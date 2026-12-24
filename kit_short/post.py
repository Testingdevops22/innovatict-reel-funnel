#!/usr/bin/env python3
"""Composite Blender frames -> final Short: grade, bloom, captions, callouts, stat; plus sound design.
  python3 post.py --still 16 38      python3 post.py --video out.mp4"""
import json, math, subprocess, sys, wave
import numpy as np, cv2, cairocffi as cairo

W, H, FPS = 1080, 1920, 30
T = json.load(open("timing.json")); WORDS = json.load(open("words.json")); DUR = T["duration"]
N = int(DUR * FPS)


def wt(sub, line, nth=0, end=False):
    h = [w for w in WORDS if w["line"] == line and sub.lower() in w["word"].lower()]
    w = h[min(nth, len(h) - 1)]; return w["end"] if end else w["start"]


def clamp(x, a=0.0, b=1.0): return max(a, min(b, x))
def prog(t, t0, d): return clamp((t - t0) / d)
def eo(x): x = clamp(x); return 1 - (1 - x) ** 3
def back(x):
    x = clamp(x); c = 1.7; return 1 + (c + 1) * (x - 1) ** 3 + c * (x - 1) ** 2


# ---------- grade + bloom (uint8 / OpenCV, glow at quarter size) ----------
VIG = np.zeros((H, W), np.float32); cv2.ellipse(VIG, (W // 2, H // 2), (760, 1250), 0, 0, 360, 1.0, -1)
VIG = (0.72 + 0.28 * cv2.GaussianBlur(VIG, (0, 0), 180))[..., None]
x_ = np.arange(256) / 255.0
LUT = np.clip((x_ ** 1.18) * 0.97 * 255 + 4, 0, 255).astype(np.uint8)


def grade(img):
    img = cv2.resize(img, (W, H), interpolation=cv2.INTER_CUBIC)
    hsv = cv2.cvtColor(img, cv2.COLOR_BGR2HSV)
    hsv[..., 1] = cv2.convertScaleAbs(hsv[..., 1], alpha=1.18)
    img = cv2.LUT(cv2.cvtColor(hsv, cv2.COLOR_HSV2BGR), LUT)
    small = cv2.resize(img, (W // 4, H // 4), interpolation=cv2.INTER_AREA)
    hs = cv2.cvtColor(small, cv2.COLOR_BGR2HSV)
    mask = ((hs[..., 1] > 120) & (hs[..., 2] > 150)).astype(np.uint8)[..., None]
    glow = cv2.GaussianBlur(small * mask, (0, 0), 9)
    img = cv2.add(img, cv2.resize(glow, (W, H)) // 2)
    return (img.astype(np.float32) * VIG).astype(np.uint8)


# ---------- overlay drawing (cairo ARGB on top) ----------
def font(c, size, weight="Bold"):
    c.select_font_face("Poppins " + weight if weight != "Bold" else "Poppins", cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD)
    c.set_font_size(size)


def text(c, s, x, y, size, rgb=(1, 1, 1), a=1.0, weight="Bold", shadow=True, align="c"):
    font(c, size, weight); e = c.text_extents(s); dx = {"c": -e[4] / 2, "l": 0}[align]
    if shadow:
        for r, sa in ((7, 0.18), (4, 0.3)):
            c.new_path(); c.move_to(x + dx, y + size * 0.35 + 3); c.text_path(s)
            c.set_source_rgba(0, 0, 0, sa * a); c.set_line_width(r * 2); c.set_line_join(cairo.LINE_JOIN_ROUND); c.stroke()
    c.new_path(); c.move_to(x + dx, y + size * 0.35); c.text_path(s); c.set_source_rgba(*rgb, a); c.fill(); c.new_path()
    return e[4]


def rrect(c, x, y, w, h, r):
    c.new_sub_path(); c.arc(x + w - r, y + r, r, -math.pi / 2, 0); c.arc(x + w - r, y + h - r, r, 0, math.pi / 2)
    c.arc(x + r, y + h - r, r, math.pi / 2, math.pi); c.arc(x + r, y + r, r, math.pi, 3 * math.pi / 2); c.close_path()


def pill(c, s, x, y, size, bg, fg=(1, 1, 1), sc=1.0, a=1.0):
    if sc <= 0.01: return
    font(c, size); tw = c.text_extents(s)[4]; w, h = tw + size * 1.3, size * 1.75
    c.save(); c.translate(x, y); c.scale(sc, sc)
    rrect(c, -w / 2, -h / 2 + 6, w, h, h / 2); c.set_source_rgba(0, 0, 0, 0.25 * a); c.fill()
    rrect(c, -w / 2, -h / 2, w, h, h / 2); c.set_source_rgba(*bg, a); c.fill()
    text(c, s, 0, 0, size, fg, a, shadow=False); c.restore()


RED, GREEN, BLUE, GOLD = (0.94, 0.22, 0.24), (0.16, 0.74, 0.40), (0.2, 0.47, 0.95), (1, 0.74, 0.2)


def chunks():
    out, cur = [], []
    for i, w in enumerate(WORDS):
        cur.append(w); nx = WORDS[i + 1] if i + 1 < len(WORDS) else None
        if len(cur) >= 3 or w["word"][-1] in ".,?" or not nx or nx["start"] - w["end"] > 0.3:
            out.append(cur); cur = []
    return [(ch[0]["start"], (out[k + 1][0]["start"] if k + 1 < len(out) else ch[-1]["end"] + 0.5), ch) for k, ch in enumerate(out)]


CAPS = chunks()
KEY = {"password", "passkey", "steal.", "copy.", "copy", "fake", "identical.", "never", "sealed", "puzzle.", "answer",
       "refuses.", "real", "address.", "ninety-eight", "thirty-two.", "hackers", "travels."}


def captions(c, t):
    for s, e, ch in CAPS:
        if s <= t < min(e, ch[-1]["end"] + 0.6):
            words = [w["word"] for w in ch]; size = 58
            font(c, size); sp = c.text_extents(" ")[4]; ws = [c.text_extents(x)[4] for x in words]
            tot = sum(ws) + sp * (len(ws) - 1); x = W / 2 - tot / 2
            pop = 0.92 + 0.08 * eo(prog(t, s, 0.12))
            c.save(); c.translate(W / 2, 1520); c.scale(pop, pop); c.translate(-W / 2, -1520)
            rrect(c, x - 36, 1520 - 52, tot + 72, 104, 30); c.set_source_rgba(0.06, 0.08, 0.14, 0.55); c.fill()
            for w, wd, wo in zip(words, ws, ch):
                active = wo["start"] <= t
                col = GOLD if w.lower() in KEY else (1, 1, 1)
                text(c, w, x, 1520, size, col, 1.0 if active else 0.55, align="l"); x += wd + sp
            c.restore(); return


def callouts(c, t):
    if 0.0 <= t < 5.9:   # hook on screen from frame 0
        pill(c, "This is what hackers steal", W / 2, 330, 52, RED, sc=1.0)
    tc = wt("signs", 2)
    if tc <= t < 17.7:
        pill(c, "Signed in as YOU", W / 2, 330, 54, RED, sc=back(prog(t, tc, 0.3)))
    tk = wt("copy", 1)
    if tk <= t < 12.6:
        pill(c, "PASSWORD = A COPY", W / 2, 330, 50, GOLD, (0.1, 0.1, 0.15), sc=back(prog(t, tk, 0.3)))
    ts = wt("sealed", 3)
    if ts <= t < 21.95:
        pill(c, "Never leaves your phone", W / 2, 330, 50, GREEN, sc=back(prog(t, ts, 0.3)))
    tf = wt("face", 4)
    if tf <= t < 28.7:
        pill(c, "Face / fingerprint = signature", W / 2, 330, 46, BLUE, sc=back(prog(t, tf, 0.3)))
    tr = wt("refuses", 5)
    if tr <= t < 33.5:
        pill(c, "Wrong address = refused", W / 2, 330, 50, RED, sc=back(prog(t, tr, 0.3)))
    ta = wt("real", 5)
    if ta <= t < 34.95:
        pill(c, "Bound to the real site", W / 2, 330, 50, GREEN, sc=back(prog(t, ta, 0.3)))
    # stat ending (like the reference's dBm read-out): count-up bars
    t0 = wt("Passkey", 6)
    if t >= wt("measured", 6) - 0.2:
        a = eo(prog(t, wt("measured", 6) - 0.2, 0.4))
        rrect(c, 90, 250, 900, 560, 48); c.set_source_rgba(1, 1, 1, 0.88 * a); c.fill()
        text(c, "Sign-in success (Microsoft data)", W / 2, 320, 38, (0.15, 0.17, 0.25), a, shadow=False)
        for k, (lab, val, col, ts_) in enumerate((("Passkeys", 98, GREEN, t0), ("Passwords", 32, RED, wt("Passwords", 6)))):
            p = eo(prog(t, ts_, 0.9)); y = 450 + k * 190
            text(c, lab, 150, y - 45, 40, (0.15, 0.17, 0.25), a, align="l", shadow=False)
            rrect(c, 150, y, 780, 70, 35); c.set_source_rgba(0.9, 0.91, 0.94, a); c.fill()
            if p > 0:
                rrect(c, 150, y, max(70, 780 * val / 100 * p), 70, 35); c.set_source_rgba(*col, a); c.fill()
                font(c, 52); vw = c.text_extents(f"{int(round(val * p))}%")[4]
                text(c, f"{int(round(val * p))}%", 150 + max(70, 780 * val / 100 * p) + 20 if val < 50 else 150 + 780 * val / 100 * p - vw - 25,
                     y + 35, 52, col if val < 50 else (1, 1, 1), a, align="l", shadow=False)


def frame(f):
    t = f / FPS
    img = None; g = f
    while img is None and g >= 0: img = cv2.imread(f"frames/{g:05d}.png"); g -= 1
    img = grade(img)
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H); c = cairo.Context(s)
    callouts(c, t); captions(c, t)
    ov = np.ndarray((H, W, 4), np.uint8, s.get_data())
    al = ov[..., 3:4].astype(np.uint16)
    img = ((img.astype(np.uint16) * (255 - al)) // 255 + ov[..., :3]).astype(np.uint8)
    return img


import glob
N_RENDER = len(glob.glob("frames/*.png"))


# ---------- sound ----------
def sound():
    SR = 44100; n = int(DUR * SR); rng = np.random.default_rng(4)
    def env(m, a, d): tt = np.arange(m) / SR; return np.minimum(1, tt / a) * np.exp(-tt / d)
    def add(buf, x, t, g):
        i = int(t * SR); j = min(len(buf), i + len(x)); buf[i:j] += x[: j - i] * g
    pad = np.zeros(n); tt = np.arange(n) / SR
    for f0, g in ((110, .5), (164.8, .35), (220, .3), (277.2, .22), (329.6, .2)):
        pad += np.sin(2 * np.pi * f0 * tt + np.sin(tt * 0.3) * 2) * g
    pad *= 0.5 + 0.5 * np.sin(tt * 2 * np.pi / 8) ** 2
    fx = np.zeros(n)
    def whoosh():
        m = int(0.45 * SR); x = rng.standard_normal(m); x = np.convolve(x, np.ones(30) / 30, "same")
        return x * np.sin(np.linspace(0, np.pi, m)) ** 2 * 1.4
    def pop(fr=700):
        m = int(0.12 * SR); return np.sin(2 * np.pi * np.cumsum(np.linspace(fr, fr * 0.5, m)) / SR) * env(m, .002, .04)
    def chime():
        m = int(1.0 * SR); return sum(np.sin(2 * np.pi * f * np.arange(m) / SR) for f in (880, 1320, 1760)) * env(m, .003, .35) * .25
    def thud():
        m = int(0.5 * SR); return np.sin(2 * np.pi * np.cumsum(np.linspace(120, 40, m)) / SR) * env(m, .002, .15)
    for t in (6.62, 12.86, 18.06, 22.22, 28.82, 34.0): add(fx, whoosh(), t - 0.2, 0.5)
    for k, w in (("copy", 1), ("puzzle", 4), ("answer", 4), ("real", 5)): add(fx, pop(), wt(k, w), 0.5)
    add(fx, thud(), wt("catches", 2), 0.8); add(fx, thud(), wt("refuses", 5), 0.8)
    add(fx, chime(), wt("sealed", 3), 0.7); add(fx, chime(), wt("Passkey", 6), 0.7)
    raw = subprocess.run(["ffmpeg", "-loglevel", "error", "-i", "voice.mp3", "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True).stdout
    v = np.frombuffer(raw, np.float32).astype(np.float64); voice = np.zeros(n); add(voice, v, 0.3, 1.0)
    envv = np.convolve(np.abs(voice), np.ones(int(0.3 * SR)) / int(0.3 * SR), "same")
    duck = 1 - 0.6 * np.clip(envv / 0.04, 0, 1)
    fade = np.minimum(1, np.minimum(tt / 0.5, (DUR - tt) / 1.2))
    mix = voice + pad / np.abs(pad).max() * 0.045 * duck * fade + fx * 0.35
    mix /= np.abs(mix).max() / 0.95
    with wave.open("mix_raw.wav", "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((mix * 32767).astype(np.int16).tobytes())
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", "mix_raw.wav", "-af", "loudnorm=I=-14:TP=-1.5:LRA=11", "-ar", "44100", "mix.wav"], check=True)


if __name__ == "__main__":
    if "--still" in sys.argv:
        for a in sys.argv[sys.argv.index("--still") + 1:]: cv2.imwrite(f"post_{a}.jpg", frame(int(float(a) * FPS)), [cv2.IMWRITE_JPEG_QUALITY, 88])
        sys.exit()
    sound()
    out = sys.argv[sys.argv.index("--video") + 1]
    p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                          "-i", "mix.wav", "-c:v", "libx264", "-preset", "veryfast", "-crf", "19", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k",
                          "-shortest", "-movflags", "+faststart", out], stdin=subprocess.PIPE)
    for f in range(N):
        p.stdin.write(frame(f).tobytes())
    p.stdin.close(); p.wait(); print("done", out)
