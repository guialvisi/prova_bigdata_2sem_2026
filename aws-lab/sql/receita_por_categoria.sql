SELECT
    category,
    CAST(revenue AS DECIMAL(38, 2)) AS revenue
FROM revenue_by_category
ORDER BY revenue DESC, category ASC;
