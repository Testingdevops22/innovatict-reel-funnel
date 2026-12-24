#!/usr/bin/env python3
"""Daily scoreboard + decisions for the test week.
Reads data/stats.json, writes out/<date>/scoreboard.md, out/<date>/share_today.md and data/decisions.json
(winners, rescue list, breakout pick, carousel pick) which the daily run uses to choose today's topics."""
import datetime as dt, json, statistics, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]; DATA = ROOT / "data"
S = json.loads((ROOT / "schedule.json").read_text()); W = S["test_week"]; T = W["targets"]
today = dt.datetime.now(dt.timezone.utc).date(); out = ROOT / "out" / today.isoformat(); out.mkdir(parents=True, exist_ok=True)
day = max(0, (today - dt.date.fromisoformat(W["start"])).days + 1)
stats = json.loads((DATA / "stats.json").read_text()) if (DATA / "stats.json").exists() else {}
done = json.loads((DATA / "carousel_done.json").read_text()) if (DATA / "carousel_done.json").exists() else []
pace = round(T["weekly_views_per_platform"] / 7)

L = [f"# Scoreboard {today} (test day {day} of 7)", "",
     f"Targets: every video >= {T['floor_views_per_video']:,} views; one video > {T['breakout_views']:,}; "
     f"{T['weekly_views_per_platform']:,} views per platform in the week (pace {pace:,}/day).", ""]
dec = {"day": day, "winners": {}, "rescue": [], "breakout": {}, "carousel": None}
for plat in ("instagram", "youtube"):
    rows = sorted([dict(k=k, **r) for k, r in stats.items() if r["platform"] == plat], key=lambda r: -(r["views"] or 0))
    known = [r for r in rows if r["views"] is not None]; total = sum(r["views"] for r in known)
    need = pace * max(1, min(day - 1, 7))
    L += [f"## {plat.title()}: {total:,} views so far (on-pace target {need:,}) {'ON TRACK' if total >= need else 'BEHIND'}", ""]
    if not rows: L += ["No live posts yet.", ""]; continue
    L += ["| # | Video | Topic | Slot | Hours live | Views | vs 1K floor |", "|---|---|---|---|---|---|---|"]
    for i, r in enumerate(rows, 1):
        v = r["views"]; floor = "-" if v is None else ("OK" if v >= T["floor_views_per_video"] else "below")
        L.append(f"| {i} | [{r['title'][:50]}]({r['url']}) | {r.get('topic') or ''} | {r.get('slot') or ''} | {r['hours_live']:.0f} | "
                 f"{'n/a' if v is None else f'{v:,}'} | {floor} |")
    if len(known) < len(rows): L.append(f"\n{len(rows) - len(known)} post(s) without view data (see README: manual_views.json).")
    L.append("")
    # views per hour ranks winners fairly between old and new posts
    vph = sorted(known, key=lambda r: -(r["views"] / max(r["hours_live"], 1)))
    dec["winners"][plat] = [{"key": r["k"], "title": r["title"], "topic": r.get("topic"), "hook_style": r.get("hook_style"),
                             "views": r["views"]} for r in vph[:2]]
    dec["rescue"] += [{"key": r["k"], "platform": plat, "title": r["title"], "topic": r.get("topic"), "views": r["views"]}
                      for r in known if r["hours_live"] >= 24 and r["views"] < T["rescue_below_views_after_24h"]]
    if day >= 3 and vph: dec["breakout"][plat] = dec["winners"][plat][0]
    if plat == "instagram" and len(known) >= 2:
        med = statistics.median(r["views"] for r in known)
        hot = [r for r in known if r["k"] not in done and (r["views"] >= 1000 or r["views"] >= 3 * max(med, 1))]
        if hot: dec["carousel"] = {"key": hot[0]["k"], "title": hot[0]["title"], "topic": hot[0].get("topic"), "views": hot[0]["views"]}

L += ["## Today's decisions", "",
      f"- Breakout slot: {'starts on day 3' if day < 3 else '; '.join(f'{p}: remake \"{b['topic'] or b['title']}\" ({b['views']:,} views) with a bigger hook' for p, b in dec['breakout'].items()) or 'no data yet'}",
      f"- Rescue (under {T['rescue_below_views_after_24h']} views after 24 h): " + ("; ".join(f"{r['platform']}: {r['topic'] or r['title']}" for r in dec["rescue"]) or "none"),
      f"- Winner carousel: " + (f"{dec['carousel']['topic'] or dec['carousel']['title']}" if dec["carousel"] else "none today"), ""]
(out / "scoreboard.md").write_text("\n".join(L)); (DATA / "decisions.json").write_text(json.dumps(dec, indent=1, ensure_ascii=False))

# share message: posts that went live in the last 26 hours
fresh = [r for r in stats.values() if r["hours_live"] <= 26 and r["url"]]
sh = ["# Share today (2 minutes)", "", "## WhatsApp groups (Hinglish)", ""]
sh += [f"Naya reel aaya hai: {r['title'][:70]}\n{r['url']}\nDekho aur apni team ke saath share karo 🙏\n" for r in fresh if r["platform"] == "instagram"] or ["(Instagram link not available yet; share from the app: instagram.com/innovatict_technologies)", ""]
sh += ["## LinkedIn (English)", ""]
sh += [f"60-second security tip: {r['title']}\n{r['url']}\n" for r in fresh if r["platform"] == "youtube"] or ["(No new Short live yet.)"]
(out / "share_today.md").write_text("\n".join(sh))
print((out / "scoreboard.md").read_text())
