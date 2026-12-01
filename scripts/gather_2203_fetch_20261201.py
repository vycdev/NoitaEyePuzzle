#!/usr/bin/env python3
"""Fetch a small page/PDF and extract plain text for step 2203 reading.

Usage: gather_2203_fetch.py URL OUTNAME [--pdf-pages A-B]
Writes generated/<OUTNAME> and generated/<OUTNAME>.txt (PDF text layer only).
Keeps replies small: caller uses grep/sed to view slices.
"""
import sys
import subprocess
from pathlib import Path

GEN = Path(__file__).resolve().parent.parent / "results" / "gather_2203_20261130" / "generated"
GEN.mkdir(parents=True, exist_ok=True)


def main() -> None:
    url = sys.argv[1]
    name = sys.argv[2]
    pages = None
    if "--pdf-pages" in sys.argv:
        pages = sys.argv[sys.argv.index("--pdf-pages") + 1]
    ext = ".pdf" if url.lower().endswith(".pdf") or "pdf" in url.lower() else ".html"
    dest = GEN / (name + ext)
    subprocess.run(
        ["curl", "-sSL", "--max-time", "90", "-A",
         "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36", url, "-o", str(dest)],
        check=False,
    )
    size = dest.stat().st_size if dest.exists() else 0
    txt = GEN / (name + ".txt")
    if dest.suffix == ".pdf" and size > 2000:
        import fitz  # PyMuPDF

        doc = fitz.open(dest)
        if pages:
            a, b = pages.split("-")
            rng = range(int(a) - 1, min(int(b), doc.page_count))
        else:
            rng = range(doc.page_count)
        with txt.open("w") as fh:
            for i in rng:
                fh.write(f"\n===== page {i + 1} =====\n")
                fh.write(doc[i].get_text())
        print(f"pdf bytes={size} pages={doc.page_count} txt={txt.stat().st_size}")
    else:
        print(f"bytes={size} saved={dest}")


if __name__ == "__main__":
    main()
