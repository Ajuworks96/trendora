from __future__ import annotations

from dataclasses import dataclass
from typing import Optional

from app.engines.intent.text_lock import verify_locked_segments_in_texts
from app.schemas.creative import (
    CopyContent,
    CreativeBrief,
    CreativeCategory,
    VariationStrategy,
)


@dataclass(frozen=True)
class CopyTriplet:
    eyebrow: Optional[str]
    headline: str
    supporting: str
    badge: Optional[str]


# Curated bilingual templates keyed by (category, language_group: "ml" | "en") -> 3 distinct tones
CURATED_COPY_BANK: dict[tuple[CreativeCategory, str], dict[VariationStrategy, CopyTriplet]] = {
    ("birthday", "ml"): {
        "editorial_clarity": CopyTriplet("ആഘോഷദിനം", "സ്നേഹം നിറഞ്ഞ ജന്മദിനാശംസകൾ", "സന്തോഷവും സമാധാനവും നിറഞ്ഞൊരു പുതുവർഷം ആശംസിക്കുന്നു.", "ജന്മദിന ആശംസകൾ"),
        "visual_storyteller": CopyTriplet("CELEBRATING YOU", "ഒരായിരം ജന്മദിനാശംസകൾ", "ഓരോ നിമിഷവും ചിരിയും വെളിച്ചവും നിറയട്ടെ.", "Warm Wishes"),
        "bold_poster": CopyTriplet("SPECIAL DAY", "ഹാപ്പി ബർത്ത്ഡേ!", "ഈ വർഷം നിങ്ങളുടെ സ്വപ്നങ്ങൾക്കെല്ലാം നിറം പകരട്ടെ.", "Cheers to You"),
    },
    ("birthday", "en"): {
        "editorial_clarity": CopyTriplet("CELEBRATING YOU", "A year of warmth and light", "May the days ahead carry quiet joy and memorable moments.", "Birthday Edition"),
        "visual_storyteller": CopyTriplet("GOLDEN YEAR", "Wishing you the brightest day", "Here is to laughter, growth, and every chapter still to come.", "With Love"),
        "bold_poster": CopyTriplet("BIRTHDAY ISSUE", "HAPPY BIRTHDAY", "Make today unforgettable and celebrate everything you are.", "Cheers"),
    },
    ("malayalam_quotes", "ml"): {
        "editorial_clarity": CopyTriplet("പ്രതീക്ഷ", "പ്രതീക്ഷയുടെ പുതിയ പുലരി", "ഇരുട്ട് എത്ര നീണ്ടതാണെങ്കിലും, പ്രഭാതം നിങ്ങളെ കാത്തിരിപ്പുണ്ട്.", "ശുഭചിന്ത"),
        "visual_storyteller": CopyTriplet("ഹൃദയസ്പർശം", "ഓരോ യാത്രയും ഒരു പുതിയ കഥയാണ്", "സ്വപ്നങ്ങൾ കാണാൻ മറക്കാതിരിക്കുക; നല്ല നാളുകൾ വരാനിരിക്കുന്നു.", "മലയാളം"),
        "bold_poster": CopyTriplet("HOPE SERIES", "സ്വപ്നങ്ങൾക്ക് ചിറകു വിരിക്കാം", "ചെറിയ തുടക്കങ്ങളാണ് വലിയ മാറ്റങ്ങൾക്ക് വഴിതുറക്കുന്നത്.", "നിങ്ങളുടെ ആശയം"),
    },
    ("malayalam_quotes", "en"): {
        "editorial_clarity": CopyTriplet("DAILY NOTE", "Every quiet step counts", "Good days are built patiently from small, honest moments.", "Editorial Note"),
        "visual_storyteller": CopyTriplet("FRIENDSHIP", "Some bonds never need words", "Grateful for the people who feel like home wherever we go.", "Always"),
        "bold_poster": CopyTriplet("MINDSET", "START BEFORE READY", "Small beginnings carry the biggest creative breakthroughs.", "Create More"),
    },
    ("romantic", "ml"): {
        "editorial_clarity": CopyTriplet("സ്നേഹപൂർവ്വം", "നിന്നോടൊപ്പം ഓരോ നിമിഷവും", "വാക്കുകൾക്കപ്പുറം ഹൃദയത്തിൽ സൂക്ഷിക്കുന്ന മനോഹരമായ ഓർമ്മകൾ.", "Always Yours"),
        "visual_storyteller": CopyTriplet("GOLDEN HOUR", "എന്നും നിൻ്റെ കൂടെ", "നമ്മുടെ കഥയിലെ ഏറ്റവും മനോഹരമായ അധ്യായം.", "Together"),
        "bold_poster": CopyTriplet("LOVE NOTES", "നീയും ഞാനും", "സ്നേഹത്തോടെ കോർത്തൊരുക്കിയ മനോഹര സായാഹ്നം.", "Forever"),
    },
    ("romantic", "en"): {
        "editorial_clarity": CopyTriplet("TOGETHER", "Always, endlessly yours", "Quiet evenings, shared laughter, and moments worth keeping.", "Love Note"),
        "visual_storyteller": CopyTriplet("GOLDEN HOUR", "Every moment feels softer with you", "Holding onto the light we found together.", "Always"),
        "bold_poster": CopyTriplet("OUR STORY", "YOU & ME", "A little reminder of how bright life looks side by side.", "Saved Moment"),
    },
    ("product_advertising", "en"): {
        "editorial_clarity": CopyTriplet("SIGNATURE SCENT", "Crafted in quiet detail", "Warm botanical notes composed for lasting everyday presence.", "New Release"),
        "visual_storyteller": CopyTriplet("ATELIER COLLECTION", "Experience pure essence", "Designed to linger softly from morning light through dusk.", "Limited Batch"),
        "bold_poster": CopyTriplet("FEATURED DROP", "TIMELESS CRAFT", "Elevated essentials made with care and unmistakable character.", "Shop Now"),
    },
    ("product_advertising", "ml"): {
        "editorial_clarity": CopyTriplet("പുതിയ ശേഖരം", "മികവിന്റെ പുതിയ അടയാളം", "ശ്രദ്ധയോടെ ഒരുക്കിയ പ്രീമിയം ഗുണമേന്മ.", "ഇപ്പോൾ ലഭ്യം"),
        "visual_storyteller": CopyTriplet("CRAFTED LOCAL", "നിങ്ങൾക്കായി പ്രത്യേകം തയ്യാറാക്കിയത്", "ഓരോ ചെറിയ വിശദാംശത്തിലും മികവ്.", "Special Edition"),
        "bold_poster": CopyTriplet("NEW ARRIVAL", "പ്രത്യേക ശേഖരം", "മികച്ച നിലവാരം, ആകർഷകമായ ഡിസൈൻ.", "Order Today"),
    },
    ("business_promotion", "en"): {
        "editorial_clarity": CopyTriplet("STUDIO ANNOUNCEMENT", "Thoughtful work, built for you", "Discover curated services tailored with care and reliability.", "Connect With Us"),
        "visual_storyteller": CopyTriplet("FEATURED OFFER", "Quality that speaks first", "Serving our community with honest craft and modern standards.", "Visit Today"),
        "bold_poster": CopyTriplet("LIMITED OFFER", "ELEVATE YOUR EVERYDAY", "Book your session or visit our studio for seasonal specials.", "Get In Touch"),
    },
    ("business_promotion", "ml"): {
        "editorial_clarity": CopyTriplet("പ്രത്യേക അറിയിപ്പ്", "മികച്ച സേവനം, വിശ്വസ്തതയോടെ", "നിങ്ങളുടെ ആവശ്യങ്ങൾക്ക് അനുയോജ്യമായ പ്രൊഫഷണൽ സൊല്യൂഷനുകൾ.", "ബന്ധപ്പെടുക"),
        "visual_storyteller": CopyTriplet("SEASONAL OFFER", "ഗുണമേന്മയിൽ വിട്ടുവീഴ്ചയില്ല", "ഇന്ന് തന്നെ ഞങ്ങളുടെ സേവനങ്ങൾ പ്രയോജനപ്പെടുത്തൂ.", "സന്ദർശിക്കുക"),
        "bold_poster": CopyTriplet("GRAND OFFER", "പ്രത്യേക ഓഫർ!", "പരിമിത കാലത്തേക്ക് മാത്രം — ഉടൻ ബുക്ക് ചെയ്യൂ.", "Book Now"),
    },
    ("cinematic", "en"): {
        "editorial_clarity": CopyTriplet("ACT II — STILLNESS", "Not every story needs to be loud", "Frames caught between shadow, silence, and silver light.", "35mm Cut"),
        "visual_storyteller": CopyTriplet("DIRECTOR'S FRAME", "Quiet frames stay longest", "A fleeting second paused in timeless monochrome contrast.", "Film Note"),
        "bold_poster": CopyTriplet("CINEMA SERIES", "IN THE FRAME", "High-contrast emotion carved cleanly out of light and shadow.", "Scene 01"),
    },
    ("minimal_luxury", "en"): {
        "editorial_clarity": CopyTriplet("QUIET ARCHIVE", "Less noise, more presence", "Refined surfaces and calm proportions built to breathe.", "Edition 01"),
        "visual_storyteller": CopyTriplet("ATELIER NOTE", "Form follows stillness", "Understated warmth shaped for modern visual storytelling.", "Curated"),
        "bold_poster": CopyTriplet("MINIMAL LUXURY", "QUIETLY BOLD", "Balanced whitespace and intentional typography without clutter.", "Studio"),
    },
    ("magazine_cover", "en"): {
        "editorial_clarity": CopyTriplet("ISSUE 09 • AUTUMN", "THE QUIET EDITION", "Conversations on visual craft, portrait light, and style.", "Feature Story"),
        "visual_storyteller": CopyTriplet("COVER STORY", "ATELIER", "Inside the creative voices shaping today's visual culture.", "Special Issue"),
        "bold_poster": CopyTriplet("CREATIVE ISSUE", "THE NEW ICON", "Fearless portraits and modern editorial typography.", "2026 Edition"),
    },
    ("travel", "en"): {
        "editorial_clarity": CopyTriplet("HIGHLAND NOTES", "Morning mist over quiet hills", "Slow roads, fresh air, and sunrise light worth remembering.", "Travel Log"),
        "visual_storyteller": CopyTriplet("WANDER SERIES", "Where the road opens up", "Chasing early morning fog across green valleys.", "06:15 AM"),
        "bold_poster": CopyTriplet("EXPLORE KERALA", "CHASING HORIZONS", "Stories gathered far away from ordinary routines.", "Trip Diary"),
    },
    ("travel", "ml"): {
        "editorial_clarity": CopyTriplet("യാത്രാ ഡയറി", "മഞ്ഞുമൂടിയ മലനിരകളിലൂടെ", "പുലർകാല വെയിലിൽ തെളിഞ്ഞുവരുന്ന മനോഹര വഴികൾ.", "യാത്ര"),
        "visual_storyteller": CopyTriplet("KERALA DIARIES", "യാത്രകൾ നൽകുന്ന സന്തോഷം", "ഓരോ വളവിലും കാത്തിരിക്കുന്ന പുതിയ കാഴ്ചകൾ.", "Travel Story"),
        "bold_poster": CopyTriplet("WANDER", "പുതിയ വഴികളിലേക്ക്", "പ്രകൃതിയോടൊപ്പം ഒരു പ്രഭാത യാത്ര.", "Explore"),
    },
    ("personal_branding", "en"): {
        "editorial_clarity": CopyTriplet("CREATOR PROFILE", "Clarity in craft and purpose", "Helping founders and teams shape meaningful digital products.", "Portfolio"),
        "visual_storyteller": CopyTriplet("SPOTLIGHT", "Building with intention", "Design, strategy, and visual storytelling under one roof.", "Connect"),
        "bold_poster": CopyTriplet("FEATURED CREATOR", "CREATE WITH PURPOSE", "Independent work grounded in clarity and real impact.", "Let's Talk"),
    },
    ("retro_film", "en"): {
        "editorial_clarity": CopyTriplet("KODAK PORTRA 400", "Warm grain and faded sun", "A roll of memories saved in soft analog tones.", "Frame 24A"),
        "visual_storyteller": CopyTriplet("35MM ARCHIVE", "Caught on afternoon film", "Golden highlights and unhurried nostalgia.", "'26 Roll"),
        "bold_poster": CopyTriplet("ANALOG CLUB", "STAY GOLDEN", "Timeless 35mm warmth with classic border framing.", "Film Lab"),
    },
    ("scrapbook", "en"): {
        "editorial_clarity": CopyTriplet("MEMORY ARCHIVE", "Collected little moments", "Snapshots, handwritten notes, and sunlight worth keeping.", "Vol. 03"),
        "visual_storyteller": CopyTriplet("SUNDAY ROLL", "Pieces of a good week", "Pinned memories arranged in soft pastel layers.", "Saved Notes"),
        "bold_poster": CopyTriplet("DIARY PAGE", "KEEP IT CLOSE", "Playful taped frames celebrating everyday joy.", "Memories"),
    },
    ("fashion", "en"): {
        "editorial_clarity": CopyTriplet("LOOKBOOK", "Tailored ease in natural light", "Clean silhouettes photographed with quiet confidence.", "Season Edit"),
        "visual_storyteller": CopyTriplet("STYLE EDIT", "Effortless form", "Modern textures meeting sharp editorial framing.", "Collection"),
        "bold_poster": CopyTriplet("RUNWAY NOTE", "DRESS FOR NOW", "Unapologetic attitude in warm neutral tones.", "Look 04"),
    },
    ("editorial", "en"): {
        "editorial_clarity": CopyTriplet("MONOGRAPH", "Ideas shaped with intention", "Clear typography and measured spacing for modern stories.", "Issue 01"),
        "visual_storyteller": CopyTriplet("JOURNAL NOTE", "Stories worth slowing down for", "Visual balance that lets every word carry weight.", "Editorial"),
        "bold_poster": CopyTriplet("STUDIO SERIES", "DESIGN SPEAKS", "Strong grids and expressive contrast made effortless.", "Curated"),
    },
    ("modern_typography", "en"): {
        "editorial_clarity": CopyTriplet("TYPE STUDY", "Letters as architecture", "Clean Swiss proportions built for unmistakable clarity.", "Grid 01"),
        "visual_storyteller": CopyTriplet("TYPE SERIES", "Say it simply, say it bold", "Expressive scale hierarchy that commands the feed.", "Display"),
        "bold_poster": CopyTriplet("POSTER CLUB", "CREATE WITHOUT LIMITS", "High-contrast modular typography with zero clutter.", "Studio"),
    },
    ("nostalgia", "en"): {
        "editorial_clarity": CopyTriplet("MONSOON NOTES", "Rain on quiet evenings", "Old songs, warm tea, and memories that never fade.", "Archive"),
        "visual_storyteller": CopyTriplet("NOSTALGIA", "The way light used to feel", "Soft faded warmth celebrating simpler days.", "Rewind"),
        "bold_poster": CopyTriplet("MEMORIES", "TIMELESS DAYS", "Preserving warm feelings in classic analog framing.", "Saved"),
    },
}


def compose_copy_for_variation(
    brief: CreativeBrief,
    strategy: VariationStrategy,
) -> CopyContent:
    """Compose tailored copy for a variation while strictly obeying Text-Lock."""
    lang_group = "ml" if brief.language in ("ml", "mixed") or (brief.language == "manglish" and "ml" in brief.visual_style_id) else "en"
    if brief.language == "manglish" and (brief.category, "ml") in CURATED_COPY_BANK:
        # For Manglish prompts without exact copy, Malayalam or warm English works naturally; prefer ml when category supports it
        if any(w in brief.prompt_raw.lower() for w in ("malayalam", "janmadinam", "pirannal", "pranayam", "sneham", "pratheeksha")):
            lang_group = "ml"

    bank_entry = (
        CURATED_COPY_BANK.get((brief.category, lang_group))
        or CURATED_COPY_BANK.get((brief.category, "en"))
        or CURATED_COPY_BANK[("editorial", "en")]
    )
    template = bank_entry[strategy]

    headline = template.headline
    supporting = template.supporting
    badge = template.badge
    eyebrow = template.eyebrow

    # Apply Text-Lock strictly: locked strings MUST appear unmodified
    locked = brief.text_lock.locked_segments
    entities = brief.text_lock.protected_entities

    if locked:
        # Non-entity exact text (quotes, Malayalam lines, custom captions) goes directly into headline
        entity_set = set(entities.phones + entities.prices + entities.urls + entities.handles)
        non_entity_locked = [seg for seg in locked if seg not in entity_set]
        entity_locked = [seg for seg in locked if seg in entity_set]

        if non_entity_locked:
            headline = non_entity_locked[0]
            if len(non_entity_locked) > 1:
                supporting = " • ".join(non_entity_locked[1:])
        elif entities.names and brief.category == "birthday":
            name = entities.names[0]
            headline = f"{headline} — {name}" if lang_group == "ml" else f"Happy Birthday, {name}"

        if entity_locked:
            badge = " • ".join(entity_locked)

        # Final deterministic guard: verify every single locked segment is present verbatim
        all_fields = [eyebrow or "", headline, supporting or "", badge or ""]
        for seg in locked:
            if not verify_locked_segments_in_texts([seg], all_fields):
                supporting = f"{supporting} — {seg}".strip(" —") if supporting else seg

    verified = verify_locked_segments_in_texts(
        locked,
        [eyebrow or "", headline, supporting or "", badge or ""],
    )

    return CopyContent(
        eyebrow=eyebrow,
        headline=headline,
        supporting_text=supporting,
        footer_badge=badge,
        text_lock_verified=verified,
    )
