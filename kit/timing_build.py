import json, re, subprocess
SEG = [(0.46,4.34),(4.78,6.84),(7.08,8.35),(8.79,10.63),(11.09,11.73),(12.18,13.04),(13.48,15.25),(15.70,18.22),(18.61,19.82),
(20.14,24.03),(24.37,26.00),(26.36,31.07),(31.40,32.67),(32.97,34.98),(35.38,37.67),(38.01,39.51),(39.86,43.31),(43.60,45.25),
(45.60,47.09),(47.41,50.95),(51.31,52.83),(53.14,53.79),(54.11,56.37)]
out = subprocess.run("ffmpeg -hide_banner -i voice.wav -af silencedetect=noise=-35dB:d=0.18 -f null -", shell=True, capture_output=True, text=True).stderr
ss = [float(x) for x in re.findall(r"silence_start: ([\d.]+)", out)]; se = [float(x) for x in re.findall(r"silence_end: ([\d.]+)", out)]
gaps = list(zip(ss, se))
lines = [l.strip() for l in open("lines.txt") if l.strip()]
sents = [(li, s.strip()) for li, l in enumerate(lines) for s in re.findall(r"[^.?!]+(?:\.\.\.|[.?!])?", l) if s.strip()]
assert len(sents) == len(SEG), (len(sents), len(SEG))
words, info = [], []
for (li, s), (a, b) in zip(sents, SEG):
    voiced, cur = [], a
    for g0, g1 in gaps:
        if a < g0 < b and g1 < b: voiced.append((cur, g0)); cur = g1
    voiced.append((cur, b)); tot = sum(y - x for x, y in voiced)
    ws = s.split(); wt = [len(w) + 1.5 for w in ws]; S = sum(wt); acc = 0.0
    def at(u):  # voiced-time u -> real time
        for x, y in voiced:
            if u <= y - x: return x + u
            u -= y - x
        return b
    for w, q in zip(ws, wt):
        d = tot * q / S
        words.append({"word": w, "start": round(at(acc), 3), "end": round(at(acc + d - 1e-4), 3), "line": li}); acc += d
    info.append({"line": li, "text": s, "start": a, "end": b})
beats = []
for li, l in enumerate(lines):
    sx = [x for x in info if x["line"] == li]
    beats.append({"id": f"b{li+1:02d}", "line": l, "start": sx[0]["start"], "end": sx[-1]["end"], "sentences": sx})
for i in range(len(beats) - 1): beats[i]["end"] = beats[i + 1]["start"]
beats[0]["start"] = 0.0; beats[-1]["end"] = 57.4
json.dump({"duration": 57.4, "beats": beats}, open("timing.json", "w"), indent=1, ensure_ascii=False)
json.dump(words, open("words.json", "w"), ensure_ascii=False)
for b in beats: print(b["id"], b["start"], b["end"], b["line"][:40])
