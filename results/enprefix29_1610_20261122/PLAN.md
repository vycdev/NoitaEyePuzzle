# ENPREFIX29 · frozen remedy benchmark · step 1610

This is development on opened synthetic W4, 29-card, nine-message packets. Freeze this plan, its worker code, the five baseline cells and the supplied-prefix masks before any remedy benchmark. Use the pinned step 1605 Phase A formula and CaDiCaL build, seed 1409, one thread, no port encoding changes and no C1 adjustment. Each plant call gets 900 measured-awake seconds, 4 GiB RSS, a 6 GiB launch disk floor and no simultaneous solver. The complete task has 12,600 awake seconds with 180 seconds reserved for closeout.

## Rationale and fixed interventions

The frozen 960 English EN0 formula has 7,405,671 clauses against 7,340,662 for Finnish FI1. Their counts reached 397,266 and 47,104 conflicts. In the equal-budget instrumented comparison, English EN0 had 19 two-step return anchors against 43 for FI1. At the 65,536th decision callback, the active move/reset trail left every read reachable in both cases. It forced the first two reads in each EN0 body and the first four to six in FI1. Move rows 26 and 19 and destination sites 15, 14 and 17 were prominent in EN0's learned clauses. These observations motivate the following fixed order.

1. **Return clauses.** For each consecutive repeat of a glyph, compute its pure-advance walk from each observed endpoint. If pure advance misses the other endpoint, both walks independently need at least one displaced site. Add the two signed disjunctions, omit tautologies and deduplicate. A declaration of zero displacements along either walk would contradict the observed return, so every original key obeys the added clauses.
2. **Displaced sites first.** Leave the formula intact. Choose the four most frequent move rows in the supplied transitions. Rank diagonal variables by the sum of inverse clause lengths over their appearances in the return clauses. Ask CaDiCaL to try displacing up to ten voted sites per row, with site index breaking ties. The callback supplies a decision preference without assigning any required literal or rejecting any model.
3. **Prefix ladder.** Build a relaxed first pass with transport for the first three quarters of every body. Keep the full opening domains and deck anchors. Delay the remaining transport links and the unchanged prefix-path implications. Spend up to 60 awake seconds on the relaxation and keep its learned clauses in the same solver. If a short-pass key exists, use its entries as phase preferences. Append all remaining clauses for the full search. The early CNF is a subset of the full formula.

Each intervention must match the exact prefix-key set on the same 84 independent brute-force toys before benchmarking. Keep all cap statuses and replays.

## Execution and pass rule

Use capped cases in this order so an early stop still covers both cut lengths.

1. 1580 EN0 at 960, true F layout `stride-01`.
2. 1605 EN1 at 770, true floor layout.
3. 1580 EN1 at 960, true F layout `stride-11`.

Then run the two baseline regressions, 1605 EN0 floor at 770 and 1580 FI1 F at 960. Drop the remainder of a remedy if both of its first two plant calls cap. Drop the third remedy if fewer than 2,160 awake seconds remain before its first call. The 640 additions were conditional on fewer than two primary English caps.

The worker returns its first key supported by the known prefix. Scoring independently replays the key on all nine prefixes and then decrypts the full packet forward. A read requires at least 1,007 correct letters and exactly matching ciphertext under a legal key, which also certifies every residual with frozen step 1605 grading. A regression must again produce a prefix key and meet any grade it met in the baseline.

For each new read, run its pinned matched shuffle. If its prefix is identical, reuse the verified prefix key as a phase preference for the full control. If different, give the frozen prefix worker 60 seconds. A prefix proof of UNSAT suffices. Otherwise give the frozen full-ending enumerator 900 seconds to find its first legal ending. A bound reached without a witness is silent within budget. A legal nine-message shuffle certificate or exact toy mismatch yields UNSOUND.

ENPREFIX-READS requires one remedy to read at least two of the three English caps, preserve both regressions and keep all triggered shuffles silent. If several pass, choose the most reads, breaking ties by the order above. A qualified read without a passing remedy yields ENPREFIX-PARTIAL. Zero additional reads yields ENPREFIX-CAPS.

If a remedy passes with at least 3,000 awake seconds left, use that remedy on the archived 1604 survivors for both English 960 plants with F readers withheld. Preserve each archived order and interleave the two plants with 240 seconds per layout. Retry up to the first three capped layouts per plant at 900 seconds when the time limit permits. Replay each prefix key with the original 1604 ending procedure, unchanged C1 and the same 1,007-letter grade. Rerun both matched shuffles across the complete 82-layout 1604 refuter before the plant search. The two previously recovered Finnish cells are carried through as development context. Stop in time for closeout and report which layouts ran.
