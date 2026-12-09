# TRENDORA AI — Milestone 00: Technical Architecture & Feasibility Report

**Tagline:** *Your Idea. Ready to Post.*  
**Status:** Milestone 00 Deliverable (Architecture & Planning — Awaiting Approval Before Milestone 01)  
**Target Deployment:** Existing Hostinger CPU-based Linux VPS (hardware-agnostic via configurable limits)

---

## 1. Executive Summary & Architectural Philosophy

**TRENDORA AI** is designed as a **Deterministic-First Hybrid AI Design Platform**, not a chat wrapper, not a generative-image lottery, and not a manual Canva-style drag-and-drop editor.

The core engineering insight behind TRENDORA AI is separating **semantic creativity** from **pixel-accurate typography and layout geometry**:

1. **Never render critical text inside diffusion/AI images.** All typography is shaped and rendered as structured text layers via **HarfBuzz/Chromium** using locally bundled **SIL Open Font License 1.1** fonts (`Noto Sans Malayalam`, `Noto Serif Malayalam`, `Manjari`, `Gayathri`, `Inter`, `Manrope`, `DM Sans`, `Playfair Display`, `Space Grotesk`).
2. **Guarantee zero-LLM operability from day one.** Every single stage—multilingual prompt understanding (English, Malayalam, Manglish, mixed), creative direction, dynamic constraint-based layout, non-generative photo compositing, automated quality inspection, and PNG/JPEG/SVG export—functions on a **CPU-only VPS with zero paid APIs and zero GPU**.
3. **Layer local open-weight intelligence optionally behind strict Pydantic schemas.** When host RAM permits (e.g., 8 GB+ VPS), an optional local **Ollama** provider enriches open-ended prompt interpretation and creative copywriting without ever mutating locked user strings (`text_lock`).
4. **Enforce truth in capabilities and validation.** Automated inspection guarantees geometric, typographic, contrast, resolution, and text-lock invariants deterministically—never displaying fake AI quality scores, never regenerating user facial pixels, and never claiming VLM vision analysis when only heuristic CV analysis ran.

---

## 2. Technical Feasibility Report

This section explicitly classifies every capability of TRENDORA AI according to software budget, compute requirements, AI model dependencies, and realistic accuracy boundaries.

### 2.1 What Can Be Implemented With Zero Additional Software Budget

The entire core platform can be built and shipped commercially using free, permissively licensed open-source technologies:

| Layer | Technology | License | Commercial Use |
| :--- | :--- | :--- | :--- |
| **Frontend UI** | Next.js (App Router), React, TypeScript, Tailwind CSS | MIT / Apache 2.0 | Permitted |
| **Icons** | Lucide React | ISC | Permitted |
| **Backend API & Schemas** | Python 3.12, FastAPI, Pydantic v2, SQLAlchemy | MIT | Permitted |
| **Database & Job Queue** | PostgreSQL 16 (`FOR UPDATE SKIP LOCKED`) | PostgreSQL License | Permitted |
| **Image Processing** | Pillow, NumPy | HPND / BSD-3 | Permitted |
| **Face-Safe Smart Crop** | OpenCV (`opencv-python-headless`) + YuNet ONNX | Apache 2.0 | Permitted |
| **Optional Product Cutout** | `rembg` (`u2netp` ONNX weights, ~4.7 MB) | MIT / Apache 2.0 | Permitted |
| **Typography & Export** | Playwright + Headless Chromium (HarfBuzz + Skia) | Apache 2.0 / BSD-3 | Permitted |
| **Malayalam & Latin Fonts** | Noto Sans/Serif Malayalam, Manjari, Gayathri, Inter, Manrope, DM Sans, Playfair Display, Space Grotesk | **SIL OFL 1.1** (all 9 verified) | Permitted |
| **Optional Local LLM Runtime** | Ollama | MIT | Permitted |
| **Infrastructure** | Docker, Docker Compose, Nginx, Let's Encrypt Certbot | Apache 2.0 / BSD-2 | Permitted |

> [!NOTE]
> All 9 requested font families carry the **SIL Open Font License 1.1**, allowing free bundling, embedding, server-side rendering, and commercial creative output without runtime Google Fonts CDN dependencies.

### 2.2 What Requires Additional Computing Resources

- **Local Multilingual LLM Inference (CPU):** Running a quantized 1.7B–4B parameter model via Ollama on CPU needs **4–8 GB of dedicated free RAM** (in addition to OS, Postgres, Next.js, FastAPI, and Chromium) and adds **3–18 seconds** of latency per prompt depending on CPU core count and memory bandwidth. It is unsuitable for a 4 GB RAM VPS alongside Chromium.
- **Local Vision-Language Model (VLM) Inference (CPU):** Running a 3B–4B VLM (e.g., Gemma 3 4B Vision) on CPU requires **6–8 GB+ free RAM** just for weights + visual KV cache and typically takes **15–60+ seconds** per reference design on 2–4 vCPUs.
- **Concurrent Playwright Exports:** Each active headless Chromium render context consumes **150–400 MB RAM** (spiking higher on large canvases or high-res photos). Serving multiple concurrent users requires a bounded worker queue rather than spawning unbounded browsers.
- **Generative Image/Video Synthesis (Out of MVP Scope):** AI photo generation or video animation requires GPU VRAM or paid APIs and is explicitly deferred to Future Milestones.

### 2.3 What Can Run Without an LLM (Zero-LLM Deterministic Core)

1. **Multilingual Intent & Entity Extraction:** Unicode script classification (Malayalam `U+0D00–U+0D7F` vs Latin), Manglish phonetic lexicon & suffix heuristics, platform/format detection (`Instagram story`, `WhatsApp status`, `Reel cover`, `square`, `portrait`, `landscape`), tone/category mapping into the 16 curated styles, and automatic `text_lock` span extraction (quoted strings, Malayalam script runs, prices, phone numbers, URLs).
2. **Structured Copy Assembly:** Curated multilingual templates and emotional phrasebanks (English, Malayalam, Manglish) across categories like birthdays, friendship, hope, romance, travel, business promos, and product ads.
3. **Engine 02 (Creative Director):** Rule-driven selection of 3 genuinely distinct design directions per prompt (varying composition family, font pairing, hierarchy split, and palette treatment—never just a color swap).
4. **Engine 03 (Intelligent Layout Engine):** Constraint-based solver computing coordinates, safe margins, typographic scale ratios, grid alignment, and non-overlapping zones.
5. **Engine 04 (Visual Composition Engine):** Pillow + OpenCV YuNet face detection (`cv2.FaceDetectorYN`) to preserve faces cleanly without cutting off heads/eyes, non-generative color grading, vignettes, gradients, overlays, and aspect-ratio adaptation.
6. **Engine 05 (Typography Engine):** Browser-based HarfBuzz shaping for Malayalam chillaksharam, conjuncts, and vowel signs, plus grapheme-safe wrapping and binary-search font fitting.
7. **Engine 06 & 07 (Quality Inspector & Export):** Deterministic DOM/bounding-box/contrast/text-lock validation, bounded regeneration, and exact-pixel PNG/JPEG/conditional SVG export.

### 2.4 What Benefits From a Local LLM

- **Nuanced Original Copywriting:** Crafting fresh, natural Malayalam or English taglines, captions, and supportive subheadings for open-ended creative prompts (e.g., *"A nostalgic monsoon evening thought in Malayalam"*).
- **Manglish & Mixed-Code Disambiguation:** Understanding informal transliterated Malayalam slang, idioms, or ambiguous mixed prompts (*"oru classy perfume ad venam dark gold vibe"*).
- **Varied Creative Angles:** Generating three meaningfully distinct editorial angles (e.g., poetic/minimal vs punchy/bold vs conversational/warm) instead of selecting strictly from static phrasebanks.
- **Strict Boundary:** Even when enabled, the LLM outputs **only** structured JSON fields (category, tone, unlocked copy suggestions, layout hints) and **never** alters user-supplied `text_lock` strings.

### 2.5 What Requires an Advanced Image or Vision Model

- **Deep Semantic Layout Extraction ("Make It Mine"):** Understanding subtle typographic hierarchies, decorative framing semantics, and brand mood from an arbitrary uploaded reference graphic requires a VLM. Without a VLM, TRENDORA AI transparently uses deterministic CV heuristics (dominant k-means palette extraction, light/dark polarity, edge-density focal quadrant map, aspect ratio, and contrast ratio) combined with user-selected style tags—explicitly marking the analysis mode as `heuristic_cv` rather than `vlm`.
- **Complex Non-Human Object Cutouts:** While `u2netp` ONNX (~4.7 MB) can run on CPU in ~1–3 seconds for clean product cutouts (perfume bottle, coffee cup), cluttered multi-object scenes or hair-fine studio compositing remain imperfect without heavier matting models.
- **Original Scene/Photo Creation:** Generating photorealistic backgrounds or custom illustrations from scratch requires a diffusion model (deferred via an abstract `ImageGenerationProvider` interface).

### 2.6 What Cannot Reasonably Achieve Guaranteed Accuracy

| Area | Accuracy Limitation | Mitigation in TRENDORA AI |
| :--- | :--- | :--- |
| **AI-Generated Malayalam Copy** | Small 1.7B–4B open models occasionally generate unnatural Malayalam inflections, mixed dialect words, or stiff translations. | Activate `text_lock` whenever the user provides exact text; expose a clean inline **Edit Text** action on Results; never claim 100% grammatical accuracy. |
| **Phonetic Manglish Variants** | Manglish has no standardized spelling (*ishtam* / *ishttam* / *ishdam*; *njan* / *njaan*). | Combine phonetic normalization rules + optional LLM + inline copy review before final share. |
| **Heuristic "Make It Mine" Without VLM** | Color histograms and edge maps cannot recognize serif vs geometric fonts or abstract editorial intent in a flattened reference JPEG. | Combine CV palette/luminance/density heuristics with explicit style fallback and honest capability metadata; support optional VLM provider when hardware allows. |
| **Automated Aesthetic Perfection** | Deterministic inspectors verify math (contrast, bounds, zero overlap, resolution, text-lock), not subjective artistic brilliance. | Ground all layouts in designer-crafted composition families and curated style rules; display pass/warning checks honestly without fake "98/100 AI Quality" scores. |
| **Universal SVG Export** | Designs containing raster user photos, complex CSS blend modes, blur filters, or multi-stop vignette overlays cannot convert cleanly to pure lightweight SVG without embedding base64 rasters. | Enable SVG export **only** for vector-compatible typographic/geometric designs (`svg_compatible: true`); disable with clear reason for photo-composited designs. |

### 2.7 Recommended Most Lightweight, Practical Architecture for Initial MVP

To run reliably on an existing Hostinger CPU VPS with minimal RAM and zero external cost:

- **Eliminate unnecessary middleware:** No Redis, no Celery/RabbitMQ, no MinIO, no vector DB. Use **PostgreSQL 16** for both relational persistence and an atomic `FOR UPDATE SKIP LOCKED` job queue.
- **Keep 4 lightweight core containers (+ Nginx on host or proxy container):**
  1. `web`: Next.js (`output: "standalone"`) — ~90–150 MB RAM.
  2. `api`: FastAPI + Pydantic + Pillow + OpenCV YuNet — ~120–220 MB RAM.
  3. `worker`: Python worker holding **1 warm Playwright Chromium process** (recycling periodically) with ephemeral `BrowserContext`s — ~250–450 MB RAM during active render.
  4. `db`: PostgreSQL 16 tuned for low memory (`shared_buffers=128MB`–`256MB`) — ~80–150 MB RAM.
- **Baseline RAM footprint (without Ollama):** ~**600 MB – 1.0 GB** idle, ~**1.2 GB – 1.8 GB** under active rendering. This runs smoothly even on Hostinger's smallest **4 GB RAM (KVM 1)** VPS!
- **Optional Profile (`ollama`):** Activated via Docker Compose profile (`--profile local-llm`) and `LLM_PROVIDER=ollama` ONLY when deployed on **8 GB+ RAM (KVM 2+)** hosts.

---

## 3. System Architecture

### 3.1 High-Level Component Architecture

```mermaid
flowchart TD
    User["Mobile or Desktop Browser"] --> Nginx["Nginx Reverse Proxy (HTTPS + Rate Limit + Upload Cap)"]
    Nginx -->|"Static and SSR Routes"| Web["Next.js Frontend (TypeScript + Tailwind + Lucide)"]
    Nginx -->|"/api/v1/*"| API["FastAPI Backend (Engines 01-04 + Validation)"]

    API -->|"Persist Jobs and Docs"| DB["PostgreSQL 16 (Data + SKIP LOCKED Queue)"]
    API -->|"Store Validated Assets"| Storage["Local Persistent Storage (StorageProvider Interface)"]

    Worker["Render and AI Worker (1 Warm Chromium + Isolated Contexts)"] -->|"Poll or LISTEN Jobs"| DB
    Worker -->|"Read Uploads / Write Exports"| Storage
    Worker -->|"Optional Local Inference"| Ollama["Optional Ollama Sidecar (Qwen3 1.7B / Gemma 3 4B)"]
    API -.->|"Optional Intent Enrichment"| Ollama

    subgraph Engines["Modular 7-Engine Pipeline"]
        E1["Engine 01: Intent Understanding"]
        E2["Engine 02: AI Creative Director"]
        E3["Engine 03: Intelligent Layout Engine"]
        E4["Engine 04: Visual Composition Engine"]
        E5["Engine 05: Typography Engine (HarfBuzz)"]
        E6["Engine 06: Creative Quality Inspector"]
        E7["Engine 07: Export Engine (Playwright)"]
        E1 --> E2 --> E3 --> E4 --> E5 --> E6 --> E7
    end
```

### 3.2 Request-to-Render Execution Sequence

```mermaid
sequenceDiagram
    actor User
    participant Web as Next.js UI
    participant API as FastAPI API
    participant DB as PostgreSQL
    participant Worker as Render Worker
    participant Chrome as Warm Chromium Context

    User->>Web: Enter prompt + optional photo/reference + format
    opt Photo or Reference Uploaded
        Web->>API: POST /api/v1/assets/upload
        API->>API: Magic-byte check + Pillow EXIF strip + YuNet face box
        API->>DB: Insert asset record with TTL
        API-->>Web: asset_id + face_boxes + dimensions
    end

    Web->>API: POST /api/v1/creatives/generate
    API->>DB: Create creative_request + generation_job (queued)
    API-->>Web: 202 Accepted (job_id)

    Worker->>DB: Claim job via SELECT FOR UPDATE SKIP LOCKED
    Worker->>Worker: Engine 01 (Intent + Text-Lock) -> Engine 02 (3 Specs)
    Worker->>Worker: Engine 03 (Layout Math) + Engine 04 (Visual Prep)

    loop For each of 3 variations (max 2 bounded retries on fail)
        Worker->>Chrome: Load isolated HTML + local SIL OFL fonts (SSRF blocked)
        Chrome->>Chrome: Engine 05 HarfBuzz shape + dynamic font fit
        Chrome-->>Worker: DOM bounding boxes + computed contrast + font status
        Worker->>Worker: Engine 06 Quality Inspector check
        alt Validation Failed and Retries Remain
            Worker->>Worker: Adjust scale/wrap/scrim or fallback layout
        else Validation Passed
            Chrome-->>Worker: Capture exact-pixel PNG/JPEG (+ SVG if compatible)
        end
    end

    Worker->>DB: Save 3 Creative Documents + validation results + export IDs
    Web->>API: GET /api/v1/jobs/{job_id}
    API-->>Web: 3 ready variations + preview URLs
    User->>Web: Download, Share, Edit Text, Change Style, or Resize
```

---

## 4. Repository Structure

```text
trendora-ai/
├── apps/
│   ├── web/                          # Next.js (App Router, TypeScript, Tailwind CSS)
│   │   ├── src/
│   │   │   ├── app/                  # Landing, Results, Trending Styles, Privacy/Delete flows
│   │   │   ├── components/           # PromptBar, UploadDropzone, VariationCard, TextEditDrawer
│   │   │   ├── lib/                  # Typed API client, mobile Web Share helpers
│   │   │   └── types/                # Strict TypeScript contracts (no `any`)
│   │   └── Dockerfile
│   ├── api/                          # FastAPI HTTP service
│   │   ├── app/
│   │   │   ├── api/v1/               # Route handlers (health, assets, creatives, styles, exports)
│   │   │   ├── core/                 # Config, security, rate limiting, logging, lifecycle
│   │   │   ├── db/                   # SQLAlchemy models, migrations (Alembic), repositories
│   │   │   ├── engines/              # Shared/importable Engines 01-04 & Quality rules
│   │   │   │   ├── intent/           # Engine 01 (Ollama adapter + Rule-based parser + Text-Lock)
│   │   │   │   ├── director/         # Engine 02 (3-variation creative specification builder)
│   │   │   │   ├── layout/           # Engine 03 (Constraint solver + composition families)
│   │   │   │   ├── composition/      # Engine 04 (Pillow + YuNet + Make-It-Mine CV heuristics)
│   │   │   │   ├── inspector/        # Engine 06 (Deterministic validation + bounded retry)
│   │   │   │   └── providers/        # Interfaces: LLMProvider, VisionProvider, ImageGenProvider, StorageProvider
│   │   │   └── main.py
│   │   └── Dockerfile
│   └── worker/                       # Dedicated Playwright + Job Queue + TTL Cleanup Worker
│       ├── worker/
│       │   ├── runner.py             # Postgres SKIP LOCKED loop + concurrency semaphore
│       │   ├── renderer.py           # Engine 05 (Typography) + Engine 07 (Playwright PNG/JPEG/SVG)
│       │   ├── templates/            # Safe deterministic HTML/CSS/SVG primitive serializer
│       │   └── cleanup.py            # Periodic retention purge for expired uploads & exports
│       └── Dockerfile                # Based on Playwright Python image with bundled fonts
├── packages/
│   ├── schemas/                      # Shared JSON Schema definitions (Creative Document v1.0.0)
│   ├── styles/                       # Curated 16 Trending Style YAML/JSON definitions
│   └── fonts/                        # Locally bundled SIL OFL 1.1 .woff2 / .ttf font files + LICENSEs
├── infra/
│   ├── docker/
│   │   ├── docker-compose.yml        # Core CPU stack (web, api, worker, db)
│   │   └── docker-compose.llm.yml    # Optional Ollama override profile (8 GB+ RAM hosts)
│   ├── nginx/
│   │   └── trendora.conf.example     # Non-destructive virtual-host snippet for existing VPS Nginx
│   └── scripts/
│       ├── preflight_vps_check.sh    # Read-only Hostinger VPS resource & port audit
│       └── backup_db.sh              # Automated pg_dump rotation script
├── tests/
│   ├── unit/                         # Intent, Manglish, Text-Lock, Layout geometry tests
│   ├── rendering/                    # Malayalam HarfBuzz shaping, overflow, pixel-dimension tests
│   ├── security/                     # Magic bytes, SSRF blocking, traversal, EXIF strip tests
│   └── e2e/                          # Mobile viewport & full prompt-to-export benchmarks
├── .env.example                      # Fully documented configurable resource & model limits
└── README.md
```

---

## 5. Modular 7-Engine Architecture & CPU-Only Fallback Strategy

### Engine 01 — Intent Understanding
- **Dual Provider Pattern (`LLMProvider`):**
  - `RuleBasedIntentProvider` (Default on `<= 4 GB` RAM or when Ollama unavailable): Uses Unicode NFC normalization, Malayalam character ratio detection (`U+0D00–U+0D7F`), a curated Manglish stem/phonetic dictionary (e.g., *janmadinam*, *pirannal*, *pranayam*, *suhruth*, *kalyanam*, *pratheeksha*, *nalla*, *oru*, *venam*), platform/dimension regexes, and tone-to-style scoring.
  - `OllamaIntentProvider` (Optional on `>= 8 GB` RAM): Prompts local quantized model (`qwen3:1.7b` or `gemma3:4b`) with `format="json"` constrained to the `CreativeBrief` Pydantic schema, with a hard `timeout_seconds` (configurable, e.g., 15s) and automatic fallback to `RuleBasedIntentProvider` on timeout or schema failure.
- **Text-Lock Extraction Rules:** Automatically activates `text_lock = true` when:
  1. User explicitly toggles "Keep Exact Text" or inputs in the dedicated exact-text field.
  2. Prompt contains quoted strings (`"..."`, `'...'`, `“...”`), Malayalam script lines intended as quote/caption content, phone numbers (`+91...`, 10-digit), prices (`₹`, `Rs.`, `\$`), or URLs/handles (`@brand`, `www...`).
  3. Protected spans are stored in `locked_segments[]` and verified byte-for-byte after Engine 02 and Engine 06.

### Engine 02 — AI Creative Director
Deterministically generates **3 meaningfully distinct creative specifications** from a single `CreativeBrief` by assigning each variation a distinct **Creative Direction Profile**:
- **Variation A (Editorial Clarity):** High-contrast asymmetric grid, serif/display headline paired with neutral sans body, generous negative space (35–45%), subtle rule lines or hairline framing.
- **Variation B (Visual Storyteller / Photo-Led):** Full-bleed or masked primary visual anchor with directional gradient scrim protecting typography legibility, expressive display font, lower-third or top-third safe-area anchor.
- **Variation C (Modern Graphic / Typographic Poster):** Bold geometric framing or split-panel layout, contrasting secondary accent block, kinetic scale contrast between headline and eyebrow/CTA, structured badge or border treatment.

*(Even without an LLM, Variations A, B, and C differ in composition family, typography pairing, color polarity/treatment, and focal hierarchy—never merely swapping background colors.)*

### Engine 03 — Intelligent Layout Engine
- **Supported Formats & Platform-Specific Safe Areas:**

| Format Key | Dimensions (px) | Safe Margins (Top / Right / Bottom / Left) | Special Platform Rule |
| :--- | :---: | :---: | :--- |
| `instagram_story` | `1080 × 1920` | `250 / 72 / 320 / 72` | Clears IG profile header (top) & reply/send bar (bottom) |
| `whatsapp_status` | `1080 × 1920` | `220 / 72 / 280 / 72` | Clears WA status header & bottom caption swipe bar |
| `reel_cover` | `1080 × 1920` | `250 / 72 / 320 / 72` | **Critical:** Core headline + subject face kept inside center `1080 × 1080` (`y: 420–1500`) for IG grid 1:1/4:5 crop |
| `instagram_portrait` | `1080 × 1350` | `72 / 72 / 72 / 72` | Optimal 4:5 feed visibility; clean margin framing |
| `instagram_square` | `1080 × 1080` | `68 / 68 / 68 / 68` | Balanced 1:1 grid and carousel card composition |
| `landscape` | `1920 × 1080` | `72 / 96 / 72 / 96` | Widescreen split or cinematic letterbox layout |

- **Design Primitives & Constraint Solver:** Layouts compose reusable primitives (`background`, `gradient`, `shape`, `frame`, `image_container`, `mask`, `decorative`, `text_block`, `typography_group`). Constraints enforce:
  - Minimum gutter (`>= 24px`) between adjacent text/visual groups.
  - Hard clamping inside `safe_area`.
  - Face-avoidance constraint: if `face_preservation=true` and `face_boxes` exist, headline/body text containers are excluded from intersecting any face bounding box (with 15% padding) and placed in the largest clear luminance-stabilized zone.

### Engine 04 — Visual Composition Engine
- **Strict Non-Generative Identity Preservation:**
  - When a user uploads a photo (especially with *"without changing my face"* or portrait categories), Engine 04 performs **only deterministic optical operations**: EXIF orientation normalization, Lanczos upscaling/downscaling, **OpenCV YuNet** face/landmark detection for smart focal-point cropping (never slicing foreheads/chins), rounded/arch/editorial frame masking, Pillow/CSS color grading (warm golden hour, monochrome cinema, faded film matte), directional gradient scrims, and soft vignettes.
  - Zero facial pixels are ever regenerated or altered by AI diffusion.
- **Make It Mine (Reference Analysis):**
  - *CPU-Only Default (`heuristic_cv`):* Extracts 5-color palette via Pillow quantization/k-means, overall brightness polarity (dark/light/muted), contrast spread, edge-density grid (3×3) to infer image vs whitespace placement, and aspect ratio. Combines this with user-selected style hints without claiming semantic VLM understanding.
  - *Optional VLM (`VisionProvider`):* Pluggable interface for future/high-RAM VLM integration. Never copies reference pixels, logos, or watermarks into the output document.
- **Future Image Gen Interface (`ImageGenerationProvider`):** Clean Python ABC stubbed as `DisabledImageGenProvider` in MVP so paid/GPU image generation can be added in later milestones without refactoring Engine 04.

### Engine 05 — Typography Engine
- **Malayalam Complex Script Integrity:**
  - All fonts are served locally from `packages/fonts/` inside the worker container (`file://` or local static server), guaranteeing offline determinism.
  - Chromium's **HarfBuzz** shaper handles Malayalam chillaksharam (`ൺ, ൻ, ർ, ൽ, ൾ, ൿ`), Virama/Chandrakkala conjuncts (`ക്ക, ങ്ങ, ന്റ, സ്റ്റ`), and post/pre-base vowel signs (`ി, ീ, ു, ൂ, െ, േ, ൈ, ൊ, ോ`).
  - **Grapheme-Aware Wrapping & Line Metrics:** Line breaks never split Unicode grapheme clusters (`\X`). Malayalam text layers automatically enforce generous `line_height >= 1.42` (displays) and `>= 1.55` (body) plus vertical padding to prevent clipping tall vowel loops and stacked conjuncts.
  - **Dynamic Fit Loop:** Binary/stepped font-size reduction inside the browser measurement harness (`min_font_size` floor enforced; never shrinks unreadable below threshold—instead escalates to Engine 06 bounded regeneration to pick a more spacious layout).
  - **Fallback Detection:** Checks `document.fonts.check(...)` and detects `.notdef` tofu widths/fallback glyphs across mixed English + Malayalam runs (pairing e.g. `Manjari` or `Noto Sans Malayalam` cleanly with `Inter` / `Manrope` in `font-family` stack).

### Engine 06 — Creative Quality Inspector
Every generated variation passes **10 deterministic checks** before delivery:

| # | Check | Deterministic Method | Action on Failure |
| :---: | :--- | :--- | :--- |
| 1 | **Output Resolution** | Exact pixel match to requested format (`1080×1920`, etc.) | Abort / Retry render |
| 2 | **Text-Lock Integrity** | Exact Unicode NFC string equality (`DOM textContent == locked_string`) | Block delivery; regenerate |
| 3 | **Text Overflow / Clipping** | `el.scrollHeight <= el.clientHeight + 1` and `el.scrollWidth <= el.clientWidth + 1` | Step down font or expand box (retry) |
| 4 | **Safe Area Compliance** | All critical text & face focal boxes inside format `safe_area` | Reposition layer (retry) |
| 5 | **Unintended Overlap** | Pairwise bounding-box IoU `== 0` between separate text groups & face boxes | Switch to alternate layout family |
| 6 | **Contrast Ratio** | WCAG relative luminance over sampled background pixels (`>= 4.5:1` body, `>= 3.0:1` large display) | Increase gradient scrim / invert ink |
| 7 | **Font Loading** | `document.fonts.status === 'loaded'` and expected family active | Reload font / fail loudly |
| 8 | **Image Quality Warning** | Warn (non-blocking) if source image upscaled `> 1.8x` | Attach honest `low_res_warning` flag |
| 9 | **Required Content** | Non-empty headline and user-requested asset rendered (`naturalWidth > 0`) | Retry layout/render |
| 10 | **Bounded Regeneration** | Maximum **2 retries** per variation (`MAX_VARIATION_RETRIES=2`) | Return best passing candidate or clear validation error |

### Engine 07 — Export Engine
- Uses **1 warm headless Chromium process** inside `apps/worker` (configured with `--disable-gpu`, `--no-sandbox` inside non-root container, `--ipc=host` or `--shm-size=1g`, `--init` reaper).
- Each variation opens a fresh, isolated **`BrowserContext`** with Playwright network interception blocking **all** external HTTP/HTTPS requests (`route.abort()`), preventing SSRF even if malicious text/URLs somehow reached markup.
- Exports:
  - **PNG:** Lossless pixel-accurate `page.screenshot(type="png")`.
  - **JPEG:** Configurable quality (`92%`), progressive RGB output.
  - **SVG (Conditional):** Generated cleanly directly from Creative Document vector/text/shape primitives **only** when `svg_compatible == true` (no raster photo masks, CSS drop-shadows, or photographic blend filters).

---

## 6. Curated Trending Styles Library (16 Initial Categories)

All 16 categories live in `packages/styles/` as versioned JSON/YAML specs (no Instagram scraping; manually curated):

| Category | Font Pairing (Latin + Malayalam) | Palette Rule | Composition Constraint | Image Treatment |
| :--- | :--- | :--- | :--- | :--- |
| **Cinematic** | Playfair Display + Noto Serif Malayalam | Deep charcoal, obsidian, muted amber/gold | Letterbox or dramatic lower-third; wide negative space | Desaturated cool shadows, subtle film vignette |
| **Minimal Luxury** | Cormorant/Playfair + Inter + Noto Sans ML | Warm ivory, bone, espresso, champagne | Centered or Swiss asymmetric grid; >= 40% whitespace | Crisp natural tones, thin hairline border |
| **Editorial** | Playfair Display + DM Sans + Noto Serif ML | Off-white newsprint, ink black, terracotta | Multi-tier magazine hierarchy + eyebrow + rule lines | High-clarity crop, editorial frame inset |
| **Retro Film** | Space Grotesk + Manrope + Gayathri | Warm cream, Kodak amber, olive, faded teal | Polaroid/35mm frame borders, timestamp label zone | Warm grain overlay, lifted blacks, subtle fade |
| **Magazine Cover** | Playfair Display + Space Grotesk + Gayathri | High-contrast monochrome + single vibrant masthead | Masthead top safe zone + side callouts around subject | Portrait subject framed cleanly without face overlap |
| **Scrapbook** | Manjari + DM Sans | Warm paper beige, sage, blush, kraft tan | Angled tape/card frames (`-3° to +3°`), organic spacing | Soft shadow cards, subtle paper texture overlay |
| **Modern Typography** | Space Grotesk + Inter + Manjari | Bold stark black/cream + cobalt or vermilion | Type-as-hero (`60%+` scale dominance), tight tracking | Optional small inset visual or pure graphic shapes |
| **Malayalam Quotes** | Gayathri / Noto Serif ML + Manjari | Calm ink slate, warm sand, deep forest/maroon | Centered breathing room, generous `1.5x` line height | Soft blurred/dimmed atmospheric backdrop |
| **Romantic** | Playfair Display + Manjari | Dusty rose, burgundy, warm cream, soft gold | Soft arched/oval portrait mask, delicate spacing | Warm soft-glow highlights, low-contrast pastel scrim |
| **Birthday** | Gayathri / Playfair + Manrope | Warm champagne, festive coral, midnight navy | Hero portrait + celebratory badge + clear date/name lock | Bright skin-preserving tone, gentle vignette |
| **Travel** | Space Grotesk + Inter + Noto Sans ML | Sky slate, sand, pine green, sunlit white | Postcard/location-tag eyebrow + wide scenic framing | Natural crisp contrast, vibrant blues/greens |
| **Fashion** | Playfair Display + Space Grotesk + Noto ML | Stark alabaster, jet black, chrome silver | Full-bleed edge-to-edge portrait + crisp minimalist caption | High-contrast editorial look, sharp vignette |
| **Product Advertising** | Space Grotesk + DM Sans + Noto Sans ML | Brand-extracted or clean studio neutral + crisp CTA | Dedicated hero product zone + price/offer text-lock badge | Clean studio drop-shadow / radial podium highlight |
| **Personal Branding** | Manrope + Inter + Noto Sans ML | Deep navy, slate, crisp white, muted gold/teal | Clean headshot split layout + role/handle lock bar | Natural balanced lighting, zero distortion |
| **Business Promotion** | Space Grotesk + Inter + Noto Sans ML | Trust blue/emerald/charcoal + clear action accent | Structured 3-zone grid: Offer, Details, Contact/URL lock | Subtle darkened overlay behind promotional text |
| **Nostalgia** | Noto Serif ML + DM Sans + Manjari | Sepia parchment, faded indigo, burnt sienna | Classic bordered memory frame + poetic lower caption | Warm analog tint, muted saturation, soft corner fade |

---

## 7. Creative Document Schema (`v1.0.0`)

The design representation is **renderer-independent JSON**, enabling future editing, resizing, regeneration, and animation without rewriting core design logic.

```json
{
  "schema_version": "1.0.0",
  "document_id": "doc_01J...",
  "request_id": "req_01J...",
  "variation_index": 1,
  "variation_strategy": "visual_storyteller",
  "canvas": {
    "format_key": "instagram_story",
    "width": 1080,
    "height": 1920,
    "unit": "px",
    "background": {
      "type": "linear_gradient",
      "colors": ["#141413", "#2A241E"],
      "angle_deg": 180
    },
    "safe_area": {
      "top": 250,
      "right": 72,
      "bottom": 320,
      "left": 72,
      "grid_crop_box": null
    }
  },
  "design_category": "birthday",
  "language": {
    "primary": "ml",
    "scripts_detected": ["Mlym", "Latn"],
    "is_code_mixed": true
  },
  "style_config": {
    "style_id": "birthday_editorial",
    "palette": {
      "primary_bg": "#141413",
      "surface": "#221E1A",
      "text_primary": "#F7F3EB",
      "text_secondary": "#D8CBB8",
      "accent": "#C99A5B"
    },
    "font_pairing": {
      "display": "Gayathri",
      "body": "Manjari",
      "latin_fallback": "Inter"
    }
  },
  "assets": [
    {
      "asset_id": "ast_01J...",
      "role": "subject_photo",
      "preserve_face": true,
      "face_boxes_normalized": [
        { "x": 0.34, "y": 0.21, "width": 0.28, "height": 0.24, "confidence": 0.96 }
      ],
      "original_width": 2400,
      "original_height": 3000
    }
  ],
  "layers": [
    {
      "layer_id": "lyr_photo_01",
      "type": "image",
      "z_index": 1,
      "asset_id": "ast_01J...",
      "position": { "x": 72, "y": 280 },
      "dimensions": { "width": 936, "height": 1080 },
      "alignment": "center",
      "opacity": 1.0,
      "transform": { "rotation_deg": 0, "scale_x": 1.0, "scale_y": 1.0 },
      "crop": { "mode": "face_safe_cover", "focal_point": { "x": 0.48, "y": 0.33 } },
      "mask": { "shape": "arch_top", "border_radius_px": 468 },
      "treatment": { "preset": "warm_editorial", "brightness": 1.02, "contrast": 1.05, "saturation": 0.94 },
      "content_lock": { "locked": true, "reason": "face_preservation" }
    },
    {
      "layer_id": "lyr_scrim_01",
      "type": "gradient",
      "z_index": 2,
      "position": { "x": 0, "y": 1050 },
      "dimensions": { "width": 1080, "height": 870 },
      "alignment": "left",
      "opacity": 0.85,
      "transform": { "rotation_deg": 0, "scale_x": 1.0, "scale_y": 1.0 },
      "gradient": { "type": "linear", "angle_deg": 180, "stops": ["rgba(20,20,19,0)", "rgba(20,20,19,0.92)"] },
      "content_lock": { "locked": false }
    },
    {
      "layer_id": "lyr_frame_01",
      "type": "shape",
      "z_index": 3,
      "shape": "rectangle",
      "position": { "x": 48, "y": 48 },
      "dimensions": { "width": 984, "height": 1824 },
      "alignment": "center",
      "opacity": 0.35,
      "transform": { "rotation_deg": 0, "scale_x": 1.0, "scale_y": 1.0 },
      "fill": "transparent",
      "stroke": { "color": "#C99A5B", "width_px": 2 },
      "content_lock": { "locked": false }
    },
    {
      "layer_id": "lyr_headline_01",
      "type": "text",
      "z_index": 4,
      "role": "headline",
      "text": "ജന്മദിനാശംസകൾ അർജുൻ",
      "position": { "x": 88, "y": 1340 },
      "dimensions": { "width": 904, "height": 180 },
      "alignment": "center",
      "opacity": 1.0,
      "transform": { "rotation_deg": 0, "scale_x": 1.0, "scale_y": 1.0 },
      "typography": {
        "font_family": "Gayathri",
        "fallback_families": ["Noto Sans Malayalam", "Inter"],
        "font_size_px": 74,
        "font_weight": 700,
        "line_height": 1.42,
        "letter_spacing_em": 0.0,
        "color": "#F7F3EB",
        "text_align": "center"
      },
      "content_lock": {
        "locked": true,
        "locked_string_nfc": "ജന്മദിനാശംസകൾ അർജുൻ",
        "preserve_case": true
      }
    }
  ],
  "export_capabilities": {
    "png": true,
    "jpeg": true,
    "svg": false,
    "svg_disabled_reason": "Contains raster photograph with non-vector mask and gradient scrim"
  },
  "validation_results": {
    "passed": true,
    "attempts_used": 1,
    "checks": {
      "resolution_exact": true,
      "text_lock_verified": true,
      "no_text_overflow": true,
      "safe_area_compliant": true,
      "no_unintended_overlaps": true,
      "contrast_min_ratio": 9.4,
      "fonts_loaded": true
    },
    "warnings": []
  }
}
```

---

## 8. Database Design (PostgreSQL 16)

PostgreSQL serves as both the system of record and the atomic job queue (`FOR UPDATE SKIP LOCKED`), avoiding Redis/Celery RAM overhead.

```mermaid
erDiagram
    SESSIONS ||--o{ ASSETS : owns
    SESSIONS ||--o{ CREATIVE_REQUESTS : submits
    CREATIVE_REQUESTS ||--o| GENERATION_JOBS : queues
    CREATIVE_REQUESTS ||--o{ CREATIVE_DOCUMENTS : produces
    ASSETS ||--o{ CREATIVE_DOCUMENTS : referenced_in
    CREATIVE_DOCUMENTS ||--o{ EXPORTS : renders_to
    CURATED_STYLES ||--o{ CREATIVE_REQUESTS : styles

    SESSIONS {
        uuid id PK
        varchar session_token_hash
        inet client_ip_hash
        timestamptz created_at
        timestamptz last_seen_at
    }
    ASSETS {
        uuid id PK
        uuid session_id FK
        varchar asset_type
        varchar mime_type
        varchar sha256
        int width
        int height
        bigint byte_size
        varchar storage_key
        jsonb face_boxes
        jsonb cv_analysis
        boolean consent_for_training
        timestamptz expires_at
        timestamptz deleted_at
    }
    CREATIVE_REQUESTS {
        uuid id PK
        uuid session_id FK
        text prompt_raw
        varchar detected_language
        varchar target_format
        varchar requested_style_id FK
        boolean text_lock_enabled
        jsonb locked_segments
        varchar intelligence_mode
        timestamptz created_at
    }
    GENERATION_JOBS {
        uuid id PK
        uuid request_id FK
        varchar status
        int attempt_count
        int max_attempts
        varchar worker_id
        text error_message
        int duration_ms
        timestamptz locked_at
        timestamptz completed_at
    }
    CREATIVE_DOCUMENTS {
        uuid id PK
        uuid request_id FK
        uuid parent_document_id FK
        int variation_index
        varchar variation_strategy
        varchar schema_version
        jsonb document_json
        jsonb validation_results
        boolean validation_passed
        timestamptz created_at
    }
    EXPORTS {
        uuid id PK
        uuid document_id FK
        varchar format
        int width
        int height
        bigint byte_size
        varchar storage_key
        timestamptz expires_at
    }
    CURATED_STYLES {
        varchar id PK
        varchar name
        varchar category
        jsonb rules_json
        boolean is_active
    }
```

### Retention & Deletion Policy
- `assets.consent_for_training` is enforced as `FALSE` (`CHECK (consent_for_training = FALSE)` in MVP).
- Temporary uploads (`assets`) and generated files (`exports`) carry `expires_at` (configurable via `ASSET_RETENTION_HOURS=24`, `EXPORT_RETENTION_HOURS=72`).
- `apps/worker` runs a periodic sweep deleting expired files from disk and marking rows purged.
- `DELETE /api/v1/assets/{asset_id}` immediately unlinks the file from storage and sets `deleted_at = NOW()`.

---

## 9. API Contracts (FastAPI `/api/v1`)

All endpoints return structured JSON with consistent error envelopes (`{"error": {"code": "...", "message": "...", "details": {...}}}`) and strict Pydantic validation.

| Method & Path | Purpose | Key Request Fields | Key Response Fields |
| :--- | :--- | :--- | :--- |
| `GET /api/v1/health` | Liveness & DB check | — | `status`, `db_ok`, `worker_active`, `version` |
| `GET /api/v1/capabilities` | Honest runtime flags | — | `llm_mode` (`rules`\|`ollama`), `vision_mode` (`heuristic_cv`\|`vlm`), `supported_formats[]`, `max_upload_mb` |
| `GET /api/v1/styles` | List 16 curated styles | Optional `?category=` | `styles[]` (`id`, `name`, `category`, `palette_preview`, `font_pairing`, `preview_url`) |
| `POST /api/v1/assets/upload` | Upload photo or reference design | `multipart/form-data`: `file`, `asset_type` (`user_photo`\|`reference_design`), `preserve_face` | `asset_id`, `width`, `height`, `face_boxes[]`, `low_res_warning`, `expires_at` |
| `DELETE /api/v1/assets/{asset_id}` | Delete uploaded photo immediately | Path `asset_id` + session ownership check | `deleted: true`, `asset_id` |
| `POST /api/v1/creatives/generate` | Submit creative generation job | `prompt`, `format` (`auto` or exact key), `style_id?`, `user_photo_asset_id?`, `reference_asset_id?`, `exact_text?`, `text_lock` (`auto`\|`force`), `preserve_face` | `202 Accepted`: `request_id`, `job_id`, `status: "queued"` |
| `GET /api/v1/jobs/{job_id}` | Poll job progress & results | Path `job_id` | `status` (`queued`\|`processing`\|`completed`\|`failed`), `stage`, `intelligence_used`, `variations[]` (`document_id`, `strategy`, `preview_url`, `svg_compatible`, `validation_results`) |
| `POST /api/v1/creatives/{document_id}/mutate` | Minimal Results actions | `action` (`edit_text`\|`change_style`\|`resize`\|`replace_photo`\|`regenerate`), `payload` | `job_id` (queues single re-validation & render) |
| `POST /api/v1/creatives/{document_id}/export` | Generate final download file | `format` (`png`\|`jpeg`\|`svg`), `jpeg_quality?` | `export_id`, `download_url`, `width`, `height`, `byte_size` |
| `GET /api/v1/exports/{export_id}` | Secure file download | Path `export_id` | Binary stream (`image/png`, `image/jpeg`, `image/svg+xml`) with safe `Content-Disposition` |

---

## 10. AI Model & License Options

Every candidate model was audited for **commercial permissibility** and **CPU-only RAM viability**.

### 10.1 Optional Local LLM Candidates (Ollama)

| Model | Quantized Size (Q4) | Min Free RAM (CPU) | License | Commercial Verdict | Malayalam Capability |
| :--- | :---: | :---: | :--- | :---: | :--- |
| **Rule-Based Fallback (Default)** | **0 MB** | **< 20 MB** | Project MIT | **Fully Permitted** | Deterministic keyword/phrasebank + lossless Text-Lock |
| **Qwen3 1.7B** | ~1.4 GB | 4–6 GB | **Apache 2.0** | **Permitted** | Good basic multilingual JSON parsing; fast on CPU |
| **Qwen3 4B** | ~2.5 GB | 8 GB | **Apache 2.0** | **Permitted** | Stronger instruction adherence & Malayalam/Manglish context |
| **Gemma 3 4B** | ~2.5–3.2 GB | 8–10 GB | Gemma Terms of Use | **Permitted (with attribution & AUP)** | Strong multilingual coverage (140+ languages) |
| **Llama 3.2 3B** | ~2.0 GB | 6–8 GB | Llama 3.2 Community | **Permitted (< 700M MAU)** | Moderate Indic support; weaker Malayalam tokenization than Gemma 3 / Qwen3 |
| ~~**Qwen2.5 3B**~~ | ~1.9 GB | 6 GB | **Qwen Research License** | **EXCLUDED (Non-Commercial!)** | Do not bundle or deploy commercially |

### 10.2 Vision & Computer Vision Models

| Component | Purpose | Size / Footprint | License | CPU Viability |
| :--- | :--- | :---: | :--- | :--- |
| **OpenCV YuNet (`FaceDetectorYN`)** | Face & landmark bounding boxes for `preserve_face` cropping | ~230 KB ONNX | Apache 2.0 | **Excellent** (~10–30 ms per image on CPU) |
| **Pillow + NumPy CV Heuristics** | Palette k-means, luminance polarity, edge density map for *Make It Mine* | Included | HPND / BSD-3 | **Excellent** (~30–80 ms on CPU) |
| **`rembg` (`u2netp`)** *(Optional toggle)* | Simple product foreground cutout | ~4.7 MB ONNX + ~250 MB runtime RAM | MIT / Apache 2.0 | **Moderate** (~1–3s per image; enable only on `>= 8 GB` RAM) |
| **Gemma 3 4B Vision** *(Optional VLM)* | Semantic reference layout analysis in *Make It Mine* | ~3.2 GB weights | Gemma Terms | **Heavy** (15–60s on CPU; disabled by default on `<= 8 GB` VPS) |

---

## 11. VPS Hardware Requirements, Pre-Deployment Audit & Resource Estimates

### 11.1 Mandatory Pre-Deployment VPS Inspection (Before Milestone 07)
Never assume VPS specifications or overwrite running Hostinger services. Before deployment, run a read-only audit on the VPS:
- OS & kernel: `uname -a`, `cat /etc/os-release`
- CPU arch & cores: `lscpu` (`x86_64` vs `aarch64`, AVX2 availability)
- Memory & swap: `free -h`
- Disk capacity: `df -h`
- Active ports & existing Nginx/Docker apps: `ss -tulpn`, `docker ps`, `systemctl status nginx`

### 11.2 Estimated Component Memory & CPU Budgets

| Component | Idle RAM | Active Peak RAM | CPU Profile | Notes |
| :--- | :---: | :---: | :--- | :--- |
| **Nginx** (shared host proxy) | ~15 MB | ~40 MB | Negligible | Terminates TLS, enforces upload cap & rate limits |
| **Next.js (`web`, standalone)** | ~90 MB | ~160 MB | Low | Serves UI & proxies SSR; mobile-first static assets |
| **FastAPI (`api`, 1–2 workers)** | ~130 MB | ~250 MB | Low–Moderate | Upload validation, YuNet face detection, job API |
| **Worker + Warm Chromium (`1` context)** | ~180 MB | ~450 MB | Burst (1–2 cores during render) | Recycles Chromium every 50 jobs to bound memory |
| **PostgreSQL 16 (tuned)** | ~80 MB | ~160 MB | Low | `shared_buffers=128MB`, `work_mem=4MB` |
| **Total Core MVP (No LLM)** | **~495 MB** | **~1.06 GB** | **Fits 1–2 vCPU** | Leaves generous headroom on 4 GB VPS |
| **Optional Ollama (`qwen3:1.7b`/`4b`)** | ~100 MB (unloaded) | **+2.2 – 4.0 GB** | High burst (2–4 cores) | Enable only on 8 GB+ RAM with `OLLAMA_KEEP_ALIVE=2m` |

### 11.3 Configurable Hostinger KVM Deployment Profiles

| Profile Env Preset | Hostinger Plan Match | `MAX_RENDER_CONCURRENCY` | `UVICORN_WORKERS` | `LLM_PROVIDER` | `ENABLE_REMBG` | Estimated Generation Time (3 Variations) |
| :--- | :--- | :---: | :---: | :---: | :---: | :--- |
| **`tier_lite`** | KVM 1 (`1 vCPU / 4 GB RAM`) | `1` | `1` | `rules` | `false` | ~3–6 seconds |
| **`tier_standard`** | KVM 2 (`2 vCPU / 8 GB RAM`) | `1` (or `2`) | `2` | `auto` (`qwen3:1.7b` optional) | `true` (on demand) | ~4–8s (`rules`) / ~12–22s (`ollama`) |
| **`tier_pro`** | KVM 4 (`4 vCPU / 16 GB RAM`) | `2`–`3` | `2`–`4` | `ollama` (`qwen3:4b` or `gemma3:4b`) | `true` | ~3–6s (`rules`) / ~8–15s (`ollama`) |

---

## 12. Security & Privacy Architecture

1. **Upload Defense-in-Depth:**
   - Reject files exceeding `MAX_UPLOAD_MB` (default `15 MB`) at Nginx **and** FastAPI streaming layer.
   - Verify actual magic bytes (`JPEG`, `PNG`, `WebP`)—never trust extensions or `Content-Type`.
   - Enforce Pillow decompression bomb protection (`MAX_IMAGE_PIXELS = 36_000_000`) and immediately re-encode to normalized sRGB PNG/JPEG, stripping all EXIF/GPS/embedded scripts.
2. **Path Traversal & Storage Isolation:** All uploaded/exported files are addressed solely by server-generated UUIDs under resolved base directories (`Path.resolve().is_relative_to(BASE_DIR)`).
3. **SSRF & Arbitrary HTML/JS Execution Prevention:**
   - User prompts and text layers are never interpolated raw into HTML; text nodes are strictly escaped/bound via deterministic template JSON.
   - Playwright render contexts apply a strict CSP (`default-src 'none'; img-src 'self' data:; font-src 'self'; style-src 'self' 'unsafe-inline';`) and intercept **all** network requests, aborting any external outbound fetch.
   - Remote image URL fetching is disabled in MVP (preventing SSRF outright).
4. **Rate Limiting & Abuse Guardrails:**
   - Nginx + API per-IP/session sliding-window limits on `/upload` and `/generate`.
   - Configurable daily generation caps per IP/session (`DAILY_GEN_LIMIT_PER_IP`).
   - Refuse harmful impersonation / unauthorized identity manipulation prompts in Engine 01 guardrails and enforce zero AI face-regeneration.
5. **Privacy Lifecycle:** Zero customer photos used for training (`consent_for_training = FALSE`), automatic TTL deletion, and explicit user-initiated `DELETE /api/v1/assets/{asset_id}` button in UI.

---

## 13. Testing Strategy & Acceptance Traceability

| Test Layer | Tooling | What It Verifies | Section 16 Acceptance Link |
| :--- | :--- | :--- | :--- |
| **Multilingual & Text-Lock Unit Tests** | `pytest` | English, Malayalam, Manglish, mixed detection; NFC preservation of chillaksharam (`ൺ, ൻ, ർ, ൽ, ൾ, ൿ`), conjuncts, prices, phone numbers, URLs under both `rules` and mock/real `ollama`. | Criteria #1, #4, #8 |
| **Variation & Layout Property Tests** | `pytest` + Hypothesis / fixture matrix | 3 variations differ in composition/typography/treatment; 0 safe-area violations; 0 face-box intersections; 0 text overlaps across all 6 sizes. | Criteria #2, #5 |
| **Visual Typography & Pixel Export Tests** | Playwright + `Pillow` | Exact exported PNG/JPEG pixel dimensions; `document.fonts.status === 'loaded'`; zero DOM `scrollHeight > clientHeight`; real visual snapshot checks on Malayalam stories/quotes. | Criteria #4, #5, #6, #10 |
| **Photo & Face-Preservation Tests** | `pytest` + OpenCV YuNet fixtures | Portrait photos preserve faces inside safe crop (`IoU > 0` intact); facial region never overwritten; EXIF stripped; delete API unlinks files. | Criteria #3 |
| **Security & Fuzz Tests** | `pytest` | Polyglot/fake MIME uploads rejected; oversized images rejected; HTML/JS `<script>` injection escaped; Playwright external URL fetch aborted. | Security & Privacy (Sec 11) |
| **Mobile & CPU Load Benchmarks** | Playwright mobile emulation + `docker stats` | Touch UI on 360px–430px viewports, native share fallback, peak RSS memory and CPU utilization measured under `tier_lite` (1–2 vCPU / 4 GB cap). | Criteria #7, #9 |

---

## 14. Known Limitations (MVP Transparency)

1. **No AI Image/Scene Generation:** Backgrounds come from procedural gradients, geometric compositions, curated textures, and user-uploaded photographs. (A `ImageGenerationProvider` interface is ready for future milestones.)
2. **Heuristic "Make It Mine" Without VLM:** On CPU-only VPS setups without a VLM, reference design analysis relies on palette extraction, brightness polarity, and spatial edge density paired with user-selected styles—not full semantic layout recognition.
3. **AI-Generated Malayalam Copy Nuance:** Small CPU models (and deterministic phrasebanks) cannot guarantee 100% poetic or idiomatic perfection across every Malayalam dialect. Users retain full inline text editing and strict `text_lock`.
4. **Conditional SVG Export:** Only vector-first typographic/geometric designs support clean SVG export; designs incorporating raster photos and optical scrim/mask treatments export as high-resolution PNG and JPEG.
5. **No Real-Time Social Trend Scraping:** Trending Styles are manually curated, structured design systems rather than scraped live Instagram feeds.

---

## 15. Development Roadmap (Milestones 01–07)

Each milestone ends with verified test execution and requires **explicit user approval** before proceeding.

| Milestone | Scope | Key Exit Gate |
| :--- | :--- | :--- |
| **Milestone 01 — Project Foundation** | Monorepo layout, Next.js + Tailwind design system shell, FastAPI app, PostgreSQL + Alembic schema, `.env.example`, `/health` & `/capabilities`, local SIL OFL 1.1 fonts verified. | Health checks pass; DB migrations run; fonts load cleanly. |
| **Milestone 02 — Creative Intelligence** | Engine 01 (Rule-based multilingual parser + Text-Lock + optional Ollama adapter) & Engine 02 (3-strategy Creative Director). | English/Malayalam/Manglish/mixed unit tests & Text-Lock invariance pass. |
| **Milestone 03 — Proprietary Design Engine** | Engine 03 (Constraint Layout Solver across 6 formats), Engine 04 (Pillow + YuNet face-safe compositing + Make-It-Mine CV heuristics), 16 Curated Styles, 3 distinct Creative Documents. | 3 meaningfully different valid documents generated across all categories. |
| **Milestone 04 — Quality & Export** | Engine 05 (Chromium HarfBuzz Typography), Engine 06 (10-point Inspector + bounded retry), Engine 07 (Warm Chromium Pool + PNG/JPEG/conditional SVG), Postgres worker loop. | Exact-pixel exports generated; Malayalam conjuncts/overflow tests pass. |
| **Milestone 05 — Consumer Interface** | Editorial landing page (*"Think it. Create it. Post it."*), unified prompt + photo/reference upload + format selector, Results screen (3 variations + minimal edits), Trending Styles gallery, mobile share & photo delete. | End-to-end user flow verified on desktop & mobile viewports. |
| **Milestone 06 — Testing & Optimization** | Comprehensive security/SSRF/upload suite, Malayalam regression suite, CPU/memory profiling under constrained Docker limits, TTL cleanup verification. | All 10 Acceptance Criteria verified with real generated outputs & measured CPU/RAM logs. |
| **Milestone 07 — VPS Deployment** | Read-only Hostinger VPS preflight audit, production Docker Compose, non-destructive Nginx + HTTPS config, structured logs, pg_dump backups, live smoke verification. | Live production health, backups, and E2E export verified on VPS. |

**Explicitly Excluded From Initial MVP (Future Milestones):** AI video/MP4 animation, AI diffusion image generation, live social trend scraping, subscription billing, drag-and-drop canvas editors, native mobile apps, team workspaces, and public social feeds.
