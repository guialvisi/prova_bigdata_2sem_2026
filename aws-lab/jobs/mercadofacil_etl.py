import argparse

from pyspark.sql import SparkSession, Window
from pyspark.sql import functions as F


def separar_validos(df, regras, chave):
    original = F.to_json(F.struct(*[F.col(c) for c in df.columns]))
    motivos = F.concat_ws(
        ";",
        *[
            F.when(F.coalesce(condicao, F.lit(True)), F.lit(motivo))
            for motivo, condicao in regras
        ],
    )

    avaliados = (
        df.withColumn("registro_original", original)
        .withColumn("motivo", motivos)
    )

    invalidos = avaliados.filter(F.col("motivo") != "").select(
        "registro_original", "motivo"
    )

    candidatos = avaliados.filter(F.col("motivo") == "")
    janela = Window.partitionBy(chave).orderBy("registro_original")
    numerados = candidatos.withColumn("_ordem", F.row_number().over(janela))

    duplicados = numerados.filter(F.col("_ordem") > 1).select(
        "registro_original",
        F.lit(f"{chave}_duplicado").alias("motivo"),
    )

    validos = numerados.filter(F.col("_ordem") == 1).drop(
        "_ordem", "registro_original", "motivo"
    )

    return validos, invalidos.unionByName(duplicados)


def gravar(df, caminho):
    df.write.mode("overwrite").option("compression", "snappy").parquet(caminho)


def executar(raw, silver, gold, quarantine):
    spark = (
        SparkSession.builder
        .appName("MercadoFacilETL")
        .config("spark.sql.session.timeZone", "UTC")
        .config("spark.sql.shuffle.partitions", "8")
        .getOrCreate()
    )
    spark.sparkContext.setLogLevel("WARN")

    try:
        eventos = spark.read.parquet(f"{raw}/events.parquet")
        produtos = spark.read.parquet(f"{raw}/products.parquet")

        produtos_validos, produtos_invalidos = separar_validos(
            produtos,
            [
                ("product_id_invalido",
                 F.col("product_id").isNull() | (F.col("product_id") < 0)),
                ("category_ausente",
                 F.col("category").isNull()
                 | (F.length(F.trim("category")) == 0)),
                ("brand_ausente",
                 F.col("brand").isNull()
                 | (F.length(F.trim("brand")) == 0)),
                ("title_ausente",
                 F.col("title").isNull()
                 | (F.length(F.trim("title")) == 0)),
                ("price_invalido",
                 F.col("price").isNull()
                 | F.isnan("price")
                 | (F.col("price") < 0)
                 | (F.abs(F.col("price")) == F.lit(float("inf")))),
            ],
            "product_id",
        )

        eventos_validos, eventos_invalidos = separar_validos(
            eventos,
            [
                ("event_id_ausente",
                 F.col("event_id").isNull()
                 | (F.length(F.trim("event_id")) == 0)),
                ("user_id_invalido",
                 F.col("user_id").isNull() | (F.col("user_id") < 0)),
                ("product_id_invalido",
                 F.col("product_id").isNull() | (F.col("product_id") < 0)),
                ("event_type_invalido",
                 F.col("event_type").isNull()
                 | ~F.col("event_type").isin("view", "add_to_cart", "purchase")),
                ("price_invalido",
                 F.col("price").isNull()
                 | F.isnan("price")
                 | (F.col("price") < 0)
                 | (F.abs(F.col("price")) == F.lit(float("inf")))),
                ("ts_invalido",
                 F.col("ts").isNull()
                 | (F.col("ts") < 0)
                 | (F.col("ts") > 253402300799)),
            ],
            "event_id",
        )

        produtos_validos = produtos_validos.select(
            F.col("product_id").cast("long").alias("product_id"),
            "category", "brand",
            F.col("price").cast("decimal(28,8)").alias("price"),
            "title",
        )

        # Eventos sem produto válido ficam na quarentena.
        referencias = produtos_validos.select("product_id")
        sem_produto = eventos_validos.join(
            referencias, "product_id", "left_anti"
        )
        eventos_invalidos = eventos_invalidos.unionByName(
            sem_produto.select(
                F.to_json(F.struct(*[
                    F.col(c) for c in eventos.columns
                ])).alias("registro_original"),
                F.lit("produto_nao_encontrado").alias("motivo"),
            )
        )

        eventos_validos = eventos_validos.join(
            referencias, "product_id", "left_semi"
        ).select(
            "event_id",
            F.col("user_id").cast("long").alias("user_id"),
            F.col("product_id").cast("long").alias("product_id"),
            "event_type",
            F.col("price").cast("decimal(28,8)").alias("price"),
            F.col("ts").cast("long").alias("ts"),
        ).withColumn(
            "event_time", F.timestamp_seconds("ts")
        ).withColumn(
            "event_date", F.to_date("event_time")
        )

        gravar(produtos_validos, f"{silver}/products")
        gravar(eventos_validos, f"{silver}/events")
        gravar(produtos_invalidos, f"{quarantine}/products")
        gravar(eventos_invalidos, f"{quarantine}/events")

        # A gold utiliza os dados efetivamente gravados na silver.
        eventos_silver = spark.read.parquet(f"{silver}/events")
        produtos_silver = spark.read.parquet(f"{silver}/products")

        receita = (
            eventos_silver.filter(F.col("event_type") == "purchase")
            .join(
                produtos_silver.select("product_id", "category"),
                "product_id",
                "inner",
            )
            .groupBy("category")
            .agg(F.sum("price").alias("revenue"))
        )

        contagens = eventos_silver.groupBy("event_type").agg(
            F.count("*").alias("count")
        )

        gravar(receita, f"{gold}/revenue_by_category")
        gravar(contagens, f"{gold}/event_counts")

        print("ETL CONCLUIDO: silver, quarentena e duas tabelas gold.")
    finally:
        spark.stop()


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--RAW_PATH", required=True)
    parser.add_argument("--SILVER_PATH", required=True)
    parser.add_argument("--GOLD_PATH", required=True)
    parser.add_argument("--QUARANTINE_PATH", required=True)
    args, _ = parser.parse_known_args()

    executar(
        args.RAW_PATH.rstrip("/"),
        args.SILVER_PATH.rstrip("/"),
        args.GOLD_PATH.rstrip("/"),
        args.QUARANTINE_PATH.rstrip("/"),
    )