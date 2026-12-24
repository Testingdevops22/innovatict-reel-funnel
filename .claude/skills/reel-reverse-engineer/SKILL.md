---
name: reel-reverse-engineer
description: Break down any reference reel or Instagram/YouTube creator into a reusable format card (hook, beats, visuals, captions, audio, pacing) using rea-video and vidIQ. Use for 'reverse engineer this reel/channel', 'how was this made', 'make one like this'.
---

# Reel Reverse Engineer

Turns a reference reel (or a whole creator's channel) into a **Format Card**: the measurable recipe behind the videos, which the other three skills then follow.

Skill family (run in this order):
1. **reel-reverse-engineer** (this) → `format-card.md`
2. **desi-analogy-script** → `script.md` + `beats.json`
3. **flat-explainer-visuals** → cast sheet, scene stills, storyboard
4. **explainer-reel-assembly** → voice, motion, captions, SFX, final MP4

A worked example (the @bytesize_gyaan format) is in `references/bytesize-gyaan-format-card.md`. Read it first: it shows exactly what a finished card looks like.

## Step 1: Pick what to study

- **Single reel**: the URL or MP4 the user gave.
- **Whole channel**: list the latest 12 reels with `vidiq_ig_profile_reels` (5 credits). Sort by plays. Study the **top 3** plus **1 flop**. The gap between hits and flops is often the most useful finding.
- Claim vidIQ daily credits first if the balance is low (`vidiq_daily_credits_claim`, free). Each watch costs 10 credits. Tell Priyanshu the total before spending more than ~50.

## Step 2: Watch each reel (two routes, use both when possible)

**Route A: vidIQ watch (no download, fast).** Call `vidiq_watch_shortform_content` with the full reel URL and this prompt, then poll `vidiq_job_poll`:

> Reverse engineer this reel for exact replication. Give: (1) full transcript with timestamps; (2) shot-by-shot table: timestamp, visual type, on-screen text exact wording, font, colour, position, motion/transitions; (3) caption style; (4) hook in first 3 seconds; (5) narrative beats; (6) voice pace, tone, language mix; (7) music and SFX placement; (8) average shot length, cut count; (9) filmed vs AI vs 3D vs code/vector animation; (10) palette and brand elements; (11) ending/CTA.

**Route B: rea-video (deep, local, needs the MP4).** On the Mac:
```bash
pip install rea-video   # or: claude plugin marketplace add JuneYaooo/rea-video
rea-video prefs lang en
rea-video decompose ref.mp4 -o out/ref --lang en
rea-video summary out/ref/breakdown.json
```
Read `out/ref/VIDEO.md` first (~2k tokens), then `video/timeline.md`, `video/rhythm.md` (cut times, keyframes), `video/packaging.md` (caption timing/style), `video/sound.md` (BPM, SFX). Never read `breakdown.json` whole. rea-video splits stems (`stems/vocals.wav`, `stems/music.wav`) and gives exact cut times, which vidIQ only estimates.

Only use an MP4 the user downloaded themselves. Don't scrape or re-upload another creator's video.

## Step 3: Separate signal from noise

For every observation, mark where it came from: **measured** (rea-video), **seen** (vidIQ/visual review), or **inferred**. Rules carried over from rea-video:
- Don't judge production method by art style alone. Flat vector with clean geometry and no warping = code/vector animation (After Effects, Rive, Remotion, HyperFrames), not AI.
- Text drawn inside the animation is part of the picture, not a caption overlay.
- If two sources disagree (e.g. caption style), record both and pick one as house default.

## Step 4: Write the Format Card

Save as `format-card.md` with these sections (copy the structure from the reference file):

1. **Verdict** (one line): what the format is and why it works.
2. **Performance pattern**: plays per reel, which topics win, which flop, and the rule that explains it.
3. **Specs**: aspect, duration, word count, wpm, scene changes, avg beat length.
4. **Hook formulas** with the original line and a reusable template.
5. **Beat structure**: the narrative ladder, with timings.
6. **Visual system**: production method, palette hex codes, cover/title card layout, recurring devices (counters, price tags, evolving diagram).
7. **Captions**: position, font, colours, highlight rule, words per chunk.
8. **Audio**: voice type, music bed, SFX → visual event map.
9. **Ending/CTA mechanics**.
10. **Remake routes**: which tool makes which layer, with cost.
11. **What NOT to copy**: their name, characters, logo, catchphrases, exact scripts. Copy the structure only.

## Step 5: Hand off

Tell Priyanshu the verdict and the 3 rules that matter most, then offer to run `desi-analogy-script` on a topic. If he already has a topic, go straight to it.

## Don'ts
- Don't copy another creator's script, characters or brand name into his videos.
- Don't spend vidIQ credits beyond the agreed batch without asking.
- Don't claim a reel is AI-made without visual evidence.
