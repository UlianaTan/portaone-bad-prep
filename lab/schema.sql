CREATE TABLE customers (
    id INTEGER PRIMARY KEY,
    name VARCHAR(80) NOT NULL UNIQUE
);

CREATE TABLE calls (
    id INTEGER PRIMARY KEY,
    customer_id INTEGER NOT NULL REFERENCES customers (id),
    day DATE NOT NULL,
    status VARCHAR(12) NOT NULL CHECK (status IN ('answered', 'failed')),
    seconds INTEGER CHECK (seconds >= 0),
    CHECK (
        (status = 'answered' AND seconds IS NOT NULL)
        OR (status = 'failed' AND seconds IS NULL)
    )
);
