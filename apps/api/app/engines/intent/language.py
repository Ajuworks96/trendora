from __future__ import annotations

import re
import unicodedata
from dataclasses import dataclass

from app.schemas.creative import LanguageCode

MALAYALAM_CHAR_RE = re.compile(r"[\u0D00-\u0D7F]")
LATIN_CHAR_RE = re.compile(r"[A-Za-z]")
WORD_RE = re.compile(r"[A-Za-z]+")

# Curated Manglish stems and phonetic variants frequently used in creative prompts
MANGLISH_LEXICON: frozenset[str] = frozenset(
    {
        "oru",
        "nalla",
        "venam",
        "vendam",
        "aan",
        "aanu",
        "anu",
        "ente",
        "entey",
        "ninte",
        "nammude",
        "namukku",
        "njan",
        "njaan",
        "nee",
        "cheyyu",
        "cheyyam",
        "cheyyan",
        "akkam",
        "akkanam",
        "janmadinam",
        "pirannal",
        "pirannaal",
        "ashamsakal",
        "aashamsakal",
        "pranayam",
        "sneham",
        "snehapoorvam",
        "ishtam",
        "ishttam",
        "ishdam",
        "suhruth",
        "suhruthu",
        "chunk",
        "chank",
        "machan",
        "koottukaran",
        "koottukari",
        "koottukar",
        "kalyanam",
        "vivaham",
        "pratheeksha",
        "swapnam",
        "mazha",
        "veyil",
        "kadal",
        "pulari",
        "raathri",
        "yathra",
        "naadu",
        "keralam",
        "kochi",
        "munnar",
        "wayanad",
        "onam",
        "vishu",
        "perunnal",
        "sandesham",
        "katha",
        "jeevitham",
        "santhosham",
        "ormakal",
        "orma",
        "mukham",
        "mattathe",
        "maattathe",
        "mattaruth",
        "adipoli",
        "kidu",
        "pwoli",
        "polich",
        "vilpana",
        "kadayude",
        "parasyam",
        "ith",
        "ath",
        "koode",
        "pole",
        "veendum",
        "kittanam",
        "pott",
        "chithram",
        "ezhuthu",
        "kavitha",
        "varikal",
    }
)


@dataclass(frozen=True)
class LanguageAnalysis:
    normalized_text: str
    language: LanguageCode
    scripts_detected: list[str]
    manglish_tokens: list[str]
    malayalam_ratio: float


def analyze_language(raw_text: str) -> LanguageAnalysis:
    """Normalize prompt to Unicode NFC and classify English, Malayalam, Manglish, or Mixed."""
    nfc = unicodedata.normalize("NFC", raw_text).strip()

    ml_chars = len(MALAYALAM_CHAR_RE.findall(nfc))
    lat_chars = len(LATIN_CHAR_RE.findall(nfc))
    total_alpha = ml_chars + lat_chars

    scripts: list[str] = []
    if ml_chars > 0:
        scripts.append("Mlym")
    if lat_chars > 0:
        scripts.append("Latn")
    if not scripts:
        scripts.append("Latn")

    tokens = [w.lower() for w in WORD_RE.findall(nfc)]
    manglish_hits = [tok for tok in tokens if tok in MANGLISH_LEXICON]
    # Preserve order while deduplicating
    manglish_unique = list(dict.fromkeys(manglish_hits))

    ml_ratio = round(ml_chars / total_alpha, 3) if total_alpha > 0 else 0.0

    # Explicit user language request cues ("in Malayalam", "in Manglish")
    lower = nfc.lower()
    explicit_ml = "in malayalam" in lower or "malayalathil" in lower
    explicit_manglish = "in manglish" in lower or "manglish" in lower

    if ml_chars > 0 and lat_chars > 0:
        # Distinguish "write a story in Malayalam" vs actual mixed copy/prompt
        language: LanguageCode = "mixed"
    elif ml_chars > 0:
        language = "ml"
    elif len(manglish_unique) >= 2 or (explicit_manglish and len(manglish_unique) >= 1) or explicit_manglish:
        language = "manglish"
    elif len(manglish_unique) == 1 and len(tokens) <= 6:
        language = "manglish"
    elif explicit_ml:
        language = "ml"
    else:
        language = "en"

    return LanguageAnalysis(
        normalized_text=nfc,
        language=language,
        scripts_detected=scripts,
        manglish_tokens=manglish_unique,
        malayalam_ratio=ml_ratio,
    )
