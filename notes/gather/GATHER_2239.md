# GATHER 2239 — the repository's own untested ideas (lane 3, gathering only)

**Read-only step. No test, solver, fit, statistic, render or script run beyond text search. No Eye input was
read, hashed or fitted. No readable text appeared or was sought.** Start `2026-12-02T01:18:42Z`; every
timestamp in this note came from `date -u` on this Mac. Clean tree at start except another lane's ignored
`generated/oa1347/`, which was left untouched; `notes/pending/step2237_IDEAS_ROWS.md` and the `step2238_*`
files were not opened.

**Counts: 55 sources read, 10 information items, 14 unqueued ideas.** Of the 1,564 dated notes that carry a
`NEXT:`/`untested` line, 96 are not cited by filename in `notes/IDEAS.md`; the fifteen oldest of those were
read in stage 4 and 77 remain unread (listed in the receipts).

## Five-line summary

I read 55 of this repository's own notes: the eight October design notes, the fifteen November family-closing
notes, the A27 queue records, the fifteen oldest notes that mention an untested idea but are cited nowhere in
the ledger, and eleven further notes read to check specific pointers or the live frontier. Almost everything written down was already queued, with 539 next-task lines in the ledger and
1,564 dated notes mentioning an untested or follow-up idea, of which only 96 are uncited. I found fourteen
concrete tests that were never queued, and the cheapest three are a one-hour retry of the Finnish 24-opening
window pilot on the detector's verified four-cell segments only, the anonymous-reader-bank count of forced reset
coordinates that two notes both list as their next task and neither ran, and a boundary-aware opening generator,
because the 2017 ladder could not place either Finnish sheet since both begin with a space. I also found one
unresolved numeric conflict, the "W price" quoted at 34.445/36.947 bits in step 882 and 36.489/40.436 bits in
step 886 with different components and neither note regrading the other. Nothing was decrypted, no glyph was
counted, no readable text appeared, and the next step is to run the cheapest of the fourteen with controls and
fold the result.

## Stage 0 — the "already covered" index used for every row

Texts grepped: `notes/IDEAS.md` (5.69 MB, 539 `NEXT:` lines), `notes/EYE_FACTS.md`, `notes/GATHER_SHORTLIST.md`,
`notes/gather/*.md` (one gather note carries a `NEXT:` line, `gather/GATHER_2167.md`; the others put their ideas in `## Ideas` sections).

Terms tested for each candidate are in the Ideas table, with the result. The search shape was
`grep -c -i "<term>" notes/IDEAS.md` plus `grep -rli "<term>" notes/*.md | grep -v IDEAS`. A term with 0 hits in
the ledger and 1–2 hits in the notes is the signature of an unqueued idea. Terms that had hits and therefore
killed a candidate: `first space` (6), `few swaps` (3), `boundary-aware` (3, other meanings), `affine-compatib`
(1, IDEAS:20674), `guard-aware` (1, IDEAS:33468), `Eye-derived equality sites` (1, IDEAS:33484),
`bidirectional card-path` (1, IDEAS:33312), `last-disturbance` (1, IDEAS:20660), `A2 negative-only`
(1, IDEAS:29303).

Scale of the already-queued pile, for honesty about what "unread" means: 1,564 dated notes (2026-10-12 …
2026-11-29) contain `NEXT:` or `untested`/`never tried`; only 96 of them are not cited by filename in
`notes/IDEAS.md`; the fifteen oldest of those 96 were read for stage 4.

## Stage 1 — the eight October design notes

| S | Note | Bytes | One-line summary | Left open? |
| --- | --- | ---: | --- | --- |
| S2239-1 | `A3_FRAMING_TOPOLOGY_INDEPENDENT_REPLAY_20261030.md` | 3,403 | Stopped A3 checkpoint: scaled forks 1/2/3/5/6 at arities 2/3/2/3/3, nine scaled lengths, 231 unique edges, A3 product `(A)_2^2(A)_3^3` = 7,776, pilot 3.676 s; the leaf-preserving refinement needs exactly three extra branching vertices. | Yes: "not a minimum over deletion, reordering, reset changes, or arbitrary alternate framings" (:7); full A3 agreement "unestablished" (:5) — later done at step 486. |
| S2239-2 | `AFFINE_CERTIFICATES_AND_BOMBE_20261029.md` | 21,843 | M8⁻¹M9 refutes a common affine labelling of all 18 saved maps (fixes 17 labels, moves 54→82 and 73→14); certificate-free maxima 10 (affine) / 4 (translation) / 6 (dihedral); bombe has 0/768 false true-crib rejections, wrong-guess rejection 4.67/8.61/13.90/20.80 % at opening/16/24/32, and never reaches 99 % even with full bodies. | Yes: compatible-subgroup maxima not decided (10-map subset UNKNOWN at 60 s), suffix membership and full moving-deck propagation not in the engine (:87). |
| S2239-3 | `ALPHABET_DOOR_REDTEAM_20261102.md` | 21,905 | Rebuild says the A22/A23 smaller-alphabet door survives (REBUILD_AGREES) and the K tape enters it at 11.37/11.79 bits; 6 covered / 24 uncovered cells; the gap-9 mismatch (8.3–8.7 vs Eye 18) is the trade. | Yes: four unbuilt follow-ups (:211-214), incl. predicting folding's R/J/M effect. |
| S2239-4 | `ALPHABET_SHORTRULE_20261103.md` | 12,227 | 30 short-rule gates: 29 pass 4/4, K1/A29 is LEGALITY_LOOSE (87 legal keys); 119/120 plants, 73 exact, 121,799/123,240 characters; six A30P cells inherit an A30 identity. | Yes: 23 uncovered passing cells held until an M66 inventory exists (:3, :72) — blocked, not run. |
| S2239-5 | `RELATED_TEXT_MODELS_20261025.md` | 21,769 | Best admissible related-text law is a two-class shared shuffle with .04 char edits, fresh rank .224066 and complete-mask 1/2049; edit estimator precision 98.85 %, recall 15.52 %; fixed-rank recency excluded by the 56-rank bound. | Yes, but its NEXT (shared-class + few swaps) was later run (IDEAS:20010). |
| S2239-6 | `WORD_UNITS_AND_CODE_HISTORY_20261024.md` | 17,486 | 9,861 hash-checked source files, 975,072 token starts, 1,717,580 oriented E1/W1 comparisons, 0 complete 98-site matches; six public repos, 1,207 pre-cutoff snapshots, 65 deletions, 78 renames, no authored Eye encoder. | Bounded negative only; no unqueued test except broader tokenizers (vague). |
| S2239-7 | `ANTICIPATORY_BOUNDARY_INFORMATION_20261101.md` | 9,915 | Deck-cover theorem: minimum advice states = chromatic number of the incompatibility graph; ≥3 states (2 bits) at any fixed L≥2, ≤83! states / 414 bits; 1,800-trial cold pilot, 14 faults rejected. | Yes: six unstarted follow-ups (:119-126), incl. pricing minimum expected advice. |
| S2239-8 | `ARC_SOLVER_LADDER_20261102.md` | 13,092 | R1 wall at 812.99 nominal action bits: 0/2 complete in 1,200 s and 392,155,138 nodes; smallest tested analogue N23 already fails at 291.69 bits; 25/27 supplied actions unlock exact text. | Yes: four unbuilt ideas (:126-129); its NEXT (bidirectional) is queued at IDEAS:33312. |

## Stage 2 — the fifteen November family-closing notes

| S | Note | Bytes | One-line summary | Left open? |
| --- | --- | ---: | --- | --- |
| S2239-9 | `WINDOWBANK_20261128.md` | 4,338 | One shared reader bank broke all four old ties and made the true deck best on 8/8 sheets; 0/4 practice decks within 16 swaps with everything withheld; 45,600,200 neighbour decks rejected. | Yes: `dr2003-v1` reader had 0 attempts (:26); its own NEXT (first space) was run at 2017. |
| S2239-10 | `WINDOWCRIB_20261128.md` | 3,932 | 246 exact copy ties gave 0/4 fresh reads at 12 cells and 0/4 at zero; all eight searches capped; a ledger check found steps 1969 and 1972 used different geometry and 2013 a different solver. | Yes: measure reader-site forcing before search (:28). |
| S2239-11 | `WINDOWDECK_20261128.md` | 3,804 | Repeated-window score failed its oracle: one wrong deck beat the planted score and three tied; scores 597/749 … 278/321. | "Recovery within 16 transpositions with the key withheld remains open" (:16) — closed for the supplied schema by 2008. |
| S2239-12 | `WINDOWIMPLY_20261128.md` | 3,740 | Four-glyph trim 269 → 246 pairs; 0/4 plants at 1,200 s; implication gate skipped; both Eye feasibility checks capped, so nothing excluded. | Yes: Eye feasibility unresolved (:66-68). |
| S2239-13 | `WINDOWJOIN_20261128.md` | 3,910 | Detected-window join: recall 3,150/3,650 = 86.30 %, precision 3,244/3,566 = 90.97 %; forcing windows made both practice decks keyless at 24 and 36. | Yes: power gate stopped the 18/12/6/0 rungs and the fresh panel (:17). |
| S2239-14 | `WINDOWLEGAL_20261128.md` | 3,856 | No common 16-card (or 2–35) move satisfies all 18 full windows as literal copies; the minimal contradiction is windows 12/13, mapping glyph 56→5 and glyph 23→5; 365 pairs, 269 after trim. | Clean exclusion; offers a 29-tie guarded cut as an alternative (:18) that the trim later replaced. |
| S2239-15 | `WINDOWTIE_20261128.md` | 4,790 | Window-tied schedule pruning: quarter-depth rejection 70.5 → 86 % with the move and 40 % without; closes window-tied schedule search at the frozen gate. | Yes: disjoint separator/letter glyph sets (:35), still unrun. |
| S2239-16 | `WINDOWMOVE_20261129.md` | 4,561 | Window-seeded space move: exact-deck reads 4/8, sixteen-error reads 2/8; copy ties alone forced all 10–14 active move edges; archived score 62 corrected to 64. | Yes: P12 and Stage 3 closed; space clocks with 16 wrong cards queued as 2071/2072. |
| S2239-17 | `WINDOWSEED_20261129.md` | 4,163 | Copy-window deck seeds failed Gate W on 8/8; true offsets touch ≤31 glyphs while the gate needs 43 correct cards; 13/464 pairs gave the true offset (2.80 %). | Yes: its NEXT (anonymous readers, forced reset positions) is still unrun. |
| S2239-18 | `BANKBEST_20261117.md` | 3,772 | Real-bank recovery 3/8 pilot, 0/2 certified, main and 25 % unrun; FI_a is root UNSAT in 1.057 s, EN1 capped; the 1358 banks lack used true rows 14 (FI_a) and 23 (EN1). | Yes: input-only bank expansion (:29); main unrun. |
| S2239-19 | `BANKSCAN_20261128.md` | 4,089 | Short-gap return test identifies 92/120 practice banks and 39/60 English plants, so false alarm passes and power fails; 15 legal spacings remain untested on the Eyes. | Yes: needs a statistic with EN power ≥45/60 before any Eye use (:21). |
| S2239-20 | `WIDTH83_20261125.md` | 4,337 | At 83 cards width four is the widest passing rung: W4 English/Finnish both certify 1,027/1,027, W6/W8 produce no complete move table. | Yes: practice panel (:29) — but the note's own text says the six searches are "pending" while tabulating them (see F2239-7). |
| S2239-21 | `WIDTHESCALATE29_20261123.md` | 6,859 | Core-guided five-site widening: FI0 recovered a legal key in 185.601 s, EN0/EN1/FI1 capped at 900 s; all four matched shuffles refuted at width five. | Yes: capped roots unresolved; the 960-letter run stayed closed with 7,468 s unused. |
| S2239-22 | `WIDESEP_20261128.md` (step 1993) | 3,694 | Widened 36-cell reader missed its pilot gate: 0/4 decks, all four capped near 900 s; key description 565.67–763.45 bits by size, 769.03 at 36. | Yes: fixed-size reader with true move sizes (:26). |
| S2239-23 | `ZEROREAD_20261125.md` | 5,629 | Zero supplied letters: 7-card practice reads 1,018/1,027 in both languages, both shuffles keyless, all four 9-card runs capped; 83-card key is 996.8 bits. | Closed by extrapolation only: 43/57/83 cards are "outside a 48-hour run" from one censored point (see F2239-8). |

**Families stopped or closed with an open branch still in them** (the notes' own words, not a reclassification):
the window-tied schedule family (2028) "closes … at the frozen gate" while reporting that move-withheld gains
appear only from the 50 % cut upward (S2239-15); the short-gap bank-return test (2038) stopped when its power
gate failed and left all 15 legal spacings untested on the Eyes (S2239-19); real-bank recovery (1373) stopped
after its pilot with the main and 25 % arms unrun (S2239-18); the zero-letter ladder (1750) was closed by an
extrapolation rather than by a measurement at 11 cards (S2239-23); the copy-window deck-seed family (2081)
failed Gate W and left the anonymous-reader count unrun (S2239-17); and the window-copy line
(1969/2011/2013/2048) left the clean-segment and reader-forcing questions unasked even though the reader and
space-clock work continued strongly through steps 2084–2098 (S2239-55, -54; S2239-13, -12, -10). **Where two notes give different values for the same quantity:** only F2239-1 survived
the two-pointer and no-supersession test; F2239-3 is a differing pair of altered-tree totals that step 486
explicitly reconciles, so it is history, not a conflict.

## Stage 3 — the queue and the joint-work record

| S | Note | Bytes | One-line summary |
| --- | --- | ---: | --- |
| S2239-24 | `ACTJOB_20261110.md` | 14,631 | Tail diagnostic recovers 2/4 synthetic texts under the owner rule (1,026/1,027 and 1,024/1,027), 0/4 strict Klein; six 3,600 s rungs UNRUN_TIME_LIMIT; conditional 44 h job never submitted. |
| S2239-25 | `ACTGATE_20261110.md` | 7,749 | The frozen four-book gate on the same 1241 construction: GATE_FAIL, 0/4 owner, 0/4 strict; closest plant 1,005/1,027 = 97.86 %, two characters under the 1,007 threshold. |
| S2239-26 | `B2EYE_JOINTLONG_20261103.md` | 9,210 | B2 A27 Eye run EYE_EMPTY: four nulls plus parent all 0 legal keys over 20,381,986,305 word/settings; "aggregate max-depth bins 57/54/51/49 for nulls and 54 for parent". |
| S2239-27 | `A27_EYE_RUN_20261102.md` | 7,314 | Step 947: B3 gate pass and Eye empty; L1/H2/T1/H3/B2 deferred; per-body longest prefixes UNAVAILABLE_FROM_FROZEN_COUNTERS. |
| S2239-28 | `A27_EYE_RUN_REST_20261103.md` | 7,816 | Step 952: L1 pass and Eye empty; H2 forecast 101.545 min vs 93.554 available, so H2/T1/H3/B2 deferred; four gate books shared. |
| S2239-29 | `A27_EYE_RUN_FINAL_20261103.md` | 9,107 | Step 957: H2 and T1 pass and are Eye-empty; H3/B2 DEFERRED_TO_SLOT; aggregate counters H2 56, T1 54. |

**Deferred, abandoned or superseded (dated, with pointers).** 2026-11-02: L1/H2/T1/H3/B2 deferred from lane 1
to lane 3 (`A27_EYE_RUN_20261102.md:10-14`) — none "failed". 2026-11-03: H2/T1/H3/B2 deferred on the machine
budget (`A27_EYE_RUN_REST_20261103.md:11-14`, `:32`). 2026-11-03: H3/B2 deferred to the long-job slot with
forecasts 86.625/96.239 min (`A27_EYE_RUN_FINAL_20261103.md:13-14`, `:43-45`) — H3 was never run; B2 ran at
964 instead. 2026-11-03: B2's preregistered follow-ups were explicitly conditional on a solved arm
(`B2EYE_JOINTLONG_20261103.md:35`) and no arm solved, so they never triggered. 2026-11-03: step 969's Stage 4
blocked on a missing M66 inventory, 23 cells held (`ALPHABET_SHORTRULE_20261103.md:5`, `:72`). 2026-11-10:
six 3,600 s rungs never ran (`ACTJOB_20261110.md:55-62`); the 44 h job was never submitted (`:68`); the
independent packet replay was blocked by the allowlist and remains a claim (`:85`). 2026-11-10: the 1244 gate
forbade any job after 0/4 (`ACTGATE_20261110.md:44`). **Stale numbers later corrected:** archived score 62 →
64 (`WINDOWMOVE_20261129.md:9`); the A30P name/space alias (`ALPHABET_SHORTRULE_20261103.md:15-17`); the
"coverage 25" reading, corrected to 25/26 with used missing rows (`BANKBEST_20261117.md:17`); the altered-tree
totals 270 vs 267, reconciled at `A3_FRAMING_COMPLETE_INDEPENDENT_CENSUS_20261030.md:25`.

## Stage 4 — the second list (fifteen oldest uncited notes)

Selection: of 1,564 dated notes carrying `NEXT:` or `untested`/`never tried`, 96 are not cited by filename in
`notes/IDEAS.md`; the fifteen earliest were read, all from 2026-10-17, 2026-10-27 and 2026-10-29. They are
mostly independent red-team audits, and their `NEXT:` lines are engineering rehearsals — re-seal the report,
re-run with the full finalizer, repeat on a fresh synthetic cohort — rather than tests that predict something
about the published glyphs or resolve a record claim; **one stage-4 note nevertheless carried a genuine fresh-source
test** (I2239-13, the K0 run-statistic band), and the other fourteen did not. That is a
finding about where the abandoned branches sit: they are in the design and family-closing notes, not in the
audit tail. One stage-4 queue item is also already closed by a later note: the atlas replication proposed at
`CONTEXT_ATLAS_INDEPENDENT_REDTEAM_20261029.md:71` exists as
`CONTEXT_ATLAS_PROSPECTIVE_REPLICATION_20261029.md`.

| S | Note | Bytes | One-line summary |
| --- | --- | ---: | --- |
| S2239-30 | `WINDOW_BLOCKER_20261017.md` | 4,362 | Documents the October 17 impasse and the two approved deadline follow-ups; the affine decision was not achieved and one prior control remained untested. |
| S2239-31 | `RAPID_FIRE_MARATHON_3_20261027.md` | 16,135 | Thirty ideas, twenty bounded tests, 19 NOTHING / 1 UNCLEAR / 0 SIGNAL; longest computation 118.138 s; NEXT is a plaintext-dependent RNG call-count test on fresh simulations. |
| S2239-32 | `CIPHERTEXT_ONLY_N7_REDTEAM_COMPLETION_20261029.md` | 5,300 | Certificate serialization repair passed, but the frozen report's seed replay asserted, so the four-plant main was never generated; no legal-plant result. |
| S2239-33 | `CLASS_GATED_DOSE_INDEPENDENT_REDTEAM_20261029.md` | 13,255 | Original and regenerated physical results agree, but all 64 gated key serialization hashes differ because the exporter adds three derived metadata fields. |
| S2239-34 | `CONTEXT_ATLAS_INDEPENDENT_REDTEAM_20261029.md` | 12,280 | AC3/DC3 atlas rebuilt: 32 groups, 192 packets, zero residuals, six floor decisions agree; prospective replication later exists at `CONTEXT_ATLAS_PROSPECTIVE_REPLICATION_20261029.md`. |
| S2239-35 | `COPY_ESTIMATOR_CAPABILITY_REDTEAM_20261029.md` | 7,818 | 576-packet fresh copy-estimator replication fails capability: 4/16, 11/16, 12/16 within ±.07 against 13/16 required. |
| S2239-36 | `CORRUPTION_SENSITIVITY_INDEPENDENT_REBUILD_20261029.md` | 8,529 | 320/320 observations; pooled joint-six counts 43/35/21/18/13 of 64 at quotas 0/.10/.25/.50/.75; zero compared-field differences. |
| S2239-37 | `DIRECTIONAL_SCORE_COMPLETE_CENSUS_20261029.md` | 7,771 | Endpoint floors equal 1/257; detections TB3 0/64, shifted TB3 44/64, Q4 0/64, O3 0/64 against a 52 threshold, so capability STOP. |
| S2239-38 | `DISCRIMINATOR_FEATURES_INDEPENDENT_REDTEAM_20261029.md` | 18,498 | FEATURE_DISCREPANCY over 512 packets and 5,120 vectors, 525,824 characters replayed; the producer omission mask is corrected only prospectively. |
| S2239-39 | `LF3_INDEPENDENT_REPLICATION_20261029.md` | 11,312 | LF3 JOINT DOES_NOT_REPLICATE: E8 fell against paired K0 in 50 of 64 groups, sign p = 3.53×10⁻⁶; 9 of 10 reference items inside their intervals. |
| S2239-40 | `LF4_S2_PROVENANCE_20261029.md` | 17,431 | 5,426 K0 vs 3,056 LF4 S2 returns in 64 paired groups; the +2,370 gap decomposes exactly into 4,923 losses − 2,553 gains with zero eligibility difference over 73,728 opportunities. |
| S2239-41 | `MARATHON17_POWER_INDEPENDENT_20261029.md` | 6,815 | Independent rebuild reproduces the six historical joint counts and the CAPABILITY FAIL; the three saved contrasts are planning proxies, not BC4/SG4/LR4 measurements. |
| S2239-42 | `MARATHON19_SAVED_SHAPE_CENSUS_20261029.md` | 11,962 | Informed recount of 544 saved originals (896 rows with 352 block nulls); NEXT is a fresh preregistered LF4-vs-K0 long-return study. |
| S2239-43 | `S01F_COPY_FAILURE_TRACES_20261029.md` | 9,225 | 32 saved pairs replay (64 packets, 65,728 characters), 2,070 maximal windows; S01 1,316 vs S01F 1,571 first contradictions, overlapping not independent. |
| S2239-44 | `SAVED_LAG_HUMP_CENSUS_20261029.md` | 10,370 | 3,456 synthetic packets agree between continuation census and recount; descriptive only, no kernel or family claim. |

## Additional sources read outside the staged lists

| S | Note | Bytes | One-line summary |
| --- | --- | ---: | --- |
| S2239-45 | `ALPHABET_GUARD_DOORS_20261102.md` (lines 40-141) | 19,493 | Step 882: A22/A23 ALPHA kernels qualify at 34.445/36.947 bits; fold adds 484.36/199.22 equal pairs; NAT folding lowers G2 but keeps median M at 11; four follow-ups. |
| S2239-46 | `PASSAGE_MAP_GROUP_STRUCTURE_20261029.md` | 20,621 | Saved maps: union components 81+1+1 (labels 28 and 35 isolated), 2,480 identity words ≤4 with 396 certified, W1→E2 not powers of one g, chart bound 3≤B≤19; affine solver pilot FAIL, maxima unknown. |
| S2239-47 | `A3_FRAMING_COMPLETE_INDEPENDENT_CENSUS_20261030.md` | 8,657 | Step 486: A2 0/8,192 legal, A3 7,776/1,594,323 legal, 10,015,488 characters per N; three extra branching vertices proved necessary and attained; altered totals 267 here vs 270 at step 402. |
| S2239-48 | `SOFTWINDOW_20261128.md` | 3,708 | Step 1972 retractable windows: Finnish 24-opening read 1,027/1,027 in 437.17 s, English capped with 3/27 sites, 3 false dropped / 1 true dropped; power of clean subsets open. |
| S2239-49 | `BANK2_20261117.md` | 5,318 | Step 1358: two-step banks certify 2/4 (EN_a, FI0) vs 0/4 one-step; coverage column out of 26 (EN_a 26, FI_a 25, EN1 25, FI0 26); FI_a letter 14 lexicographic fill. |
| S2239-50 | `DECKSEED_20261128.md` | 4,589 | Step 2017: only the complete pre-window schedule recovers 3/4 decks (26,0,0,0 swaps); 1/2/3/5/8 supplied spaces give 0/4; the 1967 opening generator misses both Finnish sheets because they begin with a space. |
| S2239-51 | `DECKSYNC_20261129.md` | 4,174 | Step 2067: Gate O fails at 15.83 % (633/4,000) and 24.2 % pooled against 30 %; 3,210/8,216 reads land at the reset-frame position; NEXT is the anonymous-reader-bank count. |
| S2239-52 | `K0_RUN_STATISTIC_BAND_20261030.md` | 5,314 | Step 557: K0 band over 384 groups — Lmax quantiles 2/3/7, N4 0/0/3, N8 0/0/0, RF .0274/.2034/.4768; 1/384 groups reach Lmax ≥13 and the joint Lmax≥13 and RF≥26/83 is 0/384; the Eye reads 13/2/1/26-of-83, outside the 97.5 % Lmax endpoint 7. |
| S2239-53 | `ORBITS_20261116.md` | 4,921 | Step 1337: the repaired S3 arrow union is 81+1+1 (isolates 28 and 35, 485 arrows), U is one component (894 arrows) but only through window 17; all 940 certified S3 repairs stay disconnected; dropping window 17 leaves 79+1+1+1+1; the power gate fails, so descriptive only. |
| S2239-54 | `READGATE_20261129.md` | 4,439 | Step 2098 (newest read gate): with the exact deck, advance and both sites supplied, 4/4 certified reads (2 exact) and 0/4 control witnesses; second-site race kept 4/8 true sites, the four misses ranking 69/72/74/74, just outside the starting 64. |
| S2239-55 | `TWOMOVERSITE_20261129.md` | 3,107 | Step 2084: 12/16 sheets read with both sites supplied, 8 exact; the old score chose the wrong extra site on every English sheet, and the true site's opening ranks were 60, 64, 38, 79, 10, 63, 1, 4. |

## Information items

Each carries two exact pointers. Where a later note explicitly reconciles or supersedes a value, it is marked
**history** and not counted as a conflict.

| F | Item | Pointer A (earlier) | Pointer B (later) | Status |
| --- | --- | --- | --- | --- |
| F2239-1 | The same named "W price" is computed with different components and quoted at different values. A: `ALPHABET_GUARD_DOORS_20261102.md:48-49` gives 34.445/36.947 bits, defined at `:60` as "log2 of the product of both alphabet menus plus Σletters log2(proposed/accepted)". B: `ALPHABET_DOOR_REDTEAM_20261102.md:49` gives 36.489/40.436 bits, defined at `:40` as the action rejection sum "plus log2(1280)=10.321928 grid bits", and says the 882 numbers are "preserved … does not replace". | step 882, 2026-11-02 | step 886, 2026-11-02 | **Conflict, unresolved**: the two definitions differ by alphabet-menu bits vs grid bits, the gap is 2.044/3.489 bits, and neither note regrades the other or states which is the price of the law. The ledger carries only 882's pair (`IDEAS.md:33465`), while `36.489` and `40.436` have **0** hits in `IDEAS.md`, so the later independent sample never reached the ledger. |
| F2239-2 | The 246 copy ties are used as exact equalities while the parent detector has 90.97 % precision on practice. A: `WINDOWJOIN_20261128.md:7` — 3,244/3,566 detected pairs had equal plaintext (90.97 %), recall 86.30 %, measured on practice decks with planted copies. B: `WINDOWCRIB_20261128.md:7` freezes "18 spans and 246 distinct post-fork, unequal-clock pairs" and `WINDOWTIE_20261128.md:7` equates the space flag at "each of the 246 repaired aligned cell pairs". | 1969, 2026-11-28 | 2028/2048, 2026-11-28 | **Unreplicated load-bearing premise**: if the parent detector's precision transfers, roughly 22 of the 246 ties are expected false; the repaired set is filtered differently, but no note records the expected false count in the 246 or shows the trim removed the false ties. |
| F2239-3 | Two different altered-tree totals for "the altered binary tree". A: `A3_FRAMING_TOPOLOGY_INDEPENDENT_REPLAY_20261030.md:7` gives lengths 25,27,31,26,35,32,31,32,31 (total 270, 234 unique edges). B: `A3_FRAMING_COMPLETE_INDEPENDENT_CENSUS_20261030.md:25` gives 25,27,31,27,34,32,31,31,29 (total 267) and states they are "distinct valid refinements, not conflicting counts". | 2026-10-30 (step 438) | 2026-10-30 (step 486) | **History**: reconciled by B; counted only so that any later note quoting "270" or "267" names its refinement. |
| F2239-4 | Per-body depths are declared unavailable, yet aggregate maxima are quoted as depths. A: `A27_EYE_RUN_FINAL_20261103.md:37` — "Per-body longest prefixes remain UNAVAILABLE_FROM_FROZEN_COUNTERS"; the same sentence appears at `A27_EYE_RUN_20261102.md:28`. B: `B2EYE_JOINTLONG_20261103.md:15` — "Existing aggregate max-depth bins are 57/54/51/49 for nulls and 54 for parent". | 2026-11-02/03 | 2026-11-03 | **Overloaded quantity**: the 56/54 figures are aggregate matched characters across bodies, not depths; a note quoting them as depth implies a per-body measurement the record says does not exist. |
| F2239-5 | Four A27 rule passes are not four independent replications: they share one four-book gate set. A: `A27_EYE_RUN_REST_20261103.md:16` — "Four gate books are shared across the non-B2 rules, so this is not independent source replication." B: `A27_EYE_RUN_FINAL_20261103.md:16` — "The shared four source books are not independent source replications." | 2026-11-03 (step 952) | 2026-11-03 (step 957) | **Record fact**: B3/L1/H2/T1 each pass 4/4 with empty nulls, but the 98 % evidence rests on four books, so the four passes are four rules, not four independent source replications. |
| F2239-6 | A capability claim that did not transfer. A: `ACTJOB_20261110.md:3` — "The tail variant recovers 2/4 fresh synthetic texts under the owner's rule" (1,026/1,027 and 1,024/1,027 at `:81`). B: `ACTGATE_20261110.md:3` — "The frozen four-book gate is GATE_FAIL, with 0/4 owner successes"; the closest plant is 1,005/1,027 = 97.86 %, "misses the 1,007-character owner threshold by two" (`:22`). | 2026-11-10 (step 1241) | 2026-11-10 (step 1244) | **Not a conflict** (ACTJOB explicitly claims no gate credit), but any later sentence quoting "2/4 owner successes" for this construction overstates it by the width of the gate. |
| F2239-7 | A note reports six searches and says they are pending. A: `WIDTH83_20261125.md:5-19` tabulates W4/W4-shuffle/W8/W6 outcomes with grades. B: `:21` — "All six searches are pending"; `:29` — "NEXT: Run the frozen six-packet W4 practice panel and lock all decisions before grading." | same note, paragraph 4 | same note, paragraphs 4 and 7 | **Sequencing defect**: either the table is the plant packet and the practice panel is unrun, or the sentence is stale; the note does not say which, so "width four passes at 83 cards" is not yet a practice-panel result. |
| F2239-8 | The 48-hour exclusion for 43+ cards rests on one censored point and two functional forms. A: `ZEROREAD_20261125.md:41` — 9-card plants visited 1.40 and 1.48 billion nodes, English completed one of 282,240 reset orders, and supplying the true rows exhausted both in 0.135/0.146 s. B: `:43-49` — "The two frozen exponential forms give the following conditional minimum log10(CPU seconds) from the 9-card censoring": 13.04 (cards) / 17.62 (bits) at 43, 25.10/28.25 at 83. | measurement, 2026-11-25 | extrapolation, 2026-11-25 | **Unreplicated extrapolation**: no 11-card run exists, so the family's closure is a fit, not a measured wall. |
| F2239-9 | Bank coverage is quoted as 25 without its denominator, and the missing rows were used by the plants. A: `BANK2_20261117.md:5` prints the coverage column "… / 26" with FI_a "19 → 25 / 25", and `:16` says only FI_a letter 14 triggers the lexicographic fill and "its coverage stays 25/26". B: `BANKBEST_20261117.md:17` — "the pinned 1358 FI_a bank lacks true row 14 and EN1 lacks true row 23, both used … Historical coverage of 25 means 25/26 nonfixed rows, not complete 25/25 coverage." | 2026-11-17 (step 1358) | 2026-11-17 (step 1373) | **Stale notation**: values agree; the later note is the only place that discloses the missing rows were used by the recovered text, which is why a "complete" reading would be wrong. |
| F2239-10 | The record holds two generations of "window copy equality" counts with no recorded crosswalk between them. A: `EYE_FACTS.md:29` (fact 7) — "The S3 contract pins 18 windows and 378 independent equalities: 109 opening, 17 mask, 252 copy", with the 404-tie alternative (109 + 32 + 263, 14 of 18 windows retained, eleven added) explained at `CLEANROOM_20261110.md:30-32`. B: `WINDOWLEGAL_20261128.md:22` — "The published 18 windows gave 365 unique pairs and 269 after trimming four glyphs"; `WINDOWIMPLY_20261128.md:17-19` drops 23 more, "leaving 246". | 2026-11-09/10 (facts 7 and 8; CLEANROOM) | 2026-11-28 (steps 2011/2013) | **Missing crosswalk**: 365 → 269 → 246 and 252 are all called copy/window ties, and no note states which of the S3 252 copy equalities the 246 unequal-clock pairs are or how the 365 untrimmed pairs reduce to 252; the 378-vs-404 relation is documented, so this gap is specifically the November trimmed set. `ORBITS_20261116.md:3,24-25` shows why the choice matters: S3's 18 windows leave glyphs 28 and 35 isolated, U connects all 83 only through window 17, and dropping window 0 or 17 fragments either set further. |

## Ideas (unqueued, concrete, none run)

Each row gives the source line, a prediction about the published structure or a record claim, a rough cost,
and the ledger search that shows it was never queued. "Covered" candidates were dropped, not counted.

| I | Idea | Source | Prediction | Cost | Ledger search → result |
| --- | --- | --- | --- | --- | --- |
| I2239-1 | Re-run the Finnish 24-opening window pilot using only the detector's *verified four-cell segments*, excluding the false segments the 1972 anatomy identified. | `SOFTWINDOW_20261128.md:21` ("power of the clean detected segment subset open"), `:25` (NEXT) | If the clean subset still caps near 900 s, the window power claim fails on its own best subset; if it reads, the false segments (3 false / 1 true dropped on FI) were the blocker. | 1 h at the frozen 900 s cap plus prep | `verified four-cell` 0 / 1 file; `clean detected segment` 0 / 1 |
| I2239-2 | Measure, *before* any search, how many reader sites the 246 Eye window ties force (chart propagation only, no deck, no move). | `WINDOWCRIB_20261128.md:28` | Either ≤3 sites beyond the space-zero gauge (windows carry no reader information pre-search) or ≥8 (usable seed for the reader bank); 1972's cap-time counts (3/27, 1/27, 5/27) suggest the low branch. | 1.5 h on the retained synthetic packets | `reader-site assignments` 0 / 1; nearest attempt is bank-pruned schedules (`BANKTREE_20261128.md:3`), not forced-site measurement |
| I2239-3 | Test whether 27 separator glyphs can be *disjoint* from the letter glyph set on 83-glyph sheets while preserving the opening tree and zero adjacent doubles. | `WINDOWTIE_20261128.md:35` | A construction exists (existence) or a counting impossibility follows; if impossible, every separator16 model that shares separators with letters is excluded regardless of search. | 2 h generator + exhaustive check | `disjoint separator` 0 / 1 |
| I2239-4 | Extend the three-extra-branching-vertex bound to changed resets and leaf deletion, which step 486 says the bound does not cover. | `A3_FRAMING_COMPLETE_INDEPENDENT_CENSUS_20261030.md:25`; `A3_FRAMING_TOPOLOGY_INDEPENDENT_REPLAY_20261030.md:7` | No nine-leaf refinement under arbitrary reset placement attains 2 extra vertices (bound stays 3), or a reset change attains 2 and the 267/270 arithmetic is not minimal. | 3–5 h: Catalan(8)=1,430 binary shapes over each retained leaf subset, with reset placement searched | `alternate framing` 0 / 2 |
| I2239-5 | Add *uncribbed suffix membership* to the bombe as a fourth correlation (the note names it and implements only prefix menus). | `AFFINE_CERTIFICATES_AND_BOMBE_20261029.md:87` | On true cribs suffix pruning keeps 0 false rejections and lifts 24-crib natural rejection from 21.5 % toward >50 %; if it stays near 22 %, suffix membership carries no bomb information. | 3–4 h engine change + 128-plant rerun | `suffix member` 0 / 1 (the anchor-site CP-SAT suffix model is a different engine, `ANCHOR_SITE_CRIB_FEASIBILITY_20261028.md:23-25`) |
| I2239-6 | Extend the affine certificate menu from length 6 to 7 on the two unresolved sets (A–E, W1→E2); length 8 is about 34× the length-7 work and is not proposed here. | `AFFINE_CERTIFICATES_AND_BOMBE_20261029.md:3, :19` | A length-7 word refutes A–E or W1→E2 and lowers the 10-map maximum, or none through 7 makes "unresolved through the frozen menu" a sharper bound; the step counts are 34^6 ≈ 1.5×10⁹ (already run) against 34^7 ≈ 5.3×10¹⁰. | 2–4 h with the frozen pruning | `through 6` 2 hits (both unrelated), `length 7` 0 about certificates |
| I2239-7 | Solve the chart count: the record has only 3 ≤ B ≤ 19 for the minimum number of base charts with arbitrary source and target charts. | `PASSAGE_MAP_GROUP_STRUCTURE_20261029.md:72` | Either B = 3 is constructible (18 maps as 3 conjugated charts) or B ≥ 5 is proved; B = 3 would make a coset-chart reading cheap and contradict "at least 3 base permutations needed" only by construction. | 2–3 h SAT/ILP over 18 maps | `3≤B≤19` 0; `source and target charts` 0 |
| I2239-8 | Predict folding's effect on R/J/M and lost isomorph passages before encryption, validated on a fresh source-only cohort. | `ALPHABET_DOOR_REDTEAM_20261102.md:214`; `ALPHABET_GUARD_DOORS_20261102.md:138` | Published fold data (484.36/199.22 added equal pairs; median M 12→11 at G33) should be predicted within ±1 median before encryption; a miss means the fold's map cost is not understood. | 2 h, synthetic only | `Predict R/J/M` 0 / 1; `predict folding` 0 |
| I2239-9 | Supply the anonymous reader bank and count how many reset coordinates the glyphs before the true first spaces force. | `DECKSYNC_20261129.md:34` and `WINDOWSEED_20261129.md:34` (the same next task, written twice) | ≤2 forced reset positions means the method cannot seed a deck; ≥6 means a usable seed at 8 sheets. | 1.5 h on the retained sheets | `anonymous reader` 0 / 1; `reset coordinates` 0; `forced reset` 0 |
| I2239-10 | Price the *minimum expected advice* over all compatible deck covers under a supplied synthetic prior (the note codes only its chosen cover's Huffman cost). | `ANTICIPATORY_BOUNDARY_INFORMATION_20261101.md:123` | The length-2/3 toy sources should drop below the recorded 6/4 expected bits (1.5 and 0.5 bits/source) if cover choice matters, or confirm 1.5 as the optimum. | 1–2 h small DP over 4/8 sources | `minimum expected advice` 0 / 1 |
| I2239-11 | Build a boundary-aware opening generator that admits leading and consecutive spaces, then measure distinct-prefix ranks on the same synthetic sheets. | `DECKSEED_20261128.md:28`, with the cause at `:3` ("both Finnish sheets … begin with a space") | At least the two Finnish sheets enter the generator's support at the 1–3-space rungs (currently 0/4 everywhere), so the ladder becomes priceable; failure would mean the 2017 zero-rank result is not an artefact of the generator. | 2–3 h generator + ladder rerun | `leading space` 0 (the *finding* is at IDEAS:2419; only the generator test is unqueued); `consecutive spaces` 0; `boundary-aware` 3 hits, all other meanings |
| I2239-12 | Give the bank-and-support law a *complete description code*, separating bank-law cost from conditional action rejection. | `ALPHABET_DOOR_REDTEAM_20261102.md:213`; `ALPHABET_GUARD_DOORS_20261102.md:139` | The missing bank-law term should be small (a few bits) if the 43-bit door limit is honest, or large enough (≥10 bits) to make the 36–40-bit prices lower bounds and weaken the door result — the direct test of F2239-1. | 2 h bookkeeping on the frozen law grid | `description code` 0 |
| I2239-13 | Rebuild the K0 run-statistic band on a freshly generated allocation with held-out books and the same pair deletion. | `K0_RUN_STATISTIC_BAND_20261030.md:28`, band at `:15-20` | The 97.5 % Lmax endpoint stays near 7 and the joint event stays near 0/384 on held-out books, so the Eye's 13/2/1/26-of-83 stays outside; if the fresh band reaches Lmax ≥13, the Eye profile is ordinary for this law and the run statistic loses its discriminator role. | 2–3 h fresh allocation + counter | `Lmax` 9 ledger hits, none a fresh-allocation replication; `run-statistic` 1 (a result row) |
| I2239-14 | Test short-prefix row constraints on space-compatible site pairs *before* the 64-site cutoff, on the eight opened step-2095 sheets. | `READGATE_20261129.md:51`, with the rank data at `:33-40` and `TWOMOVERSITE_20261129.md:7-10` | The four misses' true ranks (69, 72, 74, 74) enter the admitted set, so ≥7/8 true sites are admitted; if ranks stay above 64, the row constraints carry no site information and the ranker, not the cut, is at fault. | 2 h reusing the frozen race | `short-prefix row` 0 / 2 (both uncited); `site cutoff` 0; `starting 64` 0 |

**Dropped as already covered (grep term → pointer):** `first space` → run at step 2017 (`DECKSEED_20261128.md:22`
calls it "Step 2008's prefix search"); `drop conflicting aligned cells` → done as the 2013 trim
(`WINDOWIMPLY_20261128.md:17-19`); `fully exhaustive A3 census` → step 486 (S2239-47); `A2 negative-only
framing` → IDEAS:29303; `bidirectional card-path` → IDEAS:33312; `shared-class + few swaps` → IDEAS:20010;
`guard-aware return kernel` → IDEAS:33468; `W/K replication without Eye-derived sites` → IDEAS:33484;
`last-disturbance joint path` → IDEAS:20660; `finite-field affine-compatibility solver` → IDEAS:20674; `joint slot`
(overlapping copied intervals) → implemented as T1 over the 246 pairs at `WINDOWTIE_20261128.md:7-9`.

## Found, not read (not counted as sources)

`K0_UNICITY_V2_A3_20261030.md` (excerpt only: the eight-character context of "extra branching"), `ARC_GAP_KERNEL_20261102.md`
(headline plus one `NEXT:` line only), `A3_FRAMING_COMPLETE`'s sibling red-team notes, `CONTEXT_ATLAS_PROSPECTIVE_REPLICATION_20261029.md`
(existence checked only), `EYE_FACTS.md` (grepped; only lines 25-36 read, for facts 7 and 8), `CLEANROOM_20261110.md` (lines 30-32 only,
for the 378-vs-404 relation) and `GATHER_SHORTLIST.md` (head plus two addenda); plus the 80 further
uncited notes carrying `NEXT:`/`untested` lines that stage 4 did not reach. Their names are listed in
`results/gather_2239_20261202/UNREAD_CANDIDATES.txt` so a later step can pick them up without redoing the selection.

## Limits and defects

The selection of "oldest fifteen" is by filename date, which is the step date in most filenames; where a
filename carries a task label rather than a date (`WINDOW_BLOCKER_20261017.md`), the date in the name was used.
Stage 4 therefore sampled the 2026-10-17/27/29 red-team block, not the October 12–20 design block, because the
latter is cited by the ledger almost in its entirety (9 of 10 dated files with a `NEXT:` line are cited).
Beyond the fifteen stage-4 notes read in full, twenty-three more uncited notes were sampled: nineteen by
headline plus `NEXT:` line, three read in full and counted as sources (S2239-52, -54, -55), and one read in
full only as a negative (`GLYPHROWS_20261127.md`). The nineteen unread ones all ended in engineering rehearsals
or in families already queued many times over (`two-mover` 17 ledger hits, `second move` 12), so the sampling
supports the stage-4 finding rather than changing it. One sampled note is worth recording as a negative rather than an idea: `GLYPHROWS_20261127.md:3`
says its "both Eye verdicts are unrun" because the blind practice check was unpowered (0 accepts, 0 refutations,
160 caps), which is gate discipline rather than an abandoned test.
The `NEXT:`/`untested` filter also misses ideas written without those words; this note does not claim to have
read all 2,415 files, and the 77-name list in the receipts is the exact remainder. Greps are literal, so plural or hyphenated variants of a term may hide a
queued twin: the specific risk is `R/J/M` (118 ledger hits), which is why I2239-8 is flagged as the weakest
coverage claim of the fourteen. No statistic was computed on the eyes; the only numbers here are quoted from notes.

One candidate conflict was checked and discarded, and is recorded so it is not raised again: `EYE_FACTS.md:246`
(fact 29) excludes S3 windows 8 and 9 together, while `WINDOWLEGAL_20261128.md:18` reports a feasible model after
deleting either member of its 12/13 pair. They are about different move laws — `EXTRATIES_20261110.md:83` scopes
the 8/9 exclusion to the involutive model, and the 2011 join is not restricted to involutions — so this is not a
record conflict. A second candidate, the A30P "no-space" shorthand, is resolved inside its own note at
`ALPHABET_SHORTRULE_20261103.md:15-17`.

Clock, all read from `date -u`: start `01:18:42Z`; stage 1 closed `01:21:09Z`; stage 2 `01:29:14Z`; the
stage-4 selection `01:33Z`; a first draft at `01:37Z`; pointer verification `01:38–01:50Z`; further sources to
`02:35Z`; receipt and count corrections `02:36–03:19Z`. Closeout begins `03:19:32Z`, after the step's
120-minute reading floor (`03:18:42Z`) and well before the 180-minute stop (`04:18:42Z`). Long gaps in the
sample list are deliberate waits for the floor, not unobserved work: nothing ran except text search.
