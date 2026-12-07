import csv
from decimal import Decimal
from pathlib import Path


def executar(input_path, output_path):
    with Path(input_path).open(
        encoding="utf-8", newline=""
    ) as arquivo:
        leitor = csv.DictReader(arquivo)

        categorias = [
            (linha["category"], Decimal(linha["revenue"]))
            for linha in leitor
        ]

    # Receita decrescente; categoria crescente nos empates.
    categorias.sort(key=lambda item: (-item[1], item[0]))
    selecionadas = categorias[:5]

    destino = Path(output_path)
    destino.parent.mkdir(parents=True, exist_ok=True)

    with destino.open("w", encoding="utf-8", newline="") as arquivo:
        writer = csv.writer(arquivo, lineterminator="\n")
        writer.writerow(["category", "revenue", "rank"])

        for posicao, (categoria, receita) in enumerate(
            selecionadas, start=1
        ):
            writer.writerow([
                categoria,
                f"{receita:.2f}",
                posicao,
            ])