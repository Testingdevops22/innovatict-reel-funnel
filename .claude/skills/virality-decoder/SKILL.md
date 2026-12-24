---
name: virality-decoder
description: Find which videos in a niche are outperforming, work out WHY (hook, topic, packaging, format, timing) and turn that into a build card for our own reel. Use for 'why is this viral', 'what is working in M365', 'research these channels', 'virality check', 'find trending topics'.
---

# Virality decoder

Three jobs, in order: **find** the outliers, **diagnose** why each one won, **transfer** the winning parts into our next reel. Never copy a creator's script, footage, title wording or characters; take the *mechanism*, not the content.

## 1. Find the outliers (data, not vibes)

Run `scripts/research.py` (no API key needed; uses YouTube's public channel feeds; edit `scripts/channels.json` to add channels). For each channel it pulls the latest 15 long videos and 15 Shorts with views, likes and age, and scores:

| Score | Meaning | Use it for |
|---|---|---|
| `outlier` = views ÷ that channel's median | beat its OWN normal | what is surprising (best signal) |
| `vpd` = views per day | speed right now | what is trending this week |
| raw `views` | size | evergreen winners |

Shortlist: every video with **outlier ≥ 3×**, plus the **top 10 by vpd in the last 60 days**. Ignore channel-size effects (a 600K channel getting 20K views is a flop for them).

For Instagram references add `vidiq_ig_profile_reels` or `vidiq_watch_shortform_content` on 1-3 reels (costs credits; check `vidiq_balance` first).

## 2. Diagnose each shortlisted video — the 8 levers

Score each lever 0-2 and write one line of evidence (title, thumbnail, first 3 s, comments):

1. **Topic heat** — new launch / "First look" / outage / exam change / security scare. Is there a news peg?
2. **Personal threat or gain** — does the title make the viewer ask "is this happening to ME?" (e.g. *Is someone already in your tenant?*)
3. **Curiosity gap** — question or unfinished statement the video must answer.
4. **Number + timebox** — "7 features", "in 15 minutes", "Tech in Ten". Promises a finite payoff.
5. **Audience fit** — beginner framing ("for beginners", "what everything actually does") widens reach; expert framing deepens it.
6. **Relatable pain / humour** — shared admin pain (the printer problem) gets shares.
7. **Format** — Short vs long, talking head vs screen demo vs animation, length, pace (cuts per 10 s).
8. **Packaging** — thumbnail text ≤ 4 words, face/emotion, contrast; title ≤ 60 chars, keyword first.

Then name the **primary driver** (the lever without which it would not have popped) and **2 supporting levers**.

## 3. Transfer to a build card

Output `virality_card.json` and a short markdown summary:

```json
{
  "topic": "Is someone already inside your M365 tenant?",
  "source_signals": [{"title": "...", "channel": "...", "outlier": 5.2, "vpd": 3516}],
  "primary_driver": "personal threat",
  "levers_to_use": ["question hook naming the viewer", "number + timebox (5 checks, 15 min)", "beginner-safe analogy"],
  "hook_line": "first 2 seconds, spoken AND on screen",
  "on_screen_title": "<= 6 words",
  "structure": "Problem -> 5 numbered checks -> where to find them -> question CTA",
  "cta": "question that invites a comment (drives reach), then follow",
  "avoid": ["copying their title wording", "claims we cannot verify"]
}
```

Rules for the card:
- Hook must contain the **primary driver** in the first sentence.
- Keep the creator's *mechanism*, change the angle (our desi analogy world, Hinglish for Instagram, English for YouTube).
- Every technical claim must be checkable on Microsoft Learn; flag anything unsure.
- One topic per reel. If two topics tie, pick the one with a news peg this week.

## 4. Hand-off

- Instagram (Hinglish): `desi-analogy-script` → `flat-explainer-visuals` → `explainer-reel-assembly`.
- YouTube (English): the YouTube skill set (separate).
- After posting, re-run research weekly and compare our own reel's views to our median the same way (`outlier` on our own channel) — that closes the loop.
