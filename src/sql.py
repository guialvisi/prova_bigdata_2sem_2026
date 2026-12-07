import csv
from pathlib import Path

from pyspark.sql import SparkSession


def executar(input_path, output_path):
    entrada = Path(input_path).resolve()

    spark = (
        SparkSession.builder
        .master("local[2]")
        .appName("MercadoFacil-ReceitaPorCategoria")
        .config("spark.ui.enabled", "false")
        .config("spark.sql.shuffle.partitions", "2")
        .getOrCreate()
    )

    try:
        eventos = spark.read.parquet(
            str(entrada / "events.parquet")
        )
        produtos = spark.read.parquet(
            str(entrada / "products.parquet")
        )

        eventos.createOrReplaceTempView("events")
        produtos.createOrReplaceTempView("products")

        resultado = spark.sql("""
            SELECT
                p.category,
                SUM(CAST(e.price AS DECIMAL(28, 8))) AS revenue
            FROM events AS e
            INNER JOIN products AS p
                ON e.product_id = p.product_id
            WHERE e.event_type = 'purchase'
            GROUP BY p.category
            ORDER BY p.category ASC
        """)

        destino = Path(output_path)
        destino.parent.mkdir(parents=True, exist_ok=True)

        with destino.open("w", encoding="utf-8", newline="") as arquivo:
            writer = csv.writer(arquivo, lineterminator="\n")
            writer.writerow(["category", "revenue"])

            for linha in resultado.toLocalIterator():
                writer.writerow([
                    linha["category"],
                    f'{linha["revenue"]:.2f}',
                ])
    finally:
        spark.stop()