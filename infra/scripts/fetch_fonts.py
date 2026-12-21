#!/usr/bin/env python3
"""Fetch and SIL OFL 1.1 license-verify Google Fonts (all Malayalam + Latin) and SMC Malayalam classics."""

from __future__ import annotations

import hashlib
import json
import os
import ssl
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path

GOOGLE_FONT_DIRS = [
    ("noto-sans-malayalam", "ofl/notosansmalayalam", "Noto Sans Malayalam", ["ml", "en"]),
    ("noto-serif-malayalam", "ofl/notoserifmalayalam", "Noto Serif Malayalam", ["ml", "en"]),
    ("manjari", "ofl/manjari", "Manjari", ["ml", "en"]),
    ("gayathri", "ofl/gayathri", "Gayathri", ["ml", "en"]),
    ("anek-malayalam", "ofl/anekmalayalam", "Anek Malayalam", ["ml", "en"]),
    ("arima", "ofl/arima", "Arima", ["ml", "en"]),
    ("baloo-chettan-2", "ofl/baloochettan2", "Baloo Chettan 2", ["ml", "en"]),
    ("chilanka", "ofl/chilanka", "Chilanka", ["ml", "en"]),
    ("inter", "ofl/inter", "Inter", ["en"]),
    ("manrope", "ofl/manrope", "Manrope", ["en"]),
    ("dm-sans", "ofl/dmsans", "DM Sans", ["en"]),
    ("playfair-display", "ofl/playfairdisplay", "Playfair Display", ["en"]),
    ("space-grotesk", "ofl/spacegrotesk", "Space Grotesk", ["en"]),
]

SMC_FONTS = [
    ("meera", "meera", "Meera", ["ttf/Meera.ttf"], "LICENSE.txt", ["ml", "en"]),
    ("rachana", "rachana", "Rachana", ["ttf/Rachana-Regular.ttf", "ttf/Rachana-Bold.ttf"], "LICENSE.txt", ["ml", "en"]),
    ("dyuthi", "dyuthi", "Dyuthi", ["ttf/Dyuthi.ttf"], "LICENSE.txt", ["ml", "en"]),
    ("karumbi", "karumbi", "Karumbi", ["ttf/Karumbi.ttf"], "LICENSE.txt", ["ml", "en"]),
    ("uroob", "uroob", "Uroob", ["ttf/Uroob.ttf"], "LICENSE.txt", ["ml", "en"]),
    ("anjali-old-lipi", "anjalioldlipi", "AnjaliOldLipi", ["ttf/AnjaliOldLipi-Regular.ttf"], "LICENSE.txt", ["ml", "en"]),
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
    if dest.is_file() and dest.stat().st_size > 0:
        return hashlib.sha256(dest.read_bytes()).hexdigest()
    req = urllib.request.Request(url, headers={"User-Agent": "TrendoraAI-FontFetcher/1.0"})
    for attempt in range(4):
        try:
            with urllib.request.urlopen(req, timeout=60, context=SSL_CTX) as resp:
                data = resp.read()
            dest.parent.mkdir(parents=True, exist_ok=True)
            dest.write_bytes(data)
            return hashlib.sha256(data).hexdigest()
        except urllib.error.HTTPError as err:
            if err.code == 429 and attempt < 3:
                time.sleep(2.5 * (attempt + 1))
                continue
            raise
    raise RuntimeError(f"Failed downloading {url}")


def verify_ttf(dest: Path) -> None:
    header = dest.read_bytes()[:4]
    if header not in (b"\x00\x01\x00\x00", b"OTTO", b"ttcf"):
        raise RuntimeError(f"Invalid font binary header in {dest}")


def verify_ofl_text(text: str) -> bool:
    upper = text.upper()
    return "SIL OPEN FONT LICENSE" in upper and "1.1" in upper


def main() -> int:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    manifest: dict[str, object] = {"license_standard": "SIL Open Font License 1.1", "families": []}
    families: list[dict[str, object]] = []

    for slug, gh_path, display_name, scripts in GOOGLE_FONT_DIRS:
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
                if verify_ofl_text(dest.read_text(encoding="utf-8", errors="ignore")):
                    license_verified = True
            elif name.lower().endswith(".ttf") and "italic" not in name.lower():
                dest = target_dir / name
                sha = download_file(dl_url, dest)
                verify_ttf(dest)
                ttf_files.append(
                    {
                        "filename": name,
                        "relative_path": f"{slug}/{name}",
                        "bytes": dest.stat().st_size,
                        "sha256": sha,
                        "variable": "[" in name and "]" in name,
                    }
                )

        if not license_verified or not ttf_files:
            raise RuntimeError(f"Failed verification for Google Font {slug}")

        families.append(
            {
                "slug": slug,
                "family": display_name,
                "source": "google-fonts",
                "scripts": scripts,
                "license": "SIL OFL 1.1",
                "files": ttf_files,
            }
        )
        print(f"Fetched {display_name} (Google Fonts): {len(ttf_files)} file(s), SIL OFL 1.1 verified")

    for slug, smc_repo, display_name, ttf_paths, lic_name, scripts in SMC_FONTS:
        target_dir = OUT_DIR / slug
        target_dir.mkdir(parents=True, exist_ok=True)

        lic_enc = urllib.request.quote(lic_name, safe="")
        lic_url = (
            f"https://gitlab.com/api/v4/projects/smc%2Ffonts%2F{smc_repo}/repository/files/{lic_enc}/raw?ref=master"
        )
        lic_dest = target_dir / "OFL.txt"
        download_file(lic_url, lic_dest)
        if not verify_ofl_text(lic_dest.read_text(encoding="utf-8", errors="ignore")):
            raise RuntimeError(f"OFL 1.1 license verification failed for SMC {slug}")

        ttf_files = []
        for ttf_rel in ttf_paths:
            fname = Path(ttf_rel).name
            ttf_enc = urllib.request.quote(ttf_rel, safe="")
            dl_url = (
                f"https://gitlab.com/api/v4/projects/smc%2Ffonts%2F{smc_repo}/repository/files/{ttf_enc}/raw?ref=master"
            )
            dest = target_dir / fname
            sha = download_file(dl_url, dest)
            verify_ttf(dest)
            ttf_files.append(
                {
                    "filename": fname,
                    "relative_path": f"{slug}/{fname}",
                    "bytes": dest.stat().st_size,
                    "sha256": sha,
                    "variable": False,
                }
            )

        families.append(
            {
                "slug": slug,
                "family": display_name,
                "source": "smc",
                "scripts": scripts,
                "license": "SIL OFL 1.1",
                "files": ttf_files,
            }
        )
        print(f"Fetched {display_name} (SMC): {len(ttf_files)} file(s), SIL OFL 1.1 verified")

    manifest["families"] = families
    (OUT_DIR / "manifest.json").write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
    return 0


if __name__ == "__main__":
    sys.exit(main())
