import csv
import json
from pathlib import Path


POSITIVAS = set(
    "excelente adorei recomendo otima rapida satisfeito perfeito "
    "funcionou bem gostei muito bastante super qualidade".split()
)

NEGATIVAS = set(
    "pessimo quebrou nao ruim defeito horrivel decepcionado "
    "fraco perda".split()
)


def analisar_texto(texto):
    tokens = texto.split()

    positivos = sum(token in POSITIVAS for token in tokens)
    negativos = sum(token in NEGATIVAS for token in tokens)

    if positivos > negativos:
        sentimento = "pos"
    elif negativos > positivos:
        sentimento = "neg"
    else:
        sentimento = "neu"

    return len(tokens), sentimento


def executar(input_path, output_path):
    resultados = []

    with Path(input_path).open(encoding="utf-8") as arquivo:
        for linha in arquivo:
            if not linha.strip():
                continue

            avaliacao = json.loads(linha)
            quantidade, sentimento = analisar_texto(
                avaliacao["text"]
            )

            resultados.append((
                avaliacao["review_id"],
                quantidade,
                sentimento,
            ))

    resultados.sort(key=lambda item: item[0])

    destino = Path(output_path)
    destino.parent.mkdir(parents=True, exist_ok=True)

    with destino.open("w", encoding="utf-8", newline="") as arquivo:
        writer = csv.writer(arquivo, lineterminator="\n")
        writer.writerow(["review_id", "tokens", "sentiment"])
        writer.writerows(resultados)