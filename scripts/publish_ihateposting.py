#!/usr/bin/env python3
"""Publish step: upload today's files to iHatePosting and SCHEDULE them into each platform's slots
(schedule.json): Instagram reels at India peak times, YouTube Shorts at US/EU peak times.
Env: IHATEPOSTING_API_KEY (secret), IG_INTEGRATION_ID, YT_INTEGRATION_ID (variables),
     MODE=schedule (default) | draft, DRY_RUN=1 to print without sending.
Usage: python3 scripts/publish_ihateposting.py out/2026-12-24/"""
import datetime as dt, json, mimetypes, os, sys, urllib.request, uuid
from pathlib import Path

API = os.environ.get("IHATEPOSTING_API", "https://app.ihateposting.com/api/public/v1")
KEY = os.environ.get("IHATEPOSTING_API_KEY", "")
IDS = {"instagram": os.environ.get("IG_INTEGRATION_ID") or "cmy0nkar700ar01r4zedjptjt",   # @innovatict_technologies
       "youtube": os.environ.get("YT_INTEGRATION_ID") or "cmy0nl5ys00au01r43na1dixk"}     # @innovatict
MODE = os.environ.get("MODE") or "schedule"; DRY = os.environ.get("DRY_RUN") == "1"
ROOT = Path(__file__).resolve().parents[1]; D = Path(sys.argv[1])
meta = json.loads((D / "post.json").read_text()); SCHED = json.loads((ROOT / "schedule.json").read_text())


def upload(p: Path):
    if DRY: return {"id": "dry", "path": f"dry://{p.name}"}
    b = uuid.uuid4().hex; ct = mimetypes.guess_type(p.name)[0] or "application/octet-stream"
    body = (f"--{b}\r\nContent-Disposition: form-data; name=\"file\"; filename=\"{p.name}\"\r\nContent-Type: {ct}\r\n\r\n").encode() \
        + p.read_bytes() + f"\r\n--{b}--\r\n".encode()
    r = urllib.request.Request(f"{API}/upload", data=body, headers={"Authorization": KEY, "Content-Type": f"multipart/form-data; boundary={b}"})
    return json.load(urllib.request.urlopen(r, timeout=600))


def next_slot(hhmm, after):
    hh, mm = map(int, hhmm.split(":")); d = after.date()
    t = dt.datetime(d.year, d.month, d.day, hh, mm, tzinfo=dt.timezone.utc)
    while t < after: t += dt.timedelta(days=1)
    return t


def settings(platform, item):
    if platform == "youtube":
        return {"__type": "youtube", "title": item["title"][:100], "type": "public", "selfDeclaredMadeForKids": "no",
                "made_with_ai": False, "tags": [{"value": x, "label": x} for x in item.get("tags", [])]}
    return {"__type": "instagram", "post_type": "post", "made_with_ai": bool(item.get("made_with_ai", False))}


LOG_PATH = ROOT / "data" / "posts_log.json"; LOG_PATH.parent.mkdir(exist_ok=True)
LOG = [x for x in (json.loads(LOG_PATH.read_text()) if LOG_PATH.exists() else []) if x.get("date") != D.name]
now = dt.datetime.now(dt.timezone.utc) + dt.timedelta(minutes=20)
# slots already booked (earlier days' posts, and posts made earlier in this run) are never reused
TAKEN = {(x["platform"], x["when_utc"]) for x in (json.loads(LOG_PATH.read_text()) if LOG_PATH.exists() else []) if not x.get("dry")}


def pick_slot(plat):
    """Fill this run's own day first (until the next daily run at 03:30 UTC): free main slots, then the catch-up slot.
    Only if all of those are taken does it move on to later days."""
    nxt = next_slot("03:30", now)
    main, extra = SCHED[plat]["slots_utc"], SCHED[plat].get("catchup_utc", [])
    cands = []
    for day in range(0, 4):
        win_end = nxt + dt.timedelta(days=day)
        for group in (main, extra):
            for s in group:
                for d in range(0, 5):
                    tt = next_slot(s, now) + dt.timedelta(days=d)
                    if win_end - dt.timedelta(days=1) <= tt < win_end or (day == 0 and tt < win_end): cands.append(tt)
            for tt in sorted(set(cands)):
                key = (plat, tt.strftime("%Y-%m-%dT%H:%M:%S"))
                if key not in TAKEN: TAKEN.add(key); return tt
            cands = []
    raise SystemExit("no free slot in 4 days")
for item in meta["posts"]:
    plat = item["platform"]; when = pick_slot(plat)
    media = [upload(D / f) for f in item["files"]]
    body = {"type": MODE, "date": when.strftime("%Y-%m-%dT%H:%M:%S"), "shortLink": False, "tags": [],
            "posts": [{"integration": {"id": IDS[plat]},
                       "value": [{"content": "".join(f"<p>{l}</p>" for l in item["caption"].splitlines() if l.strip()),
                                  "image": [{"id": m.get("id", ""), "path": m["path"]} for m in media]}],
                       "settings": settings(plat, item)}]}
    print(json.dumps({"platform": plat, "when_utc": body["date"], "mode": MODE, "files": item["files"]}))
    resp = ""
    if not DRY:
        r = urllib.request.Request(f"{API}/posts", data=json.dumps(body).encode(), headers={"Authorization": KEY, "Content-Type": "application/json"})
        resp = urllib.request.urlopen(r, timeout=120).read().decode(); print(resp[:300])
    # log every post so stats.py / scoreboard.py can follow it during the test week
    try: rid = json.loads(resp) if resp else {}
    except ValueError: rid = {}
    if isinstance(rid, list): rid = rid[0] if rid else {}
    LOG.append({"key": f"{D.name}:{plat}:{item['files'][0]}", "date": D.name, "platform": plat, "when_utc": body["date"],
                "title": item.get("title") or item["caption"].splitlines()[0][:90], "topic": item.get("topic", ""),
                "hook": item.get("hook", ""), "hook_style": item.get("hook_style", ""), "slot": item.get("slot", "normal"),
                "files": item["files"], "post_id": rid.get("postId") or rid.get("id") or "", "dry": DRY})
if not DRY: LOG_PATH.write_text(json.dumps(LOG, indent=1, ensure_ascii=False))
print("done:", "DRY RUN" if DRY else MODE)
