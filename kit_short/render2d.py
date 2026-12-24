#!/usr/bin/env python3
"""2D version of the passkey Short: one wide flat 'toy desk' world drawn with cairo,
a moving 2D camera (pan/zoom/whip), soft shadows and highlights. Overlays + sound come from post.py.
  python3 render2d.py --still 2 9 16      python3 render2d.py --video short2d.mp4"""
import json, math, subprocess, sys
import numpy as np, cv2, cairocffi as cairo
import post as P                      # captions(), callouts(), sound(), wt(), timing

W, H, FPS = 1080, 1920, 30
DUR, N, wt = P.DUR, P.N, P.wt
clamp, prog, eo, back = P.clamp, P.prog, P.eo, P.back
def ease(x): x = clamp(x); return x * x * (3 - 2 * x)
def lerp(a, b, k): return [a[i] + (b[i] - a[i]) * k for i in range(len(a))]

INK = (0.13, 0.14, 0.2); WHITE = (1, 1, 1); WOOD = (0.86, 0.6, 0.38); WOODD = (0.74, 0.48, 0.29)
BLUE = (0.22, 0.5, 0.97); GOLD = (1, 0.76, 0.2); RED = (0.94, 0.25, 0.27); GREEN = (0.2, 0.8, 0.47)
GREY = (0.88, 0.89, 0.92); DGREY = (0.68, 0.7, 0.75)
DESK = 1400                                  # desk top in world y
LAP, FAKE, PHONE, SERVER = (420, DESK), (1020, DESK), (1560, DESK), (2060, DESK)


def rr(c, x, y, w, h, r):
    r = min(r, w / 2, h / 2)
    c.new_sub_path(); c.arc(x + w - r, y + r, r, -math.pi / 2, 0); c.arc(x + w - r, y + h - r, r, 0, math.pi / 2)
    c.arc(x + r, y + h - r, r, math.pi / 2, math.pi); c.arc(x + r, y + r, r, math.pi, 3 * math.pi / 2); c.close_path()


def fill(c, rgb, a=1.0): c.set_source_rgba(*rgb, a); c.fill()


def soft(c, x, y, w, h, r, rgb, shade=0.12, shadow=True):
    """toy-look block: drop shadow, body, top highlight, bottom shade"""
    if shadow:
        rr(c, x + 10, y + 14, w, h, r); fill(c, (0, 0, 0), 0.12)
    rr(c, x, y, w, h, r); fill(c, rgb)
    g = cairo.LinearGradient(0, y, 0, y + h)
    g.add_color_stop_rgba(0, 1, 1, 1, 0.28); g.add_color_stop_rgba(0.45, 1, 1, 1, 0.0); g.add_color_stop_rgba(1, 0, 0, 0, shade)
    rr(c, x, y, w, h, r); c.set_source(g); c.fill()


def floor_shadow(c, x, y, w, a=0.16):
    c.save(); c.translate(x, y); c.scale(1, 0.16); c.arc(0, 0, w / 2, 0, 2 * math.pi); c.restore(); fill(c, (0, 0, 0), a)


def text(c, s, x, y, size, rgb=INK, weight="Bold", align="c", a=1.0):
    c.select_font_face("Poppins " + weight if weight != "Bold" else "Poppins", cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD)
    c.set_font_size(size); e = c.text_extents(s)
    c.move_to(x - {"c": e[4] / 2, "l": 0}[align], y + size * 0.35); c.set_source_rgba(*rgb, a); c.show_text(s); c.new_path()


# ---------------- props ----------------
def laptop(c, x, y, s, url, fake=False, dots=10):
    c.save(); c.translate(x, y); c.scale(s, s)
    floor_shadow(c, 0, 0, 560)
    soft(c, -300, -40, 600, 40, 16, GREY)                          # base
    soft(c, -270, -400, 540, 360, 26, GREY)                        # lid
    rr(c, -248, -380, 496, 320, 14); fill(c, (1, 0.94, 0.94) if fake else WHITE)
    rr(c, -230, -365, 460, 38, 10); fill(c, (0.93, 0.93, 0.95))
    text(c, url, 0, -346, 20, RED if fake else INK, "SemiBold")
    text(c, "Sign in", 0, -270, 46, INK)
    text(c, "•" * dots, 0, -205, 34, INK)
    rr(c, -110, -160, 220, 50, 14); fill(c, BLUE)
    text(c, "Next", 0, -135, 26, WHITE)
    c.restore()


def server(c, x, y, s, t, tag=0.0):
    c.save(); c.translate(x, y); c.scale(s, s)
    floor_shadow(c, 0, 0, 380)
    soft(c, -170, -700, 340, 700, 34, (0.86, 0.9, 0.97))
    for i in range(5):
        yy = -640 + i * 92
        soft(c, -130, yy, 260, 62, 12, (0.76, 0.81, 0.9), shadow=False)
        on = (math.sin(t * 5 + i) > -0.3)
        c.arc(95, yy + 31, 11, 0, 2 * math.pi); fill(c, GREEN if on else (0.5, 0.6, 0.55))
    for k, col in enumerate([(0.95, 0.31, 0.13), (0.5, 0.73, 0.0), (0.0, 0.64, 0.94), (1, 0.73, 0)]):
        rr(c, -56 + (k % 2) * 58, -160 + (k // 2) * 58, 52, 52, 6); fill(c, col)
    if tag > 0.01:
        c.save(); c.translate(0, -790); c.scale(tag, tag)
        soft(c, -230, -50, 460, 100, 50, GREEN); text(c, "microsoft.com", 0, 0, 40, WHITE); c.restore()
    c.restore()


def phone(c, x, y, s, t, face=1.0, shield=0.0, xmark=0.0, key_in=False):
    c.save(); c.translate(x, y); c.scale(s, s)
    floor_shadow(c, 0, 0, 300)
    soft(c, -120, -60, 240, 60, 18, (0.3, 0.32, 0.38))               # stand
    c.save(); c.rotate(-0.05)
    soft(c, -115, -560, 230, 500, 40, INK)
    rr(c, -98, -540, 196, 460, 28); fill(c, (0.17, 0.19, 0.26))
    c.save(); c.translate(0, -360); c.scale(face, face)
    c.arc(0, 0, 52, 0, 2 * math.pi); c.set_source_rgba(1, 1, 1, 0.95); c.set_line_width(7); c.stroke()
    for dx in (-18, 18): rr(c, dx - 5, -16, 10, 20, 5); fill(c, WHITE)
    c.arc(0, 4, 22, 0.2 * math.pi, 0.8 * math.pi); c.set_line_width(6); c.stroke()
    c.restore()
    if key_in: key(c, -5, -200, 0.9, GREEN, 0)
    c.restore()
    if shield > 0.01:
        c.save(); c.translate(0, -300); c.scale(shield, shield)
        for r, a in ((300, 0.12), (285, 0.9)):
            c.arc(0, 0, r, 0, 2 * math.pi); c.set_source_rgba(*GREEN, a); c.set_line_width(22 if a > 0.5 else 60); c.stroke()
        c.restore()
    if xmark > 0.01:
        c.save(); c.translate(0, -330); c.scale(xmark, xmark)
        for a in (0.78, -0.78):
            c.save(); c.rotate(a); soft(c, -30, -190, 60, 380, 30, RED); c.restore()
        c.restore()
    c.restore()


def key(c, x, y, s, rgb, ang):
    c.save(); c.translate(x, y); c.rotate(ang); c.scale(s, s)
    c.arc(4, 8, 48, 0, 2 * math.pi); fill(c, (0, 0, 0), 0.12)
    c.arc(0, 0, 46, 0, 2 * math.pi); c.arc_negative(0, 0, 20, 2 * math.pi, 0); fill(c, rgb)
    soft(c, 40, -14, 140, 28, 12, rgb, shadow=False)
    soft(c, 140, 8, 20, 40, 6, rgb, shadow=False); soft(c, 100, 8, 20, 30, 6, rgb, shadow=False)
    c.arc(-14, -18, 10, 0, 2 * math.pi); fill(c, WHITE, 0.45)
    c.restore()


def hook(c, x, y, t):
    sw = math.sin(t * 1.6) * 8
    c.move_to(x, y - 1400); c.line_to(x + sw, y - 40); c.set_source_rgba(0.3, 0.3, 0.36, 1); c.set_line_width(4); c.stroke()
    bx, by = x + sw * 0.7, y - 230
    c.arc(bx, by, 34, math.pi, 2 * math.pi); fill(c, RED); c.arc(bx, by, 34, 0, math.pi); fill(c, WHITE)
    c.arc(bx - 10, by - 12, 8, 0, 2 * math.pi); fill(c, WHITE, 0.6)
    hx, hy = x + sw, y - 40
    c.arc(hx + 26, hy, 26, -math.pi * 0.5, math.pi * 1.05); c.set_source_rgb(0.55, 0.57, 0.63); c.set_line_width(9); c.stroke()
    c.move_to(hx + 2, hy + 6); c.line_to(hx - 8, hy - 14); c.stroke()


def cube(c, x, y, s, rgb, mark, ang):
    c.save(); c.translate(x, y); c.rotate(ang); c.scale(s, s)
    soft(c, -55, -55, 110, 110, 22, rgb)
    if mark == "?": text(c, "?", 0, 2, 70, WHITE)
    else:
        c.move_to(-25, 2); c.line_to(-6, 22); c.line_to(28, -20); c.set_source_rgb(1, 1, 1); c.set_line_width(13)
        c.set_line_cap(cairo.LINE_CAP_ROUND); c.stroke()
    c.restore()


# ---------------- world + camera ----------------
SHOTS = [(0.0, (420, 1185, 2.6)), (5.6, (430, 1020, 1.05)), (6.6, (650, 1050, 0.95)), (12.4, (1240, 1030, 0.43)),
         (12.9, (720, 1160, 0.95)), (17.6, (760, 1130, 1.05)), (18.0, (1560, 1200, 1.9)), (21.9, (1560, 1190, 2.05)),
         (22.2, (1800, 1080, 0.82)), (28.6, (1800, 1070, 0.88)), (28.8, (1290, 1110, 0.8)), (33.4, (1300, 1100, 0.86)),
         (34.0, (2060, 760, 1.15)), (35.0, (1240, 1050, 0.45)), (DUR, (1240, 1030, 0.42))]
WHIPS = {6.6, 12.9, 18.0, 22.2, 28.8, 34.0, 35.0}


def cam(t):
    for i in range(len(SHOTS) - 1):
        t0, a = SHOTS[i]; t1, b = SHOTS[i + 1]
        if t0 <= t <= t1:
            k = ease((t - t0) / max(1e-6, t1 - t0)); return lerp(a, b, k), (t1 in WHIPS and t1 - t0 < 1.1)
    return SHOTS[-1][1], False


def world(c, t):
    # wall + desk (drawn in world space)
    g = cairo.LinearGradient(0, -400, 0, DESK); g.add_color_stop_rgb(0, 0.56, 0.72, 0.97); g.add_color_stop_rgb(1, 0.9, 0.93, 0.99)
    c.rectangle(-2000, -2000, 6500, DESK + 2000); c.set_source(g); c.fill()
    for i in range(-4, 30):                                         # soft wall panels
        c.rectangle(i * 220, -2000, 4, DESK + 2000); fill(c, WHITE, 0.25)
    c.rectangle(-2000, DESK - 10, 6500, 60); fill(c, WOODD)
    c.rectangle(-2000, DESK + 40, 6500, 2400); g2 = cairo.LinearGradient(0, DESK, 0, DESK + 900)
    g2.add_color_stop_rgb(0, *WOOD); g2.add_color_stop_rgb(1, 0.7, 0.45, 0.27); c.set_source(g2); c.fill()
    for i in range(-10, 40):
        c.move_to(i * 180, DESK + 60); c.line_to(i * 180 - 400, DESK + 2400); c.set_source_rgba(1, 1, 1, 0.05); c.set_line_width(6); c.stroke()

    t_catch, t_copy, t_trav = wt("catches", 2), wt("copy", 1), wt("travels", 1)
    # server + tag
    t_real = wt("real", 5)
    server(c, *SERVER, 1.0, t, back(prog(t, t_real - 0.1, 0.35)) if t > t_real - 0.1 else 0)
    # fake laptop
    if 12.7 <= t <= 34.2:
        k = eo(prog(t, 12.7, 0.6)); laptop(c, FAKE[0], FAKE[1] + (1 - k) * 500, 0.95, "login.micros0ft-help.co", fake=True)
    # real laptop (hidden during the fake-vs-phone beat)
    if not (28.75 <= t < 34.2):
        laptop(c, *LAP, 1.0, "login.microsoftonline.com", dots=int(clamp((t - 0.3) / 2.2) * 10) if t < 6.6 else 10)
    # phone
    t_pk, t_seal, t_face, t_ref = wt("passkey", 3), wt("sealed", 3), wt("face", 4), wt("refuses", 5)
    face = 1 + 0.45 * math.sin(math.pi * prog(t, t_face, 0.6)) if t > t_face else 1.0
    sh = back(prog(t, t_seal, 0.4)) * (1 + 0.03 * math.sin(t * 6)) if t > t_seal else 0
    xm = back(prog(t, t_ref, 0.3)) if t_ref <= t < 34.3 else 0
    phone(c, *PHONE, 1.0, t, face, sh, xm, key_in=t >= t_seal)
    # passkey flying into the phone
    if t_pk - 0.2 <= t < t_seal:
        k = ease(prog(t, t_pk, t_seal - t_pk)); p = lerp([PHONE[0] - 330, PHONE[1] - 700], [PHONE[0] - 5, PHONE[1] - 260], k)
        key(c, p[0], p[1], 1.6 - 0.7 * k, GREEN, (1 - k) * 1.4)
    # hook
    hz = -260 - 220 * (1 - eo(prog(t, 1.0, 4.0)))
    hx = LAP[0] + 40
    if t > 12.9:
        hx = FAKE[0] + 40; hz = -120 - 260 * (1 - ease(prog(t, 12.9, t_catch - 12.9)))
        if t > t_catch: hz -= 600 * ease(prog(t, t_catch + 0.3, 1.6))
    hook(c, hx, LAP[1] - 420 + hz if t <= 12.9 else FAKE[1] - 420 + hz, t)
    # password copies: pop out of the laptop, fly to the server; one is caught by the hook
    if t_copy - 0.2 <= t <= 17.7:
        for i in range(4):
            pop = back(prog(t, t_copy - 0.2 + i * 0.22, 0.35))
            start = [LAP[0] - 150 + i * 100, LAP[1] - 560]
            p = start
            if i < 3:
                fly = ease(prog(t, t_trav + i * 0.25 - 0.6, 1.4))
                end = [SERVER[0] - 60 + i * 50, SERVER[1] - 560 + i * 70]
                p = lerp(start, end, fly); p[1] -= math.sin(math.pi * fly) * 520
                if fly >= 1: continue
            elif t > 12.9:
                p = [FAKE[0] + 66, FAKE[1] - 420 + hz + 40]
            key(c, p[0], p[1], 0.85 * max(0.01, pop), GOLD, t * 2.2 + i)
    # puzzle / answer cubes
    t_puz, t_ans, t_fk = wt("puzzle", 4), wt("answer", 4), wt("fake", 5)
    a_srv, a_ph = [SERVER[0] - 60, SERVER[1] - 520], [PHONE[0] - 10, PHONE[1] - 420]
    if t_puz - 0.6 <= t < t_ans:
        k = ease(prog(t, t_puz - 0.6, 1.3)); p = lerp(a_srv, a_ph, k); p[1] -= math.sin(math.pi * k) * 380
        cube(c, p[0], p[1], 1.0, BLUE, "?", t)
    if t_ans - 0.3 <= t < 28.7:
        k = ease(prog(t, t_ans - 0.3, 1.2)); p = lerp(a_ph, a_srv, k); p[1] -= math.sin(math.pi * k) * 380
        if k < 1: cube(c, p[0], p[1], 1.0, GREEN, "v", 0)
    if t_fk <= t < 33.5:
        a = [FAKE[0], FAKE[1] - 520]; b = [PHONE[0] - 160, PHONE[1] - 420]
        k = ease(prog(t, t_fk, t_ref - t_fk)); p = lerp(a, b, k); p[1] -= math.sin(math.pi * k) * 320
        if t > t_ref:
            q = prog(t, t_ref, 1.2); p = [b[0] - 520 * eo(q), b[1] - math.sin(math.pi * q) * 260 + 700 * q * q]
        cube(c, p[0], p[1], 1.0, RED, "?", t * 3)


def frame(f):
    t = f / FPS
    (cx, cy, z), whip = cam(t)
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H); c = cairo.Context(s)
    c.save(); c.translate(W / 2, H / 2); c.scale(z, z); c.translate(-cx, -cy); world(c, t); c.restore()
    img = np.ndarray((H, W, 4), np.uint8, s.get_data())[..., :3].copy()
    if whip:                                                         # motion blur on whip pans
        (px, py, pz), _ = cam(max(0, t - 1 / FPS)); v = abs(cx - px) * z
        k = int(min(81, v * 0.8)) | 1
        if k > 3: img = cv2.blur(img, (k, 1))
    ov = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H); oc = cairo.Context(ov)
    P.callouts(oc, t); P.captions(oc, t)
    o = np.ndarray((H, W, 4), np.uint8, ov.get_data()); al = o[..., 3:4].astype(np.uint16)
    return ((img.astype(np.uint16) * (255 - al)) // 255 + o[..., :3]).astype(np.uint8)


if __name__ == "__main__":
    if "--still" in sys.argv:
        for a in sys.argv[sys.argv.index("--still") + 1:]: cv2.imwrite(f"s2d_{a}.jpg", frame(int(float(a) * FPS)), [cv2.IMWRITE_JPEG_QUALITY, 88])
        sys.exit()
    out = sys.argv[sys.argv.index("--video") + 1]
    P.sound()
    p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                          "-i", "mix.wav", "-c:v", "libx264", "-preset", "veryfast", "-crf", "19", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k",
                          "-shortest", "-movflags", "+faststart", out], stdin=subprocess.PIPE)
    for f in range(N): p.stdin.write(frame(f).tobytes())
    p.stdin.close(); p.wait(); print("done", out)
