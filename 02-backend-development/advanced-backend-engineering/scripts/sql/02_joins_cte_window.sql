-- Stage 10a: JOINs, subqueries, CTEs, and window functions.
-- Run after 01_schema_and_crud.sql.

SET search_path TO sql_lab;

-- 1. INNER JOIN vs LEFT JOIN (Meera has 0 orders; LEFT JOIN preserves her)
SELECT c.full_name, COUNT(o.id) AS orders_count, COALESCE(SUM(o.total_amount), 0) AS total_spent
FROM customers c
LEFT JOIN orders o ON o.customer_id = c.id AND o.status <> 'cancelled'
GROUP BY c.id, c.full_name
ORDER BY total_spent DESC;

-- 2. Subquery: customers whose non-cancelled spend beats the average order total
SELECT full_name
FROM customers
WHERE id IN (
    SELECT customer_id
    FROM orders
    WHERE status <> 'cancelled'
      AND total_amount > (SELECT AVG(total_amount) FROM orders WHERE status <> 'cancelled')
);

-- 3. CTE (WITH): readable multi-step revenue rollup per SKU
WITH active_items AS (
    SELECT oi.product_sku, oi.quantity, oi.unit_price
    FROM order_items oi
    JOIN orders o ON o.id = oi.order_id
    WHERE o.status <> 'cancelled'
),
sku_totals AS (
    SELECT
        product_sku,
        SUM(quantity) AS units_sold,
        SUM(quantity * unit_price) AS sku_revenue
    FROM active_items
    GROUP BY product_sku
)
SELECT product_sku, units_sold, sku_revenue
FROM sku_totals
ORDER BY sku_revenue DESC;

-- 4. Window functions: rank orders per customer and compute running spend
SELECT
    c.full_name,
    o.id AS order_id,
    o.total_amount,
    ROW_NUMBER() OVER (PARTITION BY o.customer_id ORDER BY o.created_at, o.id) AS order_seq,
    RANK() OVER (ORDER BY o.total_amount DESC) AS global_rank,
    SUM(o.total_amount) OVER (PARTITION BY o.customer_id ORDER BY o.id) AS running_spend
FROM orders o
JOIN customers c ON c.id = o.customer_id
WHERE o.status <> 'cancelled'
ORDER BY c.full_name, order_seq;
