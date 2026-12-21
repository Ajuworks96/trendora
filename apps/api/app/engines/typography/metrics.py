from __future__ import annotations

import json
import unicodedata
from dataclasses import dataclass
from functools import lru_cache
from pathlib import Path
from typing import Optional

from PIL import ImageFont

from app.engines.typography.shaping import has_malayalam_script, wrap_text_grapheme_safe


@dataclass(frozen=True)
class FittedTextResult:
    text_nfc: str
    font_size_px: int
    line_height: float
    letter_spacing_em: float
    wrapped_lines: list[str]
    estimated_height_px: float
    fits_box: bool
    font_verified: bool


@lru_cache(maxsize=64)
def _load_manifest_paths(fonts_dir: str) -> dict[str, list[Path]]:
    base = Path(fonts_dir)
    manifest_path = base / "manifest.json"
    mapping: dict[str, list[Path]] = {}
    if not manifest_path.is_file():
        return mapping

    raw = json.loads(manifest_path.read_text(encoding="utf-8"))
    for fam in raw.get("families", []):
        paths = [
            base / entry["relative_path"]
            for entry in fam.get("files", [])
            if (base / entry["relative_path"]).is_file()
        ]
        if paths:
            mapping[fam["family"].lower()] = paths
    return mapping


def resolve_font_file(fonts_dir: str, font_family: str, font_weight: int = 400) -> Optional[Path]:
    """Resolve an exact bundled SIL OFL 1.1 font file from packages/fonts."""
    mapping = _load_manifest_paths(fonts_dir)
    candidates = mapping.get(font_family.lower())
    if not candidates:
        return None

    if len(candidates) == 1:
        return candidates[0]

    prefer_bold = font_weight >= 600
    for path in candidates:
        name = path.name.lower()
        if prefer_bold and "bold" in name:
            return path
        if not prefer_bold and "regular" in name:
            return path
    return candidates[0]


@lru_cache(maxsize=128)
def _get_truetype_font(font_path: str, size_px: int) -> ImageFont.FreeTypeFont:
    return ImageFont.truetype(font_path, size=size_px)


def fit_text_block(
    *,
    text: str,
    font_family: str,
    fallback_families: list[str],
    font_weight: int,
    box_width_px: float,
    max_height_px: float,
    preferred_font_px: int,
    min_font_px: int,
    line_height: float,
    requested_letter_spacing_em: float,
    fonts_dir: str,
    is_display_role: bool = False,
) -> FittedTextResult:
    """Fit NFC-preserved text cleanly inside a bounding box via deterministic step-down."""
    text_nfc = unicodedata.normalize("NFC", text).strip()
    uses_ml = has_malayalam_script(text_nfc)

    # Malayalam script must keep zero letter-spacing and generous line breathing room
    effective_tracking = 0.0 if uses_ml else requested_letter_spacing_em
    min_lh = 1.42 if is_display_role else 1.55
    effective_lh = max(line_height, min_lh) if uses_ml else line_height
    safety_x = 1.06 if uses_ml else 1.02

    font_path = resolve_font_file(fonts_dir, font_family, font_weight)
    if font_path is None:
        for fb in fallback_families:
            font_path = resolve_font_file(fonts_dir, fb, font_weight)
            if font_path is not None:
                break

    font_verified = font_path is not None

    def make_measurer(size_px: int):
        if font_path is not None:
            ttf = _get_truetype_font(str(font_path), size_px)
            return lambda s: float(ttf.getlength(s)) * safety_x
        avg_char = size_px * (0.68 if uses_ml else 0.56)
        return lambda s: float(len(s)) * avg_char * safety_x

    chosen_size = max(min_font_px, preferred_font_px)
    wrapped: list[str] = [text_nfc]
    est_height = float(max_height_px)
    fits = False

    # Step down deterministically until height and longest line both fit cleanly
    size = max(min_font_px, preferred_font_px)
    while size >= min_font_px:
        measure_fn = make_measurer(size)
        candidate_lines = wrap_text_grapheme_safe(text_nfc, box_width_px, measure_fn)
        line_count = max(1, len(candidate_lines))
        # Extra ascender/descender headroom prevents Malayalam vowel loop clipping
        vertical_buffer = size * (0.28 if uses_ml else 0.14)
        candidate_height = line_count * size * effective_lh + vertical_buffer
        widest_line = max((measure_fn(line) for line in candidate_lines), default=0.0)

        chosen_size = size
        wrapped = candidate_lines
        est_height = round(candidate_height, 1)

        if candidate_height <= max_height_px and widest_line <= box_width_px + 2.0:
            fits = True
            break

        step = 4 if size > 48 else 2
        size -= step

    return FittedTextResult(
        text_nfc=text_nfc,
        font_size_px=chosen_size,
        line_height=round(effective_lh, 2),
        letter_spacing_em=effective_tracking,
        wrapped_lines=wrapped,
        estimated_height_px=est_height,
        fits_box=fits,
        font_verified=font_verified,
    )
