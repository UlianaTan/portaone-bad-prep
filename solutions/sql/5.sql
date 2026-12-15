WITH totals AS (
    SELECT customer_id, SUM(seconds) AS total_seconds
    FROM calls
    WHERE status = 'answered'
    GROUP BY customer_id
)
SELECT c.name, t.total_seconds,
       DENSE_RANK() OVER (ORDER BY t.total_seconds DESC) AS position
FROM totals AS t
JOIN customers AS c ON c.id = t.customer_id
ORDER BY position, c.name;
