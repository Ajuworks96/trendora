#!/usr/bin/env python3
"""Fetch and license-verify the 9 SIL OFL 1.1 bundled font families for TRENDORA AI."""

from __future__ import annotations

import hashlib
import json
import os
import ssl
import sys
import urllib.request
from pathlib import Path

FONT_DIRS = [
    ("noto-sans-malayalam", "ofl/notosansmalayalam", "Noto Sans Malayalam", ["ml", "en"]),
    ("noto-serif-malayalam", "ofl/notoserifmalayalam", "Noto Serif Malayalam", ["ml", "en"]),
    ("manjari", "ofl/manjari", "Manjari", ["ml", "en"]),
    ("gayathri", "ofl/gayathri", "Gayathri", ["ml", "en"]),
    ("inter", "ofl/inter", "Inter", ["en"]),
    ("manrope", "ofl/manrope", "Manrope", ["en"]),
    ("dm-sans", "ofl/dmsans", "DM Sans", ["en"]),
    ("playfair-display", "ofl/playfairdisplay", "Playfair Display", ["en"]),
    ("space-grotesk", "ofl/spacegrotesk", "Space Grotesk", ["en"]),
]

REPO_ROOT = Path(__file__).resolve().parents[2]
OUT_DIR = REPO_ROOT / "packages" / "fonts"


def _ssl_context() -> ssl.SSLContext:
    for ca_path in (
        os.environ.get("SSL_CERT_FILE", ""),
        "/etc/ssl/cert.pem",
        "/opt/homebrew/etc/ca-certificates/cert.pem",
    ):
        if ca_path and Path(ca_path).is_file():
            return ssl.create_default_context(cafile=ca_path)
    return ssl.create_default_context()


SSL_CTX = _ssl_context()


def fetch_json(url: str) -> object:
    req = urllib.request.Request(url, headers={"User-Agent": "TrendoraAI-FontFetcher/1.0"})
    with urllib.request.urlopen(req, timeout=30, context=SSL_CTX) as resp:
        return json.loads(resp.read().decode("utf-8"))


def download_file(url: str, dest: Path) -> str:
    req = urllib.request.Request(url, headers={"User-Agent": "TrendoraAI-FontFetcher/1.0"})
    with urllib.request.urlopen(req, timeout=60, context=SSL_CTX) as resp:
        data = resp.read()
    dest.parent.mkdir(parents=True, exist_ok=True)
    dest.write_bytes(data)
    return hashlib.sha256(data).hexdigest()


def main() -> int:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    manifest: dict[str, object] = {"license_standard": "SIL Open Font License 1.1", "families": []}
    families: list[dict[str, object]] = []

    for slug, gh_path, display_name, scripts in FONT_DIRS:
        api_url = f"https://api.github.com/repos/google/fonts/contents/{gh_path}"
        entries = fetch_json(api_url)
        if not isinstance(entries, list):
            raise RuntimeError(f"Unexpected response for {gh_path}")

        target_dir = OUT_DIR / slug
        target_dir.mkdir(parents=True, exist_ok=True)

        ttf_files: list[dict[str, object]] = []
        license_verified = False

        for entry in entries:
            name = entry.get("name", "")
            dl_url = entry.get("download_url")
            if not dl_url:
                continue

            if name.upper() == "OFL.TXT":
                dest = target_dir / "OFL.txt"
                download_file(dl_url, dest)
                text = dest.read_text(encoding="utf-8", errors="ignore")
                if "SIL OPEN FONT LICENSE" in text.upper() and "1.1" in text:
                    license_verified = True
            elif name.lower().endswith(".ttf") and "italic" not in name.lower():
                dest = target_dir / name
                sha = download_file(dl_url, dest)
                header = dest.read_bytes()[:4]
                if header not in (b"\x00\x01\x00\x00", b"OTTO", b"ttcf"):
                    raise RuntimeError(f"Invalid font binary header in {dest}")
                ttf_files.append(
                    {
                        "filename": name,
                        "relative_path": f"{slug}/{name}",
                        "bytes": dest.stat().st_size,
                        "sha256": sha,
                        "variable": "[" in name and "]" in name,
                    }
                )

        if not license_verified:
            raise RuntimeError(f"OFL 1.1 license verification failed for {slug}")
        if not ttf_files:
            raise RuntimeError(f"No TTF files downloaded for {slug}")

        families.append(
            {
                "slug": slug,
                "family": display_name,
                "scripts": scripts,
                "license": "SIL OFL 1.1",
                "files": ttf_files,
            }
        )
        print(f"Fetched {display_name}: {len(ttf_files)} font file(s), SIL OFL 1.1 verified")

    manifest["families"] = families
    (OUT_DIR / "manifest.json").write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
    return 0


if __name__ == "__main__":
    sys.exit(main())
