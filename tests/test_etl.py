import importlib.util
from collections import Counter
from pathlib import Path

import pyarrow as pa
import pyarrow.parquet as pq


def test_etl_quarentena(tmp_path):
    raiz = Path(__file__).resolve().parents[1]
    caminho_job = raiz / "aws-lab/jobs/mercadofacil_etl.py"
    spec = importlib.util.spec_from_file_location("mercadofacil_etl", caminho_job)
    modulo = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(modulo)

    raw = tmp_path / "raw"
    raw.mkdir()

    esquema_produtos = pa.schema([
        ("product_id", pa.int64()),
        ("category", pa.string()),
        ("brand", pa.string()),
        ("price", pa.float64()),
        ("title", pa.string()),
    ])
    produto = {
        "product_id": 1, "category": "livros",
        "brand": "marca", "price": 10.0, "title": "Livro",
    }
    produtos = [
        produto,
        dict(produto),
        {**produto, "product_id": 2, "category": None},
    ]

    esquema_eventos = pa.schema([
        ("event_id", pa.string()),
        ("user_id", pa.int64()),
        ("product_id", pa.int64()),
        ("event_type", pa.string()),
        ("price", pa.float64()),
        ("ts", pa.int64()),
    ])
    evento = {
        "event_id": "evt-ok", "user_id": 10, "product_id": 1,
        "event_type": "purchase", "price": 10.0, "ts": 1704067200,
    }
    eventos = [
        evento,
        dict(evento),
        {**evento, "event_id": None},
        {**evento, "event_id": "evt-negativo", "price": -1.0},
        {**evento, "event_id": "evt-nan", "price": float("nan")},
        {**evento, "event_id": "evt-infinito", "price": float("inf")},
        {**evento, "event_id": "evt-tipo", "event_type": "invalido"},
        {**evento, "event_id": "evt-ts", "ts": None},
        {**evento, "event_id": "evt-orfa", "product_id": 999},
    ]

    pq.write_table(
        pa.Table.from_pylist(produtos, schema=esquema_produtos),
        raw / "products.parquet",
    )
    pq.write_table(
        pa.Table.from_pylist(eventos, schema=esquema_eventos),
        raw / "events.parquet",
    )

    silver = tmp_path / "silver"
    gold = tmp_path / "gold"
    quarantine = tmp_path / "quarantine"

    modulo.executar(str(raw), str(silver), str(gold), str(quarantine))

    def ler(caminho):
        return pq.read_table(caminho).to_pylist()

    eventos_validos = ler(silver / "events")
    produtos_validos = ler(silver / "products")
    erros_eventos = ler(quarantine / "events")
    erros_produtos = ler(quarantine / "products")

    assert len(eventos_validos) == 1
    assert eventos_validos[0]["event_id"] == "evt-ok"
    assert len(produtos_validos) == 1
    assert produtos_validos[0]["product_id"] == 1

    assert Counter(r["motivo"] for r in erros_eventos) == Counter({
        "event_id_duplicado": 1,
        "event_id_ausente": 1,
        "price_invalido": 3,
        "event_type_invalido": 1,
        "ts_invalido": 1,
        "produto_nao_encontrado": 1,
    })
    assert Counter(r["motivo"] for r in erros_produtos) == Counter({
        "product_id_duplicado": 1,
        "category_ausente": 1,
    })

    assert len(eventos_validos) + len(erros_eventos) == len(eventos)
    assert len(produtos_validos) + len(erros_produtos) == len(produtos)
    assert all(r["registro_original"] for r in erros_eventos + erros_produtos)

    receitas = ler(gold / "revenue_by_category")
    assert len(receitas) == 1
    assert receitas[0]["category"] == "livros"
    assert str(receitas[0]["revenue"]) == "10.00000000"
    assert ler(gold / "event_counts") == [
        {"event_type": "purchase", "count": 1}
    ]