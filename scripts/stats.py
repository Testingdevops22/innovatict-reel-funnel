#!/usr/bin/env python3
"""Collect views for every logged post (data/posts_log.json) -> data/stats.json.
YouTube: the channel's public Shorts feed (no key needed; reliable).
Instagram: iHatePosting analytics (best effort: endpoint unverified until the first live run),
then data/manual_views.json as an override ({"<post key>": views}), which you can edit on GitHub from your phone."""
import datetime as dt, json, os, re, sys, urllib.request, xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]; DATA = ROOT / "data"
API = os.environ.get("IHATEPOSTING_API", "https://app.ihateposting.com/api/public/v1"); KEY = os.environ.get("IHATEPOSTING_API_KEY", "")
YT_HANDLE = os.environ.get("YT_HANDLE") or "@innovatict"
UA = {"User-Agent": "Mozilla/5.0"}
NS = {"a": "http://www.w3.org/2005/Atom", "m": "http://search.yahoo.com/mrss/", "yt": "http://www.youtube.com/xml/schemas/2015"}
now = dt.datetime.now(dt.timezone.utc)


def get(url, headers=UA):
    return urllib.request.urlopen(urllib.request.Request(url, headers=headers), timeout=30).read().decode("utf-8", "ignore")


def norm(s): return re.sub(r"[^a-z0-9]+", " ", (s or "").lower()).strip()


def youtube():
    cache_p = DATA / "channel_ids.json"; cache = json.loads(cache_p.read_text()) if cache_p.exists() else {}
    cid = cache.get(YT_HANDLE)
    if not cid:
        m = re.search(r'"externalId":"(UC[\w-]{22})"', get(f"https://www.youtube.com/{YT_HANDLE}"))
        cid = m.group(1) if m else None; cache[YT_HANDLE] = cid; cache_p.write_text(json.dumps(cache, indent=1))
    out = []
    for pl in ("UUSH" + cid[2:], "UU" + cid[2:]) if cid else ():
        try: root = ET.fromstring(get(f"https://www.youtube.com/feeds/videos.xml?playlist_id={pl}"))
        except Exception: continue
        for e in root.findall("a:entry", NS):
            st = e.find("m:group/m:community/m:statistics", NS); rt = e.find("m:group/m:community/m:starRating", NS)
            out.append({"title": e.find("a:title", NS).text, "url": f"https://youtube.com/shorts/{e.find('yt:videoId', NS).text}",
                        "views": int(st.get("views")) if st is not None else 0, "likes": int(rt.get("count")) if rt is not None else 0})
        if out: break
    return out


def ihp(post_id):
    if not (KEY and post_id): return None
    for path in (f"/analytics/post/{post_id}", f"/posts/{post_id}/analytics", f"/posts/{post_id}"):
        try: j = json.loads(get(API + path, {"Authorization": KEY, **UA}))
        except Exception: continue
        flat = json.dumps(j).lower()
        m = re.search(r'"(?:views|plays|video_views|impressions|reach)"\s*:\s*\{?[^0-9]{0,40}?(\d+)', flat)
        url = re.search(r'"(?:releaseurl|url|permalink)"\s*:\s*"(https://[^"]*instagram[^"]*)"', flat)
        if m: return {"views": int(m.group(1)), "url": url.group(1) if url else ""}
    return None


log = json.loads((DATA / "posts_log.json").read_text()) if (DATA / "posts_log.json").exists() else []
manual = json.loads((DATA / "manual_views.json").read_text()) if (DATA / "manual_views.json").exists() else {}
yt = youtube() if any(p["platform"] == "youtube" for p in log) else []
stats = {}
for p in log:
    if p.get("dry"): continue
    when = dt.datetime.fromisoformat(p["when_utc"]).replace(tzinfo=dt.timezone.utc)
    hours = round((now - when).total_seconds() / 3600, 1)
    if hours < 0: continue                         # still scheduled, not live yet
    rec = {"platform": p["platform"], "title": p["title"], "topic": p.get("topic"), "hook_style": p.get("hook_style"),
           "slot": p.get("slot"), "date": p["date"], "hours_live": hours, "views": None, "url": "", "source": ""}
    if p["platform"] == "youtube":
        hit = next((v for v in yt if norm(v["title"]) == norm(p["title"]) or norm(p["title"])[:40] in norm(v["title"])), None)
        if hit: rec.update(views=hit["views"], likes=hit["likes"], url=hit["url"], source="youtube feed")
    else:
        hit = ihp(p.get("post_id"))
        if hit: rec.update(views=hit["views"], url=hit["url"], source="ihateposting")
    if p["key"] in manual: rec.update(views=int(manual[p["key"]]), source="manual")
    stats[p["key"]] = rec
(DATA / "stats.json").write_text(json.dumps(stats, indent=1, ensure_ascii=False))
known = sum(1 for r in stats.values() if r["views"] is not None)
print(f"stats: {len(stats)} live posts, views known for {known}")
