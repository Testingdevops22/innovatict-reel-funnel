#!/usr/bin/env python3
"""Synth a quiet lo-fi bed + SFX from events.json, mix under the voice -> mix.wav (-14 LUFS)."""
import json, subprocess, wave
import numpy as np

SR = 44100
T = json.load(open("timing.json")); DUR = T["duration"]; N = int(DUR * SR)
rng = np.random.default_rng(7)


def env(n, a=0.005, d=0.3):
    t = np.arange(n) / SR
    return np.minimum(1, t / a) * np.exp(-t / d)


def tone(f, dur, d=0.3, a=0.005, harm=(1, 0.3, 0.1)):
    n = int(dur * SR); t = np.arange(n) / SR
    y = sum(h * np.sin(2 * np.pi * f * (k + 1) * t) for k, h in enumerate(harm))
    return y * env(n, a, d)


def add(buf, sig, t, g=1.0):
    i = int(t * SR)
    if i >= len(buf): return
    j = min(len(buf), i + len(sig)); buf[i:j] += sig[: j - i] * g


# ---- music bed: 96 BPM, Cmaj7 Am7 Fmaj7 G6, soft keys + kick + shaker ----
bpm = 96; beat = 60 / bpm; music = np.zeros(N)
chords = [[261.6, 329.6, 392.0, 493.9], [220.0, 261.6, 329.6, 392.0], [174.6, 220.0, 261.6, 329.6], [196.0, 246.9, 293.7, 329.6]]
bass = [65.4, 55.0, 43.7, 49.0]
bar = 0; t = 0.0
while t < DUR:
    ch = chords[bar % 4]
    for k in range(4):  # beats in bar
        tb = t + k * beat
        for i, f in enumerate(ch):  # strum
            add(music, tone(f, 1.2, 0.5, 0.01, (1, 0.15)), tb + i * 0.012 + (0.5 * beat if k % 2 else 0), 0.05)
        add(music, tone(bass[bar % 4], 0.6, 0.35, 0.01, (1, 0.4)), tb, 0.16)
        kick = np.sin(2 * np.pi * np.cumsum(np.linspace(110, 45, int(0.18 * SR))) / SR) * env(int(0.18 * SR), 0.002, 0.08)
        if k in (0, 2): add(music, kick, tb, 0.35)
        sh = rng.standard_normal(int(0.05 * SR)) * env(int(0.05 * SR), 0.001, 0.015)
        add(music, np.diff(sh, prepend=0), tb + beat / 2, 0.12)
        if k in (1, 3): add(music, rng.standard_normal(int(0.12 * SR)) * env(int(0.12 * SR), 0.001, 0.04), tb, 0.05)
    t += 4 * beat; bar += 1
fade = np.ones(N); fl = int(1.5 * SR); fade[-fl:] = np.linspace(1, 0, fl); fade[: int(0.3 * SR)] = np.linspace(0, 1, int(0.3 * SR))
music *= fade


# ---- SFX ----
def sfx(kind):
    if kind == "pop":
        n = int(0.09 * SR); f = np.linspace(900, 300, n)
        return np.sin(2 * np.pi * np.cumsum(f) / SR) * env(n, 0.001, 0.03) * 0.8
    if kind == "ding":
        a = tone(1568, 0.7, 0.25, 0.001, (1, 0.5, 0.2)); b = np.pad(tone(2093, 0.6, 0.22, 0.001, (1, 0.3)), (int(0.07 * SR), 0))
        m = min(len(a), len(b)); return a[:m] * 0.35 + b[:m] * 0.3
        return tone(1568, 0.7, 0.25, 0.001, (1, 0.5, 0.2))[:int(0.7 * SR) - 0] * 0.35 + np.pad(tone(2093, 0.6, 0.22, 0.001, (1, 0.3)), (int(0.07 * SR), 0))[:int(0.7 * SR)] * 0.3
    if kind == "whoosh":
        n = int(0.32 * SR); x = rng.standard_normal(n); y = np.zeros(n); a = 0.0
        cut = np.linspace(0.02, 0.35, n)
        for i in range(n): a += cut[i] * (x[i] - a); y[i] = a
        return y * np.sin(np.linspace(0, np.pi, n)) * 0.5
    if kind == "scribble":
        n = int(0.35 * SR); x = rng.standard_normal(n) * (0.5 + 0.5 * np.sin(np.arange(n) / SR * 2 * np.pi * 14))
        return np.diff(x, prepend=0) * env(n, 0.01, 0.2) * 0.08
    if kind == "tick":
        n = int(0.03 * SR); return np.sin(2 * np.pi * 2400 * np.arange(n) / SR) * env(n, 0.0005, 0.008) * 0.6
    if kind == "buzz":
        n = int(0.32 * SR); t = np.arange(n) / SR
        return np.sign(np.sin(2 * np.pi * 110 * t)) * env(n, 0.005, 0.25) * 0.18
    if kind == "levelup":
        out = np.zeros(int(0.8 * SR))
        for i, f in enumerate((523.3, 659.3, 784.0)):
            s = tone(f, 0.5, 0.2, 0.002, (1, 0.4, 0.2)); o = int(i * 0.09 * SR); out[o:o + len(s)] += s * 0.35
        return out
    if kind == "click":
        n = int(0.04 * SR); return rng.standard_normal(n) * env(n, 0.0005, 0.006) * 0.6
    return np.zeros(1)


fx = np.zeros(N)
for e in json.load(open("events.json")):
    add(fx, sfx(e["sfx"]), e["t"])

# ---- voice ----
raw = subprocess.run(["ffmpeg", "-loglevel", "error", "-i", "voice.mp3", "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"],
                     capture_output=True).stdout
voice = np.frombuffer(raw, dtype=np.float32).astype(np.float64)
vbuf = np.zeros(N); add(vbuf, voice, 0.4)

# duck music under voice
venv = np.convolve(np.abs(vbuf), np.ones(int(0.25 * SR)) / int(0.25 * SR), mode="same")
duck = 1 - 0.65 * np.clip(venv / (venv.max() * 0.25 + 1e-9), 0, 1)
mix = vbuf * 1.0 + music * 0.3 * duck + fx * 0.45
mix = np.clip(mix / (np.max(np.abs(mix)) + 1e-9) * 0.89, -1, 1)
with wave.open("mix_raw.wav", "wb") as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((mix * 32767).astype(np.int16).tobytes())
subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", "mix_raw.wav", "-af", "loudnorm=I=-14:TP=-1.5:LRA=11",
                "-ar", "48000", "-ac", "2", "mix.wav"], check=True)
print("wrote mix.wav", round(DUR, 2), "s")
