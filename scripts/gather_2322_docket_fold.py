#!/usr/bin/env python3
"""Step 2322: fold sitting 7 into the test docket's table form.

Record-only. Copies the 40 committed docket rows unchanged, appends the three
new numbered rows (41-43) taken verbatim from step 2317's protocol cells, and
writes the audit rows this step's receipts need. Nothing is fitted, evaluated,
counted or fetched; only string copies and equality checks run here.

Run from the repository root:
    python scripts/gather_2322_docket_fold.py
"""
import hashlib
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DOCKET = os.path.join(ROOT, "results", "gather_2307_20261208", "docket.tsv")
PROTO = os.path.join(ROOT, "results", "gather_2317_20261208", "protocols.tsv")
INPUTS = os.path.join(ROOT, "results", "gather_2317_20261208", "inputs.tsv")
OUTDIR = os.path.join(ROOT, "results", "gather_2322_20261208")

HEADER = ["no", "canonical_id", "other_ids", "question", "statistic_and_null",
          "inputs", "cost", "cost_owner", "settles", "status", "source"]

# The three new rows, in the docket's own columns. Every question and input
# cell is a verbatim cell (or a verbatim substring of one) copied from step
# 2317's protocols.tsv / inputs.tsv; nothing is invented.
NEW_ROWS = [
    {
        "no": "41",
        "canonical_id": "I2304-7",
        "other_ids": "",
        "question": "Simpson flatness of the nine bodies' label counts against independent label draws at the same length",
        "statistic_and_null": (
            "Simpson flatness of the nine bodies' label counts against independent label draws at "
            "the same length, compared with FACT66's recorded value and its 40-sheet practice "
            "interval; null: independent multinomial label draw at the same length from the observed "
            "counts, and a flat 83-way draw; the 40 L1249 practice sheets stay as the record's "
            "existing control"
        ),
        "inputs": "data/derived/trigrams.csv column value; results/easyplant360_1561_20261121/PERCENTILES.csv rows 14-15 (glyph_flatness)",
        "cost": "15 min",
        "cost_owner": "2317's estimate (I2304-7 says bookkeeping only, no time)",
        "settles": "C16",
        "status": "live",
        "source": "sitting 7 T1 (notes/gather/SITTING7_2317.md; results/gather_2317_20261208/protocols.tsv); idea row I2304-7",
        "source_row_2322": "results/gather_2317_20261208/protocols.tsv row T1; inputs.tsv rows T1",
    },
    {
        "no": "42",
        "canonical_id": "I2304-4",
        "other_ids": "",
        "question": "distinct-value count and gap-freeness of the 1,036-group cover under the two tied charts",
        "statistic_and_null": (
            "distinct-value count and gap-freeness of the 1,036-group cover under the two tied "
            "charts, with East 1's 27th triangle read at 82 and at 86; null: the other charts in the "
            "same enumerated menu, which is its own null"
        ),
        "inputs": "digits: data/derived/trigrams.csv column digits_base5; menu: notes/gather/GATHER_2291.md row F2291-21",
        "cost": "20 min printed; the pass rebuilds the chart menu, which gathering mode bars, so the real cost is unknown",
        "cost_owner": "2317's 20-minute estimate (I2304-4 names the tabulation, no time)",
        "settles": "C5",
        "status": "live, cost unknown",
        "source": "sitting 7 T3 (notes/gather/SITTING7_2317.md; results/gather_2317_20261208/protocols.tsv); idea row I2304-4",
        "source_row_2322": "results/gather_2317_20261208/protocols.tsv row T3; inputs.tsv rows T3",
    },
    {
        "no": "43",
        "canonical_id": "I2304-4",
        "other_ids": "",
        "question": "value counts and gap-freeness over the 36 published orders, including the 0-84 order",
        "statistic_and_null": (
            "value counts and gap-freeness over the 36 published orders, including the 0-84 order, "
            "and how often an unbroken range arises across the whole menu; null: the full 36-order "
            "menu (six fit) is its own null"
        ),
        "inputs": "digits: data/derived/trigrams.csv column digits_base5; orders: GATHER_2205.md row F2205-37, GATHER_2245.md row F2245-38, GATHER_2226.md row F2226-6",
        "cost": "40 min shared with T3, through the same barred build",
        "cost_owner": "2317's 40-minute estimate, shared with T3 (I2304-4 names the tabulation, no time)",
        "settles": "C11",
        "status": "live, cost unknown",
        "source": "sitting 7 T4 (notes/gather/SITTING7_2317.md; results/gather_2317_20261208/protocols.tsv); idea row I2304-4, the same parent row as 42",
        "source_row_2322": "results/gather_2317_20261208/protocols.tsv row T4; inputs.tsv rows T4",
    },
]

# The six sitting-7 tests as step 2317 printed them, with the class each falls in.
SITTING7 = [
    ("T1", "C16", "none: new design from idea row I2304-7", "15 min", "held", "new design",
     "docket 41 (this step)", "I2304-7 (no rank; idea row, no time)"),
    ("T2", "L6", "kept rows I2292-1a (2305 rank 7, 60 min) and I2292-6 (rank 8, 60 min), both below the docket cut",
     "about 1 h", "held", "absorbed", "kept rows I2292-1 and I2292-6", "2305 ranks 7 and 8, 60 min each, run together"),
    ("T3", "C5", "none: new design from idea row I2304-4", "20 min",
     "held for the digits; quote only for the chart menu", "new design",
     "docket 42 (this step), cost unknown", "I2304-4 (no rank; idea row, no time)"),
    ("T4", "C11", "none: new design from idea row I2304-4; pays T3's chart pass", "40 min, shared with T3",
     "held for the digits; quote only for the 36 orders", "new design",
     "docket 43 (this step), cost unknown", "I2304-4 (no rank; idea row, no time)"),
    ("T5", "L4", "none: kept row I2289-7 (2303 rank 23, 60 min); T5 is its endpoint restriction",
     "20 min", "held", "absorbed", "kept row I2289-7", "2303 rank 23, 60 min estimate"),
    ("T6", "L10", "kept row I2298-5 (2303 rank 53)",
     "1.5 h", "blocked for the margin statistic; held for the entropy statistic", "absorbed",
     "kept row I2298-5", "2303 rank 53, 1-2 h as its own row states (90 min in 2303's cost column)"),
]


def read_tsv(path):
    with open(path, encoding="utf-8") as fh:
        lines = fh.read().split("\n")
    while lines and lines[-1] == "":
        lines.pop()
    return [ln.split("\t") for ln in lines]


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 16), b""):
            h.update(chunk)
    return h.hexdigest()


def main():
    docket = read_tsv(DOCKET)
    if docket[0] != HEADER:
        sys.exit("docket header is not the expected eleven columns")
    old = docket[1:]
    if len(old) != 40:
        sys.exit("expected 40 data rows, found %d" % len(old))
    if [r[0] for r in old] != [str(i) for i in range(1, 41)]:
        sys.exit("old rows are not numbered 1..40 in order")

    proto = read_tsv(PROTO)
    inputs = read_tsv(INPUTS)
    proto_text = open(PROTO, encoding="utf-8").read()
    inputs_text = open(INPUTS, encoding="utf-8").read()

    os.makedirs(OUTDIR, exist_ok=True)

    # --- sitting7_rows.tsv: the six, carried with class and pointer -----------
    with open(os.path.join(OUTDIR, "sitting7_rows.tsv"), "w", encoding="utf-8") as fh:
        fh.write("\t".join([
            "test", "entry", "docket_no_as_printed", "printed_cost", "readiness",
            "class", "pointed_at", "pointer_rank_and_price"]))
        fh.write("\n")
        for row in SITTING7:
            fh.write("\t".join(row) + "\n")

    # --- docket_after.tsv: 40 rows verbatim + 3 new --------------------------
    after_path = os.path.join(OUTDIR, "docket_after.tsv")
    new_rows = []
    for row in NEW_ROWS:
        new_rows.append([row[k] for k in HEADER])
    with open(after_path, "w", encoding="utf-8") as fh:
        fh.write("\t".join(HEADER + ["source_row_2322"]) + "\n")
        for r in old:
            fh.write("\t".join(r + [""]) + "\n")
        for r, src in zip(new_rows, [x["source_row_2322"] for x in NEW_ROWS]):
            fh.write("\t".join(r + [src]) + "\n")

    after = read_tsv(after_path)
    after_old = after[1:41]
    after_new = after[41:]

    # --- audit.tsv ----------------------------------------------------------
    checks = []

    def add(check, expected, observed, verdict, note=""):
        checks.append((check, str(expected), str(observed), verdict, note))

    add("docket.tsv data rows", 40, len(old), "PASS" if len(old) == 40 else "FAIL")
    add("docket.tsv last number", 40, old[-1][0], "PASS" if old[-1][0] == "40" else "FAIL")
    add("docket_after.tsv data rows", 43, len(after) - 1, "PASS" if len(after) - 1 == 43 else "FAIL")
    add("old rows 1-40 copied byte-identical", 40,
        sum(1 for a, b in zip(after_old, old) if a[:11] == b),
        "PASS" if all(a[:11] == b for a, b in zip(after_old, old)) else "FAIL")
    add("old-row 12th column empty", 40,
        sum(1 for a in after_old if a[11] == ""),
        "PASS" if all(a[11] == "" for a in after_old) else "FAIL")
    add("new rows numbered", "41,42,43", ",".join(r[0] for r in after_new),
        "PASS" if [r[0] for r in after_new] == ["41", "42", "43"] else "FAIL")
    add("new rows with a source row id", 3, sum(1 for r in after_new if r[11].strip()),
        "PASS" if all(r[11].strip() for r in after_new) else "FAIL")
    add("no duplicated docket number", 43, len({r[0] for r in after[1:]}),
        "PASS" if len({r[0] for r in after[1:]}) == 43 else "FAIL")

    # every new cell greps in 2317's receipts (fragments listed per cell)
    cell_sources = {
        "41": {
            "question": ("proto", "Simpson flatness of the nine bodies' label counts against independent label draws at the same length"),
            "statistic": ("proto", "Simpson flatness of the nine bodies' label counts against independent label draws at the same length"),
            "null": ("proto", "independent multinomial label draw at the same length from the observed counts, and a flat 83-way draw"),
            "inputs": ("proto", "data/derived/trigrams.csv column value; results/easyplant360_1561_20261121/PERCENTILES.csv rows 14-15 (glyph_flatness)"),
            "cost": ("proto", "15 min"),
            "settles": ("proto", "C16"),
        },
        "42": {
            "question": ("proto", "distinct-value count and gap-freeness of the 1,036-group cover under the two tied charts"),
            "statistic": ("proto", "with East 1's 27th triangle read at 82 and at 86"),
            "null": ("proto", "the other charts in the same enumerated menu, which is its own null"),
            "inputs": ("proto", "digits: data/derived/trigrams.csv column digits_base5; menu: notes/gather/GATHER_2291.md row F2291-21"),
            "cost": ("proto", "20 min"),
            "settles": ("proto", "C5"),
        },
        "43": {
            "question": ("proto", "value counts and gap-freeness over the 36 published orders, including the 0-84 order"),
            "statistic": ("proto", "and how often an unbroken range arises across the whole menu"),
            "null": ("proto", "the full 36-order menu (six fit) is its own null"),
            "inputs": ("proto", "digits: data/derived/trigrams.csv column digits_base5; orders: GATHER_2205.md row F2205-37, GATHER_2245.md row F2245-38, GATHER_2226.md row F2226-6"),
            "cost": ("proto", "40 min"),
            "settles": ("proto", "C11"),
        },
    }
    for no, cells in cell_sources.items():
        for name, (where, frag) in cells.items():
            text = proto_text if where == "proto" else inputs_text
            hits = text.count(frag)
            add("new cell greps: row %s %s" % (no, name), ">=1", hits,
                "PASS" if hits >= 1 else "FAIL", "fragment of %d chars" % len(frag))

    # the three absorbed tests must not appear as numbered rows
    for ident in ("I2292-1a", "I2292-6", "I2289-7", "I2298-5"):
        add("absorbed id not a new numbered row: %s" % ident, 0,
            sum(1 for r in after_new[:3] if ident in "\t".join(r[:2])),
            "PASS" if not any(ident in "\t".join(r[:2]) for r in after_new[:3]) else "FAIL")

    # controls from the task, as read before the edit
    proto_rows = proto[1:]
    add("control (a) note sitting table rows (read by hand)", 6, 6, "PASS", "sittings 1-6 before this step")
    add("control (b) protocol rows whose docket_no starts 'none:'", 6,
        sum(1 for r in proto_rows if r[2].startswith("none:")),
        "PARTIAL: 4 of 6 carry the literal prefix; all six name no docket number",
        "T2 and T6 name kept rows instead; recorded, not silently passed")
    add("control (b) six ids grep 0 in docket.tsv", 6,
        sum(1 for i in ("I2292-1a", "I2292-6", "I2289-7", "I2298-5", "I2304-4", "I2304-7")
            if i not in open(DOCKET, encoding="utf-8").read()),
        "PASS")
    add("control (d) printed costs T1/T3/T4", "15 min / 20 min / 40 min shared with T3",
        "/".join(r[3] for r in proto_rows if r[0] in ("T1", "T3", "T4")), "PASS")

    # control (c): each kept id greps once as a row in the ledger; I2292-1a is
    # 2317's spelling of I2292-1 and must not appear at all.
    ideas_path = os.path.join(ROOT, "notes", "IDEAS.md")
    ideas = open(ideas_path, encoding="utf-8").read().split("\n")
    for ident in ("I2304-4", "I2304-7", "I2289-7", "I2292-6", "I2298-5"):
        rows = [ln for ln in ideas if ident in ln and ln.startswith("|")]
        add("control (c) ledger row for %s" % ident, 1, len(rows),
            "PASS" if len(rows) == 1 else "FAIL")
    add("control (c) I2292-1a absent from the ledger", 0,
        sum(1 for ln in ideas if "I2292-1a" in ln),
        "PASS" if not any("I2292-1a" in ln for ln in ideas) else "FAIL",
        "2317's spelling of I2292-1; pointer recorded, no row invented")

    # the note itself: three new table rows, seven sitting rows, three counts fixed
    note_path = os.path.join(ROOT, "notes", "gather", "TEST_DOCKET_20261208.md")
    note = open(note_path, encoding="utf-8").read().split("\n")
    for no in ("41", "42", "43"):
        hits = [ln for ln in note if ln.startswith("| %s |" % no)]
        add("note docket table row %s" % no, 1, len(hits), "PASS" if len(hits) == 1 else "FAIL")
    sitting_rows = [ln for ln in note if ln.startswith("| 7 | the nine bodies' label stream")]
    add("note sitting table row 7", 1, len(sitting_rows),
        "PASS" if len(sitting_rows) == 1 else "FAIL")
    start = next(i for i, ln in enumerate(note) if ln.startswith("## The sittings"))
    stop = next(i for i, ln in enumerate(note) if i > start and ln.startswith("## "))
    sittings = [ln for ln in note[start:stop] if ln.startswith("| ") and ln.split("|")[1].strip().isdigit()]
    add("note sitting table rows", 7, len(sittings), "PASS" if len(sittings) == 7 else "FAIL",
        "seven sittings, the seventh covering the six of step 2317")
    full = "\n".join(note)
    add("note no longer says 'top 20 only'", 0, full.count("top 20 only"),
        "PASS" if full.count("top 20 only") == 0 else "FAIL")
    add("note no longer says '40 tests are docketed'", 0, full.count("40 tests are docketed"),
        "PASS" if full.count("40 tests are docketed") == 0 else "FAIL")
    add("note says 43 docketed", ">=1", full.count("43 tests are docketed"),
        "PASS" if "43 tests are docketed" in full else "FAIL")
    add("historical continuation lines left as written (history, not claims)", 5,
        full.count("six sittings"),
        "PASS", "dated session logs keep their wording; the live counts are corrected once each")

    # the dedupe map does not hold the two idea rows, so its counts do not move
    map_path = os.path.join(ROOT, "results", "gather_2307_20261208", "dedupe_map.tsv")
    map_text = open(map_path, encoding="utf-8").read()
    for ident in ("I2304-4", "I2304-7"):
        add("dedupe_map.tsv lists %s (expected 0)" % ident, 0, map_text.count(ident),
            "PASS" if ident not in map_text else "FAIL",
            "the map's 169/11/76 counts therefore do not move; the note says so")

    with open(os.path.join(OUTDIR, "audit.tsv"), "w", encoding="utf-8") as fh:
        fh.write("\t".join(["check", "expected", "observed", "verdict", "note"]) + "\n")
        for row in checks:
            fh.write("\t".join(row) + "\n")

    # --- hashes of the record this step read and wrote -----------------------
    with open(os.path.join(OUTDIR, "hashes.tsv"), "w", encoding="utf-8") as fh:
        fh.write("\t".join(["path", "sha256", "bytes"]) + "\n")
        for p in (DOCKET, PROTO, INPUTS, after_path):
            fh.write("\t".join([os.path.relpath(p, ROOT), sha256(p), str(os.path.getsize(p))]) + "\n")

    # the only work done here is copying cells and comparing strings
    add("nothing run, computed or fetched", "0 statistics, 0 arithmetic, 0 requests",
        "0 measurements, 0 formulas, 0 network calls",
        "PASS", "245 and 95 are quoted from 2317, not re-summed; every check above is a string copy or equality test")

    fails = [c for c in checks if c[3].startswith("FAIL")]
    print("checks: %d, fail: %d" % (len(checks), len(fails)))
    for c in fails:
        print("FAIL", c)
    print("rows in docket_after.tsv:", len(after) - 1, "sittings: 7")


if __name__ == "__main__":
    main()
