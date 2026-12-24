#!/usr/bin/env python3
"""Render the 1080x1920 cover / title card: cream + diamond pattern,
2-line title (line 1 ink, line 2 accent), optional hero image in the middle.

Usage:
  python3 make_cover.py beats.json -o cover.png [--style style.json]
         [--hero scenes/b01.png] [--font /path/Poppins-ExtraBold.ttf]
"""
import argparse, json, os
from PIL import Image, ImageDraw, ImageFont

W, H = 1080, 1920
DEFAULT = {"bg": "#F6EEDF", "ink": "#1E2A4A", "accent": "#E2472F"}
FALLBACK_FONTS = [
    "~/Library/Fonts/Poppins-ExtraBold.ttf", "/Library/Fonts/Poppins-ExtraBold.ttf",
    "/usr/share/fonts/truetype/poppins/Poppins-ExtraBold.ttf",
    "/System/Library/Fonts/Supplemental/Arial Rounded Bold.ttf",
    "/usr/share/fonts/truetype/dejavu/DejaVu-Sans-Bold.ttf",
    "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
]


def font(path, size):
    for p in ([path] if path else []) + FALLBACK_FONTS:
        p = os.path.expanduser(p)
        if p and os.path.exists(p):
            return ImageFont.truetype(p, size)
    return ImageFont.load_default(size)


def hexrgb(h, a=255):
    h = h.lstrip("#"); return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), a)


def fit(draw, text, fpath, start, maxw):
    s = start
    while s > 40:
        f = font(fpath, s)
        if draw.textlength(text, font=f) <= maxw:
            return f
        s -= 4
    return font(fpath, 40)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("beats"); ap.add_argument("-o", "--out", default="cover.png")
    ap.add_argument("--style"); ap.add_argument("--hero"); ap.add_argument("--font")
    a = ap.parse_args()
    data = json.load(open(a.beats, encoding="utf-8"))
    st = dict(DEFAULT)
    if a.style:
        st.update(json.load(open(a.style)))
    img = Image.new("RGBA", (W, H), hexrgb(st["bg"]))
    pat = Image.new("RGBA", (W, H), (0, 0, 0, 0)); pd = ImageDraw.Draw(pat)
    step = 120
    for y in range(-step, H + step, step):
        for x in range(-step, W + step, step):
            ox = x + (step // 2 if (y // step) % 2 else 0)
            pd.polygon([(ox, y - 26), (ox + 26, y), (ox, y + 26), (ox - 26, y)],
                       outline=hexrgb(st["ink"], 18), width=3)
    img = Image.alpha_composite(img, pat)
    d = ImageDraw.Draw(img)
    l1, l2 = (data["title"] + [""])[:2]
    f1 = fit(d, l1, a.font, 128, W - 140); f2 = fit(d, l2, a.font, 128, W - 140)
    y = 200
    for text, f, col in ((l1, f1, st["ink"]), (l2, f2, st["accent"])):
        if text:
            d.text((90, y), text, font=f, fill=hexrgb(col))
            y += f.size + 28
    if a.hero and os.path.exists(a.hero):
        hero = Image.open(a.hero).convert("RGBA")
        box_top, box_h = y + 60, H - (y + 60) - 160
        hero.thumbnail((W - 80, box_h))
        img.alpha_composite(hero, ((W - hero.width) // 2, box_top + (box_h - hero.height) // 2))
    img.convert("RGB").save(a.out)
    print(f"wrote {a.out} ({l1} / {l2})")


if __name__ == "__main__":
    main()
