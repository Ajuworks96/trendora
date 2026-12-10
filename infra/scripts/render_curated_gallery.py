#!/usr/bin/env python3
"""Render 14 art-directed gallery & Make It Mine creative assets using Chrome + bundled SIL OFL 1.1 fonts."""

from __future__ import annotations

import shutil
import subprocess
import tempfile
from pathlib import Path

from PIL import Image

REPO_ROOT = Path(__file__).resolve().parents[2]
FONTS_DIR = REPO_ROOT / "packages" / "fonts"
SOURCES_DIR = REPO_ROOT / "apps" / "web" / "public" / "creatives" / "sources"
OUT_GALLERY = REPO_ROOT / "apps" / "web" / "public" / "creatives" / "gallery"
CHROME_BIN = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"

FONT_CSS = f"""
@font-face {{ font-family: "Space Grotesk"; src: url("file://{FONTS_DIR}/space-grotesk/SpaceGrotesk[wght].ttf"); font-weight: 300 700; }}
@font-face {{ font-family: "Playfair Display"; src: url("file://{FONTS_DIR}/playfair-display/PlayfairDisplay[wght].ttf"); font-weight: 400 900; }}
@font-face {{ font-family: "Inter"; src: url("file://{FONTS_DIR}/inter/Inter[opsz,wght].ttf"); font-weight: 100 900; }}
@font-face {{ font-family: "DM Sans"; src: url("file://{FONTS_DIR}/dm-sans/DMSans[opsz,wght].ttf"); font-weight: 100 900; }}
@font-face {{ font-family: "Manrope"; src: url("file://{FONTS_DIR}/manrope/Manrope[wght].ttf"); font-weight: 200 800; }}
@font-face {{ font-family: "Gayathri"; src: url("file://{FONTS_DIR}/gayathri/Gayathri-Regular.ttf"); font-weight: 400; }}
@font-face {{ font-family: "Gayathri"; src: url("file://{FONTS_DIR}/gayathri/Gayathri-Bold.ttf"); font-weight: 700; }}
@font-face {{ font-family: "Manjari"; src: url("file://{FONTS_DIR}/manjari/Manjari-Regular.ttf"); font-weight: 400; }}
@font-face {{ font-family: "Manjari"; src: url("file://{FONTS_DIR}/manjari/Manjari-Bold.ttf"); font-weight: 700; }}
@font-face {{ font-family: "Noto Serif Malayalam"; src: url("file://{FONTS_DIR}/noto-serif-malayalam/NotoSerifMalayalam[wght].ttf"); font-weight: 100 900; }}
@font-face {{ font-family: "Noto Sans Malayalam"; src: url("file://{FONTS_DIR}/noto-sans-malayalam/NotoSansMalayalam[wdth,wght].ttf"); font-weight: 100 900; }}
* {{ box-sizing: border-box; margin: 0; padding: 0; }}
html, body {{ margin: 0; padding: 0; overflow: hidden; -webkit-font-smoothing: antialiased; background: #fafaf7; }}
"""


def wrap_html(width: int, height: int, body: str) -> str:
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8" />
<style>{FONT_CSS}</style>
</head>
<body style="width:{width}px;height:{height}px;overflow:hidden;">
<div style="position:relative;width:{width}px;height:{height}px;overflow:hidden;">
{body}
</div>
</body>
</html>"""


CREATIVES: list[tuple[str, int, int, str]] = [
    # 01. Cinematic portraits (9:16 -> 720x1280)
    (
        "01_cinematic_portrait.jpg",
        720,
        1280,
        wrap_html(
            720,
            1280,
            f"""
            <div style="position:relative;width:100%;height:100%;background:#0e0e0d;color:#fafaf7;">
              <img src="file://{SOURCES_DIR}/cinematic_bw.jpg" style="position:absolute;inset:0;width:100%;height:100%;object-fit:cover;object-position:center 22%;filter:contrast(1.08);" />
              <div style="position:absolute;inset:0;background:linear-gradient(180deg, rgba(14,14,13,0.45) 0%, rgba(14,14,13,0) 28%, rgba(14,14,13,0.18) 55%, rgba(14,14,13,0.92) 100%);"></div>
              <div style="position:absolute;top:52px;left:48px;right:48px;display:flex;justify-content:space-between;align-items:center;font-family:'Space Grotesk';font-size:16px;letter-spacing:0.22em;color:rgba(250,250,247,0.82);border-bottom:1px solid rgba(250,250,247,0.22);padding-bottom:16px;">
                <span>ACT II — STILLNESS</span>
                <span>35MM MONO</span>
              </div>
              <div style="position:absolute;bottom:84px;left:48px;right:48px;">
                <p style="font-family:'Playfair Display';font-style:italic;font-size:24px;color:#f6df85;margin-bottom:14px;">Quiet Frame Series</p>
                <h1 style="font-family:'Playfair Display';font-weight:500;font-size:56px;line-height:1.1;letter-spacing:-0.02em;">Not every story needs to be loud.</h1>
                <p style="font-family:'Inter';font-size:17px;line-height:1.6;color:rgba(250,250,247,0.72);margin-top:20px;">KOCHI • LATE EVENING CUT</p>
              </div>
            </div>
            """,
        ),
    ),
    # 02. Magazine covers (4:5 -> 720x900)
    (
        "02_magazine_cover.jpg",
        720,
        900,
        wrap_html(
            720,
            900,
            f"""
            <div style="position:relative;width:100%;height:100%;background:#ece6dc;color:#171717;">
              <img src="file://{SOURCES_DIR}/portrait_editorial.jpg" style="position:absolute;inset:0;width:100%;height:100%;object-fit:cover;object-position:center 16%;" />
              <div style="position:absolute;inset:0;background:linear-gradient(180deg, rgba(23,23,23,0.42) 0%, rgba(23,23,23,0) 32%, rgba(23,23,23,0.12) 60%, rgba(23,23,23,0.78) 100%);"></div>
              <div style="position:absolute;top:24px;left:36px;right:36px;text-align:center;">
                <div style="display:flex;justify-content:space-between;font-family:'Space Grotesk';font-size:13px;letter-spacing:0.18em;color:#fafaf7;margin-bottom:6px;">
                  <span>NO. 09 / AUTUMN</span>
                  <span>CREATIVE ISSUE</span>
                </div>
                <div style="font-family:'Playfair Display';font-weight:700;font-size:120px;line-height:0.88;letter-spacing:-0.04em;color:#fafaf7;">ATELIER</div>
              </div>
              <div style="position:absolute;left:38px;bottom:48px;right:38px;display:flex;justify-content:space-between;align-items:flex-end;color:#fafaf7;">
                <div style="max-width:360px;">
                  <span style="display:inline-block;background:#ff765f;color:#171717;font-family:'Space Grotesk';font-weight:700;font-size:12px;letter-spacing:0.12em;padding:5px 10px;margin-bottom:12px;">COVER FEATURE</span>
                  <h2 style="font-family:'Space Grotesk';font-weight:700;font-size:38px;line-height:1.05;letter-spacing:-0.02em;">THE NEW QUIET LUXURY</h2>
                  <p style="font-family:'DM Sans';font-size:16px;color:rgba(250,250,247,0.85);margin-top:8px;">Inside the studios reshaping visual culture across South India.</p>
                </div>
                <div style="font-family:'Space Grotesk';font-size:13px;letter-spacing:0.14em;text-align:right;opacity:0.85;">
                  <div>EDITION</div>
                  <div style="font-size:28px;font-weight:700;">2026</div>
                </div>
              </div>
            </div>
            """,
        ),
    ),
    # 03. Vintage photo stories (9:16 -> 720x1280)
    (
        "03_vintage_photo_story.jpg",
        720,
        1280,
        wrap_html(
            720,
            1280,
            f"""
            <div style="width:100%;height:100%;background:#f2ebe0;padding:48px 42px;display:flex;flex-direction:column;justify-content:space-between;color:#27221d;">
              <div style="display:flex;justify-content:space-between;align-items:center;font-family:'Space Grotesk';font-size:15px;letter-spacing:0.16em;color:#6d6358;">
                <span>KODAK PORTRA 400</span>
                <span>FRAME 24A</span>
              </div>
              <div style="position:relative;flex:1;margin:26px 0;background:#1f1c18;overflow:hidden;border:1px solid #d7cec0;">
                <img src="file://{SOURCES_DIR}/kerala_travel.jpg" style="width:100%;height:100%;object-fit:cover;filter:sepia(0.18) contrast(0.95) saturate(0.92);" />
                <div style="position:absolute;bottom:22px;right:24px;font-family:'Space Grotesk';font-size:18px;font-weight:600;color:#f6b468;letter-spacing:0.1em;text-shadow:0 1px 6px rgba(0,0,0,0.5);">'26  12  09</div>
              </div>
              <div style="border-top:1px solid #d7cec0;padding-top:22px;display:flex;justify-content:space-between;align-items:flex-end;">
                <div>
                  <h2 style="font-family:'Playfair Display';font-style:italic;font-size:38px;line-height:1.15;color:#171717;">Morning mist over Munnar</h2>
                  <p style="font-family:'DM Sans';font-size:16px;color:#6d6358;margin-top:8px;">Quiet roads before the valley wakes up.</p>
                </div>
                <span style="font-family:'Space Grotesk';font-size:13px;letter-spacing:0.14em;color:#6d6358;">10.08° N</span>
              </div>
            </div>
            """,
        ),
    ),
    # 04. Malayalam typography (4:5 -> 720x900)
    (
        "04_malayalam_typography.jpg",
        720,
        900,
        wrap_html(
            720,
            900,
            """
            <div style="position:relative;width:100%;height:100%;background:#f6df85;color:#171717;padding:56px;display:flex;flex-direction:column;justify-content:space-between;">
              <div style="display:flex;justify-content:space-between;align-items:center;">
                <span style="font-family:'Space Grotesk';font-size:14px;font-weight:600;letter-spacing:0.16em;">MALAYALAM EDITION • 04</span>
                <span style="width:18px;height:18px;background:#3455db;display:inline-block;"></span>
              </div>
              <div style="margin:auto 0;padding-right:16px;">
                <div style="width:72px;height:4px;background:#171717;margin-bottom:32px;"></div>
                <h1 style="font-family:'Gayathri';font-weight:700;font-size:84px;line-height:1.28;color:#171717;">പ്രതീക്ഷയുടെ<br/>പുതിയ പുലരി</h1>
                <p style="font-family:'Manjari';font-weight:400;font-size:30px;line-height:1.58;color:#2e2b24;margin-top:28px;">ഇരുട്ട് എത്ര നീണ്ടതാണെങ്കിലും,<br/>പ്രഭാതം നിങ്ങളെ കാത്തിരിപ്പുണ്ട്.</p>
              </div>
              <div style="background:#171717;color:#fafaf7;padding:20px 26px;display:flex;justify-content:space-between;align-items:center;">
                <span style="font-family:'Manjari';font-size:20px;">ഓരോ ദിവസവും ഒരു തുടക്കമാണ്</span>
                <span style="font-family:'Space Grotesk';font-size:13px;letter-spacing:0.14em;color:#f6df85;">HOPE SERIES</span>
              </div>
            </div>
            """,
        ),
    ),
    # 05. Romantic stories (9:16 -> 720x1280)
    (
        "05_romantic_story.jpg",
        720,
        1280,
        wrap_html(
            720,
            1280,
            f"""
            <div style="position:relative;width:100%;height:100%;background:#1e1817;color:#fafaf7;">
              <img src="file://{SOURCES_DIR}/romantic_dusk.jpg" style="position:absolute;inset:0;width:100%;height:100%;object-fit:cover;object-position:center 38%;" />
              <div style="position:absolute;inset:0;background:linear-gradient(180deg, rgba(30,24,23,0.3) 0%, rgba(30,24,23,0) 30%, rgba(30,24,23,0.12) 56%, rgba(30,24,23,0.88) 100%);"></div>
              <div style="position:absolute;top:56px;left:0;right:0;text-align:center;font-family:'Space Grotesk';font-size:14px;letter-spacing:0.24em;color:rgba(250,250,247,0.88);">GOLDEN HOUR • TOGETHER</div>
              <div style="position:absolute;bottom:92px;left:48px;right:48px;text-align:center;">
                <p style="font-family:'Playfair Display';font-style:italic;font-size:30px;color:#ddd6fe;margin-bottom:16px;">Always, endlessly yours</p>
                <h1 style="font-family:'Manjari';font-weight:700;font-size:50px;line-height:1.48;color:#fafaf7;">നിന്നോടൊപ്പം<br/>ഓരോ നിമിഷവും</h1>
                <p style="font-family:'DM Sans';font-size:16px;color:rgba(250,250,247,0.78);margin-top:16px;letter-spacing:0.06em;">12 . 09 . 2026</p>
              </div>
            </div>
            """,
        ),
    ),
    # 06. Minimal luxury (1:1 -> 720x720)
    (
        "06_minimal_luxury.jpg",
        720,
        720,
        wrap_html(
            720,
            720,
            f"""
            <div style="width:100%;height:100%;background:#fafaf7;padding:52px;display:flex;flex-direction:column;justify-content:space-between;color:#171717;">
              <div style="display:flex;justify-content:space-between;align-items:baseline;">
                <span style="font-family:'Playfair Display';font-size:32px;font-weight:500;letter-spacing:-0.01em;">Quiet Mornings</span>
                <span style="font-family:'Space Grotesk';font-size:12px;letter-spacing:0.18em;color:#6e685f;">NO. 06</span>
              </div>
              <div style="flex:1;margin:28px 42px;overflow:hidden;">
                <img src="file://{SOURCES_DIR}/minimal_luxury.jpg" style="width:100%;height:100%;object-fit:cover;" />
              </div>
              <div style="display:flex;justify-content:space-between;align-items:center;border-top:1px solid #e2ddd2;padding-top:18px;font-family:'Space Grotesk';font-size:13px;letter-spacing:0.16em;color:#5a554d;">
                <span>SLOW CERAMICS</span>
                <span>FORT KOCHI STUDIO</span>
              </div>
            </div>
            """,
        ),
    ),
    # 07. Scrapbook designs (4:5 -> 720x900)
    (
        "07_scrapbook_design.jpg",
        720,
        900,
        wrap_html(
            720,
            900,
            f"""
            <div style="position:relative;width:100%;height:100%;background:#ddd6fe;padding:44px;display:flex;flex-direction:column;justify-content:space-between;color:#171717;">
              <div style="display:flex;justify-content:space-between;font-family:'Space Grotesk';font-size:14px;font-weight:600;letter-spacing:0.14em;">
                <span>MEMORY ARCHIVE</span>
                <span>COASTAL NOTES</span>
              </div>
              <div style="position:relative;background:#fafaf7;padding:18px 18px 54px;transform:rotate(-2deg);box-shadow:0 18px 40px rgba(23,23,23,0.12);margin:18px 12px;">
                <div style="position:absolute;top:-14px;left:50%;transform:translateX(-50%) rotate(2deg);width:128px;height:28px;background:#f6df85;opacity:0.9;"></div>
                <img src="file://{SOURCES_DIR}/scrapbook_film.jpg" style="width:100%;height:500px;object-fit:cover;display:block;" />
                <div style="margin-top:20px;display:flex;justify-content:space-between;align-items:center;">
                  <span style="font-family:'Manjari';font-weight:700;font-size:28px;color:#171717;">കടൽത്തീരത്തെ സായാഹ്നങ്ങൾ</span>
                  <span style="font-family:'Playfair Display';font-style:italic;font-size:20px;color:#5a564e;">Sunday roll</span>
                </div>
              </div>
              <div style="display:flex;justify-content:space-between;align-items:center;font-family:'DM Sans';font-size:15px;">
                <span style="background:#b8ddad;padding:6px 14px;font-weight:600;">Saved film moments</span>
                <span style="font-family:'Space Grotesk';letter-spacing:0.12em;">VOL. 03</span>
              </div>
            </div>
            """,
        ),
    ),
    # 08. Bold editorial posters (4:5 -> 720x900)
    (
        "08_bold_editorial_poster.jpg",
        720,
        900,
        wrap_html(
            720,
            900,
            """
            <div style="position:relative;width:100%;height:100%;background:#3455db;color:#fafaf7;padding:52px;display:flex;flex-direction:column;justify-content:space-between;">
              <div style="display:flex;justify-content:space-between;align-items:center;border-bottom:1px solid rgba(250,250,247,0.3);padding-bottom:18px;font-family:'Space Grotesk';font-size:14px;letter-spacing:0.18em;">
                <span>STUDIO POSTER SERIES</span>
                <span>08 / 26</span>
              </div>
              <div style="position:relative;">
                <div style="position:absolute;right:-10px;top:-40px;width:180px;height:180px;border-radius:9999px;background:#ff765f;"></div>
                <h1 style="position:relative;font-family:'Space Grotesk';font-weight:700;font-size:88px;line-height:0.94;letter-spacing:-0.04em;">CREATE<br/>WITHOUT<br/>LIMITS.</h1>
                <p style="position:relative;font-family:'Noto Sans Malayalam';font-weight:500;font-size:26px;line-height:1.5;color:#f6df85;margin-top:28px;">നിങ്ങളുടെ ആശയങ്ങൾക്ക് പുതിയ രൂപം.</p>
              </div>
              <div style="display:grid;grid-template-columns:1fr 1fr;gap:24px;border-top:1px solid rgba(250,250,247,0.3);padding-top:20px;font-family:'DM Sans';font-size:15px;line-height:1.5;color:rgba(250,250,247,0.86);">
                <div>Bold Swiss grid hierarchy paired with high-contrast bilingual expression.</div>
                <div style="text-align:right;font-family:'Space Grotesk';letter-spacing:0.12em;">TRENDORA COLLECTION</div>
              </div>
            </div>
            """,
        ),
    ),
    # 09. Personal branding (1:1 -> 720x720)
    (
        "09_personal_branding.jpg",
        720,
        720,
        wrap_html(
            720,
            720,
            f"""
            <div style="width:100%;height:100%;background:#171717;color:#fafaf7;display:grid;grid-template-columns:1.05fr 1fr;">
              <div style="padding:44px;display:flex;flex-direction:column;justify-content:space-between;background:#f7f4ec;color:#171717;">
                <span style="display:inline-block;align-self:flex-start;background:#b8ddad;color:#171717;font-family:'Space Grotesk';font-size:12px;font-weight:700;letter-spacing:0.14em;padding:6px 12px;">CREATOR SPOTLIGHT</span>
                <div>
                  <h1 style="font-family:'Space Grotesk';font-weight:700;font-size:48px;line-height:1.0;letter-spacing:-0.03em;">ARJUN<br/>MENON</h1>
                  <div style="width:44px;height:3px;background:#ff765f;margin:18px 0;"></div>
                  <p style="font-family:'DM Sans';font-size:18px;line-height:1.45;color:#4a463f;">Spatial Designer &amp; Visual Storyteller building thoughtful consumer tools.</p>
                </div>
                <div style="font-family:'Space Grotesk';font-size:14px;font-weight:600;letter-spacing:0.06em;color:#3455db;">@arjun.studio</div>
              </div>
              <div style="position:relative;overflow:hidden;height:100%;">
                <img src="file://{SOURCES_DIR}/creator_branding.jpg" style="width:100%;height:100%;object-fit:cover;object-position:center top;" />
              </div>
            </div>
            """,
        ),
    ),
    # 10. Product campaigns (4:5 -> 720x900)
    (
        "10_product_campaign.jpg",
        720,
        900,
        wrap_html(
            720,
            900,
            f"""
            <div style="position:relative;width:100%;height:100%;background:#261f1a;color:#fafaf7;">
              <img src="file://{SOURCES_DIR}/perfume_luxury.jpg" style="position:absolute;inset:0;width:100%;height:100%;object-fit:cover;object-position:center;" />
              <div style="position:absolute;inset:0;background:linear-gradient(180deg, rgba(23,20,17,0.62) 0%, rgba(23,20,17,0) 34%, rgba(23,20,17,0.08) 65%, rgba(23,20,17,0.88) 100%);"></div>
              <div style="position:absolute;top:40px;left:42px;right:42px;display:flex;justify-content:space-between;align-items:center;">
                <span style="font-family:'Space Grotesk';font-size:13px;letter-spacing:0.22em;color:#f6df85;">EAU DE PARFUM</span>
                <span style="font-family:'Space Grotesk';font-size:13px;letter-spacing:0.16em;">50 ML</span>
              </div>
              <div style="position:absolute;bottom:44px;left:42px;right:42px;display:flex;justify-content:space-between;align-items:flex-end;">
                <div>
                  <h1 style="font-family:'Playfair Display';font-weight:600;font-size:56px;line-height:0.98;letter-spacing:-0.02em;">SOLSTICE<br/>NO. 04</h1>
                  <p style="font-family:'Space Grotesk';font-size:13px;letter-spacing:0.2em;color:rgba(250,250,247,0.84);margin-top:14px;">AMBER • VETIVER • WARM CEDAR</p>
                </div>
                <div style="background:#fafaf7;color:#171717;padding:10px 18px;font-family:'Space Grotesk';font-weight:700;font-size:18px;">₹2,450</div>
              </div>
            </div>
            """,
        ),
    ),
    # 11. Birthday wishes (9:16 -> 720x1280)
    (
        "11_birthday_wishes.jpg",
        720,
        1280,
        wrap_html(
            720,
            1280,
            f"""
            <div style="position:relative;width:100%;height:100%;background:#211b17;color:#fafaf7;">
              <img src="file://{SOURCES_DIR}/birthday_warm.jpg" style="position:absolute;inset:0;width:100%;height:100%;object-fit:cover;object-position:center;" />
              <div style="position:absolute;inset:0;background:linear-gradient(180deg, rgba(24,20,16,0.72) 0%, rgba(24,20,16,0.08) 38%, rgba(24,20,16,0.12) 62%, rgba(24,20,16,0.9) 100%);"></div>
              <div style="position:absolute;top:64px;left:48px;right:48px;text-align:center;">
                <span style="display:inline-block;background:#f6df85;color:#171717;font-family:'Space Grotesk';font-weight:700;font-size:13px;letter-spacing:0.18em;padding:7px 16px;">CELEBRATING YOU</span>
              </div>
              <div style="position:absolute;bottom:86px;left:44px;right:44px;text-align:center;">
                <h1 style="font-family:'Gayathri';font-weight:700;font-size:66px;line-height:1.35;color:#fafaf7;">ജന്മദിനാശംസകൾ<br/>മീര</h1>
                <p style="font-family:'Playfair Display';font-style:italic;font-size:26px;color:#f6df85;margin-top:12px;">Wishing you warmth, laughter &amp; light.</p>
              </div>
            </div>
            """,
        ),
    ),
    # 12. Travel memories (9:16 -> 720x1280)
    (
        "12_travel_memories.jpg",
        720,
        1280,
        wrap_html(
            720,
            1280,
            f"""
            <div style="position:relative;width:100%;height:100%;background:#18241d;color:#fafaf7;">
              <img src="file://{SOURCES_DIR}/kerala_travel.jpg" style="position:absolute;inset:0;width:100%;height:100%;object-fit:cover;" />
              <div style="position:absolute;inset:0;background:linear-gradient(180deg, rgba(16,26,20,0.65) 0%, rgba(16,26,20,0) 34%, rgba(16,26,20,0.14) 64%, rgba(16,26,20,0.88) 100%);"></div>
              <div style="position:absolute;top:60px;left:44px;right:44px;">
                <span style="display:inline-block;background:#b8ddad;color:#171717;font-family:'Space Grotesk';font-weight:700;font-size:13px;letter-spacing:0.16em;padding:6px 14px;margin-bottom:20px;">WESTERN GHATS • KERALA</span>
                <h1 style="font-family:'Space Grotesk';font-weight:700;font-size:64px;line-height:0.96;letter-spacing:-0.03em;">CHASING<br/>HIGHLAND<br/>MIST.</h1>
              </div>
              <div style="position:absolute;bottom:76px;left:44px;right:44px;border-top:1px solid rgba(250,250,247,0.32);padding-top:18px;display:flex;justify-content:space-between;align-items:center;font-family:'DM Sans';font-size:16px;">
                <span>Wayanad to Munnar • Elevation 1,600m</span>
                <span style="font-family:'Space Grotesk';font-weight:600;color:#b8ddad;">06:15 AM</span>
              </div>
            </div>
            """,
        ),
    ),
    # 13. Make It Mine — Reference Design (4:5 -> 720x900)
    (
        "make_it_mine_reference.jpg",
        720,
        900,
        wrap_html(
            720,
            900,
            f"""
            <div style="width:100%;height:100%;background:#fafaf7;padding:34px;display:grid;grid-template-rows:auto 1fr auto;gap:22px;color:#171717;">
              <div style="display:flex;justify-content:space-between;align-items:center;border-bottom:2px solid #171717;padding-bottom:14px;">
                <span style="font-family:'Space Grotesk';font-weight:700;font-size:28px;letter-spacing:-0.03em;">SUNLIT JOURNAL</span>
                <span style="background:#ff765f;color:#171717;font-family:'Space Grotesk';font-weight:700;font-size:13px;padding:5px 12px;">VOL. 14</span>
              </div>
              <div style="display:grid;grid-template-columns:1fr 86px;gap:18px;min-height:0;">
                <div style="overflow:hidden;border:1px solid #dbd5c9;">
                  <img src="file://{SOURCES_DIR}/portrait_editorial.jpg" style="width:100%;height:100%;object-fit:cover;object-position:center 18%;" />
                </div>
                <div style="background:#ff765f;color:#171717;display:flex;align-items:center;justify-content:center;writing-mode:vertical-rl;transform:rotate(180deg);font-family:'Space Grotesk';font-weight:700;font-size:24px;letter-spacing:0.14em;">
                  GOLDEN HOUR EDITION
                </div>
              </div>
              <div style="display:flex;justify-content:space-between;align-items:baseline;">
                <span style="font-family:'Playfair Display';font-style:italic;font-size:28px;">Stories told in natural light</span>
                <span style="font-family:'Space Grotesk';font-size:14px;letter-spacing:0.12em;">2026</span>
              </div>
            </div>
            """,
        ),
    ),
    # 14. Make It Mine — Personalized Result (4:5 -> 720x900)
    (
        "make_it_mine_result.jpg",
        720,
        900,
        wrap_html(
            720,
            900,
            f"""
            <div style="width:100%;height:100%;background:#fafaf7;padding:34px;display:grid;grid-template-rows:auto 1fr auto;gap:22px;color:#171717;">
              <div style="display:flex;justify-content:space-between;align-items:center;border-bottom:2px solid #171717;padding-bottom:14px;">
                <span style="font-family:'Space Grotesk';font-weight:700;font-size:28px;letter-spacing:-0.03em;">FORT KOCHI DIARIES</span>
                <span style="background:#ff765f;color:#171717;font-family:'Space Grotesk';font-weight:700;font-size:13px;padding:5px 12px;">MY EDITION</span>
              </div>
              <div style="display:grid;grid-template-columns:1fr 86px;gap:18px;min-height:0;">
                <div style="overflow:hidden;border:1px solid #dbd5c9;">
                  <img src="file://{SOURCES_DIR}/user_sample_portrait.jpg" style="width:100%;height:100%;object-fit:cover;object-position:center 16%;" />
                </div>
                <div style="background:#ff765f;color:#171717;display:flex;align-items:center;justify-content:center;writing-mode:vertical-rl;transform:rotate(180deg);font-family:'Space Grotesk';font-weight:700;font-size:24px;letter-spacing:0.14em;">
                  AFTERNOON SUNLIGHT
                </div>
              </div>
              <div style="display:flex;justify-content:space-between;align-items:baseline;">
                <span style="font-family:'Manjari';font-weight:700;font-size:26px;">കൊച്ചിയുടെ വെയിലിൽ ഒരു സായാഹ്നം</span>
                <span style="font-family:'Space Grotesk';font-size:14px;letter-spacing:0.12em;">DEC 2026</span>
              </div>
            </div>
            """,
        ),
    ),
]


def main() -> None:
    OUT_GALLERY.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory() as tmpdir:
        tmp = Path(tmpdir)
        for idx, (filename, width, height, html) in enumerate(CREATIVES):
            html_file = tmp / f"art_{idx}.html"
            raw_png = tmp / f"art_{idx}.png"
            profile_dir = tmp / f"prof_{idx}"
            html_file.write_text(html, encoding="utf-8")

            cmd = [
                CHROME_BIN,
                "--headless",
                "--disable-gpu",
                "--no-sandbox",
                "--hide-scrollbars",
                f"--user-data-dir={profile_dir}",
                f"--window-size={width},{height + 140}",
                "--force-device-scale-factor=1",
                f"--screenshot={raw_png}",
                f"file://{html_file}",
            ]
            subprocess.run(cmd, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

            dest_jpg = OUT_GALLERY / filename
            with Image.open(raw_png) as img:
                cropped = img.crop((0, 0, width, height)).convert("RGB")
                cropped.save(dest_jpg, format="JPEG", quality=88, optimize=True, progressive=True)

            shutil.rmtree(profile_dir, ignore_errors=True)
            size_kb = round(dest_jpg.stat().st_size / 1024, 1)
            print(f"Rendered {filename} ({width}x{height}, {size_kb} KB)")


if __name__ == "__main__":
    main()
