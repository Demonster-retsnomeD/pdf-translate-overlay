"""
PDF overlay engine.

For each page:
  - Image-heavy pages (text coverage < threshold) → copied unchanged
  - Text-heavy pages → English whited out, Chinese translation inserted
"""
import io
from typing import Callable, Optional

import fitz
from PIL import Image, ImageDraw

RENDER_SCALE   = 2.0    # pixmap resolution multiplier (2× ≈ 144 dpi)
MIN_TEXT_CHARS = 60     # ignore pages with fewer chars
MIN_COVERAGE   = 0.18   # ignore pages where text blocks cover < 18% of area
FONT_SIZES     = [36, 30, 24]   # try largest first; accept 24 pt truncation
LINE_HEIGHT    = 1.6


def process_pdf(
    src_path: str,
    out_path: str,
    font_path: str,
    translate_fn: Callable[[str], str],
    min_coverage: float = MIN_COVERAGE,
    progress_cb: Optional[Callable[[int, int, str], None]] = None,
) -> None:
    """
    Translate English PDF → Chinese overlay PDF.

    Args:
        src_path:     Input PDF path (or fitz stream).
        out_path:     Where to write the output PDF.
        font_path:    Path to a CJK .ttf / .ttc font file.
        translate_fn: Callable(english_str) → chinese_str.
        min_coverage: Pages with text_area/page_area below this are skipped.
        progress_cb:  Optional callback(page_num, total_pages, message).
    """
    src = fitz.open(src_path)
    out = fitz.open()
    total = len(src)

    for page_idx in range(total):
        src_page = src[page_idx]
        page_num = page_idx + 1
        pw, ph   = src_page.rect.width, src_page.rect.height

        # ── Extract text blocks (type 0 = text, skip images) ──────────────
        raw_blocks  = src_page.get_text("blocks")
        text_blocks = [
            b for b in raw_blocks
            if len(b) > 6 and b[6] == 0 and len(b[4].strip()) > 15
        ]
        combined = "\n".join(b[4].strip() for b in text_blocks)

        # ── Coverage check: skip image/diagram pages ───────────────────────
        text_area = sum((b[2] - b[0]) * (b[3] - b[1]) for b in text_blocks)
        coverage  = text_area / (pw * ph)

        if len(combined) < MIN_TEXT_CHARS or coverage < min_coverage:
            out.insert_pdf(src, from_page=page_idx, to_page=page_idx)
            if progress_cb:
                progress_cb(page_num, total, f"[{page_num}/{total}] image page, kept")
            continue

        # ── Translate ──────────────────────────────────────────────────────
        if progress_cb:
            progress_cb(page_num, total, f"[{page_num}/{total}] translating…")
        chinese = translate_fn(combined)

        # ── Render page to pixmap, then white-out text strip ──────────────
        mat     = fitz.Matrix(RENDER_SCALE, RENDER_SCALE)
        pix     = src_page.get_pixmap(matrix=mat, colorspace=fitz.csRGB)
        img     = Image.open(io.BytesIO(pix.tobytes("png")))
        draw    = ImageDraw.Draw(img)

        min_y    = min(b[1] for b in text_blocks)
        max_y    = max(b[3] for b in text_blocks)
        margin_x = pw * 0.08
        x0 = max(min(b[0] for b in text_blocks) - 10, margin_x)
        x1 = min(max(b[2] for b in text_blocks) + 10, pw - margin_x)
        s  = RENDER_SCALE

        draw.rectangle(
            [x0 * s, (min_y - 12) * s, x1 * s, (max_y + 12) * s],
            fill=(255, 255, 255),
        )
        buf = io.BytesIO()
        img.save(buf, format="PNG")

        # ── Build output page: raster background + vector Chinese text ─────
        out_page = out.new_page(width=pw, height=ph)
        out_page.insert_image(out_page.rect, stream=buf.getvalue())

        text_rect = fitz.Rect(x0, max(min_y - 10, 0),
                               x1, min(max_y + 10, ph))
        font = fitz.Font(fontfile=font_path)

        for fsize in FONT_SIZES:
            tw       = fitz.TextWriter(out_page.rect)
            overflow = tw.fill_textbox(
                text_rect, chinese,
                font=font, fontsize=fsize,
                lineheight=LINE_HEIGHT,
                align=fitz.TEXT_ALIGN_LEFT,
            )
            if not overflow or fsize == FONT_SIZES[-1]:
                break
        tw.write_text(out_page)

        if progress_cb:
            progress_cb(page_num, total, f"[{page_num}/{total}] done (font {fsize}pt)")

    out.save(out_path, deflate=True)
    out.close()
    src.close()
