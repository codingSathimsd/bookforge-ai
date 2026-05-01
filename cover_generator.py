"""
Cover Generator - VisionX BookForge AI
Creates KDP-compliant book covers using Python Pillow (100% free).
KDP specs: 2560 x 1600 px minimum, 300 DPI, RGB.
"""

import os
import json
import textwrap
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import math

with open("config.json") as f:
    CONFIG = json.load(f)

# KDP cover dimensions
COVER_W = 1600
COVER_H = 2560

FONT_DIR = "/usr/share/fonts/truetype"

def get_font(size, bold=False):
    """Try to load a system font, fallback to default."""
    font_paths = [
        f"{FONT_DIR}/dejavu/DejaVuSans-Bold.ttf" if bold else f"{FONT_DIR}/dejavu/DejaVuSans.ttf",
        f"{FONT_DIR}/liberation/LiberationSans-Bold.ttf" if bold else f"{FONT_DIR}/liberation/LiberationSans.ttf",
        f"{FONT_DIR}/freefont/FreeSansBold.ttf" if bold else f"{FONT_DIR}/freefont/FreeSans.ttf",
        "/usr/share/fonts/truetype/ubuntu/Ubuntu-B.ttf",
        "/usr/share/fonts/truetype/fonts-dejavu/DejaVuSans-Bold.ttf",
    ]
    for path in font_paths:
        if os.path.exists(path):
            try:
                return ImageFont.truetype(path, size)
            except:
                continue
    return ImageFont.load_default()

def hex_to_rgb(hex_color):
    hex_color = hex_color.lstrip("#")
    return tuple(int(hex_color[i:i+2], 16) for i in (0, 2, 4))

def draw_gradient_background(draw, w, h, color1, color2):
    """Draw a vertical gradient background."""
    r1, g1, b1 = hex_to_rgb(color1)
    r2, g2, b2 = hex_to_rgb(color2)
    for y in range(h):
        ratio = y / h
        r = int(r1 + (r2 - r1) * ratio)
        g = int(g1 + (g2 - g1) * ratio)
        b = int(b1 + (b2 - b1) * ratio)
        draw.line([(0, y), (w, y)], fill=(r, g, b))

def draw_decorative_circles(draw, w, h, accent_color):
    """Add decorative circle elements."""
    accent_rgb = hex_to_rgb(accent_color)
    accent_alpha = accent_rgb + (40,)

    # Large background circle
    draw.ellipse([w * 0.3, -h * 0.1, w * 1.3, h * 0.7], fill=accent_alpha[:3], outline=None)
    # Bottom circle
    draw.ellipse([-w * 0.3, h * 0.6, w * 0.5, h * 1.2], fill=accent_alpha[:3], outline=None)

def draw_geometric_pattern(draw, w, h, accent_color):
    """Draw subtle geometric lines."""
    accent_rgb = hex_to_rgb(accent_color)
    for i in range(0, w, 80):
        draw.line([(i, 0), (i + 200, h)], fill=accent_rgb + (20,), width=1)

def wrap_text_centered(draw, text, font, max_width, x_center):
    """Wrap text and return lines."""
    words = text.split()
    lines = []
    current = []
    for word in words:
        test = " ".join(current + [word])
        bbox = font.getbbox(test)
        if bbox[2] - bbox[0] <= max_width:
            current.append(word)
        else:
            if current:
                lines.append(" ".join(current))
            current = [word]
    if current:
        lines.append(" ".join(current))
    return lines

def create_cover(book_id, title, author, brand, book_type, subtitle=""):
    """Create a professional KDP book cover."""
    brand_config = CONFIG["brands"].get(brand, list(CONFIG["brands"].values())[0])
    primary = brand_config["cover_colors"]["primary"]
    secondary = brand_config["cover_colors"]["secondary"]
    accent = brand_config["cover_colors"]["accent"]

    # Create image
    img = Image.new("RGB", (COVER_W, COVER_H), hex_to_rgb(primary))
    draw = ImageDraw.Draw(img)

    # ── Background gradient ───────────────────────────────────────────────────
    draw_gradient_background(draw, COVER_W, COVER_H, primary, secondary)

    # ── Decorative elements ───────────────────────────────────────────────────
    draw_decorative_circles(draw, COVER_W, COVER_H, accent)

    # ── Top brand bar ─────────────────────────────────────────────────────────
    bar_height = 120
    accent_rgb = hex_to_rgb(accent)
    draw.rectangle([0, 0, COVER_W, bar_height], fill=accent_rgb)

    brand_font = get_font(52, bold=True)
    brand_text = brand.upper()
    bbox = brand_font.getbbox(brand_text)
    bw = bbox[2] - bbox[0]
    draw.text(((COVER_W - bw) // 2, 35), brand_text, font=brand_font, fill=hex_to_rgb(primary))

    # ── Book type badge ───────────────────────────────────────────────────────
    badge_y = 160
    badge_text = book_type.upper().replace("_", " ")
    badge_font = get_font(38, bold=False)
    bbox = badge_font.getbbox(badge_text)
    bw = bbox[2] - bbox[0]
    bx = (COVER_W - bw - 40) // 2
    draw.rounded_rectangle([bx, badge_y, bx + bw + 40, badge_y + 60], radius=30, fill=hex_to_rgb(secondary))
    draw.text((bx + 20, badge_y + 11), badge_text, font=badge_font, fill=(255, 255, 255))

    # ── Central illustration area ─────────────────────────────────────────────
    illus_top = 260
    illus_bottom = COVER_H - 600
    illus_color = tuple(min(255, c + 30) for c in hex_to_rgb(primary))
    draw.rounded_rectangle([80, illus_top, COVER_W - 80, illus_bottom], radius=40, fill=illus_color)

    # Inner decorative pattern
    center_x = COVER_W // 2
    center_y = (illus_top + illus_bottom) // 2
    accent_rgb = hex_to_rgb(accent)

    # Draw star/flower pattern
    for i in range(8):
        angle = i * (360 / 8) * (math.pi / 180)
        x1 = center_x + int(150 * math.cos(angle))
        y1 = center_y + int(150 * math.sin(angle))
        x2 = center_x + int(350 * math.cos(angle))
        y2 = center_y + int(350 * math.sin(angle))
        draw.line([x1, y1, x2, y2], fill=accent_rgb, width=4)

    draw.ellipse([center_x - 180, center_y - 180, center_x + 180, center_y + 180],
                 fill=hex_to_rgb(secondary), outline=accent_rgb, width=6)
    draw.ellipse([center_x - 100, center_y - 100, center_x + 100, center_y + 100],
                 fill=accent_rgb, outline=None)

    # Brand icon text in center
    icon_map = {
        "StoryNest Kids": "📚", "ColorBurst Books": "🎨", "ScholarEdge": "✏️",
        "MindSpace Journals": "📓", "WiseLeaf Press": "💡"
    }
    icon = icon_map.get(brand, "📖")
    icon_font = get_font(120, bold=True)
    try:
        draw.text((center_x - 65, center_y - 75), icon, font=icon_font, fill=(255, 255, 255))
    except:
        draw.text((center_x - 40, center_y - 50), "★", font=icon_font, fill=(255, 255, 255))

    # ── Title area ────────────────────────────────────────────────────────────
    title_top = illus_bottom + 40
    title_font_size = 88 if len(title) < 30 else (70 if len(title) < 50 else 56)
    title_font = get_font(title_font_size, bold=True)

    title_lines = wrap_text_centered(draw, title, title_font, COVER_W - 120, COVER_W // 2)
    line_spacing = title_font_size + 20
    total_title_h = len(title_lines) * line_spacing

    ty = title_top + 20
    for line in title_lines:
        bbox = title_font.getbbox(line)
        lw = bbox[2] - bbox[0]
        draw.text(((COVER_W - lw) // 2 + 2, ty + 2), line, font=title_font, fill=(0, 0, 0, 80))
        draw.text(((COVER_W - lw) // 2, ty), line, font=title_font, fill=(255, 255, 255))
        ty += line_spacing

    # ── Subtitle ──────────────────────────────────────────────────────────────
    if subtitle:
        sub_font = get_font(44, bold=False)
        sub_lines = wrap_text_centered(draw, subtitle[:80], sub_font, COVER_W - 160, COVER_W // 2)
        sy = ty + 20
        for line in sub_lines[:2]:
            bbox = sub_font.getbbox(line)
            lw = bbox[2] - bbox[0]
            draw.text(((COVER_W - lw) // 2, sy), line, font=sub_font, fill=hex_to_rgb(accent))
            sy += 60

    # ── Author name ───────────────────────────────────────────────────────────
    author_font = get_font(52, bold=False)
    author_text = f"by {author}"
    bbox = author_font.getbbox(author_text)
    aw = bbox[2] - bbox[0]
    author_y = COVER_H - 120
    draw.rectangle([0, author_y - 20, COVER_W, COVER_H], fill=hex_to_rgb(secondary))
    draw.text(((COVER_W - aw) // 2, author_y), author_text, font=author_font, fill=(255, 255, 255))

    # ── Soft vignette effect ──────────────────────────────────────────────────
    vignette = Image.new("RGB", (COVER_W, COVER_H), (0, 0, 0))
    v_draw = ImageDraw.Draw(vignette)
    for i in range(200):
        alpha = int(i * 0.4)
        v_draw.rectangle([i, i, COVER_W - i, COVER_H - i], outline=(0, 0, 0, alpha))
    img = Image.blend(img, vignette, alpha=0.08)

    # ── Save cover ────────────────────────────────────────────────────────────
    os.makedirs("books/covers", exist_ok=True)
    cover_path = f"books/covers/{book_id}_cover.png"
    img.save(cover_path, "PNG", dpi=(300, 300))

    print(f"[Cover] ✅ Cover saved: {cover_path} ({COVER_W}x{COVER_H}px)")
    return cover_path
