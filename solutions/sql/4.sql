SELECT c.name, COUNT(*) AS failed_count
FROM customers AS c
JOIN calls AS a ON a.customer_id = c.id
WHERE a.status = 'failed'
GROUP BY c.id, c.name
HAVING COUNT(*) >= 1
ORDER BY c.name;
