"""Does each docket row's cited rank name the docketed id? (read-only, continuation)

Resolves the docket's source cell against the ranking the citing step actually
printed:
  2303 and 2304 -> that step's ranking file in results/gather_<step>_20261208/
  2305          -> the printed table in notes/gather/SYNTHESIS_opening.md (the
                   results ranking.tsv orders by rate and is not the printed list)
A mismatch or an absent rank would be a provenance defect in the docket
(reported, never edited).
"""
import csv
import re

def load_tsv(path):
    m = {}
    with open(path, encoding="utf-8") as f:
        for row in csv.DictReader(f, delimiter="\t"):
            rank = (row.get("rank") or "").strip()
            tid = (row.get("test_id") or row.get("id") or "").strip()
            if rank:
                m[rank] = tid
    return m

def load_table(path):
    m = {}
    for l in open(path, encoding="utf-8"):
        cells = [c.strip() for c in l.strip().strip("|").split("|")]
        if len(cells) >= 2 and cells[0].isdigit():
            m[cells[0]] = cells[1].strip("`")
    return m

FILES = {
    ("2303", ""): "results/gather_2303_20261208/ranking.tsv",
    ("2304", ""): "results/gather_2304_20261208/ranked_tests.tsv",
    ("2305", ""): "notes/gather/SYNTHESIS_opening.md",
    ("2305", "printed"): "notes/gather/SYNTHESIS_opening.md",
    ("2305", "pass-3"): "results/gather_2305_20261208/ranking_pass3.tsv",
    ("2305", "pass-6"): "results/gather_2305_20261208/ranking_pass6.tsv",
}
cache = {}
rows = [l.split("\t") for l in open("results/gather_2307_20261208/docket.tsv", encoding="utf-8").read().splitlines()[1:]]
out = ["no\tid\tsource_cell\tresolved\tverdict"]
for r in rows:
    no, ident, source = r[0], r[1], r[10]
    m = re.search(r"(230[345])\s+(printed\s+)?(pass-\d\s+)?rank\s+(\d+)", source)
    if not m:
        out.append(f"{no}\t{ident}\t{source}\t-\tskip (no rank)")
        continue
    step, printed, pas, rank = m.group(1), m.group(2), (m.group(3) or "").strip(), m.group(4)
    key = (step, pas or ("printed" if printed else ""))
    path = FILES[key]
    if path not in cache:
        cache[path] = load_table(path) if path.endswith(".md") else load_tsv(path)
    tid = cache[path].get(rank, "")
    verdict = "match" if tid == ident else ("ABSENT" if not tid else f"MISMATCH ({tid})")
    out.append(f"{no}\t{ident}\t{source}\t{path.split('/')[-1]}:{rank}\t{verdict}")
open("results/gather_2320_20261208/continuation/docket_provenance.tsv", "w", encoding="utf-8").write("\n".join(out) + "\n")
bad = [l for l in out[1:] if "match" not in l and "skip" not in l]
print("rows", len(out) - 1, "non-match", len(bad))
print("\n".join(bad))
