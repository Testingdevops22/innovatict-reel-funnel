#!/usr/bin/env python3
"""Code-built explainer reel renderer (flat 2D vector, cairo -> ffmpeg).
Reads timing.json + words.json; writes frames to ffmpeg (video only) and
events.json (sfx cue times) for the audio mix.
  python3 render.py [--still T ...]   # PNG stills for QA
  python3 render.py --video out.mp4
"""
import json, math, subprocess, sys
import cairocffi as cairo

W, H, FPS = 1080, 1920, 30
C = {"bg": (0.965, 0.933, 0.875), "ink": (0.118, 0.165, 0.290), "red": (0.886, 0.278, 0.184),
     "yel": (0.961, 0.765, 0.259), "blue": (0.180, 0.373, 0.659), "grn": (0.180, 0.620, 0.420),
     "white": (1, 1, 1), "skin": (0.84, 0.62, 0.45), "skin2": (0.72, 0.50, 0.36), "hair": (0.12, 0.10, 0.12),
     "sky": (0.20, 0.24, 0.42), "grey": (0.80, 0.80, 0.82), "lblue": (0.62, 0.80, 0.93),
     "brown": (0.55, 0.36, 0.22), "pink": (0.93, 0.55, 0.55), "purple": (0.48, 0.36, 0.70), "orange": (0.95, 0.55, 0.20)}
T = json.load(open("timing.json")); WORDS = json.load(open("words.json"))
B = T["beats"]; DUR = T["duration"]
EVENTS = []


# ---------- timing helpers ----------
def wt(sub, line, nth=0, end=False):
    hits = [w for w in WORDS if w["line"] == line and sub.lower() in w["word"].lower()]
    w = hits[min(nth, len(hits) - 1)]
    return w["end"] if end else w["start"]


def yeh_hai(line):
    for s in B[line]["sentences"]:
        if s["text"].lower().startswith("yeh hai"):
            return s["start"] + 0.45
    return B[line]["start"] + 0.5


def ev(t, kind):
    EVENTS.append({"t": round(t, 3), "sfx": kind})


# ---------- easing ----------
def clamp(x, a=0.0, b=1.0): return max(a, min(b, x))
def eo(x): x = clamp(x); return 1 - (1 - x) ** 3
def eback(x):
    x = clamp(x); c1 = 1.70158; c3 = c1 + 1
    return 1 + c3 * (x - 1) ** 3 + c1 * (x - 1) ** 2
def prog(t, t0, d=0.35): return clamp((t - t0) / d)


# ---------- drawing primitives ----------
def col(c, k, a=1.0): c.set_source_rgba(*C[k], a) if isinstance(k, str) else c.set_source_rgba(*k, a)


def rrect(c, x, y, w, h, r):
    r = min(r, w / 2, h / 2)
    c.new_sub_path(); c.arc(x + w - r, y + r, r, -math.pi / 2, 0); c.arc(x + w - r, y + h - r, r, 0, math.pi / 2)
    c.arc(x + r, y + h - r, r, math.pi / 2, math.pi); c.arc(x + r, y + r, r, math.pi, 1.5 * math.pi); c.close_path()


def shape(c, fill, lw=6, stroke="ink"):
    if fill is not None:
        col(c, fill); c.fill_preserve()
    if lw:
        col(c, stroke); c.set_line_width(lw); c.stroke()
    else:
        c.new_path()


def font(c, size, weight="ExtraBold"):
    c.select_font_face("Poppins " + weight if weight not in ("Bold",) else "Poppins", cairo.FONT_SLANT_NORMAL,
                       cairo.FONT_WEIGHT_BOLD if weight in ("Bold",) else cairo.FONT_WEIGHT_NORMAL)
    c.set_font_size(size)


def text(c, s, x, y, size, k="ink", weight="ExtraBold", align="c", a=1.0):
    font(c, size, weight); xb, yb, ew, eh, xa, ya = c.text_extents(s)
    dx = {"c": -ew / 2 - xb, "l": -xb, "r": -ew - xb}[align]
    if align == "l": dx = 0
    c.move_to(x + dx, y - size * 0.36 + size * 0.36 * 2 - size * 0.36); c.move_to(x + dx, y + size * 0.36)
    col(c, k, a); c.show_text(s); c.new_path()
    return ew


def text_w(c, s, size, weight="ExtraBold"):
    font(c, size, weight); return c.text_extents(s)[4]


HIDE_AFTER = [1e9]


def spill(c, s, x, y, size, fill, fg="ink", scale=1.0, t=0):
    pill(c, s, x, y, size, fill, fg, scale=scale * (1 - eo(prog(t, HIDE_AFTER[0] - 0.1, 0.2))))


def pill(c, s, x, y, size, fill, fg="ink", lw=6, padx=34, pady=18, scale=1.0, weight="ExtraBold"):
    if scale <= 0.01: return
    c.save(); c.translate(x, y); c.scale(scale, scale)
    w = text_w(c, s, size, weight) + padx * 2; h = size + pady * 2
    rrect(c, -w / 2, -h / 2, w, h, h / 2); shape(c, fill, lw)
    text(c, s, 0, 2, size, fg, weight); c.restore()


def tick(c, x, y, s=1, k="grn"):
    c.save(); c.translate(x, y); c.scale(s, s); c.arc(0, 0, 40, 0, 2 * math.pi); shape(c, k, 6)
    c.move_to(-18, 0); c.line_to(-4, 15); c.line_to(20, -14); col(c, "white"); c.set_line_width(10)
    c.set_line_cap(cairo.LINE_CAP_ROUND); c.stroke(); c.restore()


def cross(c, x, y, s=1):
    c.save(); c.translate(x, y); c.scale(s, s); c.arc(0, 0, 40, 0, 2 * math.pi); shape(c, "red", 6)
    col(c, "white"); c.set_line_width(10); c.set_line_cap(cairo.LINE_CAP_ROUND)
    for a, b in ((-15, -15), (-15, 15)):
        c.move_to(a, b); c.line_to(-a, -b); c.stroke()
    c.restore()


def person(c, x, y, s=1.0, shirt="blue", pants="ink", skin="skin", hair="hair", cap=None, mask=False,
           mood="smile", bob=0.0, arm="down", arm_l="down", prop=None, hair_style="short", stripes=False, face=1):
    c.save(); c.translate(x, y + bob); c.scale(s, s)
    c.set_line_join(cairo.LINE_JOIN_ROUND); c.set_line_cap(cairo.LINE_CAP_ROUND)
    for dx in (-24, 24):  # legs
        rrect(c, dx - 16, -120, 32, 120, 12); shape(c, pants, 6)
        rrect(c, dx - 22 + (6 if dx > 0 else -6), -16, 44, 20, 8); shape(c, "ink", 0)
    # arms (behind body)
    def limb(side, pose):
        sx = 58 * side
        pts = {"down": (sx + 10 * side, -125), "up": (sx + 40 * side, -330), "out": (sx + 90 * side, -230),
               "hold": (sx + 70 * side, -190)}[pose]
        c.move_to(sx * 0.9, -245); c.line_to(*pts); col(c, "ink"); c.set_line_width(34); c.stroke()
        c.move_to(sx * 0.9, -245); c.line_to(*pts); col(c, shirt); c.set_line_width(22); c.stroke()
        c.arc(pts[0], pts[1], 15, 0, 2 * math.pi); shape(c, skin, 5)
        return pts
    hand_r = limb(1, arm); limb(-1, arm_l)
    rrect(c, -62, -265, 124, 155, 34); shape(c, shirt, 6)  # body
    if stripes:
        c.save(); rrect(c, -62, -265, 124, 155, 34); c.clip(); col(c, "ink", 0.85)
        for yy in range(-245, -110, 32):
            c.rectangle(-62, yy, 124, 12); c.fill()
        c.restore(); rrect(c, -62, -265, 124, 155, 34); shape(c, None, 6)
    c.rectangle(-14, -285, 28, 26); shape(c, skin, 5)  # neck
    c.arc(0, -330, 54, 0, 2 * math.pi); shape(c, skin, 6)  # head
    col(c, hair)  # hair
    if hair_style == "long":
        c.arc(0, -340, 58, math.pi * 0.95, math.pi * 2.05); c.line_to(58, -290); c.line_to(44, -300)
        c.arc_negative(0, -335, 46, -0.1, math.pi + 0.1); c.line_to(-58, -290); c.close_path(); shape(c, hair, 6)
    elif hair_style != "bald":
        c.arc(0, -338, 56, math.pi * 1.02, math.pi * 1.98); c.close_path(); shape(c, hair, 6)
    if cap:
        rrect(c, -58, -400, 116, 42, 10); shape(c, cap, 6); rrect(c, -66, -366, 132, 14, 6); shape(c, "ink", 0)
        c.arc(0, -382, 9, 0, 2 * math.pi); shape(c, "yel", 3)
    ex = 18 * face
    if mask:
        rrect(c, -56, -350, 112, 32, 12); shape(c, "ink", 0)
        for dx in (-20, 20):
            c.arc(dx + ex * 0.3, -334, 7, 0, 2 * math.pi); col(c, "white"); c.fill()
    else:
        for dx in (-20, 20):
            c.arc(dx + ex * 0.3, -334, 6.5, 0, 2 * math.pi); col(c, "ink"); c.fill()
    c.set_line_width(5); col(c, "ink")
    if mood == "smile":
        c.arc(ex * 0.3, -312, 16, 0.15 * math.pi, 0.85 * math.pi); c.stroke()
    elif mood == "sad":
        c.arc(ex * 0.3, -296, 14, 1.15 * math.pi, 1.85 * math.pi); c.stroke()
    elif mood == "o":
        c.arc(ex * 0.3, -306, 8, 0, 2 * math.pi); shape(c, "ink", 0)
    elif mood == "smirk":
        c.move_to(-10 + ex * 0.3, -308); c.curve_to(0, -300, 10, -300, 20 + ex * 0.3, -312); c.stroke()
    else:
        c.move_to(-12 + ex * 0.3, -306); c.line_to(14 + ex * 0.3, -306); c.stroke()
    if prop:
        prop(c, hand_r[0], hand_r[1])
    c.restore()


# ---------- props ----------
def idcard(c, x, y, s=1.0, k="lblue"):
    c.save(); c.translate(x, y); c.scale(s, s)
    rrect(c, -46, -32, 92, 64, 10); shape(c, "white", 5); rrect(c, -46, -32, 92, 18, 8); shape(c, k, 0)
    c.arc(-22, 6, 12, 0, 2 * math.pi); shape(c, "grey", 3)
    for yy in (0, 14):
        c.rectangle(-4, yy - 3, 38, 6); col(c, "ink"); c.fill()
    c.restore()


def phone(c, x, y, s=1.0, label=None, sub=None):
    c.save(); c.translate(x, y); c.scale(s, s)
    rrect(c, -70, -130, 140, 260, 24); shape(c, "ink", 6); rrect(c, -58, -108, 116, 210, 12); shape(c, "white", 0)
    if label:
        text(c, label, 0, -55, 20, "ink", "SemiBold")
    if sub:
        text(c, sub, 0, 0, 30, "blue", "ExtraBold")
    c.restore()


def key(c, x, y, s=1.0, k="yel", ang=0):
    c.save(); c.translate(x, y); c.rotate(ang); c.scale(s, s)
    c.arc(-30, 0, 20, 0, 2 * math.pi); shape(c, k, 5)
    rrect(c, -12, -7, 64, 14, 4); shape(c, k, 5); c.rectangle(34, 5, 8, 12); shape(c, k, 4); c.rectangle(46, 5, 6, 9); shape(c, k, 4)
    c.arc(-30, 0, 7, 0, 2 * math.pi); col(c, "bg"); c.fill(); c.restore()


def register_book(c, x, y, s, rows):
    c.save(); c.translate(x, y); c.scale(s, s)
    rrect(c, -250, -150, 500, 300, 18); shape(c, "red", 6)
    rrect(c, -236, -138, 232, 276, 8); shape(c, "white", 4); rrect(c, 4, -138, 232, 276, 8); shape(c, "white", 4)
    names = ["Sharma  A-101", "Khan  A-102", "Iyer  B-204", "Gill  B-305", "Das  C-110", "Rao  C-402", "Jain  D-201", "Nair  D-303"]
    for i in range(min(rows, 8)):
        px = -222 if i < 4 else 18; py = -105 + (i % 4) * 62
        text(c, names[i], px, py, 25, "ink", "SemiBold", "l")
        c.move_to(px, py + 22); c.line_to(px + 200, py + 22); col(c, "grey"); c.set_line_width(2); c.stroke()
    c.restore()


def building(c, x, y, w, h, k="lblue", floors=5):
    rrect(c, x, y, w, h, 10); shape(c, k, 6)
    cols = max(2, int(w // 70)); gw = (w - 30) / cols
    for f in range(floors):
        for i in range(cols):
            rrect(c, x + 15 + i * gw + 8, y + 18 + f * (h - 30) / floors, gw - 16, (h - 30) / floors - 18, 4)
            shape(c, "yel" if (f * 3 + i) % 4 == 0 else "white", 4)


def gate(c, cx, ground, sign="GREEN VALLEY SOCIETY", open_amt=1.0):
    for dx in (-330, 330):
        rrect(c, cx + dx - 34, ground - 330, 68, 330, 8); shape(c, "red", 6)
    rrect(c, cx - 380, ground - 400, 760, 82, 18); shape(c, "ink", 6)
    text(c, sign, cx, ground - 359, 38, "yel")
    gw = 290 * (1 - 0.85 * open_amt)
    for side in (-1, 1):
        x0 = cx + side * 296
        c.rectangle(min(x0, x0 - side * gw), ground - 170, gw, 150); col(c, "grey"); c.set_line_width(5)
        for i in range(0, int(gw), 34):
            xx = x0 - side * i; c.move_to(xx, ground - 170); c.line_to(xx, ground - 20); col(c, "ink"); c.stroke()
        c.rectangle(min(x0, x0 - side * gw), ground - 170, gw, 150); col(c, "ink"); c.stroke()


def guard_booth(c, x, ground):
    rrect(c, x - 90, ground - 260, 180, 260, 10); shape(c, "white", 6)
    rrect(c, x - 110, ground - 290, 220, 44, 10); shape(c, "blue", 6)
    rrect(c, x - 60, ground - 220, 120, 80, 8); shape(c, "lblue", 5)
    text(c, "SECURITY", x, ground - 268, 22, "white")


def ground_line(c, y):
    c.rectangle(0, y, W, 1500 - y + 40); col(c, (0.91, 0.86, 0.78)); c.fill()
    c.move_to(0, y); c.line_to(W, y); col(c, "ink"); c.set_line_width(6); c.stroke()


def bubble(c, x, y, s, txt, scale=1.0, size=34, k="white", fg="ink", tail=-1):
    if scale <= 0.01: return
    c.save(); c.translate(x, y); c.scale(scale, scale)
    w = text_w(c, txt, size) + 60; h = size + 44
    rrect(c, -w / 2, -h / 2, w, h, 22); col(c, k); c.fill_preserve(); col(c, "ink"); c.set_line_width(5); c.stroke()
    c.move_to(tail * 20, h / 2 - 3); c.line_to(tail * 50, h / 2 + 30); c.line_to(tail * 50 + 30 * -tail, h / 2 - 3)
    col(c, k); c.fill_preserve(); col(c, "ink"); c.stroke()
    text(c, txt, 0, 2, size, fg); c.restore()


# ---------- background ----------
BG = cairo.ImageSurface(cairo.FORMAT_RGB24, W, H)
_b = cairo.Context(BG); col(_b, "bg"); _b.paint()
_b.set_line_width(3)
for yy in range(-120, H + 120, 120):
    for xx in range(-120, W + 120, 120):
        ox = xx + (60 if (yy // 120) % 2 else 0)
        _b.move_to(ox, yy - 24); _b.line_to(ox + 24, yy); _b.line_to(ox, yy + 24); _b.line_to(ox - 24, yy); _b.close_path()
        col(_b, "ink", 0.06); _b.stroke()

GROUND = 1440
SCENE_TOP = 830

