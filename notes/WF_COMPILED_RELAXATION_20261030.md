# Step 742: compiled deck-free WF relaxation

No new readable text appeared. The eyes were not used. **COMPILED_WEAK**; arbitrary-deck cells excluded: **none**. All verdicts have weight zero; no Eye key bits are claimed removed.

Start **2026-10-30 18:01:15 UTC**, four-hour measured-awake cap, last 25 minutes reserved for delivery. Wall time is conservatively charged as awake time on the owner-described nonsleeping Mac. Each computational/native solver runs serially with one worker/thread; Python is the required absolute venv executable. Stage clocks and checkpoints: [CLOCK.jsonl](../results/wf_compiled_relaxation_20261030/CLOCK.jsonl).

## Exact compilation and sizes

[THEORY_C.md](../results/wf_compiled_relaxation_20261030/THEORY_C.md) proves both encodings equivalent to 736's exact relaxation: the public prefix permutation auxiliaries are uniquely determined by the shared letters/selectors, and only the original within-body comparisons through L are imposed. Both include unequal pairs, shared opening-tree letters, distinct siblings and every exceptional crossing. A41 covers all legal smaller alphabets in these 40 cells. A42 is illegal. No deck entry is modelled.

CP-SAT compiles integer public-permutation wiring, action-group tables and emission element constraints. The separately written CNF builder compiles seven-bit wiring, one-hot letters/groups, globally shared selectors, and explicit XOR inequalities. No lazy window nogoods remain. Both reuse the byte-pinned 736 sound equal-chain reducer; an immediate reducer contradiction is one shared proof with two native empty-constraint confirmations, not two independent reducer proofs. Exact source copies and pins: [PINS.json](../results/wf_compiled_relaxation_20261030/PINS.json).

The Eye-independent size template has nine published body lengths and 1,027 distinct nominal edge labels, hence 1,027 tree nodes and 11,622 local pairs at L12. This is a compile-only structural skeleton, not a legal 1,027-face planted deck. CP uses 93,581–199,362 variables; CNF uses 3,133,565–6,395,317 clauses. Native CP-SAT internal clause counts are not exposed; its explicit constraint counts are reported instead. Every cell's variables, constraints/clauses, measured compile seconds and compile hash are in [ENCODING_SIZES.json](../results/wf_compiled_relaxation_20261030/ENCODING_SIZES.json) and [SIZES_TABLE.md](../results/wf_compiled_relaxation_20261030/SIZES_TABLE.md). Inclusive pilot caps include compilation and native loading/search.

## Controls completed before first pilot call

23,720 exhaustive N11 A3/4 word/selector assignments, modulo all 11! deck face renamings, satisfy both compiled encodings. All 1200 equality-pattern feasibility fixtures agree with independent brute force and both unchanged 736 encoders. Degenerate toy action choices are retained, including duplicated actions. This is an exhaustive four-position domain, not a claim about arbitrary toy message lengths.

All 80 full-size uniform-deck witnesses (64 exact 736 plants plus 16 fresh namespace-742 plants; 40 English/40 Finnish; eight cells; TB3/A+BE3; all nine bodies/1,027 characters) satisfy the independent physical checker and both integer/bitwise auxiliary extensions. 8/8 complete nine-body pinned native controls return SAT in both encoders. **0/8 unaided full-size plants return SAT in both encoders**; any remaining caps are an explicitly measured SAT-instrument limitation, never a legal-key exclusion. No recovery credit is claimed. Eight full-size UNSAT fixtures have a hand proof: two distinct root children are both forced to letter0 by gap3. Both encoders return UNSAT in all eight.

Seven actual wrong consumers are caught: composition order, reader off by one, gap off by one, selector sharing dropped, opening-tree sharing dropped, unequal pairs dropped, and crossing edge wrong. The serialized gate/futility validator, complete nine-body checker, whole-pilot validator, seal/replay/rebuild adapters, standard Node loader on synthetic messages-shaped input, gap match/mismatch paths, all seven final verdict branches, and Markdown renderer were rehearsed before the first pilot. [CONTROL_CHECKLIST.json](../results/wf_compiled_relaxation_20261030/CONTROL_CHECKLIST.json) names every VERDICT consumer and its DONE receipt. Descriptive tables/scope are explicitly late and cannot gate a verdict.

## Frozen power pilot

[PILOT_PLAN.json](../results/wf_compiled_relaxation_20261030/PILOT_PLAN.json) was committed before exclusive PILOT_STARTED. Sixteen saved K0 blocks include all four 736 anchors, plus twelve more split six/six across the same two saved bulks. Eight uniform no-double blocks use the same sampler as 736. K0 at both frozen attempts receives priority over report-only streams. Each first encoder has 60 inclusive seconds; CNF runs only on first-encoder UNSAT, also 60 seconds. Only two UNSAT results count as joint UNSAT. A first-encoder SAT is real local feasibility, not hidden among caps. A second non-UNSAT K0 outcome makes 15/16 unreachable for that cell; subsequent views are NOT_RUN. No block, encoding, threshold or cap changed after the first pilot call. One predeclared L24 retry follows failure at L12, under the same one-hour stage limit.

**All 12 joint UNSAT views were proved by the unchanged shared reducer. No nonempty compiled instance returned SAT or UNSAT within the pilot cap.** Thus this study added no completed compiled-search proof beyond that reducer.

|L|Cell|Kind|SAT|UNSAT|UNKNOWN|NOT_RUN|Seconds|
|---:|---|---|---:|---:|---:|---:|---:|
|12|WF11|K0|0|1|2|13|127.809|
|12|WF11|uniform|0|0|8|0|480.563|
|12|BG00|K0|0|1|2|13|128.147|
|12|BG00|uniform|0|0|8|0|480.444|
|12|RF11|K0|0|3|2|11|141.819|
|12|RF11|uniform|0|1|7|0|427.497|
|24|WF11|K0|0|1|2|13|132.297|
|24|WF11|uniform|0|0|8|0|480.627|
|24|BG00|K0|0|1|2|13|131.693|
|24|BG00|uniform|0|0|8|0|480.426|
|24|RF11|K0|0|3|2|11|148.321|
|24|RF11|uniform|0|1|7|0|429.453|

|L|Cell|Kind|Process s|Reported native solver s|Calls missing native time|Shared-reducer UNSAT|Full-compiled UNSAT|
|---:|---|---|---:|---:|---:|---:|---:|
|12|WF11|K0|127.809|50.301773|1|1|0|
|12|WF11|uniform|480.563|0.000000|8|0|0|
|12|BG00|K0|128.147|0.004670|2|1|0|
|12|BG00|uniform|480.444|0.000000|8|0|0|
|12|RF11|K0|141.819|0.013963|2|3|0|
|12|RF11|uniform|427.497|0.004663|7|1|0|
|24|WF11|K0|132.297|0.006233|2|1|0|
|24|WF11|uniform|480.627|0.000000|8|0|0|
|24|BG00|K0|131.693|0.006048|2|1|0|
|24|BG00|uniform|480.426|0.000000|8|0|0|
|24|RF11|K0|148.321|0.018640|2|3|0|
|24|RF11|uniform|429.453|0.008101|7|1|0|

Exact per-cell binomial pass chances for at least15of16, computed by the real finalizer (iid Bernoulli assumption for this calculation only; no independence claim for repeated cell views):

- True rate 9/10: 205891132094649/400000000000000 = 0.514727830237.
- True rate 97/100: 18364284484966892195255002683197/20000000000000000000000000000000 = 0.918214224248.
- True rate 99/100: 19781342156749636072560940884477/20000000000000000000000000000000 = 0.989067107837.

The three-cell joint chance is not determined by marginal rates without a dependence assumption. The gate requires each cell separately. Uniform controls never gate.

|Anchor|Cell|736 L12|742 L12|742 L24|
|---|---|---|---|---|
|K0_0|WF11|UNSAT|UNSAT|UNSAT|
|K0_0|BG00|UNSAT|UNSAT|UNSAT|
|K0_0|RF11|UNSAT|UNSAT|UNSAT|
|K0_1|WF11|UNKNOWN|UNKNOWN|UNKNOWN|
|K0_1|BG00|UNKNOWN|UNKNOWN|UNKNOWN|
|K0_1|RF11|UNKNOWN|UNKNOWN|UNKNOWN|
|K0_2|WF11|NOT_RUN|UNKNOWN|UNKNOWN|
|K0_2|BG00|NOT_RUN|UNKNOWN|UNKNOWN|
|K0_2|RF11|NOT_RUN|UNSAT|UNSAT|
|K0_3|WF11|NOT_RUN|NOT_RUN|NOT_RUN|
|K0_3|BG00|NOT_RUN|NOT_RUN|NOT_RUN|
|K0_3|RF11|NOT_RUN|UNSAT|UNSAT|

Stage 3 took 3600.078 seconds, including 0.078 seconds of end bookkeeping beyond the nominal 3600-second boundary. Gates: {"12": false, "24": false}. The four anchor statuses above are compared directly against the committed 736 rows. Solver seconds, native status, compilation sizes and caps are retained per call; aggregate table seconds are inclusive process seconds. [PILOT_SEAL.json](../results/wf_compiled_relaxation_20261030/PILOT_SEAL.json) pins outputs before report consumption. [SPECIFICITY.json](../results/wf_compiled_relaxation_20261030/SPECIFICITY.json) is descriptive only; the hour boundary left only one shortened cross-cell call, UNKNOWN, so no specificity conclusion is claimed.

The frozen power gate failed, so Stages 4 and 5 were forbidden and did not run. No raw Eye file was opened, hashed, copied, loaded or fitted; the committed Eye gap receipt was not opened. This is COMPILED_WEAK on the declared budget, not a mathematical assertion that the relaxation is always feasible.

## Transfer and wider-grid cost (report only)

|Family / scope|All actions public?|Deck-free theorem?|Constraints that transfer|
|---|---|---|---|
|WF 1,722 wider cells|yes|yes, separately for each exact action cell|local equal/unequal equations, selectors, prefix sharing and sibling distinctness; conditional rails and gap3 index0; 1599 A<=41, 123 A<=3|
|BG DG SF SL CG RF AP NT SP public catalogue|yes|yes|local equations and sharing; rail/crossing/gap3 proved only where exact actions retain the property|
|Fixed public positional permutations / known clock shuffles|yes, when the complete action and reader map are specified|yes if updates are bijections Dprime=D o U and the reader is public|local equations, prefix sharing, sibling distinctness; geometry-specific rail constraints require a new proof|
|Public fixed-rank move-to-front / positional recency|conditional: only if a token names a fixed public site action|conditional on public bijective positional update and reader|general cancellation only; rank/card/deck-dependent choices need state-dependent modelling and are not covered here|
|K0 and unknown near-class / shared-class action tables|no: secret action tables, shuffle, bank or swaps|does not reduce to the present public-action compilation|bijective cancellation is formal but leaves unknown action tables; no WF rail, gap3 or fixed-table exclusion transfers|
|Solitaire / Pontifex / Mirdek / Elsie Four / Chaocipher|generally no: update depends on secret deck/card state|present fixed-public-U theorem not established|no current compiled constraints transfer without an explicit state-dependent reduction|
|Arithmetic, substitution, rotor and autokey families|depends on the specified family; public arithmetic alone is insufficient|not a claim about models outside Dprime=D o U with injective initial deck|only the abstract equal-site principle when independently modelled; no blanket family exclusion|
|IM24-WT10 ten-site aperture|public once mask, aperture, reset and reader bank are fixed|yes under the same bijective initial-label-map assumptions|general equal/unequal site equations and prefix sharing; prove alphabet embedding and any parity/gap3 rule separately|
|IM30-DICE24 (three S4 voices plus C11)|yes for the published complete seeded actions, routes and readers; hidden seed/readers require extra parameters|yes for a single injective initial-label map and blockwise public permutation updates|general local site comparisons and sharing; no WF rail/crossing/gap3 transfer|
|710-PAIR_CAGE / 710-PAIR_HINGE|mixed: public P_h or action recipe is insufficient if seeded T tables are secret|conditional after every seeded table and reader is fixed publicly|general cancellation with previous-letter context h included; A-dependent cages need a separate alphabet-embedding proof; no WF gap3 claim|
|Fixed affine shuffle with letter cuts; fixed faro/interleave/held swap|yes only for each fully specified Q and rank/read-bank parameterization|yes when every event is a public positional permutation and D0 is injective|general local equal/unequal equations and sharing; unknown arbitrary Q is not covered; WF bank/parity/maximum-A bounds do not transfer|
|Fixed-rank prefix reversal / inclusive prefix flip|yes once reader/reversal ranks are public or explicitly included as shared finite parameters|yes for the fixed positional update; no arbitrary secret bank claim here|general local site constraints; no WF no-double, parity or gap3 theorem follows|
|Literal word-keyed swap-or-not / SHA and per-letter shuffles|yes per completely pinned literal key; the unrestricted secret-key family is not public-action|conditional per pinned table; no letter-only reduction of unknown hash tables|general cancellation per fixed literal cell; no family-wide exclusion or secret-word search is supplied|
|IM30-CUE_ROLL|known tables per seed, but mode/last-label replacement is not the WF update law|no reduction established to one injective D0 followed by public site updates|no current iff comparison or opening-tree transfer asserted|
|Homophonic / repeated-label decks|may have public actions, but initial labels need not be injective|the equal-label iff equal-site theorem fails without injectivity|unequal labels still imply unequal sites for public permutation updates; equal-pair and ciphertext-prefix letter sharing do not follow|

The 1,722 wider WF cells retain the theorem; 1,599 use A<=41 and 123 degenerate cells only A<=3. Geometry-specific UNSAT does not transfer without solving that exact geometry. The four original WF cells give a mean both-encoder compile time of 31.001s on the synthetic skeleton, or 53383.5s under linear 1,722-cell extrapolation. Both 60-second solver caps alone would permit 206,640 seconds. New hole widths alter action groups and propagation; neither extrapolation is a timing guarantee. No wider-grid Eye test ran. Secret K0/near-class action tables do not reduce to these public compiled tables. Ledger/map inventory and scope conditions are in [TRANSFER.json](../results/wf_compiled_relaxation_20261030/TRANSFER.json); running 740/741 entries were omitted.

## Validation, repairs and delivery

Every pilot (and, if applicable, Eye) UNSAT is rechecked from the committed seals; eight saved K0 blocks are independently physically re-encrypted from saved source key/plaintext packets. All 40 synthetic compilation hashes are rebuilt. Every primary table is reconstructed in an empty directory, with canonical JSON and Markdown equality. [VALIDATION.json](../results/wf_compiled_relaxation_20261030/VALIDATION.json) records the receipts.

Repairs: [{"detail": "CpModelProto uses text serialization on installed OR-Tools; hash str(proto).encode() instead of unavailable SerializeToString.", "kind": "no-value API crash", "phase": "before pilot", "wrong_value": false}, {"detail": "Use explicit rejected flags in bad-order and bad-seal rehearsals; final replay checks actual rejection. Initial code already rejected both fixtures, so no solver or verdict value changes.", "kind": "rejection-test adapter hardening", "phase": "before pilot", "wrong_value": false}, {"kind": "control fixture domain coverage fix 1", "legal_key_excluded": false, "phase": "before pilot", "receipt": "PRE_PILOT_DOMAIN_REPAIR.json", "wrong_solver_value": false}]. All compilation design, L choices, source block selection, frozen caps and threshold are post hoc to 736, and pre-pilot here. No 736 Stage A solver was rerun or changed. No running 740/741 note/result, private fixture, historical Eye answer, game/save/login, external post/contact, other process, power/event log, system setting or global installation was touched. Other-clone inputs were read only. Shared ledgers/maps/AGENTS and other pending files remain untouched. All task/temp/cache/bulk writes are repository-local. The owner-reported loop restart left commits and files intact; validation completed successfully, and the same campaign resumed without repeating the pilot. The original four-hour clock remained active and wall time across the restart was charged conservatively.

[REPRODUCE.md](../results/wf_compiled_relaxation_20261030/REPRODUCE.md) gives the exact commands and spent-run boundary. Only owned files and notes/pending/step742_IDEAS_ROWS.md are committed; staged artifact budget checks pass before each commit.

NEXT: Search exhaustive small WF systems for a stronger action-independent short-gap invariant, then prove or refute it at N83 without Eye data.
