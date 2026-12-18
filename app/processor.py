from __future__ import annotations

import io
import time
from dataclasses import dataclass
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont, ImageOps

ALLOWED_OUTPUT_FORMATS = {
    "WEBP": ("WEBP", "webp", "image/webp"),
    "JPEG": ("JPEG", "jpg", "image/jpeg"),
    "PNG": ("PNG", "png", "image/png"),
}

ALLOWED_POSITIONS = {"bottom-right", "center", "top-left", "tiled"}

FONT_CANDIDATES = [
    "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
    "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
    "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf",
    "/System/Library/Fonts/Supplemental/Arial.ttf",
    "/System/Library/Fonts/Helvetica.ttc",
]


@dataclass
class ProcessOptions:
    output_format: str = "WEBP"
    quality: int = 80
    max_width: int | None = None
    watermark_text: str = ""
    watermark_position: str = "bottom-right"
    grayscale: bool = False


@dataclass
class ProcessResult:
    processed_bytes: bytes
    extension: str
    media_type: str
    original_width: int
    original_height: int
    processed_width: int
    processed_height: int
    dominant_colors: list[str]
    processing_time_ms: float


def _load_font(size: int) -> ImageFont.FreeTypeFont | ImageFont.ImageFont:
    clamped = max(14, min(size, 72))
    for path in FONT_CANDIDATES:
        if Path(path).exists():
            try:
                return ImageFont.truetype(path, size=clamped)
            except OSError:
                continue
    try:
        return ImageFont.load_default(size=clamped)
    except TypeError:
        return ImageFont.load_default()


def extract_dominant_colors(image: Image.Image, count: int = 5) -> list[str]:
    sample = image.convert("RGB")
    sample.thumbnail((120, 120))
    quantized = sample.quantize(colors=count, method=Image.Quantize.MEDIANCUT)
    palette = quantized.getpalette() or []
    color_counts = quantized.getcolors() or []
    color_counts.sort(key=lambda item: item[0], reverse=True)

    colors: list[str] = []
    for _, palette_index in color_counts[:count]:
        base = palette_index * 3
        if base + 2 < len(palette):
            r, g, b = palette[base], palette[base + 1], palette[base + 2]
            hex_color = f"#{r:02X}{g:02X}{b:02X}"
            if hex_color not in colors:
                colors.append(hex_color)
    return colors


def apply_watermark(image: Image.Image, text: str, position: str) -> Image.Image:
    clean_text = text.strip()
    if not clean_text:
        return image

    rgba = image.convert("RGBA")
    overlay = Image.new("RGBA", rgba.size, (0, 0, 0, 0))
    draw = ImageDraw.Draw(overlay)

    width, height = rgba.size
    font_size = max(16, int(min(width, height) * 0.045))
    font = _load_font(font_size)

    bbox = draw.textbbox((0, 0), clean_text, font=font)
    text_w = bbox[2] - bbox[0]
    text_h = bbox[3] - bbox[1]
    pad_x = max(12, int(font_size * 0.55))
    pad_y = max(8, int(font_size * 0.35))
    margin = max(14, int(min(width, height) * 0.03))

    def draw_badge(x: int, y: int) -> None:
        box = (x - pad_x, y - pad_y, x + text_w + pad_x, y + text_h + pad_y)
        draw.rounded_rectangle(box, radius=max(6, int(font_size * 0.25)), fill=(15, 23, 42, 145))
        draw.text((x, y), clean_text, font=font, fill=(255, 255, 255, 230))

    if position == "center":
        x = (width - text_w) // 2
        y = (height - text_h) // 2
        draw_badge(x, y)
    elif position == "top-left":
        draw_badge(margin + pad_x, margin + pad_y)
    elif position == "tiled":
        tile_font = _load_font(max(14, int(font_size * 0.85)))
        tb = draw.textbbox((0, 0), clean_text, font=tile_font)
        tw = max(tb[2] - tb[0], 40)
        th = max(tb[3] - tb[1], 20)
        step_x = int(tw * 1.6)
        step_y = int(th * 3.2)
        for row_idx, y in enumerate(range(-th, height + th, step_y)):
            offset = (step_x // 2) if row_idx % 2 else 0
            for x in range(-tw + offset, width + tw, step_x):
                draw.text((x + 1, y + 1), clean_text, font=tile_font, fill=(0, 0, 0, 70))
                draw.text((x, y), clean_text, font=tile_font, fill=(255, 255, 255, 115))
    else:
        x = max(margin + pad_x, width - text_w - margin - pad_x)
        y = max(margin + pad_y, height - text_h - margin - pad_y)
        draw_badge(x, y)

    return Image.alpha_composite(rgba, overlay)


def process_image(raw_bytes: bytes, options: ProcessOptions) -> ProcessResult:
    start = time.perf_counter()

    fmt_key = options.output_format.upper()
    if fmt_key not in ALLOWED_OUTPUT_FORMATS:
        raise ValueError(f"Desteklenmeyen çıktı formatı: {options.output_format}")
    if options.watermark_position not in ALLOWED_POSITIONS:
        raise ValueError(f"Desteklenmeyen filigran konumu: {options.watermark_position}")

    pil_format, extension, media_type = ALLOWED_OUTPUT_FORMATS[fmt_key]
    quality = max(10, min(int(options.quality), 95))

    with Image.open(io.BytesIO(raw_bytes)) as src:
        img = ImageOps.exif_transpose(src)
        original_width, original_height = img.size

        dominant_colors = extract_dominant_colors(img, count=5)

        if options.max_width and options.max_width > 0 and img.width > options.max_width:
            ratio = options.max_width / float(img.width)
            new_height = max(1, int(round(img.height * ratio)))
            img = img.resize((options.max_width, new_height), Image.Resampling.LANCZOS)

        if options.grayscale:
            img = ImageOps.grayscale(img).convert("RGBA")

        if options.watermark_text.strip():
            img = apply_watermark(img, options.watermark_text, options.watermark_position)

        processed_width, processed_height = img.size

        output_buffer = io.BytesIO()
        save_kwargs: dict[str, object] = {}

        if pil_format == "JPEG":
            if img.mode in ("RGBA", "LA", "P"):
                bg = Image.new("RGB", img.size, (255, 255, 255))
                alpha = img.convert("RGBA")
                bg.paste(alpha, mask=alpha.split()[-1])
                img = bg
            else:
                img = img.convert("RGB")
            save_kwargs = {"quality": quality, "optimize": True}
        elif pil_format == "WEBP":
            if img.mode not in ("RGB", "RGBA"):
                img = img.convert("RGBA")
            save_kwargs = {"quality": quality, "method": 4}
        else:
            save_kwargs = {"optimize": True, "compress_level": 6}

        img.save(output_buffer, format=pil_format, **save_kwargs)

    elapsed_ms = round((time.perf_counter() - start) * 1000, 2)
    return ProcessResult(
        processed_bytes=output_buffer.getvalue(),
        extension=extension,
        media_type=media_type,
        original_width=original_width,
        original_height=original_height,
        processed_width=processed_width,
        processed_height=processed_height,
        dominant_colors=dominant_colors,
        processing_time_ms=elapsed_ms,
    )
