"""Generated pictures for the demo data: avatars, chat photos and stories. Simple flat illustrations, no real photos."""
import io
import math
import random

from PIL import Image, ImageDraw, ImageFilter, ImageFont

FONT_BOLD = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
FONT_REGULAR = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"

PHOTO = (1280, 960)
STORY = (1080, 1920)
AVATAR = (640, 640)


def font(size, bold=True):
    try:
        return ImageFont.truetype(FONT_BOLD if bold else FONT_REGULAR, size)
    except OSError:
        return ImageFont.load_default()


def hex_rgb(value):
    value = value.lstrip("#")
    return tuple(int(value[i:i + 2], 16) for i in (0, 2, 4))


def gradient(size, top, bottom, diagonal=False):
    # Drawn small, then scaled up: smooth enough and fast.
    top, bottom = hex_rgb(top), hex_rgb(bottom)
    n = 64
    small = Image.new("RGB", (n, n))
    px = small.load()
    for y in range(n):
        for x in range(n):
            t = ((x + y) / (2 * (n - 1))) if diagonal else y / (n - 1)
            px[x, y] = tuple(int(top[i] + (bottom[i] - top[i]) * t) for i in range(3))
    return small.resize(size, Image.BICUBIC)


def centered_text(draw, size, y, text, fnt, fill="white"):
    box = draw.textbbox((0, 0), text, font=fnt)
    draw.text(((size[0] - (box[2] - box[0])) / 2, y), text, font=fnt, fill=fill)


def caption(img, text, sub=None):
    d = ImageDraw.Draw(img)
    w, h = img.size
    big = font(int(w * 0.075))
    centered_text(d, img.size, int(h * 0.80), text, big)
    if sub:
        centered_text(d, img.size, int(h * 0.80) + int(w * 0.1), sub, font(int(w * 0.04), bold=False), fill=(255, 255, 255))
    return img


def snow(img, count, seed=1):
    rnd = random.Random(seed)
    d = ImageDraw.Draw(img)
    w, h = img.size
    for _ in range(count):
        x, y, r = rnd.randint(0, w), rnd.randint(0, h), rnd.randint(2, 6)
        d.ellipse([x - r, y - r, x + r, y + r], fill=(255, 255, 255))


# Scenes ---------------------------------------------------------------------------------------------------------------

def mountains(size, text=None, sub=None):
    w, h = size
    img = gradient(size, "#7EC8F7", "#E8F4FD")
    d = ImageDraw.Draw(img)
    d.ellipse([w * 0.72, h * 0.08, w * 0.86, h * 0.08 + w * 0.14], fill=(255, 241, 199))
    for base, color, peaks in [(0.62, (120, 144, 176), [(0.0, 0.35), (0.3, 0.2), (0.62, 0.32), (1.0, 0.25)]),
                               (0.75, (84, 104, 140), [(0.0, 0.5), (0.22, 0.33), (0.5, 0.45), (0.8, 0.3), (1.0, 0.42)])]:
        pts = [(0, h)] + [(x * w, y * h + h * (base - 0.62)) for x, y in peaks] + [(w, h)]
        d.polygon(pts, fill=color)
        for i in range(1, len(peaks) - 1):
            peak = pts[i + 1]
            left, right = pts[i], pts[i + 2]
            k = 0.22
            a = (peak[0] + (left[0] - peak[0]) * k, peak[1] + (left[1] - peak[1]) * k)
            b = (peak[0] + (right[0] - peak[0]) * k, peak[1] + (right[1] - peak[1]) * k)
            mid = (peak[0], max(a[1], b[1]) - (max(a[1], b[1]) - peak[1]) * 0.15)
            d.polygon([peak, b, (b[0] - (b[0] - mid[0]) * 0.5, mid[1] + h * 0.01), mid, (a[0] + (mid[0] - a[0]) * 0.5, mid[1] + h * 0.012), a], fill=(250, 252, 255))
    d.rectangle([0, h * 0.86, w, h], fill=(245, 248, 252))
    snow(img, 140 if h > w else 70, seed=3)
    if text:
        overlay_bottom(img)
        caption(img, text, sub)
    return img


def overlay_bottom(img):
    w, h = img.size
    shade = Image.new("RGBA", img.size, (0, 0, 0, 0))
    sd = ImageDraw.Draw(shade)
    for y in range(int(h * 0.65), h):
        a = int(150 * (y - h * 0.65) / (h * 0.35))
        sd.line([(0, y), (w, y)], fill=(0, 0, 0, a))
    img.paste(Image.alpha_composite(img.convert("RGBA"), shade).convert("RGB"))


def coffee(size, text=None, sub=None):
    w, h = size
    img = gradient(size, "#3E2723", "#8D6E63")
    d = ImageDraw.Draw(img)
    # laptop
    lw, lh = w * 0.62, w * 0.38
    lx, ly = (w - lw) / 2, h * 0.30
    d.rounded_rectangle([lx, ly, lx + lw, ly + lh], radius=w * 0.02, fill=(55, 60, 70))
    d.rounded_rectangle([lx + w * 0.02, ly + w * 0.02, lx + lw - w * 0.02, ly + lh - w * 0.02], radius=w * 0.01, fill=(98, 160, 255))
    for i in range(5):
        y = ly + w * 0.06 + i * w * 0.05
        d.rounded_rectangle([lx + w * 0.05, y, lx + w * (0.25 + 0.06 * (i % 3)), y + w * 0.02], radius=w * 0.01, fill=(230, 240, 255))
    d.polygon([(lx - w * 0.05, ly + lh), (lx + lw + w * 0.05, ly + lh), (lx + lw + w * 0.09, ly + lh + w * 0.04), (lx - w * 0.09, ly + lh + w * 0.04)], fill=(170, 175, 185))
    # cup
    cx, cy, r = w * 0.76, ly + lh + w * 0.2, w * 0.09
    d.ellipse([cx + r * 0.7, cy - r * 0.2, cx + r * 1.5, cy + r * 0.6], outline=(255, 255, 255), width=int(w * 0.015))
    d.rounded_rectangle([cx - r, cy - r * 0.6, cx + r, cy + r], radius=r * 0.3, fill=(255, 255, 255))
    d.ellipse([cx - r, cy - r * 0.8, cx + r, cy - r * 0.4], fill=(121, 85, 72))
    for i in range(3):
        sx = cx - r * 0.5 + i * r * 0.5
        d.arc([sx - r * 0.2, cy - r * 2.0, sx + r * 0.2, cy - r * 1.0], 90, 270, fill=(255, 255, 255), width=int(w * 0.008))
    if text:
        caption(img, text, sub)
    return img


def tree(size, text=None, sub=None):
    w, h = size
    img = gradient(size, "#0D1B3E", "#283E7A")
    snow(img, 120 if h > w else 60, seed=7)
    d = ImageDraw.Draw(img)
    cx = w / 2
    top = h * 0.16
    tiers = [(0.16, 0.12), (0.26, 0.2), (0.38, 0.28)]
    for i, (half, drop) in enumerate(tiers):
        y0 = top + i * h * 0.1
        d.polygon([(cx, y0), (cx - w * half, y0 + h * drop), (cx + w * half, y0 + h * drop)], fill=(46, 160, 92))
    d.rectangle([cx - w * 0.04, top + h * 0.48, cx + w * 0.04, top + h * 0.56], fill=(121, 85, 72))
    # star
    r1, r2 = w * 0.05, w * 0.022
    pts = []
    for k in range(10):
        a = math.pi / 2 + k * math.pi / 5
        r = r1 if k % 2 == 0 else r2
        pts.append((cx + r * math.cos(a), top - r * math.sin(a)))
    d.polygon(pts, fill=(255, 214, 0))
    rnd = random.Random(5)
    colors = [(255, 82, 82), (255, 214, 0), (64, 196, 255), (255, 255, 255), (234, 128, 252)]
    for _ in range(26):
        y = rnd.uniform(top + h * 0.06, top + h * 0.47)
        frac = (y - top) / (h * 0.5)
        x = cx + rnd.uniform(-1, 1) * w * 0.3 * frac
        rr = w * 0.012
        d.ellipse([x - rr, y - rr, x + rr, y + rr], fill=rnd.choice(colors))
    if text:
        caption(img, text, sub)
    return img


def cake(size, text=None, sub=None):
    w, h = size
    img = gradient(size, "#FCE4EC", "#F8BBD0")
    d = ImageDraw.Draw(img)
    cx, base = w / 2, h * 0.62 if h > w else h * 0.8
    w = min(w, h) * 1.1
    layers = [(0.34, (255, 255, 255)), (0.28, (244, 143, 177)), (0.22, (255, 255, 255))]
    y = base
    for half, color in layers:
        hh = w * 0.11
        d.rounded_rectangle([cx - w * half, y - hh, cx + w * half, y], radius=w * 0.02, fill=color, outline=(236, 64, 122), width=3)
        y -= hh
    d.ellipse([cx - w * 0.4, base - w * 0.02, cx + w * 0.4, base + w * 0.05], fill=(255, 255, 255))
    for i in range(5):
        x = cx - w * 0.14 + i * w * 0.07
        d.rectangle([x - 6, y - w * 0.08, x + 6, y], fill=(129, 212, 250))
        d.ellipse([x - 12, y - w * 0.12, x + 12, y - w * 0.07], fill=(255, 193, 7))
    rnd = random.Random(2)
    for _ in range(40):
        x, yy = rnd.uniform(cx - w * 0.3, cx + w * 0.3), rnd.uniform(base - w * 0.33, base - w * 0.02)
        d.ellipse([x - 4, yy - 4, x + 4, yy + 4], fill=rnd.choice([(255, 87, 34), (124, 77, 255), (0, 200, 83)]))
    if text:
        overlay_bottom(img)
        caption(img, text, sub)
    return img


def run_card(size, text=None, sub=None):
    w, h = size
    img = gradient(size, "#FF7A18", "#AF002D", diagonal=False)
    d = ImageDraw.Draw(img)
    # route line
    rnd = random.Random(9)
    pts, x, y = [], w * 0.15, h * (0.55 if h > w else 0.72)
    for i in range(14):
        pts.append((x, y))
        x += w * 0.05
        y += rnd.uniform(-1, 1) * min(w, h) * 0.05
    d.line(pts, fill=(255, 255, 255), width=int(w * 0.012), joint="curve")
    d.ellipse([pts[0][0] - 14, pts[0][1] - 14, pts[0][0] + 14, pts[0][1] + 14], fill=(255, 255, 255))
    d.ellipse([pts[-1][0] - 18, pts[-1][1] - 18, pts[-1][0] + 18, pts[-1][1] + 18], fill=(255, 235, 59))
    centered_text(d, size, h * 0.12, "10.0 км", font(int(w * 0.16)))
    centered_text(d, size, h * 0.12 + w * 0.2, "52:14  ·  -12°C  ·  Терренкур", font(int(w * 0.045), bold=False))
    if text:
        caption(img, text, sub)
    return img


def build_ok(size, text=None, sub=None):
    w, h = size
    img = gradient(size, "#0F2027", "#2C5364")
    d = ImageDraw.Draw(img)
    cx, cy, r = w / 2, h * 0.38, w * 0.22
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(52, 199, 89))
    d.line([(cx - r * 0.45, cy), (cx - r * 0.1, cy + r * 0.35), (cx + r * 0.5, cy - r * 0.35)], fill=(255, 255, 255), width=int(r * 0.16), joint="curve")
    mono = font(int(w * 0.05))
    centered_text(d, size, cy + r + w * 0.08, "BUILD SUCCEEDED", mono, fill=(170, 255, 190))
    centered_text(d, size, cy + r + w * 0.16, "попытка 9 из 9", font(int(w * 0.04), bold=False), fill=(200, 220, 230))
    if text:
        caption(img, text, sub)
    return img


def glass_panels(size, text=None, sub=None, title="Liquid Glass"):
    w, h = size
    img = gradient(size, "#FF9A8B", "#7F7FD5", diagonal=True)
    blobs = Image.new("RGBA", size, (0, 0, 0, 0))
    bd = ImageDraw.Draw(blobs)
    rnd = random.Random(4)
    for _ in range(7):
        x, y, r = rnd.uniform(0, w), rnd.uniform(0, h), rnd.uniform(w * 0.08, w * 0.2)
        bd.ellipse([x - r, y - r, x + r, y + r], fill=rnd.choice([(255, 214, 0, 200), (0, 229, 255, 190), (255, 64, 129, 190), (118, 255, 3, 170)]))
    base = Image.alpha_composite(img.convert("RGBA"), blobs)
    blurred = base.filter(ImageFilter.GaussianBlur(radius=w * 0.04))
    out = base.copy()
    cols, rows = 2, 3 if h > w else 2
    pad = w * 0.06
    cw, ch = (w - pad * (cols + 1)) / cols, (h * 0.7 - pad * (rows + 1)) / rows
    for r in range(rows):
        for c in range(cols):
            x0, y0 = pad + c * (cw + pad), pad + r * (ch + pad)
            box = [int(x0), int(y0), int(x0 + cw), int(y0 + ch)]
            mask = Image.new("L", size, 0)
            ImageDraw.Draw(mask).rounded_rectangle(box, radius=int(w * 0.04), fill=255)
            out.paste(blurred, (0, 0), mask)
            frost = Image.new("RGBA", size, (0, 0, 0, 0))
            ImageDraw.Draw(frost).rounded_rectangle(box, radius=int(w * 0.04), fill=(255, 255, 255, 55), outline=(255, 255, 255, 200), width=3)
            out = Image.alpha_composite(out, frost)
    out = out.convert("RGB")
    d = ImageDraw.Draw(out)
    centered_text(d, size, h * 0.75, title, font(int(w * 0.08)))
    if text:
        caption(out, text, sub)
    return out


def digest_card(size, text=None, sub=None):
    w, h = size
    img = gradient(size, "#141E30", "#243B55")
    d = ImageDraw.Draw(img)
    d.text((w * 0.08, h * 0.08), "ИТОГИ 2026", font=font(int(w * 0.09)), fill=(255, 214, 0))
    rows = [("Агенты", "делают всё, кроме выбора еды"), ("Liquid Glass", "стекло там, где не ждали"),
            ("Дизайнеры", "собирают прототипы в коде"), ("Сборки", "с девятого раза — норма")]
    y = h * 0.3
    for title, desc in rows:
        d.rounded_rectangle([w * 0.08, y, w * 0.92, y + h * 0.13], radius=w * 0.025, fill=(44, 66, 98), outline=(90, 120, 160), width=2)
        d.text((w * 0.12, y + h * 0.02), title, font=font(int(w * 0.042)), fill="white")
        d.text((w * 0.12, y + h * 0.07), desc, font=font(int(w * 0.034), bold=False), fill=(190, 205, 225))
        y += h * 0.155
    return img


def concept(size, text=None, sub=None):
    w, h = size
    img = gradient(size, "#1F1C2C", "#928DAB")
    d = ImageDraw.Draw(img)
    pw, ph = w * 0.5, w * 1.02
    px, py = (w - pw) / 2, h * 0.14
    d.rounded_rectangle([px, py, px + pw, py + ph], radius=w * 0.07, fill=(20, 20, 24), outline=(220, 220, 230), width=6)
    d.rounded_rectangle([px + pw * 0.36, py + w * 0.025, px + pw * 0.64, py + w * 0.055], radius=w * 0.02, fill=(0, 0, 0))
    # emoji grid that "zooms"
    rnd = random.Random(11)
    cols, cell = 4, pw * 0.8 / 4
    gx, gy = px + pw * 0.1, py + ph * 0.42
    for r in range(4):
        for c in range(cols):
            x, y = gx + c * cell + cell / 2, gy + r * cell + cell / 2
            rr = cell * 0.36
            d.ellipse([x - rr, y - rr, x + rr, y + rr], fill=rnd.choice([(255, 202, 40), (255, 167, 38), (255, 213, 79)]))
            d.ellipse([x - rr * 0.4, y - rr * 0.2, x - rr * 0.2, y], fill=(60, 40, 20))
            d.ellipse([x + rr * 0.2, y - rr * 0.2, x + rr * 0.4, y], fill=(60, 40, 20))
    # pinch arrows
    for sx in (-1, 1):
        ax = w / 2 + sx * w * 0.36
        ay = py + ph * 0.6
        d.line([(ax, ay), (ax + sx * w * 0.08, ay - w * 0.08)], fill=(255, 255, 255), width=10)
        d.polygon([(ax + sx * w * 0.1, ay - w * 0.1), (ax + sx * w * 0.04, ay - w * 0.09), (ax + sx * w * 0.09, ay - w * 0.04)], fill=(255, 255, 255))
    centered_text(d, size, py - w * 0.1, "скоро в Telegram?", font(int(w * 0.06)))
    if text:
        caption(img, text, sub)
    return img


def avatar(initials, c1, c2):
    img = gradient(AVATAR, c1, c2, diagonal=True)
    d = ImageDraw.Draw(img)
    centered_text(d, AVATAR, AVATAR[1] * 0.3, initials, font(int(AVATAR[0] * 0.34)))
    return img


def icon_avatar(draw_fn, c1, c2):
    img = gradient(AVATAR, c1, c2, diagonal=True)
    draw_fn(ImageDraw.Draw(img), AVATAR[0])
    return img


def _icon_bolt(d, s):
    d.polygon([(s * 0.55, s * 0.15), (s * 0.3, s * 0.55), (s * 0.48, s * 0.55), (s * 0.42, s * 0.85), (s * 0.7, s * 0.42), (s * 0.52, s * 0.42)], fill="white")


def _icon_house(d, s):
    d.polygon([(s * 0.5, s * 0.2), (s * 0.2, s * 0.45), (s * 0.8, s * 0.45)], fill="white")
    d.rectangle([s * 0.28, s * 0.45, s * 0.72, s * 0.8], fill="white")
    for i in range(2):
        for j in range(2):
            d.rectangle([s * (0.34 + i * 0.2), s * (0.52 + j * 0.13), s * (0.44 + i * 0.2), s * (0.6 + j * 0.13)], fill=(141, 110, 99))


def _icon_shoe(d, s):
    d.rounded_rectangle([s * 0.2, s * 0.45, s * 0.8, s * 0.65], radius=s * 0.08, fill="white")
    d.polygon([(s * 0.2, s * 0.5), (s * 0.35, s * 0.3), (s * 0.5, s * 0.3), (s * 0.5, s * 0.5)], fill="white")
    d.line([(s * 0.2, s * 0.7), (s * 0.8, s * 0.7)], fill="white", width=int(s * 0.03))


def _icon_palette(d, s):
    d.ellipse([s * 0.2, s * 0.2, s * 0.8, s * 0.8], fill="white")
    for (x, y), c in zip([(0.38, 0.35), (0.55, 0.32), (0.66, 0.46), (0.36, 0.52)], [(239, 83, 80), (255, 202, 40), (66, 165, 245), (102, 187, 106)]):
        d.ellipse([s * (x - 0.05), s * (y - 0.05), s * (x + 0.05), s * (y + 0.05)], fill=c)
    d.ellipse([s * 0.5, s * 0.55, s * 0.62, s * 0.67], fill=(171, 71, 188))


def _icon_heart(d, s):
    d.ellipse([s * 0.22, s * 0.25, s * 0.52, s * 0.55], fill="white")
    d.ellipse([s * 0.48, s * 0.25, s * 0.78, s * 0.55], fill="white")
    d.polygon([(s * 0.24, s * 0.45), (s * 0.76, s * 0.45), (s * 0.5, s * 0.8)], fill="white")


ART = {
    # chat photos (4:3)
    "mountains": lambda: mountains(PHOTO),
    "liquid_glass": lambda: glass_panels(PHOTO),
    "moodboard": lambda: glass_panels(PHOTO, title="Референсы"),
    "digest_card": lambda: digest_card((1080, 1350)),
    "run_card": lambda: run_card(PHOTO),
    "cake": lambda: cake(PHOTO),
    "tree": lambda: tree(PHOTO),
    # stories (9:16)
    "story_concept": lambda: concept(STORY),
    "story_mountains": lambda: mountains(STORY, "Шымбулак", "сегодня"),
    "story_coffee": lambda: coffee(STORY, "Дедлайн", "пятница, 23:40"),
    "story_tree": lambda: tree(STORY, "Ёлка готова"),
    "story_build": lambda: build_ok(STORY),
    "story_run": lambda: run_card(STORY),
    "story_cake": lambda: cake(STORY, "Торт v1"),
    # group and channel avatars
    "avatar_digest": lambda: icon_avatar(_icon_bolt, "#141E30", "#3A7BD5"),
    "avatar_zhk": lambda: icon_avatar(_icon_house, "#8D6E63", "#FFB74D"),
    "avatar_run": lambda: icon_avatar(_icon_shoe, "#FF7A18", "#AF002D"),
    "avatar_design": lambda: icon_avatar(_icon_palette, "#7F7FD5", "#86A8E7"),
    "avatar_family": lambda: icon_avatar(_icon_heart, "#FF5277", "#FF8A65"),
}


def render(name):
    return ART[name]()


def jpeg_bytes(img, name="image.jpg"):
    buf = io.BytesIO()
    img.convert("RGB").save(buf, "JPEG", quality=90)
    buf.name = name
    buf.seek(0)
    return buf


def tiny_pdf(title):
    """A one-page PDF with an ASCII title (built by hand, no extra dependencies)."""
    text = title.encode("latin-1", "replace").decode("latin-1")
    stream = f"BT /F1 28 Tf 72 720 Td ({text}) Tj ET".encode("latin-1")
    objs = [
        b"<< /Type /Catalog /Pages 2 0 R >>",
        b"<< /Type /Pages /Kids [3 0 R] /Count 1 >>",
        b"<< /Type /Page /Parent 2 0 R /MediaBox [0 0 612 792] /Contents 4 0 R /Resources << /Font << /F1 5 0 R >> >> >>",
        b"<< /Length " + str(len(stream)).encode() + b" >>\nstream\n" + stream + b"\nendstream",
        b"<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica >>",
    ]
    out = bytearray(b"%PDF-1.4\n")
    offsets = []
    for i, body in enumerate(objs, start=1):
        offsets.append(len(out))
        out += f"{i} 0 obj\n".encode() + body + b"\nendobj\n"
    xref = len(out)
    out += f"xref\n0 {len(objs) + 1}\n0000000000 65535 f \n".encode()
    for off in offsets:
        out += f"{off:010d} 00000 n \n".encode()
    out += f"trailer\n<< /Size {len(objs) + 1} /Root 1 0 R >>\nstartxref\n{xref}\n%%EOF\n".encode()
    return bytes(out)


if __name__ == "__main__":
    # Preview every picture: python3 art.py out_dir
    import os
    import sys
    out = sys.argv[1] if len(sys.argv) > 1 else "art-preview"
    os.makedirs(out, exist_ok=True)
    for key in ART:
        render(key).save(os.path.join(out, key + ".jpg"), quality=85)
    avatar("AS", "#5B8CFF", "#9A5BFF").save(os.path.join(out, "avatar_person.jpg"))
    print("saved to", out)
