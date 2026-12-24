#!/usr/bin/env python3
"""beats.json -> captions.ass (1080x1920) in one of two house styles.

banner : white rounded box bottom-centre, navy bold text, highlight word red
stroke : white bold text, thick black outline, highlight word yellow

Timing: if --words is given (JSON list of {"word","start","end"} from ElevenLabs
alignment or whisper), chunks use real word times. Otherwise words are spread
over each beat's start..end in proportion to their length.

Usage:
  python3 make_captions.py beats.json -o captions.ass [--words words.json]
         [--style banner|stroke] [--max-words 4]
"""
import argparse, json, re, sys

W, H = 1080, 1920


def ts(t):
    t = max(0.0, t)
    h = int(t // 3600); m = int(t % 3600 // 60); s = t % 60
    return f"{h}:{m:02d}:{s:05.2f}"


def norm(w):
    return re.sub(r"[^\w₹%]", "", w.lower())


def header(style):
    if style == "banner":
        # BorderStyle 3 = opaque box behind text; OutlineColour = box colour
        st = ("Style: Cap,Poppins SemiBold,64,&H004A2A1E,&H004A2A1E,&H00FFFFFF,&H50000000,"
              "-1,0,0,0,100,100,0,0,3,18,0,2,80,80,300,1")
    else:
        st = ("Style: Cap,Poppins ExtraBold,76,&H00FFFFFF,&H00FFFFFF,&H00000000,&H64000000,"
              "-1,0,0,0,100,100,0,0,1,7,3,2,80,80,330,1")
    return f"""[Script Info]
ScriptType: v4.00+
PlayResX: {W}
PlayResY: {H}
WrapStyle: 2
ScaledBorderAndShadow: yes

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
{st}

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""


def estimate_words(beats):
    out = []
    for b in beats:
        words = b["line"].split()
        if not words:
            continue
        dur = float(b["end"]) - float(b["start"])
        weights = [len(w) + 2 for w in words]
        total = sum(weights); t = float(b["start"])
        for w, wt in zip(words, weights):
            d = dur * wt / total
            out.append({"word": w, "start": t, "end": t + d, "beat": b})
            t += d
    return out


def attach_beats(words, beats):
    for w in words:
        mid = (w["start"] + w["end"]) / 2
        w["beat"] = next((b for b in beats if b["start"] <= mid < b["end"]), beats[-1])
    return words


def chunk(words, max_words):
    chunks, cur = [], []
    for w in words:
        cur.append(w)
        end_punct = re.search(r"[.?!,:;]$", w["word"])
        if len(cur) >= max_words or end_punct or w is words[-1] or \
                (words.index(w) + 1 < len(words) and words[words.index(w) + 1]["beat"] is not w["beat"]):
            chunks.append(cur); cur = []
    if cur:
        chunks.append(cur)
    return chunks


def render(chunk_words, style):
    hl = {norm(h) for h in (chunk_words[0]["beat"].get("highlight") or [])}
    col = r"\c&H002F47E2&" if style == "banner" else r"\c&H0042C3F5&"
    base = r"\c&H004A2A1E&" if style == "banner" else r"\c&H00FFFFFF&"
    parts = []
    for w in chunk_words:
        txt = w["word"].replace("{", "(").replace("}", ")")
        parts.append("{" + col + "}" + txt + "{" + base + "}" if norm(w["word"]) in hl else txt)
    pop = r"{\fscx85\fscy85\t(0,90,\fscx100\fscy100)}"
    return pop + " ".join(parts)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("beats"); ap.add_argument("-o", "--out", default="captions.ass")
    ap.add_argument("--words"); ap.add_argument("--style")
    ap.add_argument("--max-words", type=int, default=4)
    a = ap.parse_args()
    data = json.load(open(a.beats, encoding="utf-8"))
    beats = data["beats"]
    style = a.style or data.get("caption_style", "banner")
    if a.words:
        words = attach_beats(json.load(open(a.words, encoding="utf-8")), beats)
    else:
        words = estimate_words(beats)
    if not words:
        sys.exit("no words found")
    lines = [header(style)]
    cs = chunk(words, a.max_words)
    for i, c in enumerate(cs):
        start = c[0]["start"]
        end = cs[i + 1][0]["start"] if i + 1 < len(cs) else c[-1]["end"]
        end = min(end, c[-1]["end"] + 0.4)
        lines.append(f"Dialogue: 0,{ts(start)},{ts(end)},Cap,,0,0,0,,{render(c, style)}")
    open(a.out, "w", encoding="utf-8").write("\n".join(lines) + "\n")
    print(f"wrote {a.out}: {len(cs)} caption chunks, style={style}, {words[-1]['end']:.1f}s")


if __name__ == "__main__":
    main()
