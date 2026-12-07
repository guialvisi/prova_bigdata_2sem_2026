import argparse
import csv
from pathlib import Path

import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt


def executar(input_path, output_dir):
    with Path(input_path).open(
        encoding="utf-8", newline=""
    ) as arquivo:
        linhas = list(csv.DictReader(arquivo))

    linhas.sort(key=lambda linha: int(linha["rank"]))

    if not linhas:
        raise ValueError("O dataset do dashboard está vazio")

    categorias = [linha["category"] for linha in linhas]
    receitas = [float(linha["revenue"]) for linha in linhas]
    percentuais = [float(linha["pct_share"]) for linha in linhas]

    destino = Path(output_dir)
    destino.mkdir(parents=True, exist_ok=True)

    # Gráfico 1: comparação dos valores de receita.
    fig, ax = plt.subplots(figsize=(9, 5))
    barras = ax.barh(categorias, receitas, color="#2563eb")
    ax.invert_yaxis()
    ax.set_xlim(left=0, right=max(receitas) * 1.25)
    ax.set_xlabel("Receita")
    ax.set_title("Quais categorias do ranking geram mais receita?")
    ax.bar_label(barras, fmt="%.2f", padding=5)
    fig.tight_layout()
    fig.savefig(destino / "receita_por_categoria.png", dpi=160)
    plt.close(fig)

    # Gráfico 2: concentração acumulada da receita do ranking.
    acumulados = []
    acumulado = 0.0

    for percentual in percentuais:
        acumulado += percentual
        acumulados.append(acumulado)

    fig, ax = plt.subplots(figsize=(9, 5))
    posicoes = list(range(len(categorias)))
    ax.plot(posicoes, acumulados, marker="o", color="#15803d")
    ax.set_xticks(posicoes, categorias)
    ax.set_ylim(0, 110)
    ax.set_ylabel("Participação acumulada (%)")
    ax.set_title("Quanto da receita se concentra nas primeiras categorias?")
    ax.grid(axis="y", alpha=0.3)

    for posicao, percentual in zip(posicoes, acumulados):
        ax.annotate(
            f"{percentual:.2f}%",
            (posicao, percentual),
            xytext=(0, 8),
            textcoords="offset points",
            ha="center",
        )

    fig.tight_layout()
    fig.savefig(destino / "concentracao_receita.png", dpi=160)
    plt.close(fig)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--input", required=True)
    parser.add_argument("--output-dir", required=True)
    args = parser.parse_args()
    executar(args.input, args.output_dir)