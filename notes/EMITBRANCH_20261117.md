# EMITBRANCH — step 1379, November 17, 2026

**No blank-start recovery: 0/4 blank-start plant calls returned at least 98%; best certified accuracy unavailable.** No fresh handoff qualifies. No Eye input or recovery-gate credit. Capped search is UNKNOWN for family exclusion. Readable synthetic text appeared in supplied-row diagnostics and known-key checks.

W4: 29 cards, 27 letters including space, readers floor(29x/27), reset each message; emit, cyclic advance, then a permutation touching at most four positions. Structural row 0 is identity. All other rows and all names start blank. The same open 1377 packets supply 766/1027 prefix characters at 75% and 511/1027 at 50%; no fresh case or source was opened.

**Stage 0 PASS.** Both orders, DFS and uncapped best-first, exhaust the same five W4 and two L1249 toy texts as independent brute force (544,320 / 226,800 key candidates). Every toy witness re-encrypts. MRV exactly matches the unchanged 1377 search at 128 nodes, including deepest 24 emissions, domains, failures, propagation counts and frontier. Emit with true rows/blank names recovers EN0 exactly at 50%; wrong prefix is UNSAT. Known-key round trips pass both languages at all nine lengths: 18 messages / 2,054 characters.

**Frozen ordering.** Choose the lowest hidden position, ties by message order, then its letter. Retain this exact emission observation in the state. Explain it backward from the supplied-prefix deck: filter singleton endpoints, then MRV among unresolved move/trajectory cells on its viable path. Resolve that observation before choosing the next letter; fall back to prefix MRV when all emissions are explained. Existing permutation/composition propagators, legal catalogue, physical certifier, 20,000-state / 256 MiB frontier limits, priority formula and abstention margin remain unchanged. Priority uses mean order-5 S + 0.35×decided fraction (empty −3.5); a retained letter observation counts as decided before its move dependencies finish. This is a bounded heuristic with no optimality guarantee.

**Blank runs.** Each 75% call has a 600 s ceiling; 50% uses 600 s. Outputs are sealed before grading and independently replayed under legal W4 keys. “—” means no certificate. Partials are not recoveries. BEAM_EXHAUSTED means only the retained, pruned beam emptied; CAPPED means the time limit; neither proves full exhaustion.

|Case|Texts|Best/worst /1027|Return|Emissions (1377)|Rows/names|End|
|---|---:|---:|---|---:|---:|---|
|w4_en0_p75|0|—|none; abstain|9 (24)|2/1|BEAM_EXHAUSTED|
|w4_fi0_p75|0|—|none; abstain|9 (27)|1/2|CAPPED|
|null_p75|0|—|none; abstain|36 (55)|3/4|CAPPED|
|w4_en0_p50|0|—|none; abstain|36 (9)|1/5|CAPPED|
|w4_fi0_p50|0|—|none; abstain|9 (62)|1/1|CAPPED|
|null_p50|0|—|none; abstain|55 (55)|1/8|CAPPED|

Both nulls return nothing and are clean. Rule 1360 requires unknown-suffix mean order-4 score ≥−2.46; top-two S gap ≤0.00533242768 abstains. No 75% plant reaches 98%, so EN1/FI1 at 50% are not run. The 1334 annealer had 618 EN / 596 FI correct without certificates; no certificate means no numerical accuracy comparison here.

**Scoring visibility.** MRV controls run 60 s each. S-character counts below sum scored character occurrences at enqueue per 1,000 expanded nodes, rather than distinct characters. Emit scores assigned observations; MRV scores physically traced hidden letters. Depths compare different budgets. Emissions count physically explained known prefixes, separately from assigned hidden letters.

|Case|Emit/MRV depth|Emit/MRV S characters per 1,000 nodes|Max assigned hidden|
|---|---:|---:|---:|
|w4_en0_p75|9/24|20944.6/0.0|11|
|w4_fi0_p75|9/27|22520.2/0.0|23|
|null_p75|36/55|25332.5/0.0|9|
|w4_en0_p50|36/9|7561.5/0.0|8|
|w4_fi0_p50|9/50|21955.9/0.0|11|
|null_p50|55/37|14963.8/0.0|5|

**Row ladder at 50%.** Supply the seven most frequent nonzero hidden-suffix letters' true rows (ties by letter ID), identity additionally; all names blank. Try the nested four only for languages where seven certifies; 300 s/call. The nested four rows are EN SPACE/e/t/n and FI SPACE/i/l/s, plus identity. Historical 1377 used thirteen random rows, so selection rules differ.

|Supplied rows|Texts|Best/worst /1027|Return|Emissions|Rows/names|End|
|---|---:|---:|---|---:|---:|---|
|ladder7_en|2947|1023/1010|none; abstain|511|27/29|CAPPED|
|ladder7_fi|1013|1027/1022|1026; S -2.032116; 1360 pass|511|21/29|CAPPED|
|ladder4_en|2927|1023/1010|none; abstain|511|27/29|CAPPED|
|ladder4_fi|1007|1027/1022|1026; S -2.032116; 1360 pass|511|21/29|CAPPED|

Finnish returns have one differing character, certified ciphertext-equivalent by two legal keys and exact nine-message replay; supplied-row diagnostics earn no gate credit.

83-card diagnostics: ix83_en75: 0 texts, 9 emissions, return none, status CAPPED; ix83_null75: 0 texts, 9 emissions, return none, status CAPPED. Both calls have 600 s ceilings and independent legal all-nine replay; null clean. The saved native four-gram path was outside the read allowlist and remained unopened; the existing frozen 1379 table supplies auxiliary leaf statistics. Frozen S alone governs priority/selection; legal certification is unchanged. The English 50% depth gain triggered this diagnostic. No fresh plant, long-job request or actual-input run. Development and supplied-row successes earn no owner-gate credit.

Start 2026-11-17T16:48:34Z; initial disk 65.61 GiB free. Research close 4443.4/12,600 awake seconds. Two single-thread workers maximum; timed/reaped children, 3 GiB RSS guard, 6 GiB disk floor; peak 469.9 MiB. Frozen pins replay. Bulk: generated/em1379; receipts: results/emitbranch_1379_20261117. No private/Eye/fresh input, other-clone write, long job, install, external post or system change.

NEXT: Test space-only and single-row ablations of the successful four-row W4 scaffold on these same open plants, with all names blank and the solver frozen.
