import csv
from operator import add
from pathlib import Path

from pyspark.sql import SparkSession


def executar(input_path, output_path):
    spark = (
        SparkSession.builder
        .master("local[2]")
        .appName("MercadoFacil-WordCount")
        .config("spark.ui.enabled", "false")
        .getOrCreate()
    )

    try:
        # Map: separa as palavras e associa cada ocorrência ao valor 1.
        palavras = spark.sparkContext.textFile(
            str(Path(input_path).resolve())
        )
        pares = palavras.flatMap(str.split).map(
            lambda palavra: (palavra, 1)
        )

        # Shuffle e reduce: reúne as palavras iguais e soma suas ocorrências.
        contagens = pares.reduceByKey(add)

        # Contagem decrescente; palavra crescente nos empates.
        ordenadas = contagens.sortBy(
            lambda item: (-item[1], item[0])
        )

        destino = Path(output_path)
        destino.parent.mkdir(parents=True, exist_ok=True)

        with destino.open("w", encoding="utf-8", newline="") as arquivo:
            writer = csv.writer(arquivo, lineterminator="\n")
            writer.writerow(["word", "count"])

            for palavra, quantidade in ordenadas.toLocalIterator():
                writer.writerow([palavra, quantidade])
    finally:
        spark.stop()