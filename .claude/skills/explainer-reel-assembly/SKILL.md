---
name: explainer-reel-assembly
description: Assemble a flat-2D Hinglish explainer reel from beats.json and scene stills: voiceover, word-timed captions with keyword highlight, concept/money pills, evolving diagram, SFX, music, 9:16 render and QA. Use for 'assemble/render/edit this explainer reel'.
---

# Explainer Reel Assembly

Last step of the family (reel-reverse-engineer → desi-analogy-script → flat-explainer-visuals → **this**). Input: an approved `beats.json`, `style.json`, scene stills and `cover.png`. Output: `final.mp4` (1080×1920, 30 fps), `cover.png`, `captions.srt`, posting caption.

Scripts in `scripts/` (Python 3 + Pillow + ffmpeg; tested):
| Script | Does |
|---|---|
| `make_cover.py beats.json -o cover.png [--hero img] [--style style.json] [--font ttf]` | Cover/title card: cream + diamond pattern, 2-line title |
| `make_captions.py beats.json -o captions.ass [--words words.json] [--style banner\|stroke]` | 2–4 word caption chunks, one keyword highlighted, pop-in |
| `animatic.py beats.json -o draft.mp4 --captions captions.ass --voice voice.mp3 --music bed.mp3 --cover cover.png` | Full draft render: push-in on stills, label/money pills, running total, level HUD, captions, audio mix |

Install Poppins on the Mac once (`brew install --cask font-poppins`) or pass `--font`; otherwise it falls back to a system bold font.

## Step 1: Voiceover first (it sets all timing)
- Default: Priyanshu's own cloned voice (the one his Views on Autopilot kit uses) or ElevenLabs `creative_generate_speech` with a Hindi/Hinglish male voice from `creative_list_voices`. Say which voice was used.
- Feed the script beat by beat; keep 150–165 wpm, a small pause (~0.25 s) between beats, energy up on each "Yeh hai…".
- Get **word timings**: ElevenLabs alignment, or run `whisper` / `faster-whisper --word_timestamps` on the MP3. Save as `words.json` = `[{"word","start","end"}]`.
- Rewrite each beat's `start`/`end` in `beats.json` from the real timings.

## Step 2: Captions
`python3 scripts/make_captions.py beats.json -o captions.ass --words words.json`
House style `banner` (white box, navy text, red keyword). `--style stroke` for white + yellow keyword with black outline. Also export an SRT for Instagram's own captions if wanted.

## Step 3: Pick the motion route

**Route 1: Animatic (minutes, ffmpeg only).** `scripts/animatic.py` gives a postable reel when the stills are strong: slow push-in per beat, pills, total, HUD, captions, audio. Use for quick turnarounds and always as the timing check before Route 2.

**Route 2: Code build (closest to the reference look).** Remotion or HyperFrames project driven by `beats.json`, with real character motion, the evolving blueprint diagram, counters and the follow card. Component spec and timing rules: `references/code-build.md`. Iterate by editing `beats.json`, not code.

**Route 3: Hero shots by video model.** For 1–3 beats that need real motion (crowd rushing, building zoom-out), animate the still with Kling/Seedance via Higgsfield or vidIQ `vidiq_generate_video` (image-to-video, 9:16, no text in prompt). Always quote credits and wait for his yes. Drop the clip into its beat; overlays stay in code.

## Step 4: Sound design
- Music bed: quirky lo-fi / light arcade, 90–110 BPM, ducked to ~12% under voice (the animatic does this). Royalty-free only, or generate one.
- SFX per beat from `beats.json.sfx`; default map in `references/code-build.md` (pop on labels, cash ding on money pills, page flip, marker squeak on diagram lines, whoosh on scene change, tick on counters, level-up chime). Source from ElevenLabs sound effects or vidIQ sound effects search.
- Mix: voice peak −1 dBTP, integrated ≈ −14 LUFS for Instagram.

## Step 5: QA (do it every time)
Pull stills at 3–4 timestamps (`ffmpeg -ss T -i final.mp4 -frames:v 1 qa_T.jpg`) and look at them:
- [ ] Frame 0 = cover; title readable on a phone at thumbnail size
- [ ] Nothing important under the Instagram UI (keep the top 220 px and bottom 380 px free of key text except captions; right 140 px free of labels)
- [ ] Each concept pill appears on the word that names it (±0.3 s)
- [ ] Captions never cover the diagram or the money pill
- [ ] Running total matches the sum of pills
- [ ] Duration 80–105 s; last line loops back into the cover
- [ ] All facts in the script have sources in `script.md`

## Step 6: Deliver and post
- Send `final.mp4` and `cover.png` to Priyanshu.
- Posting caption from `script.md`; for multi-platform packs hand off to the social-post-pack skill, or to his reel engine for posting.
- Never post or schedule without his explicit yes.

## Don'ts
- No other creator's name, characters, follow card or scripts.
- No text baked into AI-generated images or clips.
- No paid generation (voice, images, clips) without quoting first.
