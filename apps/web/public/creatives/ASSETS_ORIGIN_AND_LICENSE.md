# Bundled Creative Assets — Origin & Licence Documentation

All bundled photographic and composed creative assets under `apps/web/public/creatives/` are original assets generated specifically for TRENDORA AI Milestone 01A.

## Source Photography (`sources/`)

Generated locally during Milestone 01A development using the workspace `image-generator` tool (`gemini-nano-banana-3`), containing zero third-party logos, watermarks, or protected artwork:

- `portrait_editorial.jpg` — Studio editorial portrait (3:4)
- `cinematic_bw.jpg` — Monochrome dramatic portrait (9:16)
- `perfume_luxury.jpg` — Minimal unlabeled amber perfume still life (3:4)
- `kerala_travel.jpg` — Western Ghats Kerala misty hills travel shot (9:16)
- `romantic_dusk.jpg` — Coastal golden-hour couple silhouette (9:16)
- `birthday_warm.jpg` — Warm beeswax candles & fig cake table still life (9:16)
- `creator_branding.jpg` — Minimalist studio creator portrait (1:1)
- `minimal_luxury.jpg` — Handmade ceramic espresso & travertine still life (1:1)
- `scrapbook_film.jpg` — Analog Polaroid snapshots & lavender flat-lay (3:4)
- `user_sample_portrait.jpg` — Candid Fort Kochi sunlit portrait (3:4)

## Gallery & Showcase Creatives (`gallery/`)

All 14 curated creative previews (`01_cinematic_portrait.jpg` through `12_travel_memories.jpg`, `make_it_mine_reference.jpg`, `make_it_mine_result.jpg`) were composed locally by `infra/scripts/render_curated_gallery.py` using:

- Source photography listed above
- Locally bundled **SIL Open Font License 1.1** typefaces (`Space Grotesk`, `Playfair Display`, `Inter`, `DM Sans`, `Gayathri`, `Manjari`, `Noto Sans Malayalam`)
- HarfBuzz/Chromium deterministic typography shaping
