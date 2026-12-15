SELECT c.name, COUNT(a.id) AS call_count
FROM customers AS c
LEFT JOIN calls AS a ON a.customer_id = c.id
GROUP BY c.id, c.name
ORDER BY c.name;
