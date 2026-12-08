import csv
import json
from decimal import Decimal
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import unquote, urlsplit


def ler_csv(caminho):
    with caminho.open(encoding="utf-8", newline="") as arquivo:
        return list(csv.DictReader(arquivo))


def executar(input_path, port=8000):
    pasta = Path(input_path)

    receitas = [
        {
            "category": linha["category"],
            "revenue": f'{Decimal(linha["revenue"]):.2f}',
        }
        for linha in ler_csv(pasta / "revenue_by_category.csv")
    ]
    receitas.sort(key=lambda item: item["category"])

    # Confere também a existência e a leitura do ranking.
    ler_csv(pasta / "top_categories.csv")

    ranking = [
        {
            "category": linha["category"],
            "revenue": f'{Decimal(linha["revenue"]):.2f}',
            "rank": int(linha["rank"]),
            "pct_share": f'{Decimal(linha["pct_share"]):.2f}',
        }
        for linha in ler_csv(pasta / "dashboard_dataset.csv")
    ]
    ranking.sort(key=lambda item: item["rank"])

    resumo = json.loads(
        (pasta / "pipeline_summary.json").read_text(
            encoding="utf-8"
        )
    )

    por_categoria = {
        item["category"]: item for item in receitas
    }

    class Handler(BaseHTTPRequestHandler):
        def responder(self, status, dados):
            corpo = json.dumps(
                dados,
                ensure_ascii=False,
                sort_keys=True,
                allow_nan=False,
            ).encode("utf-8")

            self.send_response(status)
            self.send_header(
                "Content-Type", "application/json; charset=utf-8"
            )
            self.send_header("Content-Length", str(len(corpo)))

            if status == 405:
                self.send_header("Allow", "GET")

            self.end_headers()

            if self.command != "HEAD":
                self.wfile.write(corpo)

        def do_GET(self):
            caminho = urlsplit(self.path).path

            if caminho == "/health":
                self.responder(200, {"status": "ok"})
            elif caminho == "/receita-por-categoria":
                self.responder(200, receitas)
            elif caminho.startswith("/receita-por-categoria/"):
                categoria = unquote(
                    caminho[len("/receita-por-categoria/"):]
                )
                item = por_categoria.get(categoria)

                if item is None:
                    self.responder(
                        404, {"erro": "Categoria não encontrada"}
                    )
                else:
                    self.responder(200, item)
            elif caminho == "/top-categorias":
                self.responder(200, ranking)
            elif caminho == "/resumo":
                self.responder(200, resumo)
            else:
                self.responder(
                    404, {"erro": "Rota não encontrada"}
                )

        def metodo_nao_permitido(self):
            self.responder(
                405, {"erro": "Método não permitido"}
            )

        do_POST = metodo_nao_permitido
        do_PUT = metodo_nao_permitido
        do_PATCH = metodo_nao_permitido
        do_DELETE = metodo_nao_permitido
        do_HEAD = metodo_nao_permitido
        do_OPTIONS = metodo_nao_permitido
        do_TRACE = metodo_nao_permitido
        do_CONNECT = metodo_nao_permitido

    with ThreadingHTTPServer(("0.0.0.0", port), Handler) as servidor:
        print(f"API iniciada na porta {port}", flush=True)

        try:
            servidor.serve_forever()
        except KeyboardInterrupt:
            pass