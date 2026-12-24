CREATE TABLE IF NOT EXISTS items (
    id SERIAL PRIMARY KEY,
    title TEXT NOT NULL,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

INSERT INTO items (title)
SELECT v.title
FROM (VALUES
    ('Seed item 1: PostgreSQL volume persistence (Task 6)'),
    ('Seed item 2: Logical pg_dump backup check (Task 6)'),
    ('Seed item 3: Compose full-stack integration (Task 7)')
) AS v(title)
WHERE NOT EXISTS (SELECT 1 FROM items LIMIT 1);
