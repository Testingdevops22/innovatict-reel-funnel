#!/usr/bin/env python3
"""Final test-week report: ranks every post, checks the targets, and lists what worked. -> out/test-week-report.md"""
import collections, json
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]; DATA = ROOT / "data"
S = json.loads((ROOT / "schedule.json").read_text()); W = S["test_week"]; T = W["targets"]
stats = json.loads((DATA / "stats.json").read_text()) if (DATA / "stats.json").exists() else {}
L = [f"# Test-week report: {W['start']} to {W['end']}", ""]
for plat in ("instagram", "youtube"):
    rows = sorted([r for r in stats.values() if r["platform"] == plat and r["views"] is not None], key=lambda r: -r["views"])
    tot = sum(r["views"] for r in rows); best = rows[0]["views"] if rows else 0
    floor = sum(r["views"] >= T["floor_views_per_video"] for r in rows)
    L += [f"## {plat.title()}", "",
          f"- Total views: **{tot:,}** (target {T['weekly_views_per_platform']:,}) {'HIT' if tot >= T['weekly_views_per_platform'] else 'missed'}",
          f"- Best video: **{best:,}** (target one > {T['breakout_views']:,}) {'HIT' if best > T['breakout_views'] else 'missed'}",
          f"- Videos at 1,000+: **{floor} of {len(rows)}**", "",
          "| # | Video | Topic | Hook style | Slot | Views |", "|---|---|---|---|---|---|"]
    L += [f"| {i} | [{r['title'][:55]}]({r['url']}) | {r.get('topic') or ''} | {r.get('hook_style') or ''} | {r.get('slot') or ''} | {r['views']:,} |"
          for i, r in enumerate(rows, 1)]
    for field in ("hook_style", "slot"):
        g = collections.defaultdict(list)
        for r in rows: g[r.get(field) or "?"].append(r["views"])
        if g: L += ["", f"Average views by {field.replace('_', ' ')}: " + ", ".join(f"{k} {sum(v) // len(v):,} ({len(v)})" for k, v in sorted(g.items(), key=lambda x: -sum(x[1]) / len(x[1])))]
    L.append("")
L += ["## Decision", "", "If either platform hit its targets, move `test_week.end` in schedule.json to the end of January to keep going.", ""]
(ROOT / "out").mkdir(exist_ok=True); (ROOT / "out" / "test-week-report.md").write_text("\n".join(L)); print("\n".join(L))
