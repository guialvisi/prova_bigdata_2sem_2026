from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch

fig, ax = plt.subplots(figsize=(16, 10))
ax.set_xlim(0, 16)
ax.set_ylim(0, 10)
ax.axis("off")

def caixa(x, y, texto, cor="#e8f0fe", largura=3.4, altura=0.9):
    ax.add_patch(FancyBboxPatch(
        (x, y), largura, altura,
        boxstyle="round,pad=0.08",
        facecolor=cor, edgecolor="#334155", linewidth=1.2,
    ))
    ax.text(x + largura / 2, y + altura / 2, texto,
            ha="center", va="center", fontsize=10)

def seta(inicio, fim):
    ax.annotate("", xy=fim, xytext=inicio,
                arrowprops=dict(arrowstyle="->", color="#475569", lw=1.5))

ax.text(8, 9.65, "MercadoFácil — arquitetura implementada",
        ha="center", fontsize=19, weight="bold")
ax.text(8, 9.25, "Documentação da implementação · 08/12/2026",
        ha="center", fontsize=11, color="#475569")

ax.text(0.5, 8.65, "AMBIENTE LOCAL · Docker / Python / Spark",
        fontsize=12, weight="bold")
caixa(0.5, 7.25, "Dados sintéticos\nAmostra e escala")
caixa(5.0, 7.25, "run.sh / CLI\nEstágios e pipeline")
caixa(10.0, 7.25, "Resultados locais\nCSV e JSON")
caixa(9.0, 5.65, "Gráficos PNG", "#dcfce7", largura=2.7)
caixa(12.2, 5.65, "API HTTP local", "#dcfce7", largura=2.7)
seta((3.9, 7.7), (5.0, 7.7))
seta((8.4, 7.7), (10.0, 7.7))
seta((11.0, 7.25), (10.35, 6.55))
seta((12.5, 7.25), (13.55, 6.55))

ax.plot([0.4, 15.5], [5.2, 5.2], color="#cbd5e1")
ax.text(0.5, 4.8, "AWS · us-east-1 · LabRole existente",
        fontsize=12, weight="bold")
caixa(0.5, 3.3, "S3 raw\nArquivos originais", "#fff7ed")
caixa(5.0, 3.3, "Glue ETL\nEventos e produtos", "#fff7ed")
caixa(10.0, 3.3, "S3 silver\nParquet validado", "#fff7ed")
caixa(5.0, 1.75, "S3 quarentena\nOriginal e motivo", "#fee2e2")
caixa(10.0, 1.75, "S3 gold\nReceita e contagens", "#dcfce7")
caixa(0.5, 0.15, "Athena\nConsultas SQL", "#ede9fe")
caixa(5.0, 0.15, "Crawler / Data Catalog\nMetadados da gold", "#ede9fe")

seta((2.2, 7.25), (2.2, 4.2))
ax.text(2.35, 5.65, "Upload via CLI", fontsize=9)
seta((3.9, 3.75), (5.0, 3.75))
seta((8.4, 3.75), (10.0, 3.75))
seta((6.7, 3.3), (6.7, 2.65))
seta((11.7, 3.3), (11.7, 2.65))
seta((10.0, 2.1), (8.4, 0.8))
seta((5.0, 0.6), (3.9, 0.6))

ax.text(15.3, 0.25,
        "Terraform: provisionamento e remoção\n"
        "CLI: upload, disparos e consultas\n"
        "Infraestrutura removida após a execução",
        ha="right", va="bottom", fontsize=9, color="#475569")

destino = Path(__file__).resolve().parent / "img" / "arquitetura.png"
destino.parent.mkdir(parents=True, exist_ok=True)
fig.savefig(destino, dpi=160, bbox_inches="tight", facecolor="white")
plt.close(fig)
print(f"Diagrama gerado: {destino}")
