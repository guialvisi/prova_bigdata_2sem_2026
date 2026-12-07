import csv
import json
from decimal import Decimal
from operator import add
from pathlib import Path

from pyspark import SparkConf, SparkContext


def executar(input_path, output_path):
    configuracao = (
        SparkConf()
        .setMaster("local[2]")
        .setAppName("MercadoFacil-ReceitaPorUsuario")
        .set("spark.ui.enabled", "false")
    )

    contexto = SparkContext.getOrCreate(configuracao)

    try:
        eventos = (
            contexto
            .textFile(str(Path(input_path).resolve()))
            .filter(lambda linha: bool(linha.strip()))
            .map(lambda linha: json.loads(linha, parse_float=Decimal))
        )

        compras = eventos.filter(
            lambda evento: evento["event_type"] == "purchase"
        )

        valores = compras.map(
            lambda evento: (
                int(evento["user_id"]),
                Decimal(str(evento["price"])),
            )
        )

        receitas = valores.reduceByKey(add).sortByKey()

        destino = Path(output_path)
        destino.parent.mkdir(parents=True, exist_ok=True)

        with destino.open("w", encoding="utf-8", newline="") as arquivo:
            writer = csv.writer(arquivo, lineterminator="\n")
            writer.writerow(["user_id", "revenue"])

            for usuario, receita in receitas.toLocalIterator():
                writer.writerow([usuario, f"{receita:.2f}"])
    finally:
        contexto.stop()