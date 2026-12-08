"""Per-id journal verdict table for step 2320's continuation (read-only).

Uses the hit list journal_scan.py wrote, then records the verdict for each id:
struck where its own iteration's result names it as struck, live otherwise. The
two struck verdicts are hand-entered from the verbatim clauses; nothing is
inferred by keyword search, because the journal writes strike lists with
shorthand ranges ("-3", "-10") that a per-id search cannot see.
"""
import collections

hits = collections.defaultdict(list)
for l in open("results/gather_2320_20261208/continuation/journal_hits.tsv", encoding="utf-8").read().splitlines()[1:]:
    ident, line, heading, text = l.split("\t")
    hits[ident].append((int(line), heading, text))

ids = [l.strip() for l in open("results/gather_2320_20261208/continuation/docket_ids.txt") if l.strip()]

STRUCK = {
    "I2237-10": ("struck", "## Iteration 2237 result (journal line 37795): \"-10 (a pooling audit of our own record, not a test of the eyes)\""),
    "I2244-17": ("struck", "## Iteration 2244 result (journal line 37973): \"I2244-17 (an audit of how the record states fact 11, predicting a wording correction rather than anything about the glyphs)\""),
}
# ids named individually in a stand-list by their own iteration's result
STAND = {
    "I2237-4": "2237 result: \"The 13 that stand are I2237-2, -4, -6, -9, -11, -12, -13, -14, -15, -16, -17, -18 and -20\"",
    "I2237-9": "same 2237 stand-list",
    "I2237-11": "same 2237 stand-list",
    "I2237-15": "same 2237 stand-list",
    "I2237-18": "same 2237 stand-list",
}

out = ["id\texact_id_hits\theading_of_first_hit\tverdict\tevidence"]
for ident in ids:
    h = hits.get(ident, [])
    if ident in STRUCK:
        verdict, why = STRUCK[ident]
    else:
        verdict = "live"
        why = STAND.get(ident, "not named in any strike list; no exact-id hit" if not h else "not named in any strike list; see heading")
    first = h[0][1] if h else "-"
    out.append(f"{ident}\t{len(h)}\t{first}\t{verdict}\t{why}")
open("results/gather_2320_20261208/continuation/journal_screen.tsv", "w", encoding="utf-8").write("\n".join(out) + "\n")
print("\n".join(out[:6]))
print("rows", len(out) - 1, "struck", sum(1 for r in out[1:] if "\tstruck\t" in r))
