SELECT
    event_type,
    COUNT(*) AS quantidade,
    SUM(CAST(price AS DECIMAL(28,8))) AS valor_total
FROM events_parquet
GROUP BY event_type
ORDER BY event_type;
