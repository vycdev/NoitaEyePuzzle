#!/usr/bin/env python3
"""Minimal HTML-to-text for reading saved press pages (step 2232, lane 1).

Strips script/style/svg, drops tags, collapses whitespace, keeps paragraphs on
their own lines. No network access; reads files already saved under
generated/ and writes a .txt beside them.
"""
import sys, re, html
from pathlib import Path


def to_text(raw: str) -> str:
    raw = re.sub(r"(?is)<(script|style|svg|noscript|template)[^>]*>.*?</\1>", " ", raw)
    raw = re.sub(r"(?i)<br\s*/?>", "\n", raw)
    raw = re.sub(r"(?i)</(p|div|li|h[1-6]|tr|blockquote)>", "\n", raw)
    raw = re.sub(r"(?s)<[^>]+>", " ", raw)
    raw = html.unescape(raw)
    lines = []
    for ln in raw.split("\n"):
        ln = re.sub(r"[ \t\u00a0]+", " ", ln).strip()
        if ln:
            lines.append(ln)
    return "\n".join(lines)


if __name__ == "__main__":
    for p in sys.argv[1:]:
        src = Path(p)
        txt = to_text(src.read_text(errors="replace"))
        out = src.with_suffix(".txt")
        out.write_text(txt)
        print(f"{out.name}\t{len(txt)} chars")
