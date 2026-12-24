# InnovaticT content funnel: daily, fully automatic

Runs every day at 9:00 AM IST during the test week on **GitHub Actions** (your laptop can stay off) and **auto-publishes** through iHatePosting:

```
11 M365 channels ─► research.py ─► virality-decoder ─► 2 topics/day, explained in numbered steps
                                                        │
          ┌─────────────────────────────────────────────┴───────────────────────────────┐
  INSTAGRAM (Hinglish, 2 reels)                                   YOUTUBE SHORTS (English, 2 Shorts)
  desi-analogy-script → flat-explainer-visuals                    shorts-2d-explainer (viral toy-desk
  → explainer-reel-assembly, Mayank voice (ElevenLabs v4)          format, 2D), Wade voice (ElevenLabs v4)
          │                                                                │
  iHatePosting @innovatict_technologies                           iHatePosting @innovatict
  2:00 PM + 7:30 PM IST (India peak)                              2 PM ET / 8 PM CET + 8 PM ET (US/EU peak)
```

- Instagram is **always Hinglish**. YouTube Shorts are **always English**. Everything is **2D**, with no Blender.
- Voices are **ElevenLabs only** (eleven_v4 with emotion tags); there is no free or local fallback.
- Posts **auto-publish** (`MODE=schedule`). Set the repo variable `MODE=draft` to pause without changing code.

## 1-week test: 24 to 30 December 2026 (report on 31 December)

**Targets:** every video 1,000+ views · at least one video above 10,000 · 10,000 views per platform in the week.

| # | What the pipeline does | File |
|---|---|---|
| 1 | Shorts 20-30 s, reels 30-40 s, last line loops back into the first | `.claude/commands/daily-run.md`, both script skills |
| 2 | Hook on screen and spoken from frame 0, no intro | daily-run.md, `kit_short/post.py`, `kit/render.py` title |
| 3 | Each day: 1 wide topic (scams, hacks, passwords, career) + 1 M365 niche topic | daily-run.md step 1 |
| 4 | Learning loop: reads views every morning before picking topics | `scripts/stats.py`, `scripts/scoreboard.py` |
| 5 | Searchable YouTube titles, keyword-first Instagram captions with a comment question | daily-run.md step 6 |
| 6 | Daily scoreboard vs the 10K pace | `out/<date>/scoreboard.md` |
| 7 | 3 hooks written and scored per video; the best one is used | daily-run.md step 2 |
| 8 | Rescue: under 300 views after 24 h → remade with a new hook | `data/decisions.json` |
| 9 | Breakout slot from day 3: best performer remade with a bigger hook | `data/decisions.json` |
| 10 | Winning reel also posted as a carousel next day | daily-run.md step 5 |
| 11 | Ready-to-paste WhatsApp + LinkedIn share message | `out/<date>/share_today.md` |
| 12 | Posts only 24-30 Dec, then stops by itself | `schedule.json` → `test_week`, `scripts/window.py` |
| 13 | Final ranked report on 31 Dec | `scripts/final_report.py` → `out/test-week-report.md` |

**Your daily 2 minutes:** open the repo, open today's `out/<date>/share_today.md`, paste into your WhatsApp groups and LinkedIn.

**View numbers:** YouTube views come from the channel's public feed (works without keys). Instagram views come from iHatePosting's analytics; that endpoint is unconfirmed until the first live run. If the scoreboard shows "n/a" for Instagram, open `data/manual_views.json` on GitHub and type the views from the Instagram app, e.g. `{"2026-12-25:instagram:ig_reel_A.mp4": 850}` (keys are in `data/posts_log.json`).

**Continue after the test:** change `test_week.end` in `schedule.json` (for example to `2027-01-31`).

## One-time setup (about 10 minutes)

1. Create a **private** GitHub repo and push this folder.
2. Repo → Settings → Secrets and variables → Actions:
   - Secret `CLAUDE_CODE_OAUTH_TOKEN`: run `claude setup-token` on your Mac. This uses your Claude subscription, so no API key is needed.
   - Secret `ELEVENLABS_API_KEY`: ElevenLabs → Settings → API keys.
   - Secret `IHATEPOSTING_API_KEY`: iHatePosting → Settings → Public API.
   - Variable `IG_INTEGRATION_ID` = `cmy0nkar700ar01r4zedjptjt` (@innovatict_technologies).
   - Variable `YT_INTEGRATION_ID` = `cmy0nl5ys00au01r43na1dixk` (@innovatict).
   - Variable `MODE` = `schedule` (auto-publish; `draft` pauses).
3. Actions tab → **Daily content run** → *Run workflow* (tick `dry_run` the first time if you want to see the files before anything posts).

## Files

| Path | What |
|---|---|
| `.github/workflows/daily-run.yml` | the daily schedule (03:30 UTC = 9 AM IST) |
| `.claude/commands/daily-run.md` | the step-by-step run Claude Code follows |
| `.claude/skills/` | reel-reverse-engineer, desi-analogy-script, flat-explainer-visuals, explainer-reel-assembly, virality-decoder, **shorts-2d-explainer** |
| `kit_short/` | the 2D YouTube Short renderer + overlay/sound kit |
| `scripts/research.py` | pulls views for every channel, no API key |
| `scripts/voice_elevenlabs.py` | voice + exact word timings |
| `scripts/publish_ihateposting.py` | uploads and schedules each post into its platform's slot |
| `kit/` | the flat-2D renderer, audio mixer and carousel maker |
| `schedule.json` | posting slots and why |
| `docs/research-2026-12-24.md` | today's research |
| `out/2026-12-24/` | the demo: reel, carousel, captions |

## Costs

ElevenLabs: about 900 credits per Hinglish reel and 600 per English Short, so 4 videos a day ≈ 3,000 credits/day ≈ **90,000/month**. That needs the **Creator plan (121,000 credits/month)**; the current pay-as-you-go 10,000-credit limit runs out in about 2 days.
GitHub Actions: about 60–120 minutes per run (free for public repos; a private repo on the free plan gets 2,000 minutes a month, so use a public repo or GitHub Pro).
Claude usage counts against your subscription.

## Checked vs. to confirm on the first real run

- The research step, the publish dry run, the workflow syntax and the voice-timing logic were tested here.
- The two iHatePosting API calls (`/upload`, `/posts`) follow its public API. Confirm on the first non-dry run that a draft appears in your calendar.
