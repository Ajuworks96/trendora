from __future__ import annotations

import unicodedata
from typing import Callable

MALAYALAM_START = 0x0D00
MALAYALAM_END = 0x0D7F
MALAYALAM_VIRAMA = "\u0D4D"
ZWJ = "\u200D"
ZWNJ = "\u200C"


def has_malayalam_script(text: str) -> bool:
    """Return True if any Unicode character belongs to the Malayalam block."""
    return any(MALAYALAM_START <= ord(ch) <= MALAYALAM_END for ch in text)


def split_grapheme_clusters(text: str) -> list[str]:
    """Split NFC-normalized text into indivisible visual/conjunct grapheme clusters."""
    normalized = unicodedata.normalize("NFC", text)
    if not normalized:
        return []

    clusters: list[str] = []
    current = normalized[0]

    for ch in normalized[1:]:
        cat = unicodedata.category(ch)
        prev_char = current[-1]
        is_mark = cat in ("Mn", "Mc") or ch in (ZWJ, ZWNJ)
        # Keep Malayalam Virama + consonant conjuncts bound together inside long tokens
        joins_conjunct = prev_char in (MALAYALAM_VIRAMA, ZWJ) and (
            MALAYALAM_START <= ord(ch) <= MALAYALAM_END
        )
        if is_mark or joins_conjunct:
            current += ch
        else:
            clusters.append(current)
            current = ch

    if current:
        clusters.append(current)
    return clusters


def wrap_text_grapheme_safe(
    text: str,
    max_width_px: float,
    measure_fn: Callable[[str], float],
) -> list[str]:
    """Wrap multiline text cleanly without breaking inside Malayalam grapheme clusters."""
    normalized = unicodedata.normalize("NFC", text).strip()
    if not normalized:
        return []

    paragraphs = normalized.splitlines()
    lines: list[str] = []
    budget = max(40.0, max_width_px)

    for paragraph in paragraphs:
        words = paragraph.split()
        if not words:
            lines.append("")
            continue

        current_line = ""
        for word in words:
            candidate = f"{current_line} {word}".strip() if current_line else word
            if measure_fn(candidate) <= budget:
                current_line = candidate
                continue

            if current_line:
                lines.append(current_line)
                current_line = ""

            if measure_fn(word) <= budget:
                current_line = word
            else:
                # Split oversized word strictly at grapheme/conjunct cluster boundaries
                clusters = split_grapheme_clusters(word)
                chunk = ""
                for cluster in clusters:
                    trial = chunk + cluster
                    if chunk and measure_fn(trial) > budget:
                        lines.append(chunk)
                        chunk = cluster
                    else:
                        chunk = trial
                current_line = chunk

        if current_line:
            lines.append(current_line)

    return lines
