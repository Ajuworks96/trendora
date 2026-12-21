from __future__ import annotations

import re
import unicodedata
from typing import Literal, Optional

from app.schemas.creative import ProtectedEntities, TextLockSpec

QUOTED_RE = re.compile(r'["“]([^"”]{2,300})["”]|[\'‘]([^\'’]{2,300})[\'’]')
PHONE_RE = re.compile(r"(?:\+91[\s-]?)?[6-9]\d{4}[\s-]?\d{5}|\+\d{1,3}[\s-]?\d{6,12}")
PRICE_RE = re.compile(r"(?:₹\s?\d[\d,]*(?:\.\d{1,2})?|Rs\.?\s?\d[\d,]*(?:\.\d{1,2})?|\$\s?\d[\d,]*(?:\.\d{1,2})?)")
URL_RE = re.compile(r"(?:https?://\S+|www\.\S+|\b[A-Za-z0-9-]+\.(?:com|in|org|net|ai|co\.in)\b)")
HANDLE_RE = re.compile(r"@[A-Za-z0-9_.]{2,40}")
MALAYALAM_PHRASE_RE = re.compile(r"[\u0D00-\u0D7F][\u0D00-\u0D7F\s,.\-!?•—]{1,240}[\u0D00-\u0D7F!?]?")
AFTER_COLON_RE = re.compile(r"(?:text|quote|caption|title|heading|copy)\s*:\s*(.+)$", re.IGNORECASE)
FOR_NAME_RE = re.compile(r"\bfor\s+(?:my\s+(?:best\s+friend|friend|sister|brother|partner|wife|husband)\s+)?([A-Z][a-z]{2,24})\b")


def _nfc(text: str) -> str:
    return unicodedata.normalize("NFC", text).strip()


def extract_text_lock(
    prompt_raw: str,
    exact_text: Optional[str] = None,
    mode: Literal["auto", "force", "off"] = "auto",
) -> TextLockSpec:
    """Extract and NFC-lock exact user text, Malayalam copy, prices, phones, URLs, and handles."""
    nfc_prompt = _nfc(prompt_raw)
    if mode == "off":
        return TextLockSpec(enabled=False, mode="off")

    phones = [_nfc(m) for m in PHONE_RE.findall(nfc_prompt)]
    prices = [_nfc(m) for m in PRICE_RE.findall(nfc_prompt)]
    urls = [_nfc(m) for m in URL_RE.findall(nfc_prompt)]
    handles = [_nfc(m) for m in HANDLE_RE.findall(nfc_prompt)]
    names = [_nfc(m) for m in FOR_NAME_RE.findall(nfc_prompt) if m.lower() not in {"instagram", "whatsapp", "malayalam"}]

    locked: list[str] = []

    if exact_text and _nfc(exact_text):
        locked.append(_nfc(exact_text))

    for double_q, single_q in QUOTED_RE.findall(nfc_prompt):
        candidate = _nfc(double_q or single_q)
        if candidate:
            locked.append(candidate)

    colon_match = AFTER_COLON_RE.search(nfc_prompt)
    if colon_match:
        candidate = _nfc(colon_match.group(1))
        if candidate:
            locked.append(candidate)

    for ml_phrase in MALAYALAM_PHRASE_RE.findall(nfc_prompt):
        cleaned = _nfc(ml_phrase)
        # Skip single-word instruction connectors when longer exact phrases exist
        if len(cleaned) >= 3:
            locked.append(cleaned)

    for entity_list in (phones, prices, urls, handles):
        locked.extend(entity_list)

    # Deduplicate while preserving insertion order
    deduped = list(dict.fromkeys(seg for seg in locked if seg))

    if mode == "force" and not deduped:
        deduped = [nfc_prompt]

    enabled = mode == "force" or len(deduped) > 0

    return TextLockSpec(
        enabled=enabled,
        mode="forced" if mode == "force" else "auto",
        locked_segments=deduped,
        protected_entities=ProtectedEntities(
            phones=list(dict.fromkeys(phones)),
            prices=list(dict.fromkeys(prices)),
            urls=list(dict.fromkeys(urls)),
            handles=list(dict.fromkeys(handles)),
            names=list(dict.fromkeys(names)),
        ),
    )


def verify_locked_segments_in_texts(
    locked_segments: list[str],
    candidate_texts: list[str],
) -> bool:
    """Return True iff every NFC-normalized locked segment appears intact across rendered text fields."""
    if not locked_segments:
        return True
    combined = unicodedata.normalize("NFC", "\n".join(t for t in candidate_texts if t))
    return all(unicodedata.normalize("NFC", seg) in combined for seg in locked_segments)
