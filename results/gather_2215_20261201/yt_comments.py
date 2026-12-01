#!/usr/bin/env python3
"""Fetch a public YouTube video's first page of comments (read-only, no login).

Uses the same unauthenticated web endpoint the page itself calls. Saves every
comment (author, relative age, text) to comments_<id>.tsv.
"""
import json, re, sys, time, urllib.request

UA = "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7)"


def get(url, data=None):
    req = urllib.request.Request(url, data=data, headers={"User-Agent": UA, "Content-Type": "application/json"})
    return urllib.request.urlopen(req, timeout=60).read()


def main(vid):
    h = get(f"https://www.youtube.com/watch?v={vid}&hl=en").decode("utf-8", "ignore")
    key = re.search(r'"INNERTUBE_API_KEY":"([^"]+)"', h).group(1)
    ctx = json.loads(re.search(r'"INNERTUBE_CONTEXT":(\{.*?\}),"INNERTUBE_CONTEXT_CLIENT_NAME"', h).group(1))
    ctx.setdefault("client", {})["hl"] = "en"
    toks = list(dict.fromkeys(re.findall(r'"token":"([^"]{60,})"', h)))
    rows, seen = [], set()
    for t in toks:
        try:
            d = get("https://www.youtube.com/youtubei/v1/next?key=" + key, json.dumps({"context": ctx, "continuation": t}).encode())
        except Exception:
            continue
        if b"commentEntityPayload" not in d:
            time.sleep(1)
            continue

        def walk(o):
            if isinstance(o, dict):
                p = o.get("commentEntityPayload")
                if p:
                    a = p.get("author", {}).get("displayName")
                    c = p.get("properties", {}).get("content", {}).get("content", "").replace("\n", " ")
                    tm = p.get("properties", {}).get("publishedTime")
                    k = (a, c)
                    if k not in seen:
                        seen.add(k)
                        rows.append((a, tm, c))
                for v in o.values():
                    walk(v)
            elif isinstance(o, list):
                for v in o:
                    walk(v)

        walk(json.loads(d))
        time.sleep(1)
    with open(f"comments_{vid}.tsv", "w") as f:
        for a, tm, c in rows:
            f.write(f"{a}\t{tm}\t{c[:600]}\n")
    print(vid, len(rows))


for v in sys.argv[1:]:
    main(v)
