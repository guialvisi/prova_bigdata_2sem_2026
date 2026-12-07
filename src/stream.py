import csv
import tempfile
from pathlib import Path

from pyspark.sql import SparkSession
from pyspark.sql.types import StringType, StructField, StructType


def executar(input_path, output_path):
    origem = Path(input_path).resolve()
    destino = Path(output_path)

    if not origem.is_file():
        raise ValueError("A entrada deve ser um arquivo JSONL")

    spark = (
        SparkSession.builder
        .master("local[2]")
        .appName("MercadoFacil-Stream")
        .config("spark.ui.enabled", "false")
        .config("spark.sql.shuffle.partitions", "2")
        .getOrCreate()
    )

    consulta = None
    contagens = {}

    def receber_contagem(lote, numero_lote):
        # O modo complete fornece a contagem acumulada.
        linhas = lote.collect()
        contagens.clear()
        contagens.update(
            (linha["event_type"], linha["count"])
            for linha in linhas
        )

    try:
        with tempfile.TemporaryDirectory() as temporario:
            pasta = Path(temporario)
            entrada = pasta / "entrada"
            entrada.mkdir()

            # Disponibiliza o arquivo para a fonte de streaming.
            (entrada / "events.jsonl").symlink_to(origem)

            schema = StructType([
                StructField("event_type", StringType(), True)
            ])

            eventos = (
                spark.readStream
                .schema(schema)
                .option("mode", "FAILFAST")
                .json(str(entrada))
            )

            acumulado = eventos.groupBy("event_type").count()

            consulta = (
                acumulado.writeStream
                .outputMode("complete")
                .foreachBatch(receber_contagem)
                .option(
                    "checkpointLocation",
                    str(pasta / "checkpoint"),
                )
                .trigger(availableNow=True)
                .start()
            )

            # Aguarda consumir toda a entrada antes de exportar.
            consulta.awaitTermination()

            destino.parent.mkdir(parents=True, exist_ok=True)

            with destino.open(
                "w", encoding="utf-8", newline=""
            ) as arquivo:
                writer = csv.writer(arquivo, lineterminator="\n")
                writer.writerow(["event_type", "count"])
                writer.writerows(sorted(contagens.items()))
    finally:
        if consulta is not None and consulta.isActive:
            consulta.stop()
        spark.stop()