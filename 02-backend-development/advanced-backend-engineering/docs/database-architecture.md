# Database Architecture & Trade-offs

## Polyglot Persistence Map

| Store | Service(s) | Data Owned | Why This Engine |
|---|---|---|---|
| **PostgreSQL 17** | `user-service` (`user_db`), `order-service` (`order_db`) | Users, orders, order items, status history | ACID transactions, foreign keys, CHECK constraints, JOINs, CTEs, window functions |
| **MongoDB 8.0** | `product-service` (`product_db`) | Products, flexible `attributes`, `tags`, stock | Schema flexibility per product category, fast single-document reads, atomic `$inc` updates |
| **Redis 7** | All 3 services | Product/order cache, rate limits, refresh JTIs, counters, event queue | Microsecond RAM access, TTL expiry, atomic `INCR`, lightweight FIFO lists |

## Core Comparisons

### Redis vs MongoDB vs PostgreSQL
- **Redis** is volatile-by-design speed (cache, rate limit, sessions, queues). Never use it as your sole system of record for orders or payments.
- **MongoDB** stores self-contained JSON-like documents (`attributes`, `tags`) where reads/updates target one product document at a time.
- **PostgreSQL** enforces strict relational integrity (`orders -> order_items -> order_status_history`) and multi-row ACID commits.

### Cache vs Persistent Storage
- Cache (`cache:product:{sku}`, `cache:order:{id}`) speeds up hot reads using **cache-aside**: check Redis -> on `MISS`, read DB -> write Redis with TTL.
- Every mutating write updates the DB first and **deletes** the Redis key (invalidation) so stale prices/stock/statuses are never served.
- If Redis is unreachable, `shared/redis_helpers.py` fails gracefully to DB reads (`get_cached_json` returns `None`).

### Transactions vs Atomic Operations vs Saga Compensation
- **PostgreSQL transaction**: `orders` + `order_items` + `order_status_history` commit together or roll back together (true ACID).
- **MongoDB atomic update**: `find_one_and_update({"sku": sku, "stock": {"$gte": qty}}, {"$inc": {"stock": -qty}})` checks and decrements in one indivisible document operation (prevents overselling).
- **Cross-service consistency (Saga)**: No distributed 2PC transaction exists across MongoDB and PostgreSQL. `OrderService` reserves inventory item-by-item, tracks successes, and calls `POST /api/v1/products/{sku}/restore` to **compensate** if any later reservation or the Postgres commit fails — or when an order is cancelled.

## Observed Lab Performance (Local Docker Desktop)
- **Redis cache-aside lab:** `MISS 96.3 ms` -> `HIT 1.9 ms`
- **PostgreSQL `EXPLAIN ANALYZE` (20k rows):** `Seq Scan 2.858 ms` (148 buffers) -> `Bitmap Index Scan 0.375 ms` (42 buffers)
- **MongoDB `explain`:** confirmed `IXSCAN` on compound index `idx_category_price` (`{category: 1, price: -1}`)
