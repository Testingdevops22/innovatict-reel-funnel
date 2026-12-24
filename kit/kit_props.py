
# ---------- IAM reel: extra props ----------
def cctv(c, x, y, s=1.0, rec=False):
    c.save(); c.translate(x, y); c.scale(s, s)
    c.move_to(0, 0); c.line_to(0, 60); col(c, "ink"); c.set_line_width(10); c.stroke()
    c.save(); c.rotate(0.35); rrect(c, -20, -12, 150, 56, 14); shape(c, "white", 6)
    c.arc(115, 16, 14, 0, 2 * math.pi); shape(c, "red" if rec else "grey", 5); c.restore()
    if rec: text(c, "REC", 170, 110, 30, "red")
    c.restore()


def door(c, x, y, w, h, k, label):
    rrect(c, x - w / 2, y - h, w, h, 12); shape(c, k, 6)
    c.arc(x + w / 2 - 28, y - h / 2, 9, 0, 2 * math.pi); shape(c, "ink", 0)
    pill(c, label, x, y - h - 40, 30, "white", padx=20, pady=10, lw=5)


def laptop(c, x, y, s, lines, ok=0.0):
    c.save(); c.translate(x, y); c.scale(s, s)
    rrect(c, -230, -300, 460, 290, 22); shape(c, "ink", 6); rrect(c, -205, -278, 410, 245, 10); shape(c, "white", 0)
    rrect(c, -270, -12, 540, 34, 12); shape(c, "grey", 6)
    for i, ln in enumerate(lines):
        rrect(c, -170, -250 + i * 62, 340, 46, 8); shape(c, (0.95, 0.95, 0.96), 3)
        text(c, ln, -155, -227 + i * 62, 26, "ink", "SemiBold", "l")
    if ok > 0:
        c.save(); c.translate(0, -90); c.scale(eback(ok), eback(ok)); pill(c, "Welcome back!", 0, 0, 30, "grn", "white"); c.restore()
    c.restore()


# ---------- diagram ----------
NODES = [("AuthN", 1), ("MFA", 2), ("AuthZ", 3), ("Least priv.", 4), ("Audit", 5), ("JML", 6), ("PIM", 7)]
HUB = (540, 505)

