# TRENDORA AI

**Your Idea. Ready to Post.**

TRENDORA AI is a production-oriented, CPU-first hybrid AI creative generation platform that transforms English, Malayalam, Manglish, and mixed-language prompts—alongside optional user photographs and reference designs—into ready-to-post social media creatives.

## Current Status: Milestone 01 — Project Foundation

- **Completed:** Monorepo layout, architecture documentation & ADRs, SIL OFL 1.1 bundled Malayalam/Latin fonts, PostgreSQL schema & Alembic foundation, FastAPI health/capability/format endpoints, and editorial Next.js application shell.
- **Scheduled Next (Not Yet Active):** Creative Intelligence (Milestone 02), Proprietary Layout & Visual Engine (Milestone 03), Playwright Quality & Export Worker (Milestone 04).

## Repository Layout

- `apps/web` — Next.js + TypeScript + Tailwind CSS consumer application
- `apps/api` — FastAPI + Pydantic v2 + SQLAlchemy 2.0 + Alembic backend
- `apps/worker` — Dedicated Playwright/Chromium render & TTL cleanup worker (foundation scaffold)
- `packages/schemas` — Versioned Creative Document (`v1.0.0`) & output format specs
- `packages/fonts` — Bundled SIL OFL 1.1 Malayalam & Latin typography assets
- `packages/styles` — Curated trending style registry specification
- `docs/architecture` — Milestone 00 feasibility blueprint & Architectural Decision Records
- `infra/` — Docker Compose, Nginx config templates, and Hostinger VPS preflight audit script

## Quick Verification (Local Development)

See `.env.example` for configurable resource limits and CPU-only defaults (`VPS_PROFILE=tier_lite`, `LLM_PROVIDER=rules`).
