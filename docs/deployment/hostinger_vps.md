# TRENDORA AI — Hostinger VPS + Vercel Production Deployment Guide (Milestone 07)

This guide keeps **existing Hostinger VPS websites, Nginx configs, and services untouched** while deploying TRENDORA's CPU-only API, PostgreSQL database, Playwright Chromium renderer, and TTL cleanup worker behind HTTPS, then wiring the Vercel frontend (`https://trendora-ai-six.vercel.app`) to it.

---

## Step 1 — Run Read-Only Preflight Audit on Hostinger VPS (Mandatory First Step)

Do not edit Nginx or launch containers before checking existing OS, CPU, RAM, disk space, and listening ports:

```bash
ssh <user>@<vps-ip>
mkdir -p /opt && cd /opt
git clone https://github.com/Ajuworks96/trendora.git && cd trendora
bash infra/scripts/preflight_vps_check.sh
```

Verify:
- OS is Linux (x86_64 or arm64), Docker & Docker Compose v2 are installed (`docker compose version`).
- Free disk space `>= 8 GB` (Docker image + Chromium headless shell + fonts + database volume).
- Default port `18000` (used by `api`) is free in `ss -tulpn` output (if occupied, pick another free local port via `TRENDORA_API_PORT` in `.env`).

---

## Step 2 — Point Your API Subdomain DNS to the VPS

In your DNS provider / Hostinger DNS zone, create an **A record**:
- **Name:** `api` (or `trendora-api`) -> `api.yourdomain.com`
- **Value:** `<your-hostinger-vps-ipv4>`

*(Vercel serves the frontend over HTTPS, so modern browsers require the API endpoint `NEXT_PUBLIC_API_BASE_URL` to use HTTPS too.)*

---

## Step 3 — Configure Production `.env` Safely

```bash
cd /opt/trendora
cp .env.example .env
```

Edit `/opt/trendora/.env` with strong credentials and strict CORS origins:

```dotenv
APP_ENV=production
ALLOWED_ORIGINS=https://trendora-ai-six.vercel.app,https://trendora-ai-ajuworks96s-projects.vercel.app
POSTGRES_PASSWORD=<generate-strong-32-char-password>
DATABASE_URL=postgresql+psycopg://trendora:<same-password>@db:5432/trendora
TRENDORA_API_PORT=18000

VPS_PROFILE=tier_lite
UVICORN_WORKERS=1
MAX_RENDER_CONCURRENCY=1
CHROMIUM_MEMORY_LIMIT_MB=512
CHROMIUM_RECYCLE_AFTER_JOBS=50
JOB_TIMEOUT_SECONDS=45
DAILY_GEN_LIMIT_PER_IP=30
```

---

## Step 4 — Build & Start Backend Stack (`db`, `api`, `cleanup-worker`)

Because Vercel already hosts `apps/web`, only the backend profile needs to run on the 4 GB VPS by default:

```bash
docker compose --env-file .env -f infra/docker/docker-compose.yml up -d --build
docker compose --env-file .env -f infra/docker/docker-compose.yml ps
```

Verify local health on the VPS before adding Nginx:

```bash
curl -s http://127.0.0.1:18000/api/v1/health
```

Expected: `"status": "ok"`, `"db_ok": true`, `"storage_writable": true`, `"fonts_verified_count": 19`.

*(Check container RAM footprint anytime with `docker stats --no-stream`.)*

---

## Step 5 — Add Non-Destructive Nginx Virtual Host + HTTPS (Let's Encrypt)

Review existing sites first (`ls -la /etc/nginx/sites-enabled`), keep them untouched, and add only a new site config for your API subdomain (always pass `--env-file .env` to Compose so root `.env` variables interpolate cleanly):

```bash
sudo cp infra/nginx/trendora-api.conf.example /etc/nginx/sites-available/trendora-api.conf
# Replace api.example.com and port 18000 if customized
sudo nano /etc/nginx/sites-available/trendora-api.conf
sudo ln -s /etc/nginx/sites-available/trendora-api.conf /etc/nginx/sites-enabled/trendora-api.conf
sudo nginx -t && sudo systemctl reload nginx
sudo certbot --nginx -d api.yourdomain.com
```

Verify public HTTPS API health:

```bash
curl -s https://api.yourdomain.com/api/v1/health
```

---

## Step 6 — Connect Vercel Frontend (`trendora-ai`)

1. Open Vercel Dashboard -> Project **`trendora-ai`** -> **Settings -> Environment Variables**.
2. Add / update:
   - `NEXT_PUBLIC_API_BASE_URL` = `https://api.yourdomain.com`
   - `API_INTERNAL_URL` = `https://api.yourdomain.com`
3. Trigger **Redeploy** of the latest `main` production deployment (important: `NEXT_PUBLIC_*` variables are baked at Next.js build time).

---

## Step 7 — Backups & Retention Cron

Schedule automated daily compressed PostgreSQL dumps:

```bash
chmod +x /opt/trendora/infra/scripts/backup_db.sh
# Crontab entry (03:15 UTC daily):
# 15 3 * * * cd /opt/trendora && ./infra/scripts/backup_db.sh /var/backups/trendora >> /var/log/trendora_backup.log 2>&1
```

Temporary uploads (`ASSET_RETENTION_HOURS=24`) and exports (`EXPORT_RETENTION_HOURS=72`) are automatically purged by the `cleanup-worker` container.
