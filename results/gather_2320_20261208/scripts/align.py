#!/usr/bin/env python3
"""Step 2320: orphans.tsv and docket_align.tsv from the hand-checked per-id decisions."""
import csv

ROOT = "/Users/vycdev/code/NoitaEyePuzzle"
OUT = f"{ROOT}/results/gather_2320_20261208"

def write(name, header, rows):
    with open(f"{OUT}/{name}", "w", encoding="utf-8", newline="") as fh:
        w = csv.writer(fh, delimiter="\t", lineterminator="\n")
        w.writerow(header)
        for r in rows:
            w.writerow(r)

# id, decision, journal heading, verbatim clause, hits in IDEAS before, where in IDEAS,
# gather row, note-printed cost, gate: id fileable / verdict from source / dedupe / no row present,
# action
ORPHANS = [
 ["I2237-4", "live, already in IDEAS in a pasted pending block", "", "",
  "1", "IDEAS.md:2395, step-2237 pending-rows block", "GATHER_2237.md:953", "20–30 min, bookkeeping",
  "yes / yes (journal: '13 stand' lists -4) / hit is this same row / no id-anchored row, but the pasted block carries it",
  "no row added: pointer at IDEAS.md:2395; docket cell 30 min should read 20–30 min, bookkeeping"],
 ["I2237-9", "live, already in IDEAS in a pasted pending block", "", "",
  "1", "IDEAS.md:2400, step-2237 pending-rows block", "GATHER_2237.md:954", "20–30 min plus a shuffled-label null",
  "yes / yes ('13 stand' lists -9) / hit is this same row / no id-anchored row",
  "no row added: pointer at IDEAS.md:2400; docket cell about 1 h should read 20–30 min plus a shuffled-label null"],
 ["I2237-10", "struck", "## Iteration 2237 result",
  "Struck: I2237-1 …, -3 …, -5 …, -7 …, -8 …, -10 (a pooling audit of our own record, not a test of the eyes), and -19 …",
  "1", "IDEAS.md:2401, step-2237 pending-rows block (still reads live)", "GATHER_2237.md:955", "30–45 min, bookkeeping only",
  "yes / verdict struck / n/a / no row added",
  "no row added; docket cell 30–45 min is for a struck test; the IDEAS paste at 2399 still looks live"],
 ["I2237-11", "live, already in IDEAS in a pasted pending block", "", "",
  "1", "IDEAS.md:2402, step-2237 pending-rows block", "GATHER_2237.md:956", "15–20 min, no solver",
  "yes / yes ('13 stand' lists -11) / hit is this same row / no id-anchored row",
  "no row added: pointer at IDEAS.md:2402; docket cell 15-20 min matches"],
 ["I2237-15", "live, already in IDEAS in a pasted pending block", "", "",
  "1", "IDEAS.md:2407, step-2237 pending-rows block", "GATHER_2237.md:960", "30 min, no solver",
  "yes / yes ('13 stand' lists -15) / hit is this same row / no id-anchored row",
  "no row added: pointer at IDEAS.md:2407; docket cell 30 min matches"],
 ["I2237-18", "live, already in IDEAS in a pasted pending block", "", "",
  "2", "IDEAS.md:2411 (paste) and a prose mention at 1996", "GATHER_2237.md:963", "20–30 min, bookkeeping; no solver, no fit",
  "yes / yes ('13 stand' lists -18) / hit is this same row / no id-anchored row",
  "no row added: pointer at IDEAS.md:2411; docket cell 20-30 min matches"],
 ["I2240-12", "live, already in IDEAS in a pasted pending block", "", "",
  "1", "IDEAS.md:2013, step-2240 tier-1 rows", "GATHER_2240.md:1262", "20 min, literature comparison",
  "yes / no journal entry for the id; the note's own row is unrun / hit is this same row / no id-anchored row",
  "no row added: pointer at IDEAS.md:2013; docket cell 20 min matches"],
 ["I2240-16", "live, already in IDEAS in a pasted pending block", "", "",
  "1", "IDEAS.md:2041, step-2240 third-sitting rows", "GATHER_2240.md:1266", "30 min, linear",
  "yes / no journal entry for the id; note row unrun / hit is this same row / no id-anchored row",
  "no row added: pointer at IDEAS.md:2041; docket cell is unpriced and should read 30 min, linear"],
 ["I2242-7", "live, new ledger row folded", "", "",
  "0", "review restatement at IDEAS.md:2173 (numbered list, no id, no prediction, no status) and the same cross-check as a result in row 2242-F at 2163",
  "GATHER_2242.md:295", "0.5 h: both receipts exist; no eye input",
  "yes / yes ('26 stand'; only -5 and -3 struck) / key-noun grep hit three restatements, none an id-anchored row / no id-anchored row present",
  "folded one five-cell row transcribed verbatim, status 'unrun; folded from GATHER_2242.md at step 2320'"],
 ["I2244-17", "struck", "## Iteration 2244 result",
  "Struck I2244-13 (…), I2244-14 (…) and I2244-17 (an audit of how the record states fact 11, predicting a wording correction rather than anything about the glyphs).",
  "0", "absent", "GATHER_2244.md:566 (adjacent ideas only; no row of its own survives the strike)", "<none; struck>",
  "yes / verdict struck / n/a / no row added",
  "no row added; docket cell about 1 h is for a struck test"],
 ["F2229-17", "not a ledger idea (fact)", "", "",
  "0", "absent", "GATHER_2229.md:289", "no cost column; the fact row prints no time figure",
  "id is a fact row, not an idea / the source's own verdict is a dated retraction (a fact) / n/a / no row",
  "stays out: a fact, not a hypothesis; GATHER_2229.md prints no cost for it, so the docket's 2-3 h has no source row"],
 ["F2288-26", "not a ledger idea (fact)", "", "",
  "0", "absent", "GATHER_2288.md (fact table; no cost column)", "no cost column",
  "id is a fact row, not an idea / the source's own verdict is a convention check (a fact) / n/a / no row",
  "stays out: a fact, not a hypothesis; GATHER_2288.md prints no 15 min, so the docket's cell has no source row"],
]

DOCKET_ALIGN = [
 # id, docket cell, ledger cell after, authoritative figure, source note and row, action
 ["I2237-9", "about 1 h", "20–30 min plus a shuffled-label null (IDEAS.md:2400)", "20–30 min plus a shuffled-label null", "GATHER_2237.md:954", "update docket cell to 20–30 min plus a shuffled-label null"],
 ["I2240-12", "20 min", "20 min, literature comparison (IDEAS.md:2013)", "20 min, literature comparison", "GATHER_2240.md:1262", "keep, resolved by pointer"],
 ["I2294-2", "10 min", "10 min: read four cells (IDEAS.md:236)", "no figure printed", "GATHER_2294.md:519", "unresolved, no printed figure; ledger cell left byte-identical"],
 ["I2237-11", "15-20 min", "15–20 min, no solver (IDEAS.md:2402)", "15–20 min, no solver", "GATHER_2237.md:956", "keep, resolved by pointer"],
 ["I2242-7", "0.5 h", "0.5 h: both receipts exist; no eye input (new row, step 2320)", "0.5 h: both receipts exist; no eye input", "GATHER_2242.md:295", "keep, new row folded"],
 ["I2278-5", "25 min", "25 min, positions only (IDEAS.md:622)", "25 min, positions only", "GATHER_2278.md:562", "keep, resolved by pointer"],
 ["I2258-1", "~15 min", "15 min (IDEAS.md:1378)", "~15 min including a hand re-count of the printed support", "GATHER_2258.md:259", "keep, same figure; unit and wording only"],
 ["I2251-4", "30 min", "~20 min (cost from its own gather row, step 2320)", "~20 min", "GATHER_2251.md:860", "update docket cell to ~20 min"],
 ["I2278-1", "30 min", "30 min, positions and lengths only (IDEAS.md:618)", "30 min, positions and lengths only", "GATHER_2278.md:558", "keep, resolved by pointer"],
 ["I2295-4", "about 1 h", "1 h, read off existing gap tables; no key, no search (cost from its own gather row, step 2320)", "1 h (the note prints a bare 1)", "GATHER_2295.md:1005", "keep: docket and corrected ledger now agree"],
 ["I2288-7", "30 min", "30 min, needs an image read (forbidden here) (IDEAS.md:365)", "~30 min, no cipher work", "GATHER_2288.md:309", "keep, same figure; the docket should carry the no-image block"],
 ["I2277-10", "30 min", "One multiplicity count at the first non-shared position (IDEAS.md:652)", "no figure printed", "GATHER_2277.md:220", "unresolved, no printed figure; ledger cell left byte-identical"],
 ["I2237-10", "30-45 min", "no ledger row; pasted block at IDEAS.md:2401", "struck; the note prints 30–45 min, bookkeeping only", "GATHER_2237.md:955 + ## Iteration 2237 result", "strike the docket cell: the test was struck at 2237"],
 ["I2237-4", "30 min", "20–30 min, bookkeeping (IDEAS.md:2395)", "20–30 min, bookkeeping", "GATHER_2237.md:953", "update docket cell to 20–30 min, bookkeeping"],
 ["I2274-20", "45 min", "45 min, published images only, deferred (IDEAS.md:859)", "45 min, published images only, deferred by this step's rules", "GATHER_2274.md:428", "keep, resolved by pointer"],
 ["I2298-6", "about 1 h", "1 h (cost from its own gather row, step 2318) (IDEAS.md:162)", "1 (positions only; no key, no search), read as 1 h", "GATHER_2298.md:638", "keep, resolved by pointer"],
 ["I2281-1", "25 min", "45 min, positions and counts only (IDEAS.md:528)", "45 min, published positions and counts only", "GATHER_2281.md:661", "update docket cell to 45 min; its 'row states 25 min' citation is wrong"],
 ["I2290-10", "40 min", "…; 1 h (cost from its own gather row, step 2318) (IDEAS.md:402)", "1 h", "GATHER_2290.md:644", "update docket cell to 1 h; its 40 min is an estimate by 2305"],
 ["F2229-17", "2-3 h", "no ledger row (fact)", "no figure printed anywhere", "GATHER_2229.md:289", "not a ledger idea; the docket's 2-3 h has no source row"],
 ["I2251-2", "1 h", "~30 min (cost from its own gather row, step 2320)", "~30 min", "GATHER_2251.md:858", "update docket cell to ~30 min"],
 ["I2270-4", "60 min", "1 h (IDEAS.md:940)", "1 h", "GATHER_2270.md:549", "keep, same figure; unit only"],
 ["I2295-3", "about 1 h", "1 h: label-frequency and neighbour pass (IDEAS.md:241)", "1 (label-rate and position profile; no key), read as 1 h", "GATHER_2295.md:1004", "keep, resolved by pointer"],
 ["I2288-9", "45 min", "45 min (IDEAS.md:367)", "~45 min", "GATHER_2288.md:311", "keep, same figure; unit only"],
 ["I2256-6", "60 min", "1 h, naming-free (IDEAS.md:1530)", "1 h, naming-free", "GATHER_2256.md:721", "keep, same figure; unit only"],
 ["I2244-17", "about 1 h", "no ledger row", "struck", "GATHER_2244.md:566 + ## Iteration 2244 result", "strike the docket cell: the test was struck at 2244"],
 ["I2248-1", "45 min", "~20–30 min, no key fitting, published text only (cost from its own gather row, step 2320)", "~20–30 min, no key fitting, published text only", "GATHER_2248.md:299", "update docket cell to ~20–30 min"],
 ["F2288-26", "15 min", "no ledger row (fact)", "no figure printed", "GATHER_2288.md (fact table)", "not a ledger idea; the docket's 15 min has no source row"],
 ["I2237-18", "20-30 min", "20–30 min, bookkeeping; no solver, no fit (IDEAS.md:2411)", "20–30 min, bookkeeping; no solver, no fit", "GATHER_2237.md:963", "keep, resolved by pointer"],
 ["I2281-5", "30 min", "30 min, published positions only (IDEAS.md:532)", "30 min, published positions only", "GATHER_2281.md:665", "keep, resolved by pointer"],
 ["I2301-9", "60 min", "1 h, positions only (IDEAS.md:53)", "1, read as 1 h", "GATHER_2301.md:1300", "keep, same figure; unit only"],
 ["I2234-1", "30 min", "30 min (IDEAS.md:2481)", "30 min", "GATHER_2234.md:567", "keep, identical"],
 ["I2281-11", "45 min", "45 min, published positions only; no scoring (IDEAS.md:540)", "45 min, published positions only; no scoring", "GATHER_2281.md:671", "keep, resolved by pointer"],
 ["I2240-16", "unpriced (estimate by 2305)", "30 min, linear (IDEAS.md:2041)", "30 min, linear", "GATHER_2240.md:1266", "update docket cell to 30 min, linear"],
 ["I2247-8", "bookkeeping", "30 min, no naming (IDEAS.md:1903)", "30 min, no naming", "GATHER_2247.md:955", "update docket cell to 30 min, no naming"],
 ["I2281-13", "45 min", "45 min, published positions only; no scoring (IDEAS.md:542)", "45 min, published positions only; no scoring", "GATHER_2281.md:673", "keep, resolved by pointer"],
 ["I2274-19", "30 min (the IDEAS row says 45)", "45 min, positions only, deferred (IDEAS.md:858)", "45 min, positions only, deferred", "GATHER_2274.md:427", "update docket cell to 45 min; the docket already flags the conflict"],
 ["I2237-15", "30 min", "30 min, no solver (IDEAS.md:2407)", "30 min, no solver", "GATHER_2237.md:960", "keep, resolved by pointer"],
 ["I2288-8", "45 min", "45 min, a count (IDEAS.md:366)", "~45 min, a count with a declared rule, no key fitting", "GATHER_2288.md:310", "keep, same figure; unit only"],
 ["I2274-18", "unpriced (estimate by 2305)", "45 min, positions only (IDEAS.md:857)", "45 min, positions only", "GATHER_2274.md:426", "update docket cell to 45 min, positions only"],
 ["I2244-5", "about 1 h", "1 h (IDEAS.md:1885)", "1 h", "GATHER_2244.md:566", "keep, same figure; wording only"],
]

def main():
    write("orphans.tsv",
          ["id","decision","journal_heading","verbatim_clause","ideas_hits_before","ideas_where",
           "gather_row","note_printed_cost","gate_checks","action"], ORPHANS)
    assert len(ORPHANS) == 12, len(ORPHANS)
    assert len(DOCKET_ALIGN) == 40, len(DOCKET_ALIGN)
    write("docket_align.tsv",
          ["id","docket_cell","ledger_cell_after","authoritative_figure","source_note_and_row","action"],
          DOCKET_ALIGN)
    print("orphans 12 docket_align 40")

main()
