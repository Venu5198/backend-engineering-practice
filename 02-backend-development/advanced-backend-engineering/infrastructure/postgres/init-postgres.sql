-- Runs ONCE when the PostgreSQL data volume is first initialized.
-- Creates separate databases for User Service and Order Service.
-- Keeping one database per service enforces data ownership (no cross-service JOINs).

SELECT 'CREATE DATABASE user_db'
WHERE NOT EXISTS (SELECT FROM pg_database WHERE datname = 'user_db')\gexec

SELECT 'CREATE DATABASE order_db'
WHERE NOT EXISTS (SELECT FROM pg_database WHERE datname = 'order_db')\gexec
