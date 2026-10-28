# Affine certificates and synthetic bombe — October 29, 2026

**No readable Eye text appeared.** The 18 saved passage maps cannot all be affine under one labelling: the shortest obstruction is **M8^-1 M9**, read left to right. A–E and W1→E2 remain **unresolved for the general affine family** through the frozen length 6 menu. The exact largest certificate-free subset has **10 maps**, and its 60-second affine decider is UNKNOWN. This is a structural result on saved maps, with no plaintext, key recovery or decoding.

The compiled synthetic rejection engine has **0 false rejections in 768 true crib tests** across 208 fresh key packets, plus **208/208 feasible fixed-true-key checks** with the existing exact solver. All **9610 rejection traces** are independently verified. Main wrong-guess rejection is **4.67% /8.61% /13.90% /20.80%** at shared openings/16/24/32, at **7,870/8,833/5,184/3,688 guesses/s/worker**. Speed passes;99% rejection fails. NOT_REFUTED always means undecided.

## Freeze, scope and clock

Owner/orchestrator Tier 1, conservative UTC start **2026-10-28T22:19:18+00:00**, four-hour measured-awake cap including delivery. Protocol SHA-256 **0219ca93d644ebc266792046e82e4e8cd2f1a480b430b9c3589ce43a6520fe87**, frozen at 2026-10-28T22:21:12.847775+00:00 before reading or computing statistics on the saved maps. [Protocol](../results/affine_certificates_and_bombe_20261029/PROTOCOL.json), [freeze](../results/affine_certificates_and_bombe_20261029/FREEZE.json), [clock journal](../results/affine_certificates_and_bombe_20261029/CLOCK.jsonl). The owner-declared never-sleeping Mac uses a persistent monotonic clock; no power/event logs or system settings were inspected.

Part A uses **only results/passage_map_group_structure_20261029/MAPS.json** as scientific Eye input. No detector, raw ciphertext, language scorer or bombe was run on the eyes. The limited CP-SAT structural decider attempts a common affine coordinate witness on the selected map subset; it does not infer a cipher key or plaintext. Part B uses fresh public synthetic packets only. The active 98% plus proven-equivalence recovery gate is unchanged and receives zero credit. No gate protocol or actual-input engine run is authorized here.

One isolated checkout, one executor, no subagents. At most six direct, single-thread native children run at once; the sole controller blocks on its own children. Native workers request background QoS; numerical-library thread limits are 1. All retained task writes, binaries, temporary/compiler storage and bulk files are repository-local under ignored generated/. No download or package install was needed.

## Part A: exact fixed-point obstructions

If an affine permutation fixes two distinct field points, subtracting their equations gives a=1 and then b=0, so it fixes every point. A partial word with two fixed points and a moved point therefore forbids every common affine labelling. A translation fixing one point is identity. For the dihedral restriction, every square and every word in which each generator appears an even number of times is a translation. These proofs are invariant under every bijective relabelling of the83 labels.

The frozen scan runs in increasing word length 1..6, then oriented IDs +M0,−M0,+M1,−M1,... . Words act left to right. Immediate inverse cancellations and identity prefixes can be deleted without changing the action on the remaining domain, while enlarging that domain; therefore pruning them cannot lose an obstruction or improve a certificate-free subset. Prefix domains smaller than 3 (affine) or 2 (special cases) cannot support their respective witnesses. A certified map-set also makes every superset forbidden. The empty word supplies no obstruction.

Pilot results are **0 certificates in 32 affine sets**, **all 15 clean maps retained in the deterministically selected exact maximum in 32/32 three-corruption sets**, and **64/64 fixed-support random sets refuted**. Separate 32 translation and 32 dihedral positives have zero false certificates. Source domains/cardinalities match the saved maps; arbitrary affine image sets cannot additionally preserve their observed ranges, whereas the random power cohort preserves both exact source and range support sets. Every emitted certificate is independently composed in Python. The pilot is sound on the requested samples and is **not weak**. [Pilot](../results/affine_certificates_and_bombe_20261029/A_PILOT.json).

| Restriction | all 18 | A–E | W1→E2 | max certificate-free | selected-subset decider |
| --- | --- | --- | --- | --- | --- |
| affine | refuted | unresolved | unresolved | 10 | UNKNOWN |
| translation | refuted | refuted | refuted | 4 | NOT_TRIGGERED |
| dihedral | refuted | refuted | unresolved | 6 | INFEASIBLE |

For all 18, M8^-1 M9 is defined on19 labels, fixes17, and moves54→82 and 73→14. Labels5 and 6 are two explicit fixed points. No length 1 affine certificate exists, so length2 is minimal. M8 is A; M9 is the separate extra window with the same message pair/offset. Their agreement on much of the overlap plus their disagreement elsewhere is an obstruction to common global affine extensions, not an extra plaintext clue. It is consistent with the historical17agreements/59failures of off-overlap extensions.

Shortest named witnesses are:

| Restriction | all 18 | A–E | W1→E2 |
| --- | --- | --- | --- |
| affine | M8^-1 M9 | none through 6 | none through 6 |
| translation | M0 | M2 M8 | M1^-1 M3 M4 |
| dihedral | M0 M0 | M2 M8 M2 M8 | none through 6 |

The affine maximum is10, with selected IDs**[0,1,2,3,5,6,7,8,13,16]**,8 extras; there are6 maximum subsets. Translation maximum is4, and dihedral maximum6. Exhaustive upward closure covers all 262144 subsets; an independent combination check finds an obstruction in every 31824subset of size 11(affine),8568 of size 5(translation), and 31824 of size 7(dihedral), while verifying the selected lower witnesses are free. These are exact **certificate-free** maxima, not exact compatible-subgroup maxima. [Maximum audit](../results/affine_certificates_and_bombe_20261029/A_MAXIMUM_AUDIT.json).

The selected affine10-map subset has UNKNOWN after the60-second CP-SAT search limit (60.063 seconds including model/return overhead). The selected dihedral6-map subset is INFEASIBLE; the other maximum subsets are not decided. The4-map translation maximum does not trigger the stipulated≥5 maps/≥2 extras decider. Gauges phi(0)=0,phi(1)=1 lose no affine solution. No SAT coordinate witness was found or saved. A–E and W1→E2 have no general-affine certificate in the frozen scan; neither is declared compatible or excluded. [Affine](../results/affine_certificates_and_bombe_20261029/A_AFFINE.json), [translation](../results/affine_certificates_and_bombe_20261029/A_TRANSLATION.json), [dihedral](../results/affine_certificates_and_bombe_20261029/A_DIHEDRAL.json), [decider](../results/affine_certificates_and_bombe_20261029/A_AFFINE_DECIDER.json).

All three18×18pair tables and all 816triple tables per restriction are saved as A_*_PAIRS.csv and A_*_TRIPLES.csv. A blank cell means no certificate through 6, never SAT. During the minimum-word audit, squared witnesses of length2k were found to have been scheduled for pruning at prefix lengthk. Every original witness and feasibility bound was sound, but a shorter competing word might be missed. Pruning now waits for its actual length. A deterministic replay of the identical saved-map/menu calculation and 32 additional dihedral positives corrected this ordering; all three named verdicts and every maximum were unchanged. Original output is preserved under generated/. This is a disclosed implementation replay, not an independent second Eye experiment. [Audit](../results/affine_certificates_and_bombe_20261029/A_ORDER_AUDIT.json). Part A including the audit finished inside30minutes.

## Part B: engine, soundness and benchmark

The engine uses a small law interface and a modular partial-permutation store with trail/undo. A repeated card must reach its next reader either by ordinary rotation from its last emitted destination, or through its **last intervening destination hit**. The latter sends it to a known reader+1, followed by a known number of clock advances. First appearances similarly start at an initial card coordinate or a last hit. A reader+1 cannot be the next output site, because the bank is nonadjacent. These exhaustive alternatives form necessary equality menus shared across all nine resets.

Smallest menus run first. Component merges force card and reader identities and check initial-card injectivity, reader/nonadjacent-bank collisions, outside-bank destinations and the own-reader+1 exclusion. One viable alternative forces a merge; zero rejects immediately; two or more remain unresolved. A rejection trace contains only the forced menu IDs followed by its empty menu. Every guess undoes its trail. The independent Python checker reconstructs the menus, uses explicit integer-coordinate sets rather than native bitsets/union-find, and verifies every forced step and contradiction. [Proof and omitted constraints](../results/affine_certificates_and_bombe_20261029/B_ENGINE_PROOF.md), [source](../scripts/bombe_20261029.cpp), [checker](../scripts/bombe_check_20261029.py).

A saved four-step example first forces r[0]=z[26]+1, then requires r[4]=z[26]+1. This puts two distinct readers at one coordinate. Its two earlier reset equalities and final empty menu are independently checked in the self-contained [trace example](../results/affine_certificates_and_bombe_20261029/B_TRACE_EXAMPLE.json). The discarded alternatives of each forced step are checked too; the conclusion is not merely a score or an unverified key inconsistency.

The pilot uses16 fresh packets,8EN8 FI,64 true cribs and 8064 wrong guesses over the opening/16/24/32levels. It gives **0 false rejections**,606verified rejections, and 208/208 existing-solver cases feasible with their fixed true keys also survive. These208 calls use13 prefix lengths on the16 plants; they are not208 independent keys. The original slower implementation and the optimized binary make identical pilot decisions. The optimization stops testing a menu once two viable options establish that it cannot force an equality, and avoids own-destination scans when no reader/destination components can connect. [Pilot decision](../results/affine_certificates_and_bombe_20261029/B_PILOT_DECISION.json), [old solver comparison](../results/affine_certificates_and_bombe_20261029/B_OLD_SOLVER_AGREEMENT.json), [engine freeze](../results/affine_certificates_and_bombe_20261029/B_ENGINE_FREEZE.json).

The main benchmark uses **128 fresh packets,64EN64 FI**, distributed across all 9pinned public books, with independent keys and P2source draws. This prospectively increases the initial32-packet target to provide128 distinct true cribs per level. All nine lengths and 36opening relationships match; all 131456 main characters independently replay physically. Natural wrong cribs are **unedited exact-tree windows from a different book of the same language**. Only six books have qualifying natural roots; roots/excerpts can repeat in this arm. Mutations change1–3 distinct shared-tree events, propagating the change to every body sharing that event; random guesses are drawn on the same tree. Both preserve the tree, so manufactured reset conflicts do not inflate rejection. Rates are conditional on this source/key/guess law, with no population or independent-book confidence claim. [Sources](../results/affine_certificates_and_bombe_20261029/B_SOURCES.json), [plants](../results/affine_certificates_and_bombe_20261029/B_BENCHMARK_PLANTS.json).

There are 10368 wrong guesses at each level,3456 per kind, and 128 true cribs. All512 true cribs survive and all 4975 main rejection traces verify. The final full-input audit found two mutant sibling forks that had accidentally merged; the generator now checks current as well as original sibling values. It consumes the same RNG stream and repairs only those two guesses. All planted packets and the3068other bank/input files are byte-identical. The corrected cohort repeats the full single-worker, trace-check and six-worker measurements; original inputs/outputs/receipts stay in generated/tree_v1. Rejection counts and all true-crib decisions are unchanged. [Correction](../results/affine_certificates_and_bombe_20261029/B_TREE_CORRECTION.json), [complete62976-crib physical/tree audit](../results/affine_certificates_and_bombe_20261029/B_INDEPENDENT_INPUT_AUDIT.json). Latency is native single-worker time including menu construction, propagation, trace construction and undo, excluding parse/write. Six-worker throughput includes direct child launch, parsing, native compute and output; each fixed input is repeated20times for stable timing, without increasing the validation sample size. Batch cache/scheduling effects explain why six-worker figures are not exactly6× single-worker figures. All helpers are awaited.

| Crib/body | Wrong kind | Rejected | Median µs | p95 µs | Guesses/s/worker | 6 workers/s | Undecided |
| --- | --- | --- | --- | --- | --- | --- | --- |
| opening | natural | 225/3456 (6.51%) | 126.3 | 144.5 | 7897 | 29377 | 93.49% |
| opening | mutated | 90/3456 (2.60%) | 125.3 | 160.4 | 7845 | 29143 | 97.40% |
| opening | random | 169/3456 (4.89%) | 125.7 | 142.6 | 7867 | 29997 | 95.11% |
| 16 | natural | 444/3456 (12.85%) | 113.0 | 138.6 | 8875 | 31252 | 87.15% |
| 16 | mutated | 105/3456 (3.04%) | 112.4 | 135.8 | 8723 | 31432 | 96.96% |
| 16 | random | 344/3456 (9.95%) | 112.9 | 130.2 | 8905 | 31942 | 90.05% |
| 24 | natural | 743/3456 (21.50%) | 195.0 | 245.0 | 5293 | 22283 | 78.50% |
| 24 | mutated | 96/3456 (2.78%) | 195.4 | 253.9 | 4996 | 21802 | 97.22% |
| 24 | random | 602/3456 (17.42%) | 195.4 | 232.4 | 5274 | 22689 | 82.58% |
| 32 | natural | 1174/3456 (33.97%) | 280.6 | 367.9 | 3842 | 16503 | 66.03% |
| 32 | mutated | 116/3456 (3.36%) | 288.3 | 365.4 | 3477 | 15716 | 96.64% |
| 32 | random | 867/3456 (25.09%) | 283.2 | 363.9 | 3766 | 16643 | 74.91% |

| Crib | Combined reject | Single/s | 6 workers/s | 10^5 bank/6 workers | 10^7 bank/6 workers |
| --- | --- | --- | --- | --- | --- |
| opening | 4.67% | 7870 | 39578 | 2.53s | 4.21min |
| 16 | 8.61% | 8833 | 43807 | 2.28s | 3.80min |
| 24 | 13.90% | 5184 | 27104 | 3.69s | 6.15min |
| 32 | 20.80% | 3688 | 18808 | 5.32s | 8.86min |

These bank estimates cover **filtering only**, under the measured equal mixture and batched timing. Single-worker10^5banks take11.32–27.11s and 10^7banks18.87–45.19minutes. At openings,95.33%remain undecided. If each survivor still costs the historical180s continuation attempt,10^5opening guesses would require about**33.1days with 6 workers**, and 10^7about**9.1years**. That is a conditional cost illustration, not a measured end-to-end attack or a successful crib generator.

## Why rejection is weak

Shared-opening lengths24/24/24/5/9/5/20/20/20 supply151 characters but only**42 distinct prefix events**. Uniform16/24/32supply144/216/288 characters and 59/107/179 distinct events. The short leaves stop before their distinguishing fork character, and the long triples duplicate many events. Thus a uniform16crib can constrain more branches than the nominally longer opening menu.

The engine keeps separate possible last-hit explanations for each card and omits the earlier trajectory required to arrive at that destination. It does not require those local explanations to share one physical swap history, propagate the entire moving deck, or exploit uncribbed suffix membership. Those missing correlations, rather than native execution speed, are the exact practical bottleneck. On true main cribs the median forced merges remain small and the median largest forced **card-coordinate** component contains just1 card; p95is2. The corresponding forced-relative-coordinate lower bound removes0 bits at the median, at most6.3576 bits in these main cases, from **413.8993 bits=log2(83!)**. Mean of this lower bound is0.5960 bits at every main level. This is information exposed by this propagator, **not** an entropy estimate or a global key/label survivor count for the full crib. Absolute coordinates retain the83-fold rotation gauge.

Even the first two events impose a small additional inequality when their letters differ:80of82nonzero relative card differences remain, for log2(82/80)=0.0356 bits; when the letters agree, the relative offset is fixed, giving log2(82)=6.3576 bits. There are 123/5 such main plants. These partial information bounds do not pretend to answer the still-unknown total information in the complete crib. [Cost/information receipt](../results/affine_certificates_and_bombe_20261029/B_COST_AND_INFORMATION.json).

Some named wrong guesses are legally equivalent. A one-to-one renaming m gives r_new[m(a)]=r_old[a],z_new[m(a)]=z_old[a],phi unchanged. It preserves every action and every ciphertext character in all nine bodies, not merely the crib. The post-answer audit finds these certified counts among mutation guesses:

| Crib | Full-ciphertext renamings/3456 | Fraction | Sound rejection ceiling within mutation arm |
| --- | --- | --- | --- |
| opening | 62 | 1.79% | 98.21% |
| 16 | 59 | 1.71% | 98.29% |
| 24 | 27 | 0.78% | 99.22% |
| 32 | 9 | 0.26% | 99.74% |

Every counted map extends to a full bijection, every such case survives, and 8 representative alternative keys independently re-encrypt8216 characters. The mutation-arm99%target is impossible at opening and 16on these exact draws; that does not alone exclude99%in the combined three-kind bank. Many other survivors are still probably false; these counts neither explain the whole power deficit nor certify those survivors. [Equivalence witnesses](../results/affine_certificates_and_bombe_20261029/B_BENCHMARK_EQUIVALENCE.json).

A prospectively specified secondary test uses32 additional fresh anchor-site plants,2112 wrong guesses/level, and 128 true cribs across 48/64/96/full-body levels. All true cribs survive; all 4029 rejections verify. **No tested length reaches99%, even when every body is completely guessed.** Therefore no shortest99%length is established; untested lengths and a stronger engine remain unknown.

| Crib/body | Total rejected/2112 | Natural | Mutated | Random |
| --- | --- | --- | --- | --- |
| 48 | 744/2112 | 55.26% | 3.69% | 46.73% |
| 64 | 840/2112 | 62.07% | 4.40% | 52.84% |
| 96 | 1170/2112 | 87.93% | 3.41% | 74.86% |
| full bodies | 1275/2112 | 93.18% | 4.26% | 83.66% |

The optional full-body generator initially indexed tree nodes past a body's available length. No long-engine output existed then. It was corrected to min(requested,available), and all 192existing48/64/96 input/case files replay byte-for-byte before the full-body run. Seeds and plants were preserved; no case was replaced. [Prospective extension](../results/affine_certificates_and_bombe_20261029/B_LONG_PROTOCOL.json), [correction](../results/affine_certificates_and_bombe_20261029/B_LONG_CORRECTION.json), [long results](../results/affine_certificates_and_bombe_20261029/B_LONG_SINGLE.json).

## Second-law interface

cycle83_swap1_100 adds two arbitrary, distinct post-clock swap endpoints per letter. Its last-hit menu can end at either endpoint, so the anchored-destination constraints are replaced by endpoint inequality and a broader necessary menu; the common reader/card store, trail, ordering, first-contradiction status and independent checker interface stay the same. The legal no-double generation prior is preserved, but its extra action restriction is not propagated. This law-specific relaxation is especially weak.

Reduced test:32 fresh plants,16EN16 FI;2112 wrong guesses each at openings and 16, **0/4224rejected,0/64 false true-crib rejections**. Single-worker speeds are3779/3783/3775 per second for natural/mutated/random openings, and 4178/4219/4188at16. Six-worker aggregate is17831/s and 19844/s. Its zero rejection gives no practical discrimination and no family evidence. [Swap results](../results/affine_certificates_and_bombe_20261029/B_SWAP_SINGLE.json), [six-worker runs](../results/affine_certificates_and_bombe_20261029/B_SWAP_SIX.json).

## Preservation, reproducibility and delivery

All208 fresh key packets independently replay213616 characters. Across the distinct plant suites there are0/768 false true-crib rejections and 9610verified rejection traces; the208 old-solver checks are additional repeated-plant prefix tests. No output is called a decode. Readable source passages are known supplied public plants only; no readable Eye candidate was generated, fitted or inspected. No recovery/null-selection gate was attempted.

The note, compact protocols/receipts, compiled-engine sources, ledger and research map are updated. No pending *_IDEAS_ROWS.md files existed at discovery; closeout folds any later arrivals. AGENTS.md has no new Completed section and remains byte-identical. Historical sources/receipts remain unchanged. No private fixture or historical Eye answer, broad scratch/results/raw/truth search, game/saves/login, contact/external post, unrelated-process action or power/security/system-setting change occurred.

[Reproduction](../results/affine_certificates_and_bombe_20261029/REPRODUCE.md) gives the exact generation, compile, validation and benchmark commands. Bulk packets, keys, source windows, full output traces and binaries remain ignored, with a compact committed hash/size manifest pointing to the full generated file manifest. Research-map checks and the staged artifact-budget check are recorded in CHECKS.json; commit/push and all delivery work remain under the same four-hour cap.

NEXT: Add joint last-disturbance path propagation to the synthetic anchor-site bombe, with equivalence-aware scoring.
