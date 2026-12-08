import argparse

from pathlib import Path

parser = argparse.ArgumentParser()
parser.add_argument(
    "estagio",
    choices=[
        "wordcount",
        "stream",
        "nosql",
        "rdd",
        "sql",
        "ml",
        "nlp",
        "dw",
        "viz",
        "pipeline",
        "api",
    ],
    help="Estágio que será executado",
)

parser.add_argument("--input", required=True, help="Caminho dos dados de entrada")
parser.add_argument("--output", help="Caminho do arquivo de saída")
parser.add_argument("--port", type=int, default=8000, help="Porta da API")

args = parser.parse_args()

if args.estagio != "api" and not args.output:
    parser.error("--output é obrigatório para este estágio")

entrada = Path(args.input)

if not entrada.exists():
    parser.error(f"O caminho de entrada não existe: {entrada}")

if args.estagio == "wordcount":
    from wordcount import executar

    executar(args.input, args.output)
elif args.estagio == "stream":
    from stream import executar

    executar(args.input, args.output)

elif args.estagio == "nosql":
    from nosql import executar

    executar(args.input, args.output)

elif args.estagio == "rdd":
    from rdd import executar

    executar(args.input, args.output)

elif args.estagio == "sql":
    from sql import executar

    executar(args.input, args.output)

elif args.estagio == "ml":
    from ml import executar

    executar(args.input, args.output)

elif args.estagio == "nlp":
    from nlp import executar

    executar(args.input, args.output)

elif args.estagio == "dw":
    from dw import executar

    executar(args.input, args.output)

elif args.estagio == "viz":
    from viz import executar

    executar(args.input, args.output)

elif args.estagio == "pipeline":
    from pipeline import executar

    executar(args.input, args.output)

elif args.estagio == "api":
    from api import executar

    executar(args.input, args.port)    

else:
    parser.error(f"Estágio ainda não implementado: {args.estagio}")