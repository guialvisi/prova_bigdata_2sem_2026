CREATE EXTERNAL TABLE IF NOT EXISTS events_parquet (
    event_id STRING,
    user_id BIGINT,
    product_id BIGINT,
    event_type STRING,
    price DOUBLE,
    ts BIGINT
)
STORED AS PARQUET
LOCATION 's3://mercadofacil-6325197-261416185491/comparacao/events_parquet/';
