import csv
from decimal import Decimal
from pathlib import Path


def executar(input_path, output_path):
    with Path(input_path).open(
        encoding="utf-8", newline=""
    ) as arquivo:
        leitor = csv.DictReader(arquivo)

        categorias = [
            {
                "category": linha["category"],
                "revenue": Decimal(linha["revenue"]),
                "rank": int(linha["rank"]),
            }
            for linha in leitor
        ]

    categorias.sort(key=lambda item: item["rank"])

    total = sum(
        (item["revenue"] for item in categorias),
        Decimal("0"),
    )

    destino = Path(output_path)
    destino.parent.mkdir(parents=True, exist_ok=True)

    with destino.open("w", encoding="utf-8", newline="") as arquivo:
        writer = csv.writer(arquivo, lineterminator="\n")
        writer.writerow([
            "category", "revenue", "rank", "pct_share"
        ])

        for item in categorias:
            percentual = (
                item["revenue"] / total * Decimal("100")
                if total != 0
                else Decimal("0")
            )

            writer.writerow([
                item["category"],
                f'{item["revenue"]:.2f}',
                item["rank"],
                f"{percentual:.2f}",
            ])