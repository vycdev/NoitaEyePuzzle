# Repeat map — October 29, 2026

**No readable Eye text appeared. The two synthetic gates pass, and the requested structural map and nine-book census are complete.** The map is a conditional plaintext-equality interpretation, not a decode. It constrains 363 positions in 111 nontrivial classes and implies two 25-character same-body copies. Pilot closure and especially same-body precision are weaker than pooled direct precision, so rare implied repeats cannot by themselves refute prose or a cipher.

Owner/orchestrator Tier 1. UTC start **2026-10-29T01:38:38+00:00**, hard cap 10,800 measured awake seconds including delivery. Each stage has a before/after checkpoint in [CLOCK.jsonl](../results/repeat_map_20261029/CLOCK.jsonl). Clocks charge monotonic elapsed plus initial setup, conservatively checked against UTC on the never-sleep Mac. No power/event logs or settings are accessed.

## Freeze and exposure qualification

[PROTOCOL.json](../results/repeat_map_20261029/PROTOCOL.json), SHA-256 `f85a0e0025fe6080ea6b6eb2856ff420f3e29f21f9424185037706208d3122eb`, freezes at 2026-10-29T01:41:09.009314+00:00, before any pilot result and before the named map/ciphertext input reads. **The literal before-any-Eye-read requirement was not fully met:** while looking up detector settings during setup, the historical detector note's already-published window table was read before the freeze. This exposure was announced and recorded in the protocol itself. No fresh Eye holdout, pristine pre-exposure freeze or new parameter choice is claimed. The actual map JSON first opens at 01:42:29.873UTC, after gate PASS at 01:42:21.075UTC; ciphertext opens at 01:43:00.856UTC. No key, mechanism parameter or plaintext is fitted.

The original statistical protocol stays unchanged. The initial pilot implementation snapshot hash and the unchanged pilot function prefix are documented in [implementation history](../results/repeat_map_20261029/IMPLEMENTATION_HISTORY.json). Later helpers implement the frozen graph, self scan and census. The deterministic graph/BFS and synthetic supplied-key checks do not earn unknown-key recovery credit.

## Stage1: packing, reliability and separation

All 200/200 multi-copy packing trials fit, before encryption. Use unchanged step 66 R1 p=.6, same pinned books and twelve-percent background edits. Original source/key trials 8,820,000–8,820,031 are paired across cycle-three/full XGAK. New variant trials 8,830,000–8,830,031 are disjoint; sixteen use each mechanism. Packing uses 8,810,000–8,810,199. The two-copy variant retains other R1 memberships and forces two intact nonoverlapping copies in a feasible pair at lag max(30,motif length), 30–40. This changes pair membership probabilities and is explicitly a new source variant. No detector outcome is used for packing.

| Group | Direct correct / asserted | Direct precision | Closure precision | Planted-copy recall | At least 3 offsets |
| --- | --- | --- | --- | --- | --- |
| cycle3_R1 | 14477/15855 | 91.31% | 89.33% | 90.65% | 0/32 |
| full_xgak_R1 | 15359/16830 | 91.26% | 90.22% | 97.22% | 0/32 |
| multi_copy | 24686/26986 | 91.48% | 81.29% | 85.67% | 26/32 |

Gate A: **54522/59671=91.37%**, above 90%. All positional pairs are deduplicated; no within-window same-label plaintext constraints are invented. Pooled transitive precision is **57822/67569=85.57%**. Second-order-only precision is **3300/7898=41.78%**. Closure adds exposure to incorrect endpoint edges; this is not a proof that an individual Eye equality is true.

Gate B: all 96 shuffled-order nulls yield **zero passages / zero implied equalities**; their pooled equality count is 0% of the plants'. Nulls preserve exact per-body counts, protected openings and no doubles. The first 16/group train the count threshold; the last 16/group are held out. Threshold≥1 gives **95/96=98.96%** held-out plant/null classifications, with 47/48 plants and 48/48 nulls correct. Training 94/96. Paired source trials and the variant's mechanism split limit population generalization. This is a reliability/power check, not a new cipher signal. [PILOT.json](../results/repeat_map_20261029/PILOT.json).

The multi-copy variant produces ≥3 offsets in **26/32** plants; neither original R1 group does so in any of 32. Recall is over all matching character positions between planted event copies, including newly connected transitive pairs. No requirement was added after the result.

An independent post-gate audit specifically examines the rarer same-body implication, without changing either gate:

| Group | True same-body equalities / asserted | Precision |
| --- | --- | --- |
| cycle3_R1 | 6/22 | 27.27% |
| full_xgak_R1 | 2/19 | 10.53% |
| multi_copy | 1818/2486 | 73.13% |

The two original one-copy groups have no designed within-body motif; their few such inferences are mostly wrong. Even the multi-copy group gives only 73.13% precision. This substantially qualifies any interpretation of the Eye's implied repeats as established plaintext facts. [Independent audit](../results/repeat_map_20261029/VALIDATION.json).

## Stage2: conditional Eye graph

All 18 canonical windows exactly replay. Union-find nodes are body positions; a passage joins aligned positions. Arrow maps are not a fitted key. The passage-only graph has **363 constrained positions, 111 nontrivial classes, 664 singleton positions and 252 merges**. Class sizes: **41 of size 2,17 of size 3,35 of size 4,18 of size 5**. It asserts 365 direct and 482 total distinct positional equalities.

The separately labelled opening layer constrains 151 positions in 42 classes and makes 109 merges. The combined graph has 514 constrained positions in 153 classes, 361 merges and 513 singletons. The opening layer adds no same-body repeat here. It is not evidence from a newly found passage.

Every implied same-body span is listed below. Indices are zero-based c1 with exclusive ends; add one to each endpoint for original c0-inclusive indexing.

| Body | Lag | First c1 span | Second c1 span | Length |
| --- | --- | --- | --- | --- |
| west1 | 30 | [31:56) | [61:86) | 25 |
| east2 | 35 | [36:61) | [71:96) | 25 |

**No lag 5 repeat is implied in either W1 or E2; no W1 lag 35 or E2 lag 30 repeat is implied.** The four cross-message offsets do not have the same domains, so their differences cannot be treated as universally applicable periods. Under the equality premise, the two spans and their cross-links require four copies of one 25-character segment, with 5-character and 10-character gaps within W1/E2. Their induced ciphertext isomorphs are transitivity sanity checks, not independent evidence.

The free copied-material budget is **252/867=29.07%**: combined graph rank minus opening-only rank. The free-endpoint-only calculation also gives252. At an explicitly assumed 1.5 entropy bits per character, the rough free-plaintext reduction is **378 bits**; no actual plaintext entropy is estimated. This does not count each closure pair as a separate saved character. [Full classes and layers](../results/repeat_map_20261029/EYE_REPEAT_MAP.json).

## Stage3: self-isomorphs and the null

The same detector now scans positive self-lags, with unchanged earlier-prefix cuts, length≥24, strength≥3, literal equality≤25%, and two-sided maximality. Independent brute-force self-window checks pass 128/128 packets, including 64 relabelled-copy plants.

| Body | Lag | First c1 span | Second c1 span | Length / strength | Already linked positions |
| --- | --- | --- | --- | --- | --- |
| east1 | 28 | [32:58) | [60:86) | 26 / 3 | 0 |
| west1 | 30 | [31:57) | [61:87) | 26 / 5 | 25 |
| west1 | 30 | [32:65) | [62:95) | 33 / 6 | 24 |
| east2 | 35 | [36:64) | [71:99) | 28 / 6 | 25 |
| east2 | 35 | [38:70) | [73:105) | 32 / 6 | 23 |

The frozen endpoint counts maximal self windows that are **not fully linked** by the passage graph: **5**, with **0 fully linked maximal windows**. Four contain already implied cores and only extend them by1,9,3,9 aligned positions; **do not count those four cores as new structure**. Only **E1 lag 28/span 26** is wholly unlinked. Maximal overlapping windows are not independent observations.

The unchanged block null preserves A–E under one legal common block relabelling, exact message counts, opening tree and no doubles. It does not preserve all18 detected passages. Re-detect cross passages in every null, construct its graph, and count its not-fully-linked self windows. Four dispersed-start chains each retain 2,048 draws after 65,536 burn and 256 thinning; 8,192 total. [Null design](../results/repeat_map_20261029/NULL_DESIGN.json).

| Metric | R-hat | Bulk ESS | Constant |
| --- | --- | --- | --- |
| non_implied | 0.999944 | 8192.0 | False |
| total_self | 0.999944 | 8192.0 | False |
| changed | 1.014588 | 389.5 | False |

Certification: **UNCERTIFIED**. Frozen count≥5 exceedances **0/8192**, giving **p=0.00012206**. One global endpoint already includes every searched body, lag and window; its corrected p is the same. Smallest attainable corrected p is **1/8193=0.00012206**. These are empirical mixing diagnostics, not a finite-time stationarity proof. The changed-position guard fails at bulk ESS 389.54 < 400, even though both self-count endpoints have ESS 8192. All p-values therefore remain descriptive.

For the genuinely new E1 window, a deliberately conservative **descriptive** sensitivity compares its count 1 to the original null's superset count. That gives **p=0.00073233** (5 exceedances). This post-observation safeguard is not another frozen discovery endpoint. The frozen 5-window result must not be presented as five independent new structures or evidence beyond all eighteen preserved passages. [SELF_ISOMORPHS.json](../results/repeat_map_20261029/SELF_ISOMORPHS.json).

## Stage4: natural text

Nine exact pinned public books, total **6,114,921 normalized positions**, use the unchanged Gutenberg stripping/uppercase/alphabet normalization, including spaces. Count every start with an exact repeat of length≥25 at the given lag; overlapping starts remain. Rates below divide by the book's full normalized length; eligible-start counts and rates are also retained. The exact per-book rates are in the table; do not replace this finite census with a universal prose claim.

| Book | Language | Normalized positions | W1 lag 30/span25: count; per million | E2 lag 35/span25: count; per million |
| --- | --- | --- | --- | --- |
| 1400 | en | 951726 | 2; 2.101445 | 0; 0.000000 |
| 1342 | en | 692488 | 0; 0.000000 | 0; 0.000000 |
| 5186 | en | 785942 | 0; 0.000000 | 3; 3.817076 |
| 11940 | fi | 601601 | 7; 11.635619 | 7; 11.635619 |
| 13691 | fi | 766474 | 0; 0.000000 | 0; 0.000000 |
| 13920 | fi | 810386 | 0; 0.000000 | 0; 0.000000 |
| 36190 | fi | 519445 | 0; 0.000000 | 0; 0.000000 |
| 7000 | fi | 521476 | 0; 0.000000 | 0; 0.000000 |
| 45046 | fi | 465383 | 0; 0.000000 | 0; 0.000000 |

Each span 25 is shorter than its lag 30/35, so **periodic text is not logically required**. This describes tightly repeated material rather than ordinary independently varying prose, but the finite census cannot diagnose verse or lists. Each pattern is absent in seven books and present in two: this does not meet the task's strong-finding criterion of vanishing rarity across all nine books. The pilot's weaker same-body reliability further limits the inference. It does not exclude natural text generally, identify source words, or falsify either cipher family. The joint four-copy pattern cannot be more common than either marginal repeat. No corpus passages or reconstructed Eye characters are emitted. [PLAUSIBILITY.json](../results/repeat_map_20261029/PLAUSIBILITY.json).

## Validation and delivery

Independent BFS checks all 96 plant graphs, 96 null graphs, the Eye class histogram and every implied same-body span. The pilot's 120 independent tiny BFS cases compare 69,120 node pairs. Corpus counting agrees with brute-force substring counting on198 small cases. Historical detector, planting, sampler and cipher sources remain hash-pinned and unchanged. Bulk synthetic packets, cached ciphertext, null traces and the original pilot source snapshot stay ignored with hashes/sizes in the generated manifest.

All task/cache/temp writes are repository-local; no downloads or installations, private fixture/scratch search, historical-answer access, game/saves/login, contact/external research post, other-process intervention or persistent settings change. No subagents. Production uses one single-threaded Node compute worker; brief Python analysis overlaps stay within six workers/threads. Every owned helper exits. No recovery gate run/credit/change, readable Eye candidate, cipher SIGNAL or Tier 2 promotion. AGENTS.md gains no Completed section.

Ledger Tier 1 rows, five-sentence daily summary, existing research-map node and short README brief are updated. Pending idea rows are folded/deleted if present. Required map tests and staged artifact budget run before publication through the isolated checkout. See [reproduction](../results/repeat_map_20261029/REPRODUCE.md), [validation](../results/repeat_map_20261029/VALIDATION.json), and CHECKS.json for delivery checks.

NEXT: Measure whole-component and same-message repeat precision on fresh multi-copy synthetic plants before using inferred Eye repeats as plaintext constraints.
