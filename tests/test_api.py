import json
import os
from concurrent.futures import ThreadPoolExecutor
from urllib.error import HTTPError
from urllib.request import Request, urlopen

import pytest


BASE_URL = os.environ.get("API_BASE_URL", "http://localhost:8000")


def consultar(caminho, metodo="GET"):
    requisicao = Request(
        BASE_URL + caminho,
        method=metodo,
    )

    try:
        resposta = urlopen(requisicao, timeout=5)
    except HTTPError as erro:
        resposta = erro

    with resposta:
        return resposta.status, json.loads(
            resposta.read().decode("utf-8")
        )


def test_health():
    assert consultar("/health") == (200, {"status": "ok"})


def test_receitas():
    status, dados = consultar("/receita-por-categoria")

    assert status == 200
    categorias = [item["category"] for item in dados]
    assert categorias == sorted(categorias)

    for item in dados:
        assert set(item) == {"category", "revenue"}
        assert isinstance(item["revenue"], str)
        assert item["revenue"] == f'{float(item["revenue"]):.2f}'


def test_categoria_livros():
    status, dados = consultar("/receita-por-categoria/livros")

    assert status == 200
    assert dados == {"category": "livros", "revenue": "885.52"}


def test_top_categorias():
    status, dados = consultar("/top-categorias")

    assert status == 200
    assert [item["rank"] for item in dados] == [1, 2, 3]
    assert [item["category"] for item in dados] == [
        "livros", "eletronicos", "moda"
    ]

    for item in dados:
        assert type(item["rank"]) is int
        for campo in ("revenue", "pct_share"):
            assert isinstance(item[campo], str)
            assert item[campo] == f'{float(item[campo]):.2f}'


def test_resumo():
    status, dados = consultar("/resumo")

    assert status == 200
    assert dados["top_category"] == "livros"
    assert dados["usuarios_com_receita"] == 6
    assert dados["event_counts"] == {
        "add_to_cart": 14,
        "purchase": 6,
        "view": 40,
    }


@pytest.mark.parametrize("caminho", [
    "/receita-por-categoria/inexistente",
    "/rota-inexistente",
])
def test_nao_encontrado(caminho):
    status, dados = consultar(caminho)

    assert status == 404
    assert isinstance(dados["erro"], str)


@pytest.mark.parametrize("metodo", [
    "POST", "PUT", "PATCH", "DELETE", "OPTIONS",
])
def test_metodo_nao_permitido(metodo):
    status, dados = consultar("/health", metodo)

    assert status == 405
    assert isinstance(dados["erro"], str)


def test_requisicoes_concorrentes():
    with ThreadPoolExecutor(max_workers=4) as executor:
        respostas = list(
            executor.map(consultar, ["/health"] * 12)
        )

    assert all(
        resposta == (200, {"status": "ok"})
        for resposta in respostas
    )

@pytest.fixture(scope="module", autouse=True)
def api_durante_testes(tmp_path_factory):
    import socket
    import subprocess
    import sys
    import time
    from pathlib import Path

    global BASE_URL

    # Permite testar um servidor externo quando solicitado explicitamente.
    if os.environ.get("API_BASE_URL"):
        yield
        return

    raiz = Path(__file__).resolve().parents[1]
    pasta = tmp_path_factory.mktemp("api")
    saida = pasta / "pipeline_summary.json"

    subprocess.run(
        [
            sys.executable, str(raiz / "src/cli.py"), "pipeline",
            "--input", str(raiz / "data/amostra"),
            "--output", str(saida),
        ],
        check=True,
        cwd=pasta,
        timeout=180,
    )

    with socket.socket() as reserva:
        reserva.bind(("127.0.0.1", 0))
        porta = reserva.getsockname()[1]

    anterior = BASE_URL
    BASE_URL = f"http://127.0.0.1:{porta}"

    with (pasta / "api.log").open("w+") as log:
        processo = subprocess.Popen(
            [
                sys.executable, str(raiz / "src/cli.py"), "api",
                "--input", str(pasta),
                "--port", str(porta),
            ],
            cwd=pasta,
            stdout=log,
            stderr=subprocess.STDOUT,
        )
        try:
            limite = time.monotonic() + 15
            while True:
                if processo.poll() is not None:
                    log.seek(0)
                    pytest.fail(f"API encerrou ao iniciar:\n{log.read()}")

                try:
                    if consultar("/health") == (200, {"status": "ok"}):
                        break
                except OSError:
                    pass

                if time.monotonic() >= limite:
                    log.seek(0)
                    pytest.fail(f"API não ficou pronta:\n{log.read()}")
                time.sleep(0.1)

            yield
        finally:
            if processo.poll() is None:
                processo.terminate()
                try:
                    processo.wait(timeout=5)
                except subprocess.TimeoutExpired:
                    processo.kill()
                    processo.wait(timeout=5)
            BASE_URL = anterior
