-- Stage 10b: Transactions, SAVEPOINT, ACID, isolation levels, and EXPLAIN ANALYZE.
-- Run after 01_schema_and_crud.sql.

SET search_path TO sql_lab;

-- 1. Transaction with SAVEPOINT (partial rollback keeps valid work)
BEGIN;
INSERT INTO orders (customer_id, status, total_amount) VALUES (3, 'pending', 75.00);
SAVEPOINT after_order;
INSERT INTO order_items (order_id, product_sku, quantity, unit_price)
VALUES (currval('orders_id_seq'), 'BAD-SKU', 1, 75.00);
ROLLBACK TO SAVEPOINT after_order;
INSERT INTO order_items (order_id, product_sku, quantity, unit_price)
VALUES (currval('orders_id_seq'), 'MS-001', 1, 75.00);
COMMIT;

-- 2. Inspect current transaction isolation level (Postgres default: read committed)
SHOW default_transaction_isolation;

-- 3. Generate enough rows to compare Seq Scan vs Index Scan with EXPLAIN ANALYZE
CREATE TABLE perf_orders (
    id BIGSERIAL PRIMARY KEY,
    customer_id BIGINT NOT NULL,
    status VARCHAR(20) NOT NULL,
    amount NUMERIC(10, 2) NOT NULL
);

INSERT INTO perf_orders (customer_id, status, amount)
SELECT
    (gs % 500) + 1,
    CASE WHEN gs % 5 = 0 THEN 'cancelled' ELSE 'confirmed' END,
    (gs % 200) + 10.00
FROM generate_series(1, 20000) AS gs;

ANALYZE perf_orders;

EXPLAIN (ANALYZE, BUFFERS)
SELECT id, amount FROM perf_orders WHERE customer_id = 42 AND status = 'confirmed';

CREATE INDEX idx_perf_orders_cust_status ON perf_orders (customer_id, status);
ANALYZE perf_orders;

EXPLAIN (ANALYZE, BUFFERS)
SELECT id, amount FROM perf_orders WHERE customer_id = 42 AND status = 'confirmed';

-- Cleanup isolated lab schema when done:
DROP SCHEMA sql_lab CASCADE;
