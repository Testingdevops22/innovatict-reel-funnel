---
name: shorts-2d-explainer
description: Make an English YouTube Short in the viral 'toy-desk explainer' format (myth-bust hook, invisible made visible, one rule per camera move, proof number ending) as flat 2D animation with cairo. No Blender. Use for 'make a YouTube short', 'English short', 'daily YouTube short'.
---
> **Daily pipeline override (test week):** when run from `/daily-run`, Shorts are 20-30 s (55-75 words), the hook callout shows from 0.0 s, and the last line loops back into line 1.


# 2D toy-desk YouTube Short (English only)

Reverse-engineered from "which way should router antennas point" (3.2M views in 6 days on a 47K channel); see `format_card_router_antennas.md`.
YouTube = **English**. Instagram = Hinglish (desi-analogy reel skills). Topic comes from `virality-decoder`.

## 1. Script: 35–45 s, 95–120 words, one beat per line in `lines.txt`
1. **Myth-bust hook aimed at the viewer** in line 1 ("Your password isn't what protects you…"). No intro, no name.
2. **Make the invisible thing physical**: a key that gets copied, a puzzle cube, a signal ring.
3. **2–4 steps**, each one short sentence = one camera move. Number them in the visuals (1, 2, 3).
4. **Proof**: one named-source number, checked on the source page; put the link in the description.
5. **Stop on the payoff**: no "follow" in the voice; that helps it loop.
Add ElevenLabs v4 emotion tags in square brackets where they help: `[curious]`, `[serious]`, `[whispers]`, `[excited]`. Tags are not spoken and are dropped from captions.

## 2. Voice: ElevenLabs only (never a free or local voice)
`python3 scripts/voice_elevenlabs.py kit_short/ --lang en`: model `eleven_v4`, narrator Wade `7vpHuImRrAohCnXor07P`. Writes voice.mp3, words.json, timing.json with exact word times.

## 3. Visuals (`templates/render2d.py`)
- One wide **world** drawn in world coordinates (desk at y = 1400, props spaced along x), and a 2D **camera** = `SHOTS` list of (time, (x, y, zoom)). Whip pans at beat changes get horizontal motion blur.
- Props are "soft toy" blocks: `soft()` = drop shadow + body + top highlight + bottom shade; `floor_shadow()` under every object. Pastel palette: blue wall gradient, wood desk.
- Animate every prop from word times: `wt("word", line)`. One hero object per beat; numbered steps appear as 1-2-3 badges.
- Overlays come from `templates/post.py`: 3-word captions with dark backing at y 1520 (keywords in gold), one ≤5-word callout pill per beat at y 330, and a count-up stat card at the end.
- QA: `python3 render2d.py --still 2 9 16 24 31 38`, look at every still, fix overlaps, then `--video`. About 0.5 s per frame on CPU, so 6–10 min per Short.

## 4. Sound
Voice + very quiet ducked pad + a whoosh on each cut + pop/chime/thud on key events; loudnorm to -14 LUFS (`post.sound()`).

## 5. Publish
`post.json` item with `"platform": "youtube"`, `"title"` (the searched question, ≤ 60 chars), description (2 lines + source link + #shorts #microsoft365), `made_with_ai: false` (animation is not realistic). Scheduled automatically by `scripts/publish_ihateposting.py` into the YouTube slots in `schedule.json`.
