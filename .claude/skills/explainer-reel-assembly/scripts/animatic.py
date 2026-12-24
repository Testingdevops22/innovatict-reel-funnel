#!/usr/bin/env python3
"""Fast animatic / draft render with ffmpeg only (no Remotion needed).

Per beat: its still (beats[i].image, or a cream placeholder card with the scene
text) with a slow push-in, concept pill + money pill + running total + level
HUD popped in as ASS overlays, captions burned on top, voice + music mixed.

Usage:
  python3 animatic.py beats.json -o draft.mp4 [--captions captions.ass]
       [--voice voice.mp3] [--music bed.mp3] [--cover cover.png] [--fps 30]

Use it to check timing and story before the full Remotion/HyperFrames build,
or as the final video for quick-turn reels.
"""
import argparse, json, os, shutil, subprocess, tempfile
from PIL import Image, ImageDraw, ImageFont

W, H = 1080, 1920
FONTS = ["~/Library/Fonts/Poppins-SemiBold.ttf", "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"]


def run(cmd):
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode:
        raise SystemExit("ffmpeg failed:\n" + r.stderr[-2000:])


def placeholder(text, path):
    img = Image.new("RGB", (W, H), (246, 238, 223)); d = ImageDraw.Draw(img)
    fp = next((os.path.expanduser(p) for p in FONTS if os.path.exists(os.path.expanduser(p))), None)
    f = ImageFont.truetype(fp, 52) if fp else ImageFont.load_default(52)
    words, lines, cur = (text or "scene").split(), [], ""
    for w in words:
        if d.textlength(cur + " " + w, font=f) > W - 200:
            lines.append(cur); cur = w
        else:
            cur = (cur + " " + w).strip()
    lines.append(cur)
    d.rounded_rectangle((70, 640, W - 70, 1240), 40, outline=(30, 42, 74), width=6)
    y = 940 - len(lines) * 35
    for ln in lines:
        d.text((W // 2, y), ln, font=f, fill=(30, 42, 74), anchor="ma"); y += 70
    img.save(path)


def ts(t):
    return f"{int(t // 3600)}:{int(t % 3600 // 60):02d}:{t % 60:05.2f}"


def overlays_ass(data):
    pill = lambda name, size, fg, box: (
        f"Style: {name},Poppins ExtraBold,{size},{fg},{fg},{box},&H00000000,-1,0,0,0,100,100,0,0,3,20,0,8,60,60,0,1")
    head = f"""[Script Info]
ScriptType: v4.00+
PlayResX: {W}
PlayResY: {H}
ScaledBorderAndShadow: yes

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
{pill('Label', 70, '&H004A2A1E', '&H0042C3F5')}
{pill('Money', 58, '&H00FFFFFF', '&H006B9E2E')}
{pill('Total', 44, '&H00FFFFFF', '&H004A2A1E')}
{pill('Hud', 44, '&H00FFFFFF', '&H004A2A1E')}

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
    ev, total, beats = [], None, data["beats"]
    pop = r"{\fscx60\fscy60\t(0,120,\fscx100\fscy100)}"
    for i, b in enumerate(beats):
        s, e = float(b["start"]), float(b["end"])
        lab_t = s + max(0.0, (e - s) * 0.55)  # term is named near the end of the beat
        if b.get("label"):
            ev.append(f"Dialogue: 1,{ts(lab_t)},{ts(e)},Label,,0,0,0,,{{\\pos(540,520)\\an5}}{pop}{b['label']}")
        n = b.get("numbers") or {}
        if n.get("pill"):
            ev.append(f"Dialogue: 1,{ts(s + 0.3)},{ts(e)},Money,,0,0,0,,{{\\pos(540,660)\\an5}}{pop}{n['pill']}")
        if n.get("total"):
            total = n["total"]
        if total:
            ev.append(f"Dialogue: 1,{ts(s)},{ts(e)},Total,,0,0,0,,{{\\pos(1020,120)\\an9}}Total {total}")
        if b.get("level"):
            ev.append(f"Dialogue: 1,{ts(s)},{ts(e)},Hud,,0,0,0,,{{\\pos(60,120)\\an7}}{b['level']}")
    return head + "\n".join(ev) + "\n"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("beats"); ap.add_argument("-o", "--out", default="draft.mp4")
    ap.add_argument("--captions"); ap.add_argument("--voice"); ap.add_argument("--music")
    ap.add_argument("--cover"); ap.add_argument("--fps", type=int, default=30)
    a = ap.parse_args()
    base = os.path.dirname(os.path.abspath(a.beats))
    data = json.load(open(a.beats, encoding="utf-8"))
    tmp = tempfile.mkdtemp(prefix="animatic_")
    segs = []
    beats = data["beats"]
    for i, b in enumerate(beats):
        dur = float(b["end"]) - float(b["start"])
        if i == 0 and a.cover:
            img = a.cover  # beat 1 opens on the cover art
        else:
            img = b.get("image")
            img = os.path.join(base, img) if img and not os.path.isabs(img) else img
            if not img or not os.path.exists(img):
                img = os.path.join(tmp, f"ph{i:02d}.png"); placeholder(b.get("scene") or b["line"], img)
        frames = max(1, round(dur * a.fps))
        seg = os.path.join(tmp, f"s{i:02d}.mp4")
        z = f"zoompan=z='1+0.06*on/{frames}':x='iw/2-iw/zoom/2':y='ih/2-ih/zoom/2':d={frames}:s={W}x{H}:fps={a.fps}"
        run(["ffmpeg", "-y", "-loglevel", "error", "-loop", "1", "-i", img, "-vf",
             f"scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},{z},format=yuv420p",
             "-frames:v", str(frames), "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", seg])
        segs.append(seg)
    lst = os.path.join(tmp, "list.txt")
    open(lst, "w").write("".join(f"file '{s}'\n" for s in segs))
    joined = os.path.join(tmp, "joined.mp4")
    run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", lst, "-c", "copy", joined])

    ov = os.path.join(tmp, "overlays.ass"); open(ov, "w", encoding="utf-8").write(overlays_ass(data))
    vf = f"subtitles='{ov}'"
    if a.captions:
        vf += f",subtitles='{os.path.abspath(a.captions)}'"
    cmd = ["ffmpeg", "-y", "-loglevel", "error", "-i", joined]
    if a.voice:
        cmd += ["-i", a.voice]
    if a.music:
        cmd += ["-stream_loop", "-1", "-i", a.music]
    if a.voice and a.music:
        cmd += ["-filter_complex",
                f"[0:v]{vf}[v];[2:a]volume=0.12[m];[1:a][m]amix=inputs=2:duration=first:normalize=0[a]",
                "-map", "[v]", "-map", "[a]"]
    elif a.voice or a.music:
        cmd += ["-vf", vf, "-map", "0:v", "-map", "1:a"]
    else:
        cmd += ["-vf", vf]
    cmd += ["-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-pix_fmt", "yuv420p",
            "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", a.out]
    run(cmd)
    shutil.rmtree(tmp, ignore_errors=True)
    print(f"wrote {a.out}")


if __name__ == "__main__":
    main()
