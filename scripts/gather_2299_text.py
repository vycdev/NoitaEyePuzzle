#!/usr/bin/env python3
"""Fetch a public page and dump its readable text (read-only gather helper).

Used by gather step 2299. Strips scripts/styles/tags, collapses whitespace and
prints at most --max characters so a long body never floods a terminal.
Saves the raw HTML under generated/gather_2299/raw/ (ignored).
"""
from __future__ import annotations

import argparse
import html
import os
import re
import sys
import urllib.request

UA = "eyeloop-research/1.0 (read-only art-project research)"
BASE = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
                    "generated", "gather_2299", "raw")


def fetch(url: str) -> str:
    req = urllib.request.Request(url, headers={"User-Agent": UA,
                                              "Accept": "text/html,*/*"})
    with urllib.request.urlopen(req, timeout=45) as r:
        return r.read().decode("utf-8", "replace")


def text_of(doc: str) -> str:
    doc = re.sub(r"(?is)<(script|style|noscript|svg)[^>]*>.*?</\1>", " ", doc)
    doc = re.sub(r"(?is)<!--.*?-->", " ", doc)
    doc = re.sub(r"(?s)<[^>]+>", "\n", doc)
    doc = html.unescape(doc)
    lines = [l.strip() for l in doc.split("\n")]
    return "\n".join(l for l in lines if l)


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("url")
    ap.add_argument("--name", default=None)
    ap.add_argument("--max", type=int, default=9000)
    ap.add_argument("--grep", default=None)
    ap.add_argument("--skip", type=int, default=0)
    a = ap.parse_args()
    os.makedirs(BASE, exist_ok=True)
    raw = fetch(a.url)
    name = a.name or re.sub(r"[^A-Za-z0-9]+", "_", a.url)[-80:]
    with open(os.path.join(BASE, name + ".html"), "w") as fh:
        fh.write(raw)
    txt = text_of(raw)
    with open(os.path.join(BASE, name + ".txt"), "w") as fh:
        fh.write(txt)
    print(f"# {a.url}\n# raw {len(raw)} B -> text {len(txt)} chars\n")
    if a.grep:
        pat = re.compile(a.grep, re.I)
        for line in txt.split("\n"):
            if pat.search(line):
                print(line[:400])
        return 0
    body = txt.split("\n")[a.skip:]
    out = "\n".join(body)
    print(out[: a.max])
    return 0


if __name__ == "__main__":
    sys.exit(main())
