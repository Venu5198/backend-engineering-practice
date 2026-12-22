-- Stage 9: PostgreSQL fundamentals (schema, keys, constraints, CRUD, filtering, GROUP BY).
-- Runs inside an isolated schema `sql_lab` so user_db and order_db stay clean.

DROP SCHEMA IF EXISTS sql_lab CASCADE;
CREATE SCHEMA sql_lab;
SET search_path TO sql_lab;

CREATE TABLE customers (
    id BIGSERIAL PRIMARY KEY,
    email VARCHAR(255) NOT NULL UNIQUE,
    full_name VARCHAR(120) NOT NULL,
    tier VARCHAR(20) NOT NULL DEFAULT 'standard'
        CHECK (tier IN ('standard', 'vip')),
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE TABLE orders (
    id BIGSERIAL PRIMARY KEY,
    customer_id BIGINT NOT NULL REFERENCES customers(id) ON DELETE RESTRICT,
    status VARCHAR(20) NOT NULL DEFAULT 'pending'
        CHECK (status IN ('pending', 'confirmed', 'cancelled')),
    total_amount NUMERIC(12, 2) NOT NULL CHECK (total_amount >= 0),
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE TABLE order_items (
    id BIGSERIAL PRIMARY KEY,
    order_id BIGINT NOT NULL REFERENCES orders(id) ON DELETE CASCADE,
    product_sku VARCHAR(64) NOT NULL,
    quantity INT NOT NULL CHECK (quantity > 0),
    unit_price NUMERIC(12, 2) NOT NULL CHECK (unit_price >= 0)
);

CREATE INDEX idx_orders_customer_id ON orders(customer_id);
CREATE INDEX idx_order_items_order_id ON order_items(order_id);

INSERT INTO customers (email, full_name, tier) VALUES
    ('asha@example.com', 'Asha Rao', 'vip'),
    ('ravi@example.com', 'Ravi Kumar', 'standard'),
    ('meera@example.com', 'Meera Nair', 'vip');

INSERT INTO orders (customer_id, status, total_amount) VALUES
    (1, 'confirmed', 249.98),
    (1, 'confirmed', 99.99),
    (2, 'pending',   59.99),
    (2, 'cancelled', 120.00);

INSERT INTO order_items (order_id, product_sku, quantity, unit_price) VALUES
    (1, 'KB-001', 2, 99.99),
    (1, 'MS-001', 1, 50.00),
    (2, 'KB-001', 1, 99.99),
    (3, 'MS-001', 1, 59.99),
    (4, 'MN-001', 1, 120.00);

-- SELECT with WHERE + ORDER BY
SELECT id, customer_id, status, total_amount
FROM orders
WHERE status <> 'cancelled'
ORDER BY total_amount DESC;

-- GROUP BY + HAVING
SELECT status, COUNT(*) AS order_count, SUM(total_amount) AS revenue
FROM orders
GROUP BY status
HAVING COUNT(*) >= 1
ORDER BY revenue DESC;

-- UPDATE & DELETE demonstration (inside transaction rolled back at end)
BEGIN;
UPDATE orders SET status = 'confirmed' WHERE id = 3;
DELETE FROM order_items WHERE order_id = 4;
ROLLBACK;
