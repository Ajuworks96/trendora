from __future__ import annotations

from app.schemas.creative import (
    ColorDirection,
    CreativeBrief,
    CreativeCategory,
    TypographyDirection,
    VariationStrategy,
)

# Category + Variation font pairings using verified Google Fonts (all Malayalam + Latin) and SMC SIL OFL 1.1 fonts
MALAYALAM_PAIRINGS: dict[CreativeCategory, dict[VariationStrategy, tuple[str, str, str]]] = {
    "malayalam_quotes": {
        "editorial_clarity": ("Rachana", "Manjari", "Playfair Display"),
        "visual_storyteller": ("Gayathri", "Noto Sans Malayalam", "Inter"),
        "bold_poster": ("Baloo Chettan 2", "Anek Malayalam", "Space Grotesk"),
    },
    "birthday": {
        "editorial_clarity": ("Gayathri", "Manjari", "Playfair Display"),
        "visual_storyteller": ("Chilanka", "Manjari", "DM Sans"),
        "bold_poster": ("Baloo Chettan 2", "Anek Malayalam", "Space Grotesk"),
    },
    "romantic": {
        "editorial_clarity": ("Noto Serif Malayalam", "Manjari", "Playfair Display"),
        "visual_storyteller": ("Gayathri", "Manjari", "DM Sans"),
        "bold_poster": ("Karumbi", "Anek Malayalam", "Space Grotesk"),
    },
    "scrapbook": {
        "editorial_clarity": ("Chilanka", "Manjari", "DM Sans"),
        "visual_storyteller": ("Manjari", "Meera", "Inter"),
        "bold_poster": ("Dyuthi", "Anek Malayalam", "Space Grotesk"),
    },
    "retro_film": {
        "editorial_clarity": ("Uroob", "Meera", "Playfair Display"),
        "visual_storyteller": ("AnjaliOldLipi", "Manjari", "DM Sans"),
        "bold_poster": ("Uroob", "Anek Malayalam", "Space Grotesk"),
    },
    "nostalgia": {
        "editorial_clarity": ("AnjaliOldLipi", "Noto Serif Malayalam", "Playfair Display"),
        "visual_storyteller": ("Rachana", "Manjari", "DM Sans"),
        "bold_poster": ("Dyuthi", "Meera", "Space Grotesk"),
    },
    "business_promotion": {
        "editorial_clarity": ("Anek Malayalam", "Noto Sans Malayalam", "Inter"),
        "visual_storyteller": ("Gayathri", "Anek Malayalam", "DM Sans"),
        "bold_poster": ("Baloo Chettan 2", "Anek Malayalam", "Space Grotesk"),
    },
    "product_advertising": {
        "editorial_clarity": ("Noto Serif Malayalam", "Anek Malayalam", "Playfair Display"),
        "visual_storyteller": ("Anek Malayalam", "Manjari", "Manrope"),
        "bold_poster": ("Karumbi", "Anek Malayalam", "Space Grotesk"),
    },
    "minimal_luxury": {
        "editorial_clarity": ("Arima", "Manjari", "Playfair Display"),
        "visual_storyteller": ("Noto Serif Malayalam", "Noto Sans Malayalam", "Manrope"),
        "bold_poster": ("Anek Malayalam", "Manjari", "Space Grotesk"),
    },
    "editorial": {
        "editorial_clarity": ("Arima", "Noto Sans Malayalam", "Playfair Display"),
        "visual_storyteller": ("Gayathri", "Manjari", "DM Sans"),
        "bold_poster": ("Anek Malayalam", "Noto Sans Malayalam", "Space Grotesk"),
    },
}

DEFAULT_MALAYALAM_PAIRING: dict[VariationStrategy, tuple[str, str, str]] = {
    "editorial_clarity": ("Noto Serif Malayalam", "Manjari", "Playfair Display"),
    "visual_storyteller": ("Gayathri", "Noto Sans Malayalam", "DM Sans"),
    "bold_poster": ("Anek Malayalam", "Noto Sans Malayalam", "Space Grotesk"),
}

LATIN_PAIRINGS: dict[CreativeCategory, dict[VariationStrategy, tuple[str, str, str]]] = {
    "magazine_cover": {
        "editorial_clarity": ("Playfair Display", "DM Sans", "Inter"),
        "visual_storyteller": ("Space Grotesk", "Inter", "Inter"),
        "bold_poster": ("Playfair Display", "Space Grotesk", "Inter"),
    },
    "minimal_luxury": {
        "editorial_clarity": ("Playfair Display", "Inter", "Inter"),
        "visual_storyteller": ("Manrope", "DM Sans", "Inter"),
        "bold_poster": ("Space Grotesk", "Inter", "Inter"),
    },
    "modern_typography": {
        "editorial_clarity": ("Space Grotesk", "Inter", "Inter"),
        "visual_storyteller": ("DM Sans", "Manrope", "Inter"),
        "bold_poster": ("Space Grotesk", "DM Sans", "Inter"),
    },
    "cinematic": {
        "editorial_clarity": ("Playfair Display", "Inter", "Inter"),
        "visual_storyteller": ("DM Sans", "Inter", "Inter"),
        "bold_poster": ("Space Grotesk", "Manrope", "Inter"),
    },
}

DEFAULT_LATIN_PAIRING: dict[VariationStrategy, tuple[str, str, str]] = {
    "editorial_clarity": ("Playfair Display", "DM Sans", "Inter"),
    "visual_storyteller": ("Manrope", "Inter", "Inter"),
    "bold_poster": ("Space Grotesk", "DM Sans", "Inter"),
}


def select_typography(brief: CreativeBrief, strategy: VariationStrategy) -> TypographyDirection:
    uses_malayalam = brief.language in ("ml", "mixed") or any(
        0x0D00 <= ord(ch) <= 0x0D7F for seg in brief.text_lock.locked_segments for ch in seg
    )

    if uses_malayalam:
        pairings = MALAYALAM_PAIRINGS.get(brief.category, DEFAULT_MALAYALAM_PAIRING)
        display_font, body_font, latin_companion = pairings[strategy]
        line_height_display = 1.38 if strategy == "bold_poster" else 1.44
        line_height_body = 1.56
    else:
        pairings = LATIN_PAIRINGS.get(brief.category, DEFAULT_LATIN_PAIRING)
        display_font, body_font, latin_companion = pairings[strategy]
        line_height_display = 0.98 if strategy == "bold_poster" else 1.12
        line_height_body = 1.46

    alignment = (
        "left"
        if strategy == "editorial_clarity"
        else "center"
        if strategy == "visual_storyteller"
        else "left"
    )
    scale_ratio = 2.6 if strategy == "editorial_clarity" else 2.8 if strategy == "visual_storyteller" else 3.4

    return TypographyDirection(
        display_font=display_font,
        body_font=body_font,
        latin_companion=latin_companion,
        headline_scale_ratio=scale_ratio,
        line_height_display=line_height_display,
        line_height_body=line_height_body,
        alignment=alignment,
    )


PALETTE_BANK: dict[str, ColorDirection] = {
    "warm_ivory": ColorDirection(
        palette_name="Warm Ivory Editorial",
        background_hex="#FAFAF7",
        surface_hex="#F2EFE9",
        text_primary_hex="#171717",
        text_secondary_hex="#5C5852",
        accent_hex="#FF765F",
        scrim_needed=False,
        polarity="warm_neutral",
    ),
    "obsidian_gold": ColorDirection(
        palette_name="Obsidian & Amber Gold",
        background_hex="#141311",
        surface_hex="#23201B",
        text_primary_hex="#FAFAF7",
        text_secondary_hex="#D6CEC0",
        accent_hex="#F6DF85",
        scrim_needed=True,
        polarity="dark",
    ),
    "cobalt_swiss": ColorDirection(
        palette_name="Cobalt & Coral Swiss",
        background_hex="#3455DB",
        surface_hex="#2643BA",
        text_primary_hex="#FAFAF7",
        text_secondary_hex="#DCE4FF",
        accent_hex="#FF765F",
        scrim_needed=False,
        polarity="vibrant",
    ),
    "butter_ink": ColorDirection(
        palette_name="Butter Yellow & Ink",
        background_hex="#F6DF85",
        surface_hex="#FAFAF7",
        text_primary_hex="#171717",
        text_secondary_hex="#38342C",
        accent_hex="#3455DB",
        scrim_needed=False,
        polarity="vibrant",
    ),
    "lavender_paper": ColorDirection(
        palette_name="Soft Lavender Scrapbook",
        background_hex="#DDD6FE",
        surface_hex="#FAFAF7",
        text_primary_hex="#171717",
        text_secondary_hex="#4A4554",
        accent_hex="#B8DDAD",
        scrim_needed=False,
        polarity="light",
    ),
    "mono_cinema": ColorDirection(
        palette_name="35mm Silver Noir",
        background_hex="#0E0E0D",
        surface_hex="#1C1C1A",
        text_primary_hex="#FAFAF7",
        text_secondary_hex="#B8B5AE",
        accent_hex="#F6DF85",
        scrim_needed=True,
        polarity="dark",
    ),
    "highland_green": ColorDirection(
        palette_name="Highland Sage & Forest",
        background_hex="#18241D",
        surface_hex="#23332A",
        text_primary_hex="#FAFAF7",
        text_secondary_hex="#D5E3D8",
        accent_hex="#B8DDAD",
        scrim_needed=True,
        polarity="dark",
    ),
    "portra_cream": ColorDirection(
        palette_name="Portra Analog Cream",
        background_hex="#F2EBE0",
        surface_hex="#E8DFD1",
        text_primary_hex="#171717",
        text_secondary_hex="#6D6358",
        accent_hex="#FF765F",
        scrim_needed=False,
        polarity="warm_neutral",
    ),
}


def select_colors(brief: CreativeBrief, strategy: VariationStrategy) -> ColorDirection:
    prefs = set(brief.color_preferences)
    if "monochrome" in prefs or brief.category == "cinematic":
        if strategy == "editorial_clarity":
            return PALETTE_BANK["warm_ivory"]
        if strategy == "visual_storyteller":
            return PALETTE_BANK["mono_cinema"]
        return ColorDirection(
            palette_name="High-Contrast Noir",
            background_hex="#171717",
            surface_hex="#262626",
            text_primary_hex="#FAFAF7",
            text_secondary_hex="#D4D4D4",
            accent_hex="#FAFAF7",
            scrim_needed=True,
            polarity="dark",
        )

    if brief.category in ("malayalam_quotes", "birthday"):
        mapping = {
            "editorial_clarity": "warm_ivory",
            "visual_storyteller": "obsidian_gold",
            "bold_poster": "butter_ink",
        }
        return PALETTE_BANK[mapping[strategy]]

    if brief.category in ("scrapbook", "romantic"):
        mapping = {
            "editorial_clarity": "portra_cream",
            "visual_storyteller": "obsidian_gold",
            "bold_poster": "lavender_paper",
        }
        return PALETTE_BANK[mapping[strategy]]

    if brief.category in ("travel", "personal_branding"):
        mapping = {
            "editorial_clarity": "warm_ivory",
            "visual_storyteller": "highland_green",
            "bold_poster": "cobalt_swiss",
        }
        return PALETTE_BANK[mapping[strategy]]

    if "cobalt" in prefs:
        return PALETTE_BANK["cobalt_swiss" if strategy != "editorial_clarity" else "warm_ivory"]
    if "gold" in prefs or brief.category in ("product_advertising", "minimal_luxury"):
        mapping = {
            "editorial_clarity": "warm_ivory",
            "visual_storyteller": "obsidian_gold",
            "bold_poster": "portra_cream",
        }
        return PALETTE_BANK[mapping[strategy]]

    default_map = {
        "editorial_clarity": "warm_ivory",
        "visual_storyteller": "obsidian_gold",
        "bold_poster": "cobalt_swiss",
    }
    return PALETTE_BANK[default_map[strategy]]
