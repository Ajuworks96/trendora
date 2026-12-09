# ADR-002: PostgreSQL `FOR UPDATE SKIP LOCKED` Job Queue Over Redis/Celery

- **Status:** Accepted (Milestone 00)
- **Context:** Hosting on a 4 GB–8 GB CPU-only Hostinger VPS leaves limited memory headroom alongside Next.js, FastAPI, PostgreSQL, and a headless Chromium render worker.
- **Decision:** Use PostgreSQL 16 (`generation_jobs` table with partial index on `status = 'queued'` and atomic `SELECT ... FOR UPDATE SKIP LOCKED`) instead of deploying Redis + Celery/RQ.
- **Consequences:**
  - Eliminates an entire stateful broker container (~80–150 MB RAM saved plus operational simplicity).
  - Keeps job state, retries, timings, and Creative Documents ACID-consistent in one database.
  - Supports horizontal scaling of render workers on larger VPS tiers without code rewrites.
