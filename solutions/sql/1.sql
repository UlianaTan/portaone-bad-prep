SELECT id, customer_id, seconds
FROM calls
WHERE status = 'answered' AND seconds >= 60
ORDER BY seconds DESC, id;
