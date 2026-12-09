# ADR-001: Deterministic-First Hybrid AI Architecture & Zero-Text-In-Diffusion

- **Status:** Accepted (Milestone 00)
- **Context:** TRENDORA AI must run on an existing CPU-only Hostinger VPS without paid APIs, while reliably rendering complex Malayalam typography (`chillaksharam`, conjuncts, vowel signs) and strictly preserving user-provided exact text (`text_lock`) and user facial pixels.
- **Decision:**
  1. Separate creative intelligence from visual rendering via a versioned JSON Creative Document (`v1.0.0`).
  2. Never use generative image diffusion to render important text inside pixels. All typography renders as real DOM/SVG text layers via Chromium + HarfBuzz using locally bundled SIL OFL 1.1 fonts.
  3. Default `LLM_PROVIDER=rules` (`VPS_PROFILE=tier_lite`) so 100% of core design, layout, face-safe cropping, and export pipelines run deterministically on CPU with zero LLM dependency.
  4. Support optional local `Ollama` models (`qwen3:1.7b`, `qwen3:4b`, `gemma3:4b`) strictly behind Pydantic schemas—excluding non-commercial models such as `Qwen2.5-3B`.
- **Consequences:** Predictable sub-8s generation on CPU-only VPS, zero Malayalam glyph corruption, exact `text_lock` guarantees, and clean future extensibility via provider interfaces (`LLMProvider`, `VisionProvider`, `ImageGenerationProvider`).
