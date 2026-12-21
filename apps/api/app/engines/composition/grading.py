from __future__ import annotations

from pathlib import Path
from typing import Optional

from PIL import Image, ImageEnhance, ImageOps

from app.schemas.document import NormalizedBox, StyleImageTreatment

DEFAULT_TREATMENT_BY_PRESET: dict[str, StyleImageTreatment] = {
    "studio_clean": StyleImageTreatment(
        preset="studio_clean", grayscale=False, contrast=1.05, brightness=1.0, saturation=0.98, vignette=0.06
    ),
    "warm_editorial": StyleImageTreatment(
        preset="warm_editorial", grayscale=False, contrast=1.05, brightness=1.02, saturation=0.94, vignette=0.10
    ),
    "cinematic_noir": StyleImageTreatment(
        preset="cinematic_noir", grayscale=True, contrast=1.18, brightness=0.94, saturation=0.0, vignette=0.32
    ),
    "portra_film": StyleImageTreatment(
        preset="portra_film", grayscale=False, contrast=0.96, brightness=1.03, saturation=0.86, vignette=0.18
    ),
    "highland_fresh": StyleImageTreatment(
        preset="highland_fresh", grayscale=False, contrast=1.08, brightness=1.02, saturation=1.08, vignette=0.14
    ),
    "soft_romantic": StyleImageTreatment(
        preset="soft_romantic", grayscale=False, contrast=0.98, brightness=1.04, saturation=0.95, vignette=0.22
    ),
}


def compute_face_safe_crop_box(
    src_w: int,
    src_h: int,
    target_w: int,
    target_h: int,
    face_boxes: list[NormalizedBox],
) -> tuple[int, int, int, int]:
    """Return a pixel crop rectangle (left, top, right, bottom) covering target aspect without slicing faces."""
    target_ratio = max(0.1, target_w / max(1, target_h))
    src_ratio = src_w / max(1, src_h)

    if src_ratio > target_ratio:
        crop_h = src_h
        crop_w = min(src_w, max(1, int(round(src_h * target_ratio))))
    else:
        crop_w = src_w
        crop_h = min(src_h, max(1, int(round(src_w / target_ratio))))

    # Default focal anchor favors portrait upper-third (never truncating heads)
    focal_x = 0.5
    focal_y = 0.34 if src_h >= src_w else 0.45

    if face_boxes:
        box = face_boxes[0]
        focal_x = box.x + box.width * 0.5
        focal_y = max(0.18, box.y + box.height * 0.42)

    cx = int(round(focal_x * src_w))
    cy = int(round(focal_y * src_h))

    left = max(0, min(src_w - crop_w, cx - crop_w // 2))
    top = max(0, min(src_h - crop_h, cy - crop_h // 2))

    # Protect top of primary face box when present
    if face_boxes:
        min_face_top = max(0, int(face_boxes[0].y * src_h) - int(0.06 * src_h))
        if top > min_face_top:
            top = max(0, min(src_h - crop_h, min_face_top))

    return (left, top, left + crop_w, top + crop_h)


def _apply_vignette(img: Image.Image, strength: float) -> Image.Image:
    if strength <= 0.02:
        return img
    w, h = img.size
    mask_dim = 64
    small = Image.new("L", (mask_dim, mask_dim), 255)
    pixels = small.load()
    if pixels is None:
        return img

    max_alpha = int(min(180, strength * 240))
    for py in range(mask_dim):
        ny = (py / (mask_dim - 1)) * 2.0 - 1.0
        for px in range(mask_dim):
            nx = (px / (mask_dim - 1)) * 2.0 - 1.0
            dist = min(1.0, ((nx * nx + ny * ny) ** 0.5) / 1.25)
            vignette_factor = max(0.0, (dist - 0.35) / 0.65)
            alpha = int(255 - max_alpha * (vignette_factor ** 1.7))
            pixels[px, py] = max(40, min(255, alpha))

    luma_mask = small.resize((w, h), Image.Resampling.BILINEAR)
    dark_layer = Image.new("RGB", (w, h), (12, 11, 10))
    return Image.composite(img, dark_layer, luma_mask)


def render_composed_image(
    *,
    source_path: Path,
    dest_path: Path,
    target_w: int,
    target_h: int,
    treatment: StyleImageTreatment,
    face_boxes: Optional[list[NormalizedBox]] = None,
) -> Path:
    """Strictly non-generative optical crop + color grading to dest_path."""
    if dest_path.is_file():
        return dest_path

    # Keep intermediate cached previews light on CPU while crisp in 1080p frames
    max_edge = max(target_w, target_h)
    if max_edge > 1440:
        scale = 1440.0 / max_edge
        out_w = max(200, int(round(target_w * scale)))
        out_h = max(200, int(round(target_h * scale)))
    else:
        out_w = max(200, int(target_w))
        out_h = max(200, int(target_h))

    with Image.open(source_path) as src:
        rgb = ImageOps.exif_transpose(src).convert("RGB")
        crop_rect = compute_face_safe_crop_box(
            rgb.width, rgb.height, out_w, out_h, face_boxes or []
        )
        cropped = rgb.crop(crop_rect)
        resized = cropped.resize((out_w, out_h), Image.Resampling.LANCZOS)

        if treatment.grayscale:
            graded = ImageOps.grayscale(resized).convert("RGB")
        else:
            graded = ImageEnhance.Color(resized).enhance(treatment.saturation)

        if abs(treatment.brightness - 1.0) > 0.01:
            graded = ImageEnhance.Brightness(graded).enhance(treatment.brightness)
        if abs(treatment.contrast - 1.0) > 0.01:
            graded = ImageEnhance.Contrast(graded).enhance(treatment.contrast)

        if treatment.preset == "portra_film":
            warm_tint = Image.new("RGB", graded.size, (246, 226, 198))
            graded = Image.blend(graded, warm_tint, 0.07)
        elif treatment.preset == "soft_romantic":
            rose_tint = Image.new("RGB", graded.size, (244, 214, 208))
            graded = Image.blend(graded, rose_tint, 0.08)

        final_img = _apply_vignette(graded, treatment.vignette)
        dest_path.parent.mkdir(parents=True, exist_ok=True)
        final_img.save(dest_path, format="JPEG", quality=92, optimize=True)

    return dest_path
