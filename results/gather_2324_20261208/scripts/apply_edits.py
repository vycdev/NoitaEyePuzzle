#!/usr/bin/env python3
"""Step 2324 stages 2-6: apply apply.tsv to notes/gather/TEST_DOCKET_20261208.md.

Every replacement is an exact full-line match, asserted to occur exactly once.
Only the named cells and the count sentences are touched.
"""
import os, sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..', '..'))
P = os.path.join(ROOT, 'notes', 'gather', 'TEST_DOCKET_20261208.md')
S = " (2320's receipt, applied at 2324)"

EDITS = [
# --- stage 2: eleven cost cells (full row lines) ---
("| 1 | I2237-9 (+I2237-17, I2304-8) | equal labels at lag two against the memory-1 chain; the signed profile is the same pass | about 1 h | C4, C13, L18 | live |",
 "| 1 | I2237-9 (+I2237-17, I2304-8) | equal labels at lag two against the memory-1 chain; the signed profile is the same pass | 20\u201330 min plus a shuffled-label null" + S + " | C4, C13, L18 | live |"),
("| 8 | I2251-4 | East 5 at the two disjoint full-coverage cells | 30 min | East/West pairing (L5) | live |",
 "| 8 | I2251-4 | East 5 at the two disjoint full-coverage cells | ~20 min" + S + " | East/West pairing (L5) | live |"),
("| 14 | I2237-4 | union of forced pairs against an unconstrained sheet | 30 min | 2303 C3 | live |",
 "| 14 | I2237-4 | union of forced pairs against an unconstrained sheet | 20\u201330 min, bookkeeping" + S + " | 2303 C3 | live |"),
("| 17 | I2281-1 | shared 24-glyph opening as devise | 25 min | C2, C13 | live |",
 "| 17 | I2281-1 | shared 24-glyph opening as devise | 45 min, published positions and counts only" + S + " | C2, C13 | live |"),
("| 18 | I2290-10 | one subset with a changed convention | 40 min | head convention | live |",
 "| 18 | I2290-10 | one subset with a changed convention | 1 h" + S + " | head convention | live |"),
("| 20 | I2251-2 | random 5/4 re-split of the Jaccard | 1 h | L9 | live |",
 "| 20 | I2251-2 | random 5/4 re-split of the Jaccard | ~30 min" + S + " | L9 | live |"),
("| 26 | I2248-1 | Korean ASCII string against East 1 | 45 min | L15 | live |",
 "| 26 | I2248-1 | Korean ASCII string against East 1 | ~20\u201330 min, no key fitting, published text only" + S + " | L15 | live |"),
("| 33 | I2240-16 | period match above 2 | not stated | periodic structure | live |",
 "| 33 | I2240-16 | period match above 2 | 30 min, linear" + S + " | periodic structure | live |"),
("| 34 | I2247-8 | Finnish doubled-letter rate as an alias budget | bookkeeping | C8 | live |",
 "| 34 | I2247-8 | Finnish doubled-letter rate as an alias budget | 30 min, no naming" + S + " | C8 | live |"),
("| 36 | I2274-19 | can the shared run be quoted alone, as a tag | 30 min (45 in IDEAS) | M14, L8 | live |",
 "| 36 | I2274-19 | can the shared run be quoted alone, as a tag | 45 min, positions only, deferred" + S + " | M14, L8 | live |"),
("| 39 | I2274-18 | tail-to-head continuation of messages | not stated | L8 | live |",
 "| 39 | I2274-18 | tail-to-head continuation of messages | 45 min, positions only" + S + " | L8 | live |"),
# --- stage 4: two unresolved cost cells ---
("| 3 | I2294-2 | are positions 2\u20133 a header field | 10 min | opening C6, C11 | live |",
 "| 3 | I2294-2 | are positions 2\u20133 a header field | 10 min (ledger only); cost unresolved: its own note prints no figure | opening C6, C11 | live |"),
("| 12 | I2277-10 | recurring value in the discriminator slot | 30 min | head/slot reading | live |",
 "| 12 | I2277-10 | recurring value in the discriminator slot | 30 min (docket only); cost unresolved: its own note prints no figure | head/slot reading | live |"),
# --- stage 3: two strikes ---
("| 13 | I2237-10 | pooled or per-body published counts | 30\u201345 min | C3, C14 | live |",
 "| 13 | I2237-10 | pooled or per-body published counts | 30\u201345 min | C3, C14 | struck at 2237: a pooling audit of our own record, not a test of the eyes; kept for numbering, do not run |"),
("| 25 | I2244-17 | no-double rule as a scoring filter | about 1 h | M8, M9, L18 | live |",
 "| 25 | I2244-17 | no-double rule as a scoring filter | about 1 h | M8, M9, L18 | struck at 2244: an audit of how the record states fact 11, predicting a wording correction rather than anything about the glyphs; kept for numbering, do not run |"),
# --- stage 5: two ledger facts ---
("| 19 | F2229-17 | lag-2/3 shortfall under a deck-cipher null | 2\u20133 h | C10 | live |",
 "| 19 | F2229-17 | lag-2/3 shortfall under a deck-cipher null | 2\u20133 h | C10 | ledger fact, not an idea; pointer GATHER_2229.md:289 |"),
("| 27 | F2288-26 | is raw 2 the second body cell, so the shared 5 is a body cell | 15 min | 2305 C6, C11; I2294-2's base | live |",
 "| 27 | F2288-26 | is raw 2 the second body cell, so the shared 5 is a body cell | 15 min | 2305 C6, C11; I2294-2's base | ledger fact, not an idea; pointer GATHER_2288.md:271 (fact table) |"),
# --- stage 5 consequence: a fact must not appear in a sitting ---
("| 6 | English and Finnish corpora plus simulated deck-cipher plants | 19 | 2\u20133 h | stop when the shortfall is inside or outside the retraction's bands |",
 "| 6 | English and Finnish corpora plus simulated deck-cipher plants | none: 19 is a ledger fact, not a test (2324) | \u2014 (no test) | not runnable: its only row is a fact, not a test |"),
("Every test 1\u201320 sits in exactly one sitting; sitting 1 is not a new test but the shared stream the\nsix counting tests all read.",
 "Every test 1\u201320 sits in exactly one sitting, except 19: `F2229-17` is rowed as a ledger fact at 2324,\nso sitting 6 now carries no test; sitting 1 is not a new test but the shared stream the six counting\ntests all read. Row 13 (`I2237-10`) is struck at 2237 and is not to be run, so sitting 1's \"about\n4.5 h\" over-counts by that row's 30\u201345 min as printed."),
# --- stage 6: the count sentences ---
("   tests printed only in their notes gives 255 distinct test ids, of which 43 are docketed (41\n   runnable live tests, two of them with a cost unknown, and 2 live but blocked by the image rule);",
 "   tests printed only in their notes gives 255 distinct test ids, of which 43 rows are docketed:\n   39 live tests (35 priced, two with a cost unknown, 2 blocked by the image rule), 2 ledger facts\n   and 2 struck rows kept for numbering;"),
("   merged, so the docket contains no struck id.",
 "   merged. Two docketed ids are struck in the journal itself, `I2237-10` at 2237 and `I2244-17` at\n   2244; both stay in place for numbering, marked do not run, so the docket holds two struck ids."),
("printed in its top table). After the strikes **43 tests are docketed (41 runnable live, two of them\nwith a cost unknown, and 2 image-blocked)**;",
 "printed in its top table). After the strikes **43 rows are docketed: 39 live tests (35 priced, two\nwith a cost unknown, 2 image-blocked), 2 ledger facts that are not tests, and 2 struck rows kept for\nnumbering**;"),
]

def main():
    text = open(P, encoding='utf-8').read()
    for old, new in EDITS:
        n = text.count(old)
        if n != 1:
            print('FAIL count', n, old[:70])
            sys.exit(1)
        text = text.replace(old, new)
    open(P, 'w', encoding='utf-8').write(text)
    print('applied', len(EDITS), 'replacements')

if __name__ == '__main__':
    main()
