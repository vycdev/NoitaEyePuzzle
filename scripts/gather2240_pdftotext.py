#!/usr/bin/env python3
"""Dump PDF text to a .txt file for the step-2240 reading pass.

Reading aid only: no analysis, no measurement. Usage:
    python scripts/gather2240_pdftotext.py IN.pdf OUT.txt
"""
import sys

from pypdf import PdfReader


def main() -> int:
    src, dst = sys.argv[1], sys.argv[2]
    reader = PdfReader(src)
    parts = []
    for page in reader.pages:
        parts.append(page.extract_text() or "")
    text = "\n\f\n".join(parts)
    with open(dst, "w", encoding="utf-8") as fh:
        fh.write(text)
    print(f"{src}: {len(reader.pages)} pages, {len(text)} chars -> {dst}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
