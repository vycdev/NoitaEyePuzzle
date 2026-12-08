#!/usr/bin/env python3
"""Step 2321 verifier: does every held phrase grep on the line that carries its id,
and does every transcript row appear verbatim in the body it was taken from?

Read-only.  It opens the five gather notes, the synthesis, and (if present) the
four bodies cached under generated/gather2321/.  It writes one TSV of results.
No puzzle digit is read and no chart or order is measured.
"""
import os
import re
import sys
import unicodedata

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
REC = os.path.join(ROOT, "results", "gather_2321_20261208")
BODIES = os.path.join(ROOT, "generated", "gather2321")

QUOTES = {
    "\u201c": '"', "\u201d": '"', "\u2018": "'", "\u2019": "'",
    "\u2014": "-", "\u2013": "-", "\u2026": "...", "\u00a0": " ",
}


def norm(s: str) -> str:
    s = unicodedata.normalize("NFKC", s)
    for a, b in QUOTES.items():
        s = s.replace(a, b)
    # the transcripts declare "markup stripped": drop wikitext bold and unwrap
    # [url label] links to their label, and drop table pipes / cell separators so a
    # table row copied across lines compares equal.
    s = s.replace("'''", "").replace("''", "")
    s = re.sub(r"\[https?://\S+\s+([^\]]+)\]", r"\1", s)
    s = re.sub(r"\[\[([^\]|]+)\|([^\]]+)\]\]", r"\2", s)
    s = re.sub(r"\[\[([^\]]+)\]\]", r"\1", s)
    s = s.replace("|", " ").replace(";", " ")
    return re.sub(r"\s+", " ", s).strip().lower()


def rows(path):
    with open(path, encoding="utf-8") as f:
        head = f.readline().rstrip("\n").split("\t")
        for line in f:
            yield dict(zip(head, line.rstrip("\n").split("\t")))


def main() -> int:
    out = []
    held = list(rows(os.path.join(REC, "held_rows.tsv")))
    for r in held:
        note_path = os.path.join(ROOT, "notes", "gather", r["note"])
        ident = r["id"]
        phrase = norm(r["verbatim_phrase"])
        hits = []
        with open(note_path, encoding="utf-8") as f:
            for n, line in enumerate(f, 1):
                if re.search(r"(?<![A-Za-z0-9-])" + re.escape(ident) + r"(?![0-9])", line):
                    hits.append((n, line))
        found = [n for n, line in hits if phrase in norm(line)]
        link_ok = "yes" if r["link"].strip() else "no"
        out.append((
            "held", ident, r["note"],
            "PASS" if found else "FAIL",
            "%d id-lines; %s" % (len(hits), ("phrase on line %d" % found[0]) if found else "phrase not on any id-line"),
            link_ok,
        ))

    bodies = {
        "S2245-1": [("wiki.wikitext", "S2245-1")],
        "S2205-32": [("cw0.txt", "S2205-32")],
        "S2248-2": [("korean.md", "S2248-2")],
        "S2219-19": [("toboter.py", "S2219-19")],
        "S2205-17": [("lymm_orders.md", "S2205-17")],
        "S2205-18": [("lymm_trigrams.md", "S2205-18")],
        # session 5: the Progress document itself, a body the record holds by id
        # (S2205-3 / S2208-29) but had only quoted second-hand.
        "S2205-3": [("toboter_progress.txt", "S2205-3")],
        # session 5: the Korean log's cited script tree (held source S2248-2).
        "S2248-2alt": [("k_alt1.py", "S2248-2")],
        "S2248-2tri": [("k_tri.py", "S2248-2")],
        # session 5: the directory sheet the record holds as S2211-50.
        "S2211-50": [("emerald.csv", "S2211-50")],
    }
    cached = {}
    for k, v in bodies.items():
        p = os.path.join(BODIES, v[0][0])
        cached[k] = open(p, encoding="utf-8", errors="replace").read() if os.path.exists(p) else None
    for r in rows(os.path.join(REC, "transcripts.tsv")):
        sid = r["source_id"]
        body = cached.get(sid)
        if body is None:
            out.append(("transcript", sid, r["locator"], "NO-BODY-CACHE", "body not cached this session", "-"))
            continue
        text = norm(body)
        parts = [norm(p) for p in re.split(r"\s+/\s+", r["verbatim_text"]) if p.strip()]
        elided = [p for p in parts if p in ("...", "\u2026")]
        parts = [p for p in parts if p not in ("...", "\u2026")]
        miss = [p for p in parts if p not in text]
        out.append((
            "transcript", sid, r["locator"],
            "PASS" if not miss else "FAIL",
            "%d/%d segments found verbatim" % (len(parts) - len(miss), len(parts)),
            "yes" if r["url"].strip() else "no",
        ))
        for m in miss:
            out.append(("transcript-miss", sid, r["locator"], "MISSING", m, "-"))

    dest = os.path.join(REC, "verify_2321.tsv")
    with open(dest, "w", encoding="utf-8") as f:
        f.write("kind\tid\twhere\tresult\tdetail\tlink_present\n")
        for row in out:
            f.write("\t".join(row) + "\n")
    bad = [r for r in out if r[3] in ("FAIL", "MISSING")]
    print("wrote", os.path.relpath(dest, ROOT), "rows", len(out), "failures", len(bad))
    for b in bad:
        print("  ", b[:5])
    return 0


if __name__ == "__main__":
    sys.exit(main())
