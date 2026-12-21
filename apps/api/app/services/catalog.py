from __future__ import annotations

import json
from functools import lru_cache
from pathlib import Path
from typing import Optional

from app.schemas.document import CuratedStyleDefinition, StylesResponse
from app.schemas.system import FontFamilyInfo, FontFileEntry, FontsResponse, FormatsResponse, OutputFormatSpec


@lru_cache
def load_output_formats(schemas_dir: str) -> FormatsResponse:
    path = Path(schemas_dir) / "output_formats.json"
    raw = json.loads(path.read_text(encoding="utf-8"))
    formats = [OutputFormatSpec(**item) for item in raw.get("formats", [])]
    return FormatsResponse(schema_version=raw.get("schema_version", "1.0.0"), formats=formats)


@lru_cache
def load_curated_styles(styles_dir: str) -> StylesResponse:
    path = Path(styles_dir) / "styles.v1.json"
    raw = json.loads(path.read_text(encoding="utf-8"))
    return StylesResponse.model_validate(raw)


def get_style_by_id(
    styles_dir: str,
    style_id_or_category: Optional[str],
    fallback_category: Optional[str] = None,
) -> CuratedStyleDefinition:
    catalog = load_curated_styles(styles_dir)
    for candidate in (style_id_or_category, fallback_category):
        if not candidate:
            continue
        normalized = candidate.strip().lower().replace("-", "_")
        for style in catalog.styles:
            if style.style_id == normalized or style.category == normalized:
                return style
    return catalog.styles[0]


def load_bundled_fonts(font_dir: str) -> FontsResponse:
    base = Path(font_dir)
    manifest_path = base / "manifest.json"
    if not manifest_path.is_file():
        return FontsResponse(license_standard="SIL Open Font License 1.1", families=[])

    raw = json.loads(manifest_path.read_text(encoding="utf-8"))
    families: list[FontFamilyInfo] = []

    for item in raw.get("families", []):
        slug = item["slug"]
        ofl_file = base / slug / "OFL.txt"
        ofl_valid = ofl_file.is_file() and "SIL OPEN FONT LICENSE" in ofl_file.read_text(
            encoding="utf-8", errors="ignore"
        ).upper()

        files: list[FontFileEntry] = []
        for entry in item.get("files", []):
            file_path = base / entry["relative_path"]
            files.append(
                FontFileEntry(
                    filename=entry["filename"],
                    relative_path=entry["relative_path"],
                    bytes=entry["bytes"],
                    sha256=entry["sha256"],
                    variable=entry["variable"],
                    present_on_disk=file_path.is_file(),
                )
            )

        families.append(
            FontFamilyInfo(
                slug=slug,
                family=item["family"],
                scripts=item.get("scripts", []),
                license=item.get("license", "SIL OFL 1.1"),
                license_verified=ofl_valid and all(f.present_on_disk for f in files),
                files=files,
            )
        )

    return FontsResponse(
        license_standard=raw.get("license_standard", "SIL Open Font License 1.1"),
        families=families,
    )
