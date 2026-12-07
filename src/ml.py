import json
from pathlib import Path

import pandas as pd
from sklearn.metrics import accuracy_score
from sklearn.model_selection import train_test_split
from sklearn.tree import DecisionTreeClassifier


def executar(input_path, output_path):
    dados = pd.read_parquet(input_path)

    # Mantém exatamente as variáveis e a ordem exigidas.
    atributos = dados[["price", "price_ratio", "user_bucket"]]
    alvo = dados["converteu"]

    x_treino, x_teste, y_treino, y_teste = train_test_split(
        atributos,
        alvo,
        test_size=0.3,
        random_state=42,
        shuffle=True,
    )

    modelo = DecisionTreeClassifier(random_state=42)
    modelo.fit(x_treino, y_treino)

    previsoes = modelo.predict(x_teste)
    acuracia = round(
        float(accuracy_score(y_teste, previsoes)),
        4,
    )

    destino = Path(output_path)
    destino.parent.mkdir(parents=True, exist_ok=True)
    destino.write_text(
        json.dumps(
            {"accuracy": acuracia},
            sort_keys=True,
            allow_nan=False,
        ) + "\n",
        encoding="utf-8",
    )