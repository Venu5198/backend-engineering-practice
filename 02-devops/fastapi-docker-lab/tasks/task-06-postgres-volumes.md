# Task 6: PostgreSQL Named Volumes, Persistence & Logical Backups

Deploys `postgres:17-alpine` with a named volume (`lab_pgdata_t6`), inserts data through the shared FastAPI backend (`lab-api:t4`), proves persistence across container deletion, runs `pg_dump`, simulates `DROP TABLE items`, and restores from the SQL backup.

## Files

- [`../db/init.sql`](../db/init.sql) — creates `items` table and inserts 3 seed rows
- [`../backups/sample_backup.sql`](../backups/sample_backup.sql) — logical backup generated via `pg_dump` (`2,693` bytes)

## Measured Results

1. **Initial seed:** 3 rows created by `db/init.sql`.
2. **Write via FastAPI:** `POST /items` returned `{"storage_mode":"postgres","item":{"id":4,"title":"Inserted via FastAPI before container removal"}}`.
3. **Persistence check:** `docker rm -f lab-pg-t6` and recreating the container with `lab_pgdata_t6` preserved all **4 rows**.
4. **Backup:** `pg_dump -U labuser -d labdb --clean --if-exists` produced `backups/sample_backup.sql` (`2,693` bytes).
5. **Logical loss simulation:** `DROP TABLE items;` wiped the table inside the live volume (`Did not find any relations.`).
6. **Restore:** piping `sample_backup.sql` back into `psql` restored all **4 rows**.

## Why a Volume Is NOT a Backup

A Docker volume persists container disk state across container replacement, including mistakes (`DROP TABLE`, `DELETE` without `WHERE`, corrupted writes, or host disk failure). Backups require separate point-in-time snapshots (`pg_dump`, WAL archiving) stored outside the volume.

## Commands

```powershell
docker volume create lab_pgdata_t6
docker exec lab-pg-t6 pg_dump -U labuser -d labdb --clean --if-exists | Set-Content backups/sample_backup.sql -Encoding UTF8
docker exec lab-pg-t6 psql -U labuser -d labdb -c "DROP TABLE items;"
Get-Content -Raw backups/sample_backup.sql | docker exec -i lab-pg-t6 psql -U labuser -d labdb -q
```
