terraform {
  required_version = ">= 1.5.0"

  required_providers {
    aws = {
      source  = "hashicorp/aws"
      version = "= 5.31.0"
    }
  }
}

provider "aws" {
  region = var.regiao

  default_tags {
    tags = {
      Projeto  = "mercadofacil"
      Aluno    = var.student_id
      Ambiente = "LearnerLab"
    }
  }
}

locals {
  prefixo = "mercadofacil-${var.student_id}"
  s3      = "s3://${terraform_data.lake.output.bucket}"
}

resource "terraform_data" "lake" {
  input = {
    bucket = var.bucket_name
    region = var.regiao
  }

  triggers_replace = [var.bucket_name, var.regiao]

  provisioner "local-exec" {
    interpreter = ["/bin/bash", "-c"]

    environment = {
      BUCKET_NAME   = self.input.bucket
      BUCKET_REGION = self.input.region
    }

    command = <<-EOT
      set -euo pipefail
      if ! /usr/local/bin/aws s3api head-bucket \
        --bucket "$BUCKET_NAME" \
        --region "$BUCKET_REGION" >/dev/null 2>&1; then
        if [ "$BUCKET_REGION" = "us-east-1" ]; then
          /usr/local/bin/aws s3api create-bucket \
            --bucket "$BUCKET_NAME" \
            --region "$BUCKET_REGION"
        else
          /usr/local/bin/aws s3api create-bucket \
            --bucket "$BUCKET_NAME" \
            --region "$BUCKET_REGION" \
            --create-bucket-configuration "LocationConstraint=$BUCKET_REGION"
        fi
      fi
    EOT
  }

  provisioner "local-exec" {
    when        = destroy
    interpreter = ["/bin/bash", "-c"]

    environment = {
      BUCKET_NAME   = self.input.bucket
      BUCKET_REGION = self.input.region
    }

    command = <<-EOT
      set -euo pipefail
      /usr/local/bin/aws s3 rb "s3://$BUCKET_NAME" \
        --force --region "$BUCKET_REGION"
    EOT
  }
}

resource "aws_s3_bucket_public_access_block" "lake" {
  bucket = terraform_data.lake.output.bucket

  block_public_acls       = true
  block_public_policy     = true
  ignore_public_acls      = true
  restrict_public_buckets = true
}

resource "aws_s3_bucket_server_side_encryption_configuration" "lake" {
  bucket = terraform_data.lake.output.bucket

  rule {
    apply_server_side_encryption_by_default {
      sse_algorithm = "AES256"
    }
  }
}

resource "aws_s3_object" "job" {
  bucket       = terraform_data.lake.output.bucket
  key          = "scripts/mercadofacil_etl.py"
  source       = "${path.module}/../jobs/mercadofacil_etl.py"
  source_hash  = filemd5("${path.module}/../jobs/mercadofacil_etl.py")
  content_type = "text/x-python"
}

resource "aws_glue_catalog_database" "gold" {
  name = "mercadofacil_${var.student_id}"
}

resource "aws_glue_job" "etl" {
  name              = "${local.prefixo}-etl"
  role_arn          = var.lab_role_arn
  glue_version      = "4.0"
  worker_type       = "G.1X"
  number_of_workers = 2
  timeout           = 20
  max_retries       = 0

  command {
    name            = "glueetl"
    python_version  = "3"
    script_location = "${local.s3}/${aws_s3_object.job.key}"
  }

  execution_property {
    max_concurrent_runs = 1
  }

  default_arguments = {
    "--job-language"                     = "python"
    "--job-bookmark-option"              = "job-bookmark-disable"
    "--enable-metrics"                   = ""
    "--enable-continuous-cloudwatch-log" = "true"
    "--TempDir"                          = "${local.s3}/temp/"
    "--RAW_PATH"                         = "${local.s3}/raw/amostra"
    "--SILVER_PATH"                      = "${local.s3}/silver/amostra"
    "--GOLD_PATH"                        = "${local.s3}/gold/amostra"
    "--QUARANTINE_PATH"                  = "${local.s3}/quarantine/amostra"
  }
}

resource "aws_glue_crawler" "gold" {
  name          = "${local.prefixo}-gold"
  database_name = aws_glue_catalog_database.gold.name
  role          = var.lab_role_arn

  s3_target {
    path = "${local.s3}/gold/escala/revenue_by_category/"
  }

  s3_target {
    path = "${local.s3}/gold/escala/event_counts/"
  }

  schema_change_policy {
    update_behavior = "UPDATE_IN_DATABASE"
    delete_behavior = "LOG"
  }
}

resource "aws_athena_workgroup" "consultas" {
  name          = local.prefixo
  force_destroy = true

  configuration {
    enforce_workgroup_configuration    = true
    publish_cloudwatch_metrics_enabled = true

    result_configuration {
      output_location = "${local.s3}/athena-results/"

      encryption_configuration {
        encryption_option = "SSE_S3"
      }
    }
  }
}