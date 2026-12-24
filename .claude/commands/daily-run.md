---
description: Test-week daily run - stats + scoreboard, pick 2 topics (wide + niche / breakout / rescue), make 2 Hinglish Instagram reels + 2 English 2D YouTube Shorts built for views, schedule all 4 in iHatePosting.
---
You run unattended in GitHub Actions. Nobody can answer questions. ElevenLabs only, never a free or local voice.
On a hard error write `out/<date>/ERROR.md` and stop. Today's folder: `out/$(date -u +%F)/`. Test day N is in $TEST_DAY.

**Targets this week:** every video >= 1,000 views; at least one video > 10,000; 10,000 views per platform in total.
The rules below override the length rules inside the skills.

## 0. Read yesterday's results
1. `python3 scripts/stats.py && python3 scripts/scoreboard.py` (writes `scoreboard.md`, `share_today.md`, `data/decisions.json`).
2. Read `data/decisions.json`: winners (views per hour), rescue list, breakout pick (from day 3), carousel pick.

## 1. Pick today's 2 topics (one per slot, same 2 topics on both platforms)
1. `python3 scripts/research.py > out/<date>/outliers.txt`, then follow `.claude/skills/virality-decoder/SKILL.md`.
2. Slot A = **wide** topic everyone cares about: scams, hacked accounts, passwords, phishing, phone/WhatsApp security, fake login pages, AI scams; on Instagram it may be an IT-career angle ("interview question 90% get wrong", "fresher salary skill"). Must still connect to Microsoft/work accounts in one line.
   Slot B = **niche** M365 / Entra / Intune / Exchange / Copilot topic for admins.
3. Overrides, in this order:
   - **Day >= 3: slot A becomes the BREAKOUT slot**: remake `decisions.breakout.<platform>` (same topic, new angle, bigger and more shocking hook, wider audience).
   - **Rescue**: if `decisions.rescue` lists a topic, slot B remakes it with a new hook style and a new angle (instead of a new niche topic). Max one rescue per day.
   - No topic posted in the last 21 days except breakout/rescue remakes (`data/history.json`).
4. Write `out/<date>/virality_card_A.json` and `_B.json` (topic, angle, audience, lever, slot).

## 2. Hooks: 3 options, best one wins
For each video write 3 hook options (each a different style: **threat**, **myth-bust**, **number**, **curiosity gap**) and score each 0-10 on: stops the scroll in 1 s, specific (number/name/consequence), personal ("your"), <= 10 words, makes a non-IT person care. Save `out/<date>/hooks_<video>.json`; use the top-scoring hook as line 1, word for word. Record its `hook_style`.

## 3. Instagram: 2 Hinglish reels (4 reel skills)
**Max 2 Instagram reels per day:** if `data/posts_log.json` already has an Instagram post with today's date (posted by hand), make only reel A (the wide topic) and leave reel B out of post.json. A winner carousel (step 5) is extra and allowed.
For each slot X (A, B): `cp -r kit kit_X`.
- Script (`desi-analogy-script`, with these overrides): Roman **Hinglish only**, **6-8 lines, 80-105 words, 30-40 s**. Line 1 = the winning hook (no greeting, no intro). One desi analogy. Numbered "Pehla / Doosra / Teesra" steps, "Yeh hai <term>." naming line. **Loop ending**: the last line flows straight back into line 1 (e.g. ends on "...aur isiliye," / a question line 1 answers). Last line before loop = one comment question. ElevenLabs v4 emotion tags in brackets where they help ([excited], [serious], [whispers], [curious]). Write `kit_X/lines.txt`.
- Voice: `python3 scripts/voice_elevenlabs.py kit_X/ --lang hi`. If the voice is over 42 s, cut words and re-voice.
- Visuals + render (`flat-explainer-visuals`, `explainer-reel-assembly`): edit only scenes, TERMS, CHECKS, HIGHLIGHT, the title text in `draw_title` (= the hook, 2-3 short lines, visible from frame 0) and events. Render QA stills at 0.0 s, 3 s, middle, last 2 s; fix overlaps; then
  `cd kit_X && python3 audio.py && python3 render.py --video v.mp4 && ffmpeg -y -i v.mp4 -i mix.wav -c:v copy -c:a aac -b:a 192k -shortest -movflags +faststart ../out/<date>/ig_reel_X.mp4`

## 4. YouTube: 2 English Shorts, 2D
For each slot X: `cp -r kit_short short_X`, follow `.claude/skills/shorts-2d-explainer/SKILL.md` with these overrides:
- **55-75 words, 20-30 s**. Line 1 = winning hook, on screen from frame 0 (first callout starts at 0.0 s). 2-3 numbered steps, proof number from a named source at the end (verify it on the source page), then a **loop line** that leads back into line 1. No CTA, no "subscribe".
- Voice: `python3 scripts/voice_elevenlabs.py short_X/ --lang en` (over 32 s: cut and re-voice).
- Edit world props, SHOTS and callouts; QA stills; `cd short_X && python3 render2d.py --video ../out/<date>/yt_short_X.mp4`.

## 5. Winner carousel
If `decisions.carousel` is set: make a 5-7 slide Hinglish carousel on that topic with `kit/carousel.py` (edit SL), save `out/<date>/carousel_*.png`, add it as a third Instagram post, and append its key to `data/carousel_done.json`.

## 6. Packaging + schedule
Write `out/<date>/post.json`. Every item also has `"topic"`, `"hook"`, `"hook_style"`, `"slot"` (`wide` / `niche` / `breakout` / `rescue` / `carousel`).
- Instagram caption: line 1 = keyword hook (what people search: "Microsoft account hack", "OTP scam"), 2-3 short value lines, the comment question, 5-8 hashtags. Hinglish.
- YouTube title: the exact question people search, <= 60 chars, no clickbait the video doesn't answer. Caption: 2 English lines + source link + #shorts #microsoft365 #cybersecurity.
```
{"posts": [
 {"platform":"instagram","files":["ig_reel_A.mp4"],"caption":"...","topic":"...","hook":"...","hook_style":"threat","slot":"wide"},
 {"platform":"instagram","files":["ig_reel_B.mp4"],"caption":"...","topic":"...","hook":"...","hook_style":"number","slot":"niche"},
 {"platform":"youtube","files":["yt_short_A.mp4"],"title":"...","tags":["cybersecurity","microsoft365"],"caption":"...","topic":"...","hook":"...","hook_style":"myth-bust","slot":"wide"},
 {"platform":"youtube","files":["yt_short_B.mp4"],"title":"...","tags":[...],"caption":"...","topic":"...","hook":"...","hook_style":"...","slot":"niche"}]}
```
(Carousel post, if any: `"files":["carousel_1.png", ...]`, platform instagram, slot carousel.)
Then `python3 scripts/publish_ihateposting.py out/<date>/`.

## 7. Log
Append `{date, topic, slot}` for each topic to `data/history.json`. Add to the end of `out/<date>/scoreboard.md` a "Made today" list: topic, slot, hook, length in seconds per video.
