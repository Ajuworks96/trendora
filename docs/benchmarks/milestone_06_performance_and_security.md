# Milestone 06 — Testing, Security Hardening & CPU Resource Benchmark

## 1. Test Coverage Summary

Executed against the complete monorepo via `RUN_DB_INTEGRATION_TESTS=1 apps/api/.venv/bin/pytest tests -v`:

| Suite | Scope | Verified Cases | Status |
| :--- | :--- | :---: | :--- |
| `tests/integration/test_postgres_health.py` | PostgreSQL 18 schema, connection latency, all 7 foundation tables | 1 | Passed |
| `tests/unit/test_foundation.py` | 6 output formats, 19 SIL OFL 1.1 fonts, storage traversal lock, schema v1.0.0, capabilities readiness | 5 | Passed |
| `tests/unit/test_intelligence.py` | Multilingual/Manglish detection, Text-Lock (conjuncts/chillaksharam/entities), 3 distinct specs, safety blocklist, Ollama timeout fallback | 7 | Passed |
| `tests/unit/test_design_engine.py` | 16 curated styles, Malayalam grapheme wrapping, EXIF strip & upload security, Make It Mine CV heuristics, all 6 formats geometry | 5 | Passed |
| `tests/rendering/test_export_pipeline.py` | Playwright PNG/JPEG/SVG export, photo arch masking, Engine 06 contrast/overflow repair loop, retention cleanup | 4 | Passed |
| `tests/rendering/test_multilingual_stress.py` | All 19 bundled fonts loaded & shaped in Chromium HarfBuzz, 125+ char Malayalam & mixed overflow stress across 4 formats | 2 | Passed |
| `tests/security/test_security.py` | Security headers, traversal rejection, malicious SVG/HTML uploads, CSS/XSS escaping, Chromium SSRF blocking, 429 IP rate limiting | 5 | Passed |
| `tests/performance/test_resource_budget.py` | Compose latency, Chromium PNG/JPEG render latency, and Python + Chrome peak RSS budget | 1 | Passed |
| **Total** | | **30** | **30 Passed** |

Static analysis & frontend build checks:
- `apps/api/.venv/bin/ruff check apps/api apps/worker tests infra/scripts`: `All checks passed!`
- `apps/web`: `tsc --noEmit` (0 errors) and `eslint .` (0 errors/warnings).

---

## 2. Measured CPU & Memory Consumption (`benchmark_cpu.py`)

Measured locally on macOS arm64 (CPU-only, `LLM_PROVIDER=rules`, `VISION_PROVIDER=heuristic_cv`, `ENABLE_REMBG=false`, `MAX_RENDER_CONCURRENCY=1`):

| Metric | Measured Value | Notes |
| :--- | :---: | :--- |
| Engine 01–05 Compose Latency (3 variations) | **8.8 ms** | Rules + Engine 02–05 full JSON document suite |
| Cold Chromium Render + Engine 06 + PNG Export (`1080×1920`) | **754.5 ms** | Starts single Chromium process, loads local fonts, runs 10 checks |
| Warm Chromium Render + Engine 06 + JPEG Export (`1080×1920`) | **204.5 ms** | Reuses warm thread-affine browser instance |
| Python + Headless Chrome Process Tree Peak RSS | **651.8 MB** | Measured via `ps` on Python API + Playwright driver + Chrome helpers |

### 4 GB Hostinger VPS (`tier_lite`) Fit Assessment
- **Observed Headless Render + API Tree (`~652 MB`)**: Leaves generous headroom on a 4 GB RAM VPS alongside Next.js standalone (`~90–160 MB`), PostgreSQL (`~150–250 MB` tuned), Nginx, and OS memory.
- **Note on Linux vs macOS**: macOS numbers used desktop `/Applications/Google Chrome.app` binary; Linux Docker production will use `chromium` / `playwright-chromium` headless shell under `MAX_RENDER_CONCURRENCY=1` and `CHROMIUM_RECYCLE_AFTER_JOBS=50` (actual Hostinger VPS RSS should be measured post-Milestone 07 deploy via `docker stats`).

---

## 3. Security & Privacy Controls Verified

- **CSS & Prompt Injection Guard**: `apps/api/app/schemas/document.py` strictly validates hex/rgb/rgba colors, safe font names, safe asset IDs, and canvas dimensions (`<= 2500px`) before rendering; `html_serializer.py` and `svg_exporter.py` HTML-escape all user copy.
- **Chromium SSRF Isolation**: Every render context uses `context.route("**/*", ...)` fulfilling strictly allowlisted virtual `https://trendora.local/` font and asset paths while calling `route.abort()` on all external HTTP/HTTPS requests.
- **Upload Hardening & Privacy**: Magic-byte + Pillow `.verify()` validation rejects SVG/HTML/corrupted payloads (`415`), enforces upload byte & pixel caps, strips EXIF/GPS metadata, restricts storage keys against traversal (`is_relative_to`), and supports immediate deletion via `DELETE /api/v1/assets/{asset_id}` plus TTL cleanup (`worker/cleanup.py`).
- **Rate Limiting**: `apps/api/app/core/rate_limit.py` enforces configurable `daily_gen_limit_per_ip` across `/compose`, `/export`, and `/upload`, returning HTTP `429` with `Retry-After`.

---

## 4. Responsive & End-to-End Browser Verification

Tested across **5 breakpoints** (`1440×900`, `1024×768`, `768×1024`, `390×844`, `360×800`) and all 5 public routes (`/`, `/explore`, `/trending`, `/styles`, `/creations`):
- **25 viewport-route combinations**: Zero horizontal overflow (`scrollWidth <= innerWidth`), zero broken images, zero console/page errors.
- **Interactive flows verified**: `Surprise Me` -> Compose -> Variation switching -> `360px` mobile `Resize` (`1080×1080`), Make It Mine reference upload + Pillow CV palette composition, portrait upload + `1080×1920` PNG download (`874 KB`).
