BEGIN;
INSERT INTO calls VALUES (108, 4, '2026-12-03', 'failed', NULL);
UPDATE calls SET status = 'answered', seconds = 15 WHERE id = 108;
DELETE FROM calls WHERE id = 102;
COMMIT;
