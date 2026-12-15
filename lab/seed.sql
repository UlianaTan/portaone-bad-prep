INSERT INTO customers (id, name) VALUES (1, 'Ada'), (2, 'Bohdan'), (3, 'Ira'), (4, 'Oleh');
INSERT INTO calls (id, customer_id, day, status, seconds) VALUES
    (101, 1, '2026-12-01', 'answered', 60),
    (102, 1, '2026-12-01', 'failed', NULL),
    (103, 1, '2026-12-02', 'answered', 120),
    (104, 2, '2026-12-01', 'answered', 60),
    (105, 2, '2026-12-02', 'failed', NULL),
    (106, 3, '2026-12-02', 'failed', NULL),
    (107, 3, '2026-12-03', 'answered', 60);
