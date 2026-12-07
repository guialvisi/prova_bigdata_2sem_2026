import json

from collections import Counter
from pathlib import Path

def parse_catalogo(texto):
    produtos = json.loads(texto)

    if not isinstance(produtos, list):
        raise ValueError("O catálogo deve ser uma lista de produtos")

    return [
        {
            "product_id": int(produto["product_id"]),
            "category": produto["category"],
            "brand": produto["brand"],
            "price": float(produto["price"]),
            "title": produto["title"],
        }
        for produto in produtos
    ]


def print_catalogo(produtos):
    return json.dumps(
        produtos,
        ensure_ascii=False,
        allow_nan=False,
    )

def contar_por_categoria(documentos):
    return dict(
        sorted(
            Counter(
                produto["category"]
                for produto in documentos
            ).items()
        )
    )


def executar(input_path, output_path):
    texto = Path(input_path).read_text(encoding="utf-8")
    documentos = parse_catalogo(texto)
    resultado = contar_por_categoria(documentos)

    destino = Path(output_path)
    destino.parent.mkdir(parents=True, exist_ok=True)
    destino.write_text(
        json.dumps(
            resultado,
            ensure_ascii=False,
            sort_keys=True,
            allow_nan=False,
        ) + "\n",
        encoding="utf-8",
    )