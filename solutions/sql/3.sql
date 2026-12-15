SELECT c.name, COUNT(a.id) AS answered_count,
       COALESCE(SUM(a.seconds), 0) AS total_seconds
FROM customers AS c
LEFT JOIN calls AS a ON a.customer_id = c.id AND a.status = 'answered'
GROUP BY c.id, c.name
ORDER BY c.name;
