variable "regiao" {
  type    = string
  default = "us-east-1"
}

variable "student_id" {
  type    = string
  default = "6325197"
}

variable "bucket_name" {
  type        = string
  description = "Nome globalmente unico do bucket deste projeto."
}

variable "lab_role_arn" {
  type        = string
  description = "ARN da LabRole existente."
}