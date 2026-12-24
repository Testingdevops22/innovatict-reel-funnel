# Format Card: @bytesize_gyaan (studied 22 Dec 2026)

Sources: 12 latest reels (vidIQ profile pull), 3 reels watched scene by scene (System design 101, Cloud kya hai, Python 4 levels). Marked **[seen]** = vidIQ visual review, **[inferred]** = my judgement. No rea-video measurement yet: run it on a downloaded MP4 to get exact cut times and BPM.

## 1. Verdict
Hinglish, flat-2D animated tech explainers (~85 s) where one everyday Indian scene (a Maggi stall, Mummy's tiffin business, a desk computer) grows step by step, and every step is given its real tech name ("Yeh hai load balancer"). The viewer learns a whole system by watching one small story scale up.

## 2. Performance pattern
| Reel | Plays | Type |
|---|---|---|
| System design kya hota hai | 2.8M | Fundamentals + one analogy world |
| Cloud kya hai | 2.1M (pinned) | Fundamentals, first principles build |
| Python ke 4 levels | 1.5M, 2.2K comments | Roadmap + comment CTA |
| Charger kitni bijli khata hai | 593K | Everyday-object question |
| FASTag kaise kaam karta hai | 483K | Everyday Indian tech |
| Scale of the Universe | 455K | Visual wonder / save-worthy |
| Database kya hai | 122K (1 day old) | Fundamentals |
| AI vs Bitcoin, ANC earbuds, www, Cloud midlife crisis, Yellow colour | 9K–31K | News, product comparison, business commentary |

**Rule:** evergreen "X kya hai / kaise kaam karta hai" on a thing every Indian uses or every learner fears wins 20–100x over news, product reviews and industry commentary. Comment CTA ("comment karo, list bhejunga") multiplies comments 10x.

## 3. Specs
- 9:16, 1080×1920. Duration 80–105 s, sweet spot 82–86 s.
- Voice 140–170 wpm → **200–230 spoken words**.
- 16–24 visual state changes; a new thing appears every **2.5–4.5 s**.
- No face cam. 100% animation. [seen]

## 4. Hook formulas
| Formula | Example line | Template |
|---|---|---|
| "You" premise | *Tum duniya ki best Maggi banate ho…* | Tum [relatable Indian action] karte ho… |
| First-principles strip-down | *Ek computer lo. Screen hatao, keyboard hatao.* | Ek [familiar object] lo. [part] hatao, [part] hatao. |
| Low-barrier bold claim | *…bas 35 ghante chahiye.* | [Scary goal] ke liye bas [small number] chahiye. |
| Everyday question | Charger kitni bijli khata hai, bina phone ke? | [Common object] actually [hidden thing] kaise/kitna? |

The first 3 s show the object/scene and say the premise. No intro, no "hi guys", no channel name.

## 5. Beat structure: the Problem → Fix → Name ladder
```
0–4s    HOOK: premise in the analogy world
4–8s    RUNG 1: base thing = tech term ("aur yeh hua ek server")
        RUNG 2..6 (each 5–9 s):
          problem in the story ("par 50 log aa gaye…")
          fix in the story ("toh tum doosra cook laate ho")
          NAME IT ("Yeh hai horizontal scaling") + diagram updates
~70s    PAYOFF: zoom out, sum it up, tie to money/business/life
~80s    ENDING: open question OR comment CTA + follow line cut mid-sentence ("Kyunki…")
```
Variants: **Levels** (Level 1→4 roadmap), **Facts climb** (number → bigger number → twist → origin reveal, as in Cloud).

## 6. Visual system
- **Method:** flat 2D vector animation, thick dark outlines, no gradients, no AI artifacts. [seen] Made in After Effects / Rive or programmatically (Remotion, Motion Canvas, HyperFrames). [inferred]
- **Cover/title card** (frame 0): cream background with a faint diamond/rhombus tile pattern; 2-line title top third, line 1 navy, line 2 red-orange, heavy rounded geometric sans (Poppins/Nunito Black-like); one hero illustration centre; sometimes a big "?" accent.
- **Palette:** cream `#F6EEDF` bg, navy `#1E2A4A` text/outline, red-orange `#E2472F` accent title, yellow `#F5C342` badges, blueprint blue `#2E5FA8` diagrams, green `#2E9E6B` money pills.
- **Characters:** Indian everyman protagonist (dark hair, simple shirt), side characters (customer, mummy, relatives, receptionist). Simple, rubber-hose-lite.
- **Recurring devices:**
  - **Evolving diagram**: a blueprint tablet/whiteboard that adds one box per rung (Client → LB → Servers → DB).
  - **Money pills**: green pill price tag on each fix + running "Total ₹…" counter.
  - **Counters**: customers/servers/GB ticking up.
  - **Yellow label pills** naming the concept ("Server", "Data Center").
  - **Progress HUD** for level formats ("LEVEL 2" badge top-left).
- **Camera:** continuous pans/zooms inside one world; zoom out on scale moments.

## 7. Captions
Two styles seen; pick A as house default.
- **A (System design):** white rounded banner, bottom-centre, black bold sans, **keyword in red**.
- **B (Cloud, Python):** 2–4 words per chunk, white text + yellow keyword, thick black stroke, lower third.
Rule: highlight exactly one keyword per chunk (the tech term or number).

## 8. Audio
- Voice: one male narrator, conversational Hinglish, energetic mid, pitch lift on reveals.
- Music: quiet quirky lo-fi / hyper-casual arcade bed, ~-24 LUFS under voice.
- SFX on every visual event: pop (bubble/label), cash-register ding (price pill), page flip, chalk/marker squeak (diagram line), whoosh (scene change), tick (counter), level-up chime, error buzz.

## 9. Ending/CTA mechanics
- Open question back to the story ("Toh yeh sab aakhir karna kyun tha?") → debate in comments.
- Comment-for-resource ("Tutorials ki list ke liye comment karo") → DM automation, 2.2K comments.
- Follow card: channel card with a finger pressing Follow → Following ✓.
- Last line cut mid-sentence so the reel loops.

## 10. Remake routes for Priyanshu
| Layer | Tool | Cost |
|---|---|---|
| Script | desi-analogy-script skill | free |
| Character + scene stills | Nano Banana Pro / Higgsfield / vidIQ image gen | credits per image |
| Motion | Remotion or HyperFrames code (best match to original); or image-to-video for a few hero shots | free locally |
| Voice | his ElevenLabs clone (Views on Autopilot) or ElevenLabs stock Hindi voice | per character |
| Captions | `explainer-reel-assembly/scripts/make_captions.py` | free |
| Music/SFX | ElevenLabs SFX / vidIQ sound effects / royalty-free bed | small |

## 11. Do NOT copy
The name ByteSize Gyaan, its follow-card, characters, scripts, the Maggi-stall storyline. Use the structure with InnovaticT's own topics (M365, Azure, migration, Copilot), own analogy worlds and own brand card.
