import csv
import json
import subprocess
import sys
from collections import Counter
from pathlib import Path


def ler_csv(caminho):
    with caminho.open(encoding="utf-8", newline="") as arquivo:
        return list(csv.DictReader(arquivo))


def executar(input_path, output_path):
    entrada = Path(input_path).resolve()
    destino = Path(output_path).resolve()
    destino.parent.mkdir(parents=True, exist_ok=True)

    # Mantém os resultados disponíveis para consulta pela API.
    pasta = destino.parent
    cli = Path(__file__).resolve().with_name("cli.py")

    etapas = [
        ("wordcount", entrada / "titles.txt", "wordcount.csv"),
        ("stream", entrada / "events.jsonl", "event_counts.csv"),
        ("nosql", entrada / "products.json", "catalog_query.json"),
        ("rdd", entrada / "events.jsonl", "revenue_by_user.csv"),
        ("sql", entrada, "revenue_by_category.csv"),
        ("ml", entrada / "features.parquet", "ml_metrics.json"),
        ("nlp", entrada / "reviews.jsonl", "sentiment.csv"),
        (
            "dw",
            pasta / "revenue_by_category.csv",
            "top_categories.csv",
        ),
        (
            "viz",
            pasta / "top_categories.csv",
            "dashboard_dataset.csv",
        ),
    ]

    caminhos = [pasta / nome for _, _, nome in etapas]
    if destino in caminhos:
        raise ValueError(
            "O resumo deve ter um nome diferente dos arquivos dos estágios"
        )

    for estagio, origem, nome_saida in etapas:
        print(f"Executando: {estagio}", flush=True)

        subprocess.run(
            [
                sys.executable,
                str(cli),
                estagio,
                "--input",
                str(origem),
                "--output",
                str(pasta / nome_saida),
            ],
            check=True,
        )

    eventos = ler_csv(pasta / "event_counts.csv")
    usuarios = ler_csv(pasta / "revenue_by_user.csv")
    categorias = ler_csv(pasta / "top_categories.csv")
    sentimentos = ler_csv(pasta / "sentiment.csv")

    categorias.sort(key=lambda linha: int(linha["rank"]))

    produtos = json.loads(
        (pasta / "catalog_query.json").read_text(encoding="utf-8")
    )
    metricas = json.loads(
        (pasta / "ml_metrics.json").read_text(encoding="utf-8")
    )

    contagem_sentimentos = Counter(
        linha["sentiment"] for linha in sentimentos
    )

    resumo = {
        "event_counts": {
            linha["event_type"]: int(linha["count"])
            for linha in eventos
        },
        "products_por_categoria": produtos,
        "usuarios_com_receita": len(usuarios),
        "categorias_ranqueadas": [
            linha["category"] for linha in categorias
        ],
        "top_category": (
            categorias[0]["category"] if categorias else None
        ),
        "ml_accuracy": metricas["accuracy"],
        "sentiment_counts": {
            sentimento: contagem_sentimentos[sentimento]
            for sentimento in ("neg", "neu", "pos")
        },
    }

    destino.write_text(
        json.dumps(
            resumo,
            ensure_ascii=False,
            sort_keys=True,
            allow_nan=False,
        ) + "\n",
        encoding="utf-8",
    )