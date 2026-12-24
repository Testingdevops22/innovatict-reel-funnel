#!/usr/bin/env python3
"""Demo explainer reel: 'Kya koi already aapke tenant mein hai?' (flat 2D, cairo -> ffmpeg).
Built with the explainer-reel skills; helpers reused from the IAM reel kit."""
import json, math, subprocess, sys
import cairocffi as cairo
exec(open("kit_head.py").read())          # palette, timing, easing, shapes, people, props, BG
exec(open("kit_props.py").read())         # cctv, door, laptop

TERMS = {2: "Sign-in logs", 3: "Inbox forwarding rule", 4: "App consent", 5: "Global Admin role", 6: "Naya MFA method"}
CHECKS = ["Sign-in logs", "Forwarding rules", "App consents", "Admin roles", "MFA methods"]
HIGHLIGHT = {"tenant", "pandrah", "minute", "paanch", "nishaan", "sign-in", "logs.", "inbox", "forwarding", "rule.", "app",
             "consent.", "global", "admin", "role.", "mfa", "method.", "entra", "exchange", "follow", "khatra.", "otp",
             "duplicate", "chaabi", "register.", "anjaan"}


def envelope(c, x, y, s=1.0, k="white", ang=0.0):
    c.save(); c.translate(x, y); c.rotate(ang); c.scale(s, s)
    rrect(c, -50, -34, 100, 68, 8); shape(c, k, 5)
    c.move_to(-50, -32); c.line_to(0, 6); c.line_to(50, -32); col(c, "ink"); c.set_line_width(5); c.stroke(); c.restore()


def house(c, x, ground, w=360, h=300, k="pink", label=None, intruder=0.0):
    c.move_to(x - w / 2 - 30, ground - h); c.line_to(x, ground - h - 160); c.line_to(x + w / 2 + 30, ground - h); c.close_path(); shape(c, "red", 6)
    rrect(c, x - w / 2, ground - h, w, h, 6); shape(c, k, 6)
    rrect(c, x - 40, ground - 150, 80, 150, 6); shape(c, "brown", 6)
    rrect(c, x + 60, ground - h + 50, 100, 90, 6); shape(c, "yel" if intruder > 0 else "lblue", 5)
    if intruder > 0:   # shadow in the window
        c.save(); rrect(c, x + 60, ground - h + 50, 100, 90, 6); c.clip()
        c.arc(x + 110, ground - h + 95, 22 * intruder, 0, 2 * math.pi); col(c, "ink"); c.fill()
        rrect(c, x + 80, ground - h + 115, 60, 40, 14); c.fill(); c.restore()
    if label: pill(c, label, x, ground - h - 205, 30, "white", padx=20, pady=10, lw=5)


def suitcase(c, x, y, s=1.0):
    c.save(); c.translate(x, y); c.scale(s, s)
    rrect(c, -55, -80, 110, 80, 10); shape(c, "orange", 6); rrect(c, -20, -100, 40, 24, 8); shape(c, None, 6); c.restore()


# ---------- top panel: the 5-check list ----------
def panel(c, t, slide):
    if slide <= 0: return
    c.save(); c.translate(0, (1 - eo(slide)) * -700)
    rrect(c, 60, 215, 960, 590, 46); shape(c, "ink", 0)
    rrect(c, 86, 241, 908, 538, 26); shape(c, "blue", 0)
    text(c, "15-MIN TENANT CHECK", 540, 300, 44, "yel")
    allok = t > wt("Paanch", 7)
    for i, name in enumerate(CHECKS):
        t0 = yeh_hai(i + 2)
        y = 380 + i * 82
        if t < t0 - 0.3:
            rrect(c, 150, y - 30, 780, 62, 16); col(c, "white", 0.12); c.fill()
            text(c, f"{i + 1}", 190, y + 2, 34, "white", a=0.4); continue
        p = eback(prog(t, t0 - 0.3, 0.35))
        c.save(); c.translate(540, y); c.scale(p, p)
        rrect(c, -390, -30, 780, 62, 16); shape(c, "white", 5)
        text(c, f"{i + 1}", -350, 2, 34, "red"); text(c, name, -300, 2, 36, "ink", "Bold", "l")
        c.restore()
        if allok:
            tick(c, 880, y, 0.62 * eback(prog(t, wt("Paanch", 7) + i * 0.12, 0.3)))
        elif t > t0 + 0.4:
            c.save(); c.translate(880, y); c.scale(0.62, 0.62); c.arc(0, 0, 40, 0, 2 * math.pi); shape(c, "yel", 6)
            text(c, "!", 0, 3, 52, "ink"); c.restore()
    c.restore()


# ---------- scenes ----------
def sc_hook(c, t, b):
    ground_line(c, GROUND)
    rrect(c, 140, 1240, 800, 40, 10); shape(c, "brown", 6)
    for x in (200, 880): c.rectangle(x - 15, 1280, 30, 160); shape(c, "brown", 6)
    laptop(c, 380, 1235, 0.95, ["admin.microsoft.com", "Users: 250  OK"], ok=0)
    peek = eo(prog(t, wt("ghusa", 0) - 0.2, 0.5))
    person(c, 790, GROUND + 20 + (1 - peek) * 200, 0.72, shirt="ink", mask=True, mood="smirk", face=-1, arm="out")
    if t > wt("Pandrah", 0):
        p = eback(prog(t, wt("Pandrah", 0), 0.35)); secs = max(0, 15 * 60 - int((t - wt("Pandrah", 0)) * 40))
        c.save(); c.translate(820, 930); c.scale(p, p); c.arc(0, 0, 95, 0, 2 * math.pi); shape(c, "yel", 7)
        text(c, f"{secs // 60:02d}:{secs % 60:02d}", 0, 4, 46, "ink"); c.restore()


def sc_house(c, t, b):
    ground_line(c, GROUND)
    house(c, 650, GROUND, label="Mera ghar", intruder=eo(prog(t, wt("Lekin", 1), 0.5)))
    walk = eo(prog(t, b["start"], 1.4))
    person(c, 120 + walk * 220, GROUND + 20, 0.62, shirt="blue", mood="o" if t > wt("Lekin", 1) else "smile", arm="hold",
           prop=lambda cc, hx, hy: suitcase(cc, hx + 40, hy + 110, 1.6))
    if t > wt("Kaise", 1):
        bubble(c, 330, 960, 1, "Kaun hai andar?", eback(prog(t, wt("Kaise", 1), 0.3)), 40, "yel", tail=-1)


def sc_register(c, t, b):
    ground_line(c, GROUND)
    guard_booth(c, 150, GROUND)
    register_book(c, 620, 1180, 1.05, int(clamp((t - b["start"]) / 1.2) * 8))
    t0 = wt("teen", 2)
    if t > t0:
        p = eback(prog(t, t0, 0.35)); c.save(); c.translate(620, 1390); c.scale(p, p)
        rrect(c, -300, -40, 600, 80, 16); shape(c, "red", 6); text(c, "03:00 AM  ·  ??? desh", 0, 2, 40, "white"); c.restore()


def sc_letters(c, t, b):
    ground_line(c, GROUND)
    house(c, 230, GROUND, 300, 260, "lblue", "Aapka inbox")
    house(c, 850, GROUND, 260, 240, "grey", "???")
    t0 = wt("chupke", 3)
    for i in range(4):
        p = prog(t, t0 + i * 0.45, 1.1)
        if p <= 0 or p >= 1: continue
        x = 300 + (780 - 300) * p; y = 1060 - math.sin(math.pi * p) * 260
        envelope(c, x, y, 0.9, "white", ang=(p - 0.5) * 0.8)


def sc_dupkey(c, t, b):
    ground_line(c, GROUND)
    key(c, 300, 1100, 3.2, "yel")
    t0 = wt("duplicate", 4)
    if t > t0: key(c, 300 + 380 * eo(prog(t, t0, 0.6)), 1100, 3.2, "orange")
    t1 = wt("password", 4)
    if t > t1:
        p = eback(prog(t, t1, 0.3)); c.save(); c.translate(540, 1330); c.scale(p, p)
        pill(c, "Password reset ho gaya", 0, 0, 36, "white"); c.restore()
        t2 = wt("chalti", 4)
        if t > t2: tick(c, 860, 1330, 0.9 * eback(prog(t, t2, 0.3)), "red")


def sc_master(c, t, b):
    ground_line(c, GROUND)
    rrect(c, 230, 930, 620, 470, 24); shape(c, "white", 6)
    text(c, "GLOBAL ADMINS", 540, 985, 40, "ink")
    names = ["Priyanshu (aap)", "IT Admin", "svc-backup-2"]
    for i, n in enumerate(names):
        y = 1070 + i * 95; isnew = i == 2
        if isnew and t < wt("naya", 5): continue
        sc = eback(prog(t, wt("naya", 5), 0.3)) if isnew else 1
        c.save(); c.translate(540, y); c.scale(sc, sc)
        rrect(c, -260, -36, 520, 72, 14); shape(c, "red" if isnew else (0.95, 0.95, 0.96), 5)
        key(c, -200, 0, 0.9, "yel"); text(c, n, -140, 2, 34, "white" if isnew else "ink", "Bold", "l"); c.restore()
    if t > wt("khatra", 5): pill(c, "NAYA?!", 870, 1250, 40, "yel", scale=eback(prog(t, wt("khatra", 5), 0.3)))


def sc_otp(c, t, b):
    ground_line(c, GROUND)
    phone(c, 300, 1150, 1.5, "Aapka", "------")
    t0 = wt("OTP", 6)
    if t > t0:
        p = eback(prog(t, t0 + 0.3, 0.4))
        c.save(); c.translate(780, 1150); c.scale(p, p); phone(c, 0, 0, 1.5, "Kisi aur ka", "482193"); c.restore()
        person(c, 930, GROUND + 20, 0.5, shirt="ink", mask=True, mood="smirk", face=-1)
        for i in range(3):
            q = prog(t, t0 + i * 0.25, 0.8)
            if 0 < q < 1:
                c.arc(540, 1080, 60 + q * 80, -0.6, 0.6); col(c, "red", 1 - q); c.set_line_width(8); c.stroke()


def sc_payoff(c, t, b):
    ground_line(c, GROUND)
    person(c, 540, GROUND + 20, 0.66, shirt="blue", mood="smile", arm="up")
    if t > wt("Entra", 7):
        pill(c, "Entra admin center", 300, 980, 36, "white", scale=eback(prog(t, wt("Entra", 7), 0.3)))
    if t > wt("Exchange", 7):
        pill(c, "Exchange admin center", 780, 1080, 36, "white", scale=eback(prog(t, wt("Exchange", 7), 0.3)))


def sc_cta(c, t, b):
    p = eback(prog(t, b["start"], 0.5))
    c.save(); c.translate(540, 1080); c.scale(p, p)
    rrect(c, -420, -330, 840, 660, 50); shape(c, "white", 7)
    c.arc(0, -170, 90, 0, 2 * math.pi); shape(c, "ink", 6); text(c, "iT", 0, -170, 70, "yel")
    text(c, "InnovaticT", 0, -30, 72, "ink"); text(c, "@innovatict_technologies", 0, 40, 30, "blue", "SemiBold")
    press = wt("follow", 8); done = t > press + 0.25
    rrect(c, -230, 120, 460, 110, 55); shape(c, "grn" if done else "red", 6)
    text(c, "Following" if done else "Follow", 0, 176, 48, "white")
    c.restore()
    if t > wt("Comment", 8):
        bubble(c, 540, 650, 1, "Last check kab kiya?", eback(prog(t, wt("Comment", 8), 0.35)), 40, "yel", tail=1)


SCENES = [sc_hook, sc_house, sc_register, sc_letters, sc_dupkey, sc_master, sc_otp, sc_payoff, sc_cta]


def caption_chunks():
    chunks, cur = [], []
    for i, w in enumerate(WORDS):
        cur.append(w); nxt = WORDS[i + 1] if i + 1 < len(WORDS) else None
        if len(cur) >= 4 or w["word"][-1] in ".?!,:" or not nxt or nxt["line"] != w["line"] or nxt["start"] - w["end"] > 0.25:
            chunks.append(cur); cur = []
    return [(ch[0]["start"], min(chunks[i + 1][0]["start"] if i + 1 < len(chunks) else ch[-1]["end"] + 0.4, ch[-1]["end"] + 0.35), ch)
            for i, ch in enumerate(chunks)]


CAPS = caption_chunks()


def draw_caption(c, t):
    for s, e, ch in CAPS:
        if s <= t < e:
            size = 54; words = [w["word"] for w in ch]
            sp = text_w(c, " ", size, "Bold"); ws = [text_w(c, x, size, "Bold") for x in words]
            tw = sum(ws) + sp * (len(ws) - 1); sc = min(1.0, 940 / (tw + 68)) * (0.88 + 0.12 * eo(prog(t, s, 0.09)))
            c.save(); c.translate(540, 1600); c.scale(sc, sc)
            rrect(c, -tw / 2 - 34, -50, tw + 68, 100, 26); col(c, "white"); c.fill_preserve(); col(c, "ink"); c.set_line_width(5); c.stroke()
            rrect(c, -tw / 2 - 34, -50, 18, 100, 9); col(c, "red"); c.fill()
            x = -tw / 2
            for w, wd in zip(words, ws):
                k = "red" if w.lower().strip("?!,:") in HIGHLIGHT or w.lower() in HIGHLIGHT else "ink"
                text(c, w, x, 2, size, k, "Bold", "l"); x += wd + sp
            c.restore(); return


def draw_title(c, t):
    out = eo(prog(t, B[1]["start"] + 0.6, 0.4))
    if out >= 1: return
    c.save(); c.translate(0, -out * 600)
    text(c, "Koi already", 90, 330, 110, "ink", "ExtraBold", "l")
    text(c, "andar hai?", 90, 460, 110, "red", "ExtraBold", "l")
    text(c, "5 checks · 15 minute", 90, 580, 56, "blue", "ExtraBold", "l")
    c.restore()


def frame(t):
    s = cairo.ImageSurface(cairo.FORMAT_RGB24, W, H); c = cairo.Context(s)
    c.set_source_surface(BG); c.paint()
    bi = max(i for i, b in enumerate(B) if b["start"] <= t) if t >= 0 else 0
    b = B[bi]
    sl = eo(prog(t, b["start"], 0.28)) if bi > 0 else 1.0
    c.save(); c.translate((1 - sl) * W * 0.6, 0); SCENES[bi](c, t, b); c.restore()
    if bi < 8: panel(c, t, prog(t, B[1]["start"] + 0.8, 0.6))
    if bi <= 1: draw_title(c, t)
    if bi in TERMS:
        tt = yeh_hai(bi)
        if t > tt: pill(c, TERMS[bi], 540, 875, 52, "yel", scale=eback(prog(t, tt, 0.35)))
    draw_caption(c, t)
    return s


def build_events():
    for i, b in enumerate(B):
        if i: ev(b["start"], "whoosh")
    for i in TERMS: ev(yeh_hai(i), "ding"); ev(yeh_hai(i) - 0.3, "pop")
    ev(wt("ghusa", 0), "buzz"); ev(wt("Pandrah", 0), "tick"); ev(wt("Lekin", 1), "buzz"); ev(wt("teen", 2), "buzz")
    ev(wt("chupke", 3), "whoosh"); ev(wt("duplicate", 4), "pop"); ev(wt("chalti", 4), "buzz"); ev(wt("naya", 5), "buzz")
    ev(wt("OTP", 6) + 0.3, "buzz"); ev(wt("Paanch", 7), "levelup"); ev(wt("Comment", 8), "pop"); ev(wt("follow", 8) + 0.25, "click")
    EVENTS.sort(key=lambda e: e["t"]); json.dump(EVENTS, open("events.json", "w"), indent=0)


if __name__ == "__main__":
    build_events()
    if "--still" in sys.argv:
        for a in sys.argv[sys.argv.index("--still") + 1:]: frame(float(a)).write_to_png(f"still_{a}.png")
        sys.exit()
    out = sys.argv[sys.argv.index("--video") + 1]; nfr = int(DUR * FPS)
    p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "bgra", "-s", f"{W}x{H}", "-r", str(FPS),
                          "-i", "-", "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-pix_fmt", "yuv420p", out], stdin=subprocess.PIPE)
    for f in range(nfr):
        p.stdin.write(bytes(frame(f / FPS).get_data()))
        if f % 300 == 0: print(f"{f}/{nfr}", flush=True)
    p.stdin.close(); p.wait(); print("done", out)
