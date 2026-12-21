from __future__ import annotations

import math
from io import BytesIO
from typing import Literal

from PIL import Image, ImageFilter, ImageStat

from app.engines.composition.providers import VisionProvider
from app.schemas.document import ReferenceAnalysisResult


def _rgb_to_hex(rgb: tuple[int, int, int]) -> str:
    return f"#{rgb[0]:02X}{rgb[1]:02X}{rgb[2]:02X}"


def _relative_luminance(rgb: tuple[int, int, int]) -> float:
    def channel(c: int) -> float:
        s = c / 255.0
        return s / 12.92 if s <= 0.03928 else ((s + 0.055) / 1.055) ** 2.4

    return 0.2126 * channel(rgb[0]) + 0.7152 * channel(rgb[1]) + 0.0722 * channel(rgb[2])


def _contrast_ratio(rgb_a: tuple[int, int, int], rgb_b: tuple[int, int, int]) -> float:
    la = _relative_luminance(rgb_a)
    lb = _relative_luminance(rgb_b)
    lighter, darker = max(la, lb), min(la, lb)
    return (lighter + 0.05) / (darker + 0.05)


def _saturation(rgb: tuple[int, int, int]) -> float:
    hi = max(rgb)
    lo = min(rgb)
    if hi == 0:
        return 0.0
    return (hi - lo) / hi


def _color_distance(a: tuple[int, int, int], b: tuple[int, int, int]) -> float:
    return math.sqrt((a[0] - b[0]) ** 2 + (a[1] - b[1]) ** 2 + (a[2] - b[2]) ** 2)


def _shift_surface(rgb: tuple[int, int, int], dark_bg: bool) -> tuple[int, int, int]:
    delta = 18 if dark_bg else -12
    return (
        max(0, min(255, rgb[0] + delta)),
        max(0, min(255, rgb[1] + delta)),
        max(0, min(255, rgb[2] + delta)),
    )


class HeuristicVisionProvider(VisionProvider):
    """Deterministic Pillow CV analyzer for Make It Mine (no external VLM claims)."""

    @property
    def provider_id(self) -> str:
        return "heuristic_cv"

    def analyze_reference(self, image_bytes: bytes) -> ReferenceAnalysisResult:
        with Image.open(BytesIO(image_bytes)) as src:
            aspect_ratio = round(src.width / max(1, src.height), 3)
            thumb = src.convert("RGB")
            thumb.thumbnail((144, 144), Image.Resampling.LANCZOS)

        # Quantize dominant palette swatches via median cut
        quantized = thumb.quantize(colors=8, method=Image.Quantize.MEDIANCUT)
        palette_raw = quantized.getpalette() or []
        color_counts = sorted(quantized.getcolors() or [], reverse=True)

        unique_rgbs: list[tuple[int, int, int]] = []
        for _, idx in color_counts:
            offset = int(idx) * 3
            if offset + 2 >= len(palette_raw):
                continue
            rgb = (palette_raw[offset], palette_raw[offset + 1], palette_raw[offset + 2])
            if all(_color_distance(rgb, existing) > 40.0 for existing in unique_rgbs):
                unique_rgbs.append(rgb)
            if len(unique_rgbs) == 5:
                break

        if not unique_rgbs:
            unique_rgbs = [(250, 250, 247), (23, 23, 23), (255, 118, 95)]
        while len(unique_rgbs) < 3:
            unique_rgbs.append((255, 118, 95) if len(unique_rgbs) == 1 else (52, 85, 219))

        dominant = unique_rgbs[0]
        dom_lum = _relative_luminance(dominant)
        mean_sat = sum(_saturation(c) for c in unique_rgbs) / len(unique_rgbs)

        if dom_lum < 0.28:
            polarity: Literal["dark", "light", "warm_neutral", "vibrant"] = "dark"
        elif _saturation(dominant) > 0.42:
            polarity = "vibrant"
        elif dominant[0] >= dominant[2] + 8 and dom_lum >= 0.45:
            polarity = "warm_neutral"
        else:
            polarity = "light"

        # Ensure accessible text contrast over dominant background
        dark_ink = (23, 23, 23)
        light_ink = (250, 250, 247)
        if _contrast_ratio(dominant, light_ink) >= _contrast_ratio(dominant, dark_ink):
            text_primary = light_ink
            text_secondary = (214, 206, 192)
            surface = _shift_surface(dominant, dark_bg=True)
        else:
            text_primary = dark_ink
            text_secondary = (92, 88, 82)
            surface = _shift_surface(dominant, dark_bg=False)

        # Pick strongest saturated accent with legible distinction
        accent_candidate = max(
            unique_rgbs,
            key=lambda c: _saturation(c) + (0.35 if _color_distance(c, dominant) > 75 else 0.0),
        )
        if _color_distance(accent_candidate, dominant) < 55:
            accent_candidate = (246, 223, 133) if polarity == "dark" else (255, 118, 95)

        # 3x3 edge-density analysis for layout zone inference
        gray = thumb.convert("L")
        edges = gray.filter(ImageFilter.FIND_EDGES)
        w, h = edges.size
        cell_w, cell_h = max(1, w // 3), max(1, h // 3)
        grid: list[list[float]] = []
        for gy in range(3):
            row: list[float] = []
            for gx in range(3):
                crop = edges.crop((gx * cell_w, gy * cell_h, (gx + 1) * cell_w, (gy + 1) * cell_h))
                row.append(float(ImageStat.Stat(crop).mean[0]))
            grid.append(row)

        top_energy = sum(grid[0]) / 3.0
        mid_energy = grid[1][1]
        bot_energy = sum(grid[2]) / 3.0
        left_energy = (grid[0][0] + grid[1][0] + grid[2][0]) / 3.0
        right_energy = (grid[0][2] + grid[1][2] + grid[2][2]) / 3.0

        zone: Literal["top", "bottom", "left", "right", "center", "balanced"] = "balanced"
        if mid_energy > max(top_energy, bot_energy) * 1.25:
            zone = "center"
        elif top_energy > bot_energy * 1.22:
            zone = "top"
        elif bot_energy > top_energy * 1.22:
            zone = "bottom"
        elif right_energy > left_energy * 1.22:
            zone = "right"
        elif left_energy > right_energy * 1.22:
            zone = "left"

        if zone in ("left", "right"):
            suggested: Literal[
                "swiss_editorial_grid",
                "full_bleed_atmospheric",
                "asymmetric_split_panel",
                "arched_portrait_frame",
                "polaroid_scrapbook",
                "letterbox_cinema",
            ] = "asymmetric_split_panel"
        elif zone == "center" and aspect_ratio < 0.88:
            suggested = "arched_portrait_frame"
        elif zone == "top":
            suggested = "swiss_editorial_grid"
        elif zone == "bottom" or mean_sat < 0.25 and polarity == "dark":
            suggested = "letterbox_cinema" if polarity == "dark" else "full_bleed_atmospheric"
        else:
            suggested = "full_bleed_atmospheric" if polarity == "dark" else "swiss_editorial_grid"

        return ReferenceAnalysisResult(
            provider="heuristic_cv",
            note=(
                "Extracted quantized palette, tonal polarity, and 3x3 edge-balance heuristics "
                "using Pillow CV. Original layouts only; no artwork or logos were copied."
            ),
            extracted_palette_hex=[_rgb_to_hex(c) for c in unique_rgbs],
            recommended_background_hex=_rgb_to_hex(dominant),
            recommended_surface_hex=_rgb_to_hex(surface),
            recommended_text_primary_hex=_rgb_to_hex(text_primary),
            recommended_text_secondary_hex=_rgb_to_hex(text_secondary),
            recommended_accent_hex=_rgb_to_hex(accent_candidate),
            brightness_polarity=polarity,
            aspect_ratio=aspect_ratio,
            dominant_visual_zone=zone,
            suggested_composition=suggested,
        )
