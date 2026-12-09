PRAGMA foreign_keys = ON;

CREATE TABLE dim_data (
    data_sk INTEGER PRIMARY KEY,
    data_completa DATE NOT NULL UNIQUE,
    ano INTEGER NOT NULL,
    mes INTEGER NOT NULL CHECK (mes BETWEEN 1 AND 12),
    dia INTEGER NOT NULL CHECK (dia BETWEEN 1 AND 31)
);

CREATE TABLE dim_produto (
    produto_sk INTEGER PRIMARY KEY,
    product_id BIGINT NOT NULL UNIQUE,
    categoria TEXT NOT NULL,
    marca TEXT NOT NULL,
    titulo TEXT NOT NULL
);

CREATE TABLE dim_usuario (
    usuario_sk INTEGER PRIMARY KEY,
    user_id BIGINT NOT NULL UNIQUE
);

CREATE TABLE dim_tipo_evento (
    tipo_evento_sk INTEGER PRIMARY KEY,
    event_type TEXT NOT NULL UNIQUE
        CHECK (event_type IN ('view', 'add_to_cart', 'purchase'))
);

CREATE TABLE fato_evento (
    event_id TEXT PRIMARY KEY NOT NULL,
    data_sk INTEGER NOT NULL REFERENCES dim_data(data_sk),
    produto_sk INTEGER NOT NULL REFERENCES dim_produto(produto_sk),
    usuario_sk INTEGER NOT NULL REFERENCES dim_usuario(usuario_sk),
    tipo_evento_sk INTEGER NOT NULL
        REFERENCES dim_tipo_evento(tipo_evento_sk),
    instante_utc TIMESTAMP NOT NULL,
    valor_evento DECIMAL(28, 8) NOT NULL CHECK (valor_evento >= 0),
    quantidade_eventos INTEGER NOT NULL DEFAULT 1
        CHECK (quantidade_eventos = 1)
);

SELECT
    d.ano,
    d.mes,
    p.categoria,
    SUM(f.valor_evento) AS receita,
    SUM(f.quantidade_eventos) AS quantidade_compras,
    SUM(f.valor_evento) / NULLIF(
        CAST(SUM(f.quantidade_eventos) AS REAL), 0
    ) AS valor_medio_por_compra
FROM fato_evento AS f
JOIN dim_data AS d ON d.data_sk = f.data_sk
JOIN dim_produto AS p ON p.produto_sk = f.produto_sk
JOIN dim_tipo_evento AS t ON t.tipo_evento_sk = f.tipo_evento_sk
WHERE t.event_type = 'purchase'
GROUP BY d.ano, d.mes, p.categoria
ORDER BY d.ano, d.mes, receita DESC, p.categoria;
