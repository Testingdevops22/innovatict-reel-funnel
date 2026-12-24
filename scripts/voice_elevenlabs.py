#!/usr/bin/env python3
"""Voice step (ElevenLabs only): lines.txt -> voice.mp3 + words.json + timing.json, using
text-to-speech WITH TIMESTAMPS so captions and cuts land on the exact word.
Emotion tags like [excited] or [whispers] in lines.txt are performed by eleven_v4 and
left out of the captions.
Env: ELEVENLABS_API_KEY (secret).
Usage: python3 scripts/voice_elevenlabs.py kit/ --lang hi     (Hinglish, Mayank)
       python3 scripts/voice_elevenlabs.py kit_short/ --lang en (English, Wade)"""
import base64, json, os, re, sys, urllib.request
from pathlib import Path

D = Path(sys.argv[1]); LANG = sys.argv[sys.argv.index("--lang") + 1] if "--lang" in sys.argv else "hi"
VOICES = {"hi": "39m7C2CL9vJqXNRnEBUD",   # Mayank - Energetic Hinglish Explainer
          "en": "7vpHuImRrAohCnXor07P"}   # Wade - Warm Documentary Narrator
VOICE = os.environ.get("ELEVEN_VOICE_ID") or VOICES[LANG]
MODEL = os.environ.get("ELEVEN_MODEL", "eleven_v4")
LEAD = 0.3 if LANG == "en" else 0.4

lines = [l.strip() for l in (D / "lines.txt").read_text().splitlines() if l.strip()]
text = " ".join(lines)
req = urllib.request.Request(
    f"https://api.elevenlabs.io/v1/text-to-speech/{VOICE}/with-timestamps",
    data=json.dumps({"text": text, "model_id": MODEL}).encode(),
    headers={"xi-api-key": os.environ["ELEVENLABS_API_KEY"], "Content-Type": "application/json"})
res = json.load(urllib.request.urlopen(req, timeout=300))
(D / "voice.mp3").write_bytes(base64.b64decode(res["audio_base64"]))
al = res["alignment"]; st, en = al["character_start_times_seconds"], al["character_end_times_seconds"]

tags = [(m.start(), m.end()) for m in re.finditer(r"\[[^\]]*\]", text)]
in_tag = lambda i: any(a <= i < b for a, b in tags)
ends, acc = [], 0
for l in lines: acc += len(l) + 1; ends.append(acc)
words = []
for m in re.finditer(r"\S+", text):
    a, b = m.start(), m.end() - 1
    if in_tag(a) or in_tag(b): continue                       # emotion tag, not spoken
    li = next(k for k, e in enumerate(ends) if a < e)
    words.append({"word": m.group(), "start": round(st[a] + LEAD, 3), "end": round(en[b] + LEAD, 3), "line": li})
(D / "words.json").write_text(json.dumps(words, ensure_ascii=False))
(D / "lines_clean.txt").write_text("\n".join(re.sub(r"\s*\[[^\]]*\]\s*", " ", l).strip() for l in lines) + "\n")

beats = []
for li, l in enumerate(lines):
    ws = [w for w in words if w["line"] == li]
    sents, cur = [], []
    for w in ws:
        cur.append(w)
        if re.search(r"[.?!]$", w["word"]):
            sents.append({"line": li, "text": " ".join(x["word"] for x in cur), "start": cur[0]["start"], "end": cur[-1]["end"]}); cur = []
    if cur: sents.append({"line": li, "text": " ".join(x["word"] for x in cur), "start": cur[0]["start"], "end": cur[-1]["end"]})
    beats.append({"id": f"b{li + 1:02d}", "line": l, "start": ws[0]["start"], "end": ws[-1]["end"], "sentences": sents})
for k in range(len(beats) - 1): beats[k]["end"] = beats[k + 1]["start"]
dur = round(words[-1]["end"] + 1.2, 2); beats[0]["start"] = 0.0; beats[-1]["end"] = dur
(D / "timing.json").write_text(json.dumps({"duration": dur, "beats": beats}, indent=1, ensure_ascii=False))
print(f"voice ok ({LANG}, {MODEL}): {dur}s, {len(words)} words, {len(beats)} beats")
