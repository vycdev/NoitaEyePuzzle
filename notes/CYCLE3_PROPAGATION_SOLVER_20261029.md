# Cycle3 propagation solver — October 29, 2026

**One synthetic English held-out body was recovered exactly with all readers and actions supplied. No Eye data was read or fitted.** The supplied-component R0 search returns legal keys in 4/4 plants, but the stated >=98% held-out target passes only 1/4. The owner/orchestrator's R0 stop-and-debug rule therefore stops R1, R2 and Stage 2. A valid completion and a high-accuracy plaintext prediction are different results.

## Scope, freeze and stop interpretation

Owner/orchestrator Tier1, UTC start **2026-10-29T04:19:32Z**, hard cap 10,800 measured awake seconds, including closeout. This report checkpoint charges 806.951s. The never-sleep Mac charges the greater of UTC elapsed and monotonic elapsed plus the initial charge. All stage checks/checkpoints are in [CLOCK.jsonl](../results/cycle3_propagation_solver_20261029/CLOCK.jsonl).

The [protocol](../results/cycle3_propagation_solver_20261029/PROTOCOL.json) was frozen at 2026-10-29T04:26:37Z before any plants: SHA256 `e52b7ad86ea4bea1173c4f7bf0d4efa73d3621a1b84d1a393128929e07173253`. Its code hashes, deterministic enumeration, seeds, caps, inputs, wrong controls and first-witness selection remain unchanged. A pre-plant interpretation separated R0's 4/4 consistency sanity check from the >=98% rung score. **The user says the accuracy target applies throughout; that stricter instruction takes precedence.** We apply the stop at 1/4 and do not use consistency 4/4 to advance. This correction is explicit in [NOT_RUN](../results/cycle3_propagation_solver_20261029/NOT_RUN.json). No results are selected again or regraded after seeing answers.

Fresh trials use namespace 14,000,000, disjoint from steps 66–70. [Stage 0 plants](../results/cycle3_propagation_solver_20261029/STAGE0_PLANTS.json) and [pilot plants](../results/cycle3_propagation_solver_20261029/PILOT_PLANTS.json) list exact trials, books and hashes. Source is unchanged step 68 `E.eyeVariant` with its nine-body lengths 98/102/117/101/136/123/118/119/113, nominal 12% edits, motif p=.6/cap30 and lags30/35; `P.makeKey` is unchanged. The two EN draws use Gutenberg 1400; two FI use 11940. These are two books, not four independent corpora. Existing source loaders verify all nine public book pins; no missing source required regeneration.

The native solver receives bodies 1/2 as 200 known characters and body 3 as 117 ciphertext-only characters. Bodies 4–9 are not exported to it. Alphabet-only constraints from the held-out ciphertext are used, so held-out accuracy means unknown-plaintext prediction, not an unused-ciphertext holdout. All outputs are hashed before automated plaintext comparison. Evaluator/solver directories are separate but not protected by OS permissions; this is not a formally blinded owner recovery gate. Reader/action exports are deliberate supplied-component inputs in R0; the native binary receives no complete planted deck.

## Stage 0: full_xgak identifiability count

Stage 0 finishes at 426.542 measured seconds, well inside its 30-minute cap. Four fresh full-shape plants independently roundtrip 4,108 characters. No key search is run. Full_xgak emits **after** its per-letter deck permutation, from slot 0. Its legal heads P[a](0) are distinct/nonzero; the full per-letter tails are otherwise free. This differs from cycle3's emit-before-update convention.

| Plant | All entries touched / unary forced | Oracle path pinned / free | Certified conditional key bits | Ideal prior 99.9999% key-count bound |
| --- | --- | --- | --- | --- |
| xgak_en0 | 2241 / 0 | 2167 / 74 | 258.556 | 5318.027 |
| xgak_en1 | 2241 / 0 | 2224 / 17 | 21.206 | 5318.027 |
| xgak_fi0 | 2490 / 0 | 2328 / 162 | 546.288 | 6557.864 |
| xgak_fi1 | 2490 / 0 | 2342 / 148 | 490.394 | 6557.864 |

The basic no-search forward pass updates 85,241 card-position domains per plant. Every used action physically touches all 83 entries. With no coordinate/deck hint, its unary entry domains force **zero numeric permutation entries**. Position conjugations fixing slot 0 preserve the observations, so numeric forcing without a gauge is not a gauge-independent measure of information. This pass is weak: zero forced entries does **not** mean every independent domain completion satisfies all observations.

For a certified per-packet lower bound, a separate **answer-aware stronger-oracle diagnostic** holds fixed each emitted card's complete path from reset through its last emission, and every legal head. Let u_a be the unpinned entries of inverse P[a]. Every independent bijection between its residual domain/range preserves those paths, giving exactly **product(u_a!) completions conditional on the oracle paths**. No numeric path is asserted to have been inferred by the unknown propagator. One altered legal key per case is physically replayed against all 1,027 supplied characters; the residual factorial counts are therefore certified lower bounds on the larger observation-compatible class. These are same-plaintext keys, not decryption or original-key recovery. [Full counts and replay](../results/cycle3_propagation_solver_20261029/STAGE0.json).

The requested ciphertext-only constraint estimate is **5,006.665 bits at H=1.5**, or **4,493.165 bits at H=2.0**, from 1027(log2(83)-H). The certified per-case residual lower bounds **21.206–546.288 bits do not exceed either estimate**. They do not upper-bound the unknown full completion count.

For context, ideal legal key space after the fixed-slot 0 gauge is **83 × (82!/(82-A)!) × (82!)^A**, or 11,174.209 EN /12,414.046 FI bits. All four texts have 918 distinct nonempty reset-prefix nodes. Hence the ciphertext outcome count for a fixed plaintext is at most 83^r ×82^(918-r), where r is the number of distinct first letters: 5,836.250 bits here. A counting theorem gives, under **ideal uniform legal keys**, probability at most delta that a key lands in a fiber smaller than delta·K/M. At delta=10^-6 this gives **5,318.027 EN /6,557.864 FI residual key bits**, exceeding both constraint estimates; union failure bound is 4×10^-6 for four ideal draws. This is a probabilistic population statement, not a certified lower bound for these seeded packets or a claim of random independence from a finite PRNG.

**Verdict: ciphertext-only plaintext ambiguity under the specified natural-text source law is not proved by this count.** The certified lower bounds fall below the estimates; the larger prior bounds concern keys encrypting the *same* plaintext. Even a rigorous surplus of such nuisance keys does not imply that two different source-valid plaintexts explain a particular ciphertext. H is an assumed entropy rate, not a verified support/cardinality law for these manufactured texts. A direct different-plaintext witness or a bound on plaintext classes would be needed. The broad named-alphabet model also has trivial renaming ambiguities, but those do not settle the language-constrained question. No full_xgak exclusion or recovery gate follows.

## Purpose-built cycle3 solver and finite controls

The C++ solver maintains a deck of 83 distinct initial-slot names and a partial bijection from initial slots to emitted card labels. Every observed character binds exactly one slot/card pair; conflicting row or inverse-column bindings reject immediately. An update is exactly **D_new[p]=D_old[(T_a(p)+1) mod83]**; equivalently, a physical card advances by inverse T_a after shifting minus1. Bodies reset to the same initial deck; all observations share the bijection.

At a letter's first action use, chronological DFS branches over identity, then both orientations of every 3-subset, in fixed order. Legal reader/action conditions are checked. Unknown readers branch in ascending position order, with distinct/nonadjacent bank constraints and the R2 rotation quotient fixing the first used reader at 0. Unknown held-out letters branch only over the alphabet; there is no corpus scorer. The first complete legal key is selected; remaining unused actions use identity and unused initial deck entries complete by ascending matching. Every candidate leaf must explain the complete supplied packet. Native timeout checks every1,024 nodes; each solve is single-threaded.

The [development oracle](../results/cycle3_propagation_solver_20261029/DEVELOPMENT.json) independently enumerates **all legal identity/oriented3-cycle action pairs at N=5, readers 0/2**, and infers initial deck consistency without using the native search. All 24 fresh constructed packets agree: 17 SAT and 7 UNSAT. Returned keys physically replay exactly. These tiny controls exercise first-use action branching; R0's actual plants supply every action. R1/R2 search performance is unmeasured.

## Stage 1: R0 results and stop

| Plant | Seconds | Known re-encryption | Held-out correct /117 | Accuracy | >=98% |
| --- | --- | --- | --- | --- | --- |
| cycle3_en0 | 0.001512 | 200/200 | 112/117 | 95.73% | False |
| cycle3_en1 | 0.001092 | 200/200 | 117/117 | 100.00% | True |
| cycle3_fi0 | 0.265871 | 200/200 | 107/117 | 91.45% | False |
| cycle3_fi1 | 0.000984 | 200/200 | 114/117 | 97.44% | False |

R0 consistency is 4/4, with median **0.001302s**, range 0.000984–0.265871s. Four selected keys re-encrypt all 800 known characters, then validly decrypt and re-encrypt 468 held-out characters. Overall held-out accuracy is **450/468=96.15%**; median per-plant accuracy 96.58%. Only EN1 has>=98%, giving **1/4 and no passing rung**. The native search reaches all 317 packet events and has 321–220,160 nodes; propagation rates are 251,246–828,057 exact deck updates/s. Full-key independent replay controls pass 4/4 across all 4,108 original plant characters.

The strict >=98% target fails even though R0 supplies all action choices. Debugging confirms the physical convention, gauge, readers and every action are correct. Every selected/planted initial-deck discrepancy lies in a position unobserved by the 200-character crib.

| Plant | Known / unknown initial deck entries | Exact training deck completions | Local valid keys / different texts, at least | Unused-letter held-out chars / undetermined-action chars |
| --- | --- | --- | --- | --- |
| cycle3_en0 | 73 / 10 | 3628800 | 13 / 7 | 1 / 0 |
| cycle3_en1 | 76 / 7 | 5040 | 8 / 1 | 0 / 0 |
| cycle3_fi0 | 64 / 19 | 121645100408832000 | 20 / 10 | 2 / 0 |
| cycle3_fi1 | 75 / 8 | 40320 | 14 / 8 | 2 / 0 |

The initial-deck completion counts are **exact for the training observations with supplied readers/actions**: k unseen deck positions permit k! assignments of the unseen labels. The selected-key local-swap diagnostic enumerates only swaps of those unobserved positions, plus the planted and selected keys. Its feasible-key/text counts are certified lower bounds, never exhaustive global counts or fresh selected recoveries. Three cases explicitly admit 7/10/8 distinct compatible held-out texts; the exact EN1 case's local neighborhood finds only one text, without proving uniqueness. Every saved alternative is legal and exactly re-encrypts all three supplied ciphertext bodies. [Debug receipt](../results/cycle3_propagation_solver_20261029/R0_DEBUG.json).

Previously unused letters occur in **1/0/2/2 held-out characters**. All their actions are nevertheless supplied in R0, so **zero held-out characters rely on an undetermined action**. Previously unseen ciphertext labels occur 11/5/19/4 times. Of 18 held-out errors, 17 occur at those labels and one occurs after the changed trajectory reaches an already-seen label. These are reported as support/identification limitations, not solver timeouts or a failure to re-encrypt. The accuracy after removing unused-letter positions is separately recorded in [R0_SUPPORT](../results/cycle3_propagation_solver_20261029/R0_SUPPORT.json); it does not replace the task's overall98% success rule.

### Wrong-plaintext controls and continuation

All **8/8 wrong-passage controls are UNSAT**, false consistency **0/8=0%**, median 0.000027s, maximum 0.000061s. Each plant has two different source passages from the same named public book with fresh edit draws; ciphertext/readers/actions remain fixed. These are diagnostic controls on the failed R0 rung, not evidence about an unknown-action rung or random-cipher readable-null rejection. [Sealed control outputs](../results/cycle3_propagation_solver_20261029/R0_WRONG_SEAL.json), [control audit](../results/cycle3_propagation_solver_20261029/R0_WRONG_RESULTS.json).

| Rung / stage | >=98% successes | Median solve time | Held-out accuracy |
| --- | --- | --- | --- |
| R0 supplied readers/actions | 1/4; consistency 4/4 | 0.001302s | 91.45–100%; pooled 96.15% |
| R1 readers supplied | NOT_RUN | unavailable | unavailable |
| R2 all unknown | NOT_RUN | unavailable | unavailable |
| Stage 2 full shape and dose curve | NOT_RUN; 0 plants generated | unavailable | no working dose established |

No R1 failure rate, nodes, depth or propagation speed is invented: the earlier R0 stop prevents that measurement. No 15-minute cap is spent on an unauthorized continuation, and no Stage 2/dose plants are generated. The owner's 98% plus certified-equivalence recovery gate remains unchanged. This synthetic supplied-component experiment supplies **zero owner-gate credit**, no new cipher SIGNAL/Tier2 promotion and no authorization to fit the eyes.

## Checkpoints and closeout

| Checkpoint | UTC | Measured elapsed seconds |
| --- | --- | --- |
| native build checkpoint | 2026-10-29T04:25:54.376193+00:00 | 382.376 |
| development checkpoint | 2026-10-29T04:25:55.202031+00:00 | 383.202 |
| protocol frozen checkpoint | 2026-10-29T04:26:37.056834+00:00 | 425.057 |
| stage0 checkpoint | 2026-10-29T04:26:38.541909+00:00 | 426.542 |
| R0 batch0 checkpoint | 2026-10-29T04:26:48.216270+00:00 | 436.216 |
| R0 sealed checkpoint | 2026-10-29T04:26:48.216775+00:00 | 436.217 |
| R0 evaluated checkpoint | 2026-10-29T04:26:48.422417+00:00 | 436.423 |
| R0 wrong batch0 checkpoint | 2026-10-29T04:27:57.750961+00:00 | 505.751 |
| R0 wrong batch1 checkpoint | 2026-10-29T04:27:57.849412+00:00 | 505.849 |
| R0 sealed checkpoint | 2026-10-29T04:27:57.850231+00:00 | 505.850 |
| R0 evaluated checkpoint | 2026-10-29T04:27:58.079137+00:00 | 506.079 |
| R0 debug checkpoint | 2026-10-29T04:28:48.107978+00:00 | 556.108 |

At most four native single-thread children run concurrently, with a waiting controller; source generation/build stages are separate. Numerical/V8 pool limits are 1; no helper process survives. All task outputs, compiler temporary files and caches stay under the repository's ignored task generated directory. No installs, network fetches, game/saves/login access, contact, external research posts, unrelated-process intervention, system/power changes or power/event-log access occur. The forbidden private fixture and historical Eye answer artifacts are not read, hashed or searched; no Eye message/map file is opened or hashed. AGENTS.md is unchanged, with no new Completed section.

Pending idea rows are folded if present; this run finds none. The daily ledger summary has five full plain-English sentences. Existing map node `fingerprint-catalogue` is updated, preserving historical results. Required research-map tests and staged artifact-budget checks are recorded in CHECKS.json. Compact scripts/protocols/receipts are committed; bulk keys, texts, native binary, packets and logs are ignored and [hash-manifested](../results/cycle3_propagation_solver_20261029/GENERATED_MANIFEST.json). [Source/preservation audit](../results/cycle3_propagation_solver_20261029/SOURCE_AUDIT.json), [reproduction](../results/cycle3_propagation_solver_20261029/REPRODUCE.md).

NEXT: Freeze a public-corpus language scorer for selecting among R0 deck completions, then validate it on fresh synthetic plants.
