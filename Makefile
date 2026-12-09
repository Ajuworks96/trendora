.PHONY: api-dev web-dev test lint migrate

api-dev:
	cd apps/api && .venv/bin/uvicorn app.main:app --reload --port 8000

web-dev:
	cd apps/web && npm run dev

migrate:
	cd apps/api && .venv/bin/alembic upgrade head

test:
	apps/api/.venv/bin/pytest tests/unit -v

lint:
	apps/api/.venv/bin/ruff check apps/api apps/worker tests
	cd apps/web && npm run lint && npm run typecheck
