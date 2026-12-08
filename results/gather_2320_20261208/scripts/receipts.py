#!/usr/bin/env python3
"""Step 2320 receipt builder. Record repair: no statistic is computed here.

Every figure written into a receipt is copied from a text read by grep; the script
only formats rows whose content was verified by eye first.
"""
import csv, json, os

ROOT = "/Users/vycdev/code/NoitaEyePuzzle"
OUT = f"{ROOT}/results/gather_2320_20261208"
src = json.load(open(f"{ROOT}/generated/gather_2320/recon.json"))

# per-id verdicts, verified by reading each owning gather row (see ctx.py output)
# class: docket-vs-ledger comparison from 2318's docket_costs.tsv
NOTE = {
 "I2294-2": ("GATHER_2294.md:519", "<none printed>", "unresolved"),
 "I2278-5": ("GATHER_2278.md:562", "25 min, positions only", "ok"),
 "I2258-1": ("GATHER_2258.md:259", "~15 min including a hand re-count of the printed support", "ok"),
 "I2251-4": ("GATHER_2251.md:860", "~20 min", "correct"),
 "I2278-1": ("GATHER_2278.md:558", "30 min, positions and lengths only", "ok"),
 "I2295-4": ("GATHER_2295.md:1005", "1 (read off existing gap tables; no key, no search)", "correct"),
 "I2288-7": ("GATHER_2288.md:309", "~30 min, no cipher work", "ok"),
 "I2277-10": ("GATHER_2277.md:220", "<none printed>", "unresolved"),
 "I2274-20": ("GATHER_2274.md:428", "45 min, published images only, deferred by this step's rules", "ok"),
 "I2298-6": ("GATHER_2298.md:638", "1 (positions only; no key, no search)", "ok"),
 "I2281-1": ("GATHER_2281.md:661", "45 min, published positions and counts only", "ok"),
 "I2290-10": ("GATHER_2290.md:644", "shape and placement bookkeeping only; no fitting and no counts at 83, 1,027, the window lengths or the panel counts; 1 h", "ok"),
 "I2251-2": ("GATHER_2251.md:858", "~30 min", "correct"),
 "I2270-4": ("GATHER_2270.md:549", "1 h", "ok"),
 "I2295-3": ("GATHER_2295.md:1004", "1 (label-rate and position profile; no key)", "ok"),
 "I2256-6": ("GATHER_2256.md:721", "1 h, naming-free", "ok"),
 "I2248-1": ("GATHER_2248.md:299", "~20–30 min, no key fitting, published text only", "correct"),
 "I2281-5": ("GATHER_2281.md:665", "30 min, published positions only", "ok"),
 "I2301-9": ("GATHER_2301.md:1300", "1", "ok"),
 "I2281-11": ("GATHER_2281.md:671", "45 min, published positions only; no scoring", "ok"),
 "I2247-8": ("GATHER_2247.md:955", "30 min, no naming", "ok"),
 "I2281-13": ("GATHER_2281.md:673", "45 min, published positions only; no scoring", "ok"),
 "I2274-19": ("GATHER_2274.md:427", "45 min, positions only, deferred", "ok"),
 "I2288-8": ("GATHER_2288.md:310", "~45 min, a count with a declared rule, no key fitting", "ok"),
 "I2274-18": ("GATHER_2274.md:426", "45 min, positions only", "ok"),
 "I2244-5": ("GATHER_2244.md:566", "1 h", "ok"),
 "I2288-9": ("GATHER_2288.md:311", "~45 min", "ok"),
 "I2234-1": ("GATHER_2234.md:567", "30 min", "ok"),
}

AFTER = {
 "I2251-4": "~20 min (cost from its own gather row, step 2320)",
 "I2295-4": "1 h, read off existing gap tables; no key, no search (cost from its own gather row, step 2320)",
 "I2251-2": "~30 min (cost from its own gather row, step 2320)",
 "I2248-1": "~20–30 min, no key fitting, published text only (cost from its own gather row, step 2320)",
}

REASON = {
 "I2251-4": "ledger 30 min vs note ~20 min: figure differs, cell corrected",
 "I2295-4": "ledger 30 min vs note's bare 1 (read as 1 h, the 2315/2318 convention): figure differs, cell corrected",
 "I2251-2": "ledger 1 h vs note ~30 min: figure differs, cell corrected",
 "I2248-1": "ledger 45 min vs note ~20–30 min: figure differs, cell corrected (outside the declared 25; see note)",
 "I2294-2": "note prints no time figure; ledger left byte-identical, conflict recorded as unresolved",
 "I2277-10": "note prints no time figure; ledger left byte-identical, conflict recorded as unresolved",
}

DOCKET_ACTION = {
 "I2294-2": "unresolved, no printed figure; docket's 10 min is an estimate by 2305",
 "I2277-10": "unresolved, no printed figure; docket's 30 min is an estimate by 2305",
 "I2281-1": "update docket cell to 45 min, published positions and counts only",
 "I2290-10": "update docket cell to the note's 1 h (docket prints 40 min, an estimate by 2305)",
 "I2247-8": "update docket cell to 30 min, no naming (docket prints bookkeeping)",
 "I2274-19": "update docket cell to 45 min, positions only, deferred (docket prints 30 min)",
 "I2274-18": "update docket cell to 45 min, positions only (docket prints unpriced)",
 "I2248-1": "update docket cell to ~20–30 min, no key fitting, published text only",
 "I2251-4": "update docket cell to ~20 min (docket 30 min was 2305's estimate)",
 "I2251-2": "update docket cell to ~30 min (docket 1 h was 2305's estimate)",
 "I2295-4": "keep: docket's about 1 h matches the note's printed 1 h",
}

IDENT = {"I2288-9", "I2248-1", "I2234-1"}
FIGDIFF = {"I2295-4", "I2277-10", "I2281-1", "I2290-10", "I2247-8", "I2274-19", "I2274-18"}

def write(name, header, rows):
    with open(f"{OUT}/{name}", "w", encoding="utf-8", newline="") as fh:
        w = csv.writer(fh, delimiter="\t", lineterminator="\n")
        w.writerow(header)
        for r in rows:
            w.writerow(r)

def main():
    os.makedirs(OUT, exist_ok=True)
    recon = []
    align = []
    corrections = []
    for r in src:
        i = r["id"]
        n_where, n_print, n_status = NOTE.get(i, ("<fact row>", "<no cost column>", "n/a"))
        lc = r["ledger_cost"]
        after = AFTER.get(i, lc)
        if lc is None:
            klass = "no-ledger-row"
        elif i in IDENT:
            klass = "identical"
        elif i in FIGDIFF:
            klass = "figure-differing"
        else:
            klass = "unit-or-wording-only"
        recon.append([r["no"], i, r["docket_cost"], r["docket_owner"], r["ledger_n"] or "",
                      lc if lc is not None else "<ABSENT-FROM-LEDGER>", r["ledger_status"] or "", klass])
        if lc is not None and i in NOTE:
            align.append([r["no"], i, r["docket_cost"], after, n_print, n_where,
                          n_status if n_status != "ok" else "keep, ledger figure matches its own gather row",
                          DOCKET_ACTION.get(i, "keep: docket figure matches the note" if n_status == "ok" else "")])
        if i in AFTER:
            corrections.append([i, r["ledger_n"], lc, after, n_where, n_print, REASON[i],
                                "outside the declared 25" if i == "I2248-1" else "in the 25"])
    write("recon.tsv", ["no","id","docket_cost","docket_cost_owner","ledger_line","ledger_cost","ledger_status","class"], recon)
    write("cost_alignments.tsv",
          ["no","id","docket_cost","ledger_cost_after","note_printed","source_row","ledger_verdict","action"],
          align)
    write("cost_corrections.tsv",
          ["id","ledger_line","cell_before","cell_after","source_row","note_printed","reason","scope"],
          corrections)
    print("recon", len(recon), "align", len(align), "corrections", len(corrections))

main()
