CREATE EXTERNAL TABLE IF NOT EXISTS events_jsonl (
    event_id STRING,
    user_id BIGINT,
    product_id BIGINT,
    event_type STRING,
    price DOUBLE,
    ts BIGINT
)
ROW FORMAT SERDE 'org.openx.data.jsonserde.JsonSerDe'
STORED AS TEXTFILE
LOCATION 's3://mercadofacil-6325197-261416185491/comparacao/events_jsonl/';
