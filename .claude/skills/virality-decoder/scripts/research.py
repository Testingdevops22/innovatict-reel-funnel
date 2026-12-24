#!/usr/bin/env python3
"""Step 1 - research. Pulls the latest long videos and Shorts of each tracked channel
from YouTube's public RSS feeds (no API key), with views, likes and age.
Writes data/research.json and prints the outliers (views vs that channel's median)."""
import json, re, statistics, sys, urllib.request, datetime as dt, xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "data"; OUT.mkdir(exist_ok=True)
UA = {"User-Agent": "Mozilla/5.0 (research bot; InnovaticT)", "Accept-Language": "en-US,en"}
NS = {"a": "http://www.w3.org/2005/Atom", "m": "http://search.yahoo.com/mrss/", "yt": "http://www.youtube.com/xml/schemas/2015"}


def get(url):
    return urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=25).read().decode("utf-8", "ignore")


def channel_id(handle, cache):
    if handle in cache: return cache[handle]
    html = get(f"https://www.youtube.com/{handle}")
    m = re.search(r'"externalId":"(UC[\w-]{22})"', html) or re.search(r'"channelId":"(UC[\w-]{22})"', html)
    cid = m.group(1) if m else None
    cache[handle] = cid; return cid


def feed(pl):
    try:
        root = ET.fromstring(get(f"https://www.youtube.com/feeds/videos.xml?playlist_id={pl}"))
    except Exception:
        return []
    now = dt.datetime.now(dt.timezone.utc); out = []
    for e in root.findall("a:entry", NS):
        g = e.find("m:group", NS); st = g.find("m:community/m:statistics", NS); rt = g.find("m:community/m:starRating", NS)
        pub = dt.datetime.fromisoformat(e.find("a:published", NS).text)
        out.append({"id": e.find("yt:videoId", NS).text, "title": e.find("a:title", NS).text,
                    "views": int(st.get("views")) if st is not None else 0,
                    "likes": int(rt.get("count")) if rt is not None else 0,
                    "days": round((now - pub).total_seconds() / 86400, 1),
                    "desc": (g.find("m:description", NS).text or "")[:300]})
    return out


def main():
    chans = json.loads((ROOT / "channels.json").read_text())
    cache_f = OUT / "channel_ids.json"; cache = json.loads(cache_f.read_text()) if cache_f.exists() else {}
    res = []
    for c in chans:
        try:
            cid = channel_id(c["handle"], cache)
        except Exception as e:
            print("skip", c["name"], e, file=sys.stderr); continue
        if not cid: print("no id", c["name"], file=sys.stderr); continue
        longs, shorts = feed("UULF" + cid[2:]), feed("UUSH" + cid[2:])
        for kind, vids in (("long", longs), ("short", shorts)):
            if not vids: continue
            med = statistics.median([max(1, v["views"]) for v in vids])
            for v in vids:
                v.update(channel=c["name"], kind=kind, outlier=round(v["views"] / med, 2),
                         vpd=round(v["views"] / max(v["days"], 0.5)))
                res.append(v)
        print(f'{c["name"]:34s} long={len(longs):2d} shorts={len(shorts):2d}', file=sys.stderr)
    cache_f.write_text(json.dumps(cache, indent=1))
    (OUT / "research.json").write_text(json.dumps(res, indent=1, ensure_ascii=False))
    top = sorted(res, key=lambda v: -v["outlier"])[:25]
    for v in top:
        print(f'{v["outlier"]:5.1f}x {v["views"]:>9,} {v["days"]:6.0f}d {v["kind"]:5s} {v["channel"][:22]:22s} {v["title"][:80]}')


if __name__ == "__main__":
    main()
