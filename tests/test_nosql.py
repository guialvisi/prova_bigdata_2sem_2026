import json
import sys
from pathlib import Path

from hypothesis import given, strategies as st

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from nosql import parse_catalogo, print_catalogo


produto = st.fixed_dictionaries({
    "product_id": st.one_of(
        st.integers(min_value=0, max_value=1_000_000),
        st.integers(min_value=0, max_value=1_000_000).map(str),
    ),
    "category": st.text(max_size=40),
    "brand": st.text(max_size=40),
    "price": st.one_of(
        st.floats(
            min_value=0,
            max_value=1_000_000,
            allow_nan=False,
            allow_infinity=False,
        ),
        st.integers(min_value=0, max_value=100_000).map(str),
    ),
    "title": st.text(max_size=100),
})


@given(st.lists(produto, max_size=30))
def test_catalogo_ida_e_volta(produtos):
    texto = json.dumps(produtos)
    normalizados = parse_catalogo(texto)

    reconstruidos = parse_catalogo(
        print_catalogo(normalizados)
    )

    assert reconstruidos == normalizados

    for documento in reconstruidos:
        assert list(documento) == [
            "product_id", "category", "brand", "price", "title"
        ]
        assert type(documento["product_id"]) is int
        assert type(documento["price"]) is float