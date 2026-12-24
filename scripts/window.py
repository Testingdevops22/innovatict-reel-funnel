#!/usr/bin/env python3
"""Test-week gate. Prints mode=run|report|off and day=N, and writes them to $GITHUB_OUTPUT.
run: inside the test week (post as usual). report: report_date (final report, no posting). off: anything else."""
import datetime as dt, json, os
from pathlib import Path
w = json.loads((Path(__file__).resolve().parents[1] / "schedule.json").read_text())["test_week"]
today = dt.date.fromisoformat(os.environ.get("TODAY") or dt.datetime.now(dt.timezone.utc).date().isoformat())
start, end, rep = (dt.date.fromisoformat(w[k]) for k in ("start", "end", "report_date"))
mode = "run" if start <= today <= end else "report" if today == rep else "off"
day = (today - start).days + 1 if mode == "run" else 0
out = f"mode={mode}\nday={day}\n"; print(out, end="")
if os.environ.get("GITHUB_OUTPUT"): open(os.environ["GITHUB_OUTPUT"], "a").write(out)
