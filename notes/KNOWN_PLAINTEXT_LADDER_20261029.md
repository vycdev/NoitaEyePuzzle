# Known-plaintext ladder — October 29, 2026

**No readable text was recovered. Both exact-key pilots fail: cycle3 0/2, full XGAK 0/2.** All four unknown-key searches time out at approximately 180 seconds without a complete witness. The explicit stage-1 stop rule therefore prevents the full-size, dose-curve and equality-uplift stages. No Eye message or Eye map file was opened, hashed or fitted.

The short plants also have a genuine identification problem under the task's **exact key up to the declared gauge** rule: English leaves three letter actions unused and Finnish leaves seven unused. Independently replayed alternatives prove many legal keys outside the position-label gauge fit the same complete supplied plaintext and ciphertext. This does **not** make plaintext-equivalent completion impossible, exclude either family, or change the owner's **98% plus certified equivalence** rule. No unknown solver returned even one such completion in this pilot.

## Scope, freeze and clock

Owner/orchestrator Tier1, start **2026-10-29T03:57:37Z**, hard cap **10,800 measured awake seconds including delivery**. This closeout checkpoint charges **994.500 seconds**. The never-sleep Mac charges the greater of UTC elapsed and monotonic elapsed plus the initial charge. Checkpoints are explicit and resumable; see [clock journal](../results/known_plaintext_ladder_20261029/CLOCK.jsonl).

The final pre-plant [protocol](../results/known_plaintext_ladder_20261029/PROTOCOL.json) SHA-256 is **`4abd72d81125388072d274ef001228cb8e2fddec2e4df3d687d64f8019198382`**. It fixes the encoders, source, gauge, solver code, selection, seeds, timeouts and stop rule. An initial guarded import was blocked before any plant was generated because a transitive module reads the named `selection_matched_families_20261028/PROTOCOL.json` configuration. Exactly that configuration path was added to the read allowlist; initial freeze files are preserved as `PREPLANT_V0_*`, with [amendment receipt](../results/known_plaintext_ladder_20261029/FREEZE_AMENDMENT.json). No model, seed or solver setting changed after generation.

Fresh source trials **13,000,005 EN / 13,000,008 FI**, paired across the two families, are disjoint from steps 66–69. Keys use the unchanged `P.makeKey(cell,A,trial+3000000)` formula and separate family mechanical indices. The unchanged step-68 `E.eyeVariant` generator supplies the exact source law: shared-opening manufactured tree, nominal 12% substitutions, R1 p=.6 motif capped at30, lags30/35 in bodies1/2, other memberships retained. The pilot takes its **first two bodies, lengths98/102**, for200 known characters per plant; source generation retains the original nine-body geometry before this crop. All four roundtrips, all 800 characters, opening24 and no-double checks pass. EN is pinned Gutenberg1400 and FI11940; helper loaders verify all nine existing public book pins. Two source draws and fresh keys are not independent corpora. [Plants and actual reads](../results/known_plaintext_ladder_20261029/PLANTS.json).

Unknown solvers read only the explicit ciphertext/complete-known-text packet and alphabet size. Separate supplied-key controls read their own generated answer; they are implementation controls, never recovery. Every unknown output is hashed in [PILOT_SEAL](../results/known_plaintext_ladder_20261029/PILOT_SEAL.json) before automated answer comparison and the ambiguity audit. Answer files are sibling generated directories without OS isolation; no formal blind owner gate is claimed. No language scorer, source-corpus lookup, detector edges or key hints enter the unknown solve.

## Exact laws, key spaces and gauges

Let D map83 physical slots to the fixed ciphertext labels0..82. Every body starts from the same D. Letter names remain fixed, c0 is omitted, and the intended full shape is9 bodies /1,027 characters. Neither model has an unknown per-message reset or fitted framing. The encoder support and canonical gauges were fixed in code before planting; the numerical support sizes below were calculated during the pilot and changed no solving settings.

**Cycle3** is exactly `cycle83_cycle3_50`. Distinct readers R have no adjacent sites on a common83-cycle S, equivalently S(R) is disjoint from R. Each letter has one fixed T[a], independently inactive with probability.5 or an oriented3-cycle with probability.5, redrawn only until the no-double rule holds. Its complete action is **U[a](p)=S(T[a](p))**. Emit **D[r[a]] before** D becomes D composed with U[a]. No number of active letters is supplied to the solver. Legal3-cycles require U[a](R) to exclude r[a]; identity is legal by the base bank construction. There are no additional cuts, steps, classes or mechanical parameters.

Common position relabeling h is the known **83! gauge**: D'[p]=D[h(p)], r'[a]=h^-1(r[a]), S'=h^-1 S h and T'[a]=h^-1 T[a] h. Fixed labels and letter names are not renamed. Canonicalization chooses **S(p)=p+1 mod83** and the initial position of card0 equal to0, removing the remaining ring rotation. Card motion is then q=p−1 followed by T[a]^-1(q); this matches the historical composition order.

For A letters and M=83−A, the raw structural key-tuple support is

`83! × (83)_A × (M−1)! × (M)_A × [1 + 2 choose(83,3) − 81A]^A`.

Here `(n)_k` is a falling factorial. For a fixed reader bank, order the M nonread sites cyclically, then inject the A named readers into distinct gaps; this gives `(M−1)! (M)_A` legal S. Of183,762 oriented3-cycles, exactly81A map some reader to S^-1(r[a]) and are illegal. After dividing by the83! gauge, the support is approximately **2^1025.638 EN /2^1089.076 FI**. Activity is a mixture prior, so these support counts are not Shannon entropies or counts of distinct cipher functions.

**Full XGAK** is exactly `nonabelian_letter_permutations`, calling `R.key('full_xgak',...)`. It has a random D, one arbitrary83-permutation P[a] for each letter, and distinct heads **q[a]=P[a](0) in1..82**. Each tail is an independent permutation of the other82 slots. Update **D←D composed with P[a], then emit D[0]**. Distinct nonzero heads ensure injective letter output and no doubles. There is no common-cycle restriction, class partition or extra mechanical parameter. It must not be substituted with the earlier supplied-class SAT law in the XGAK audit.

Its raw support is **83! × (82)_A × (82!)^A**. The known slot gauge fixes the distinguished slot0, so it is **82!**, not83!. Canonical D swaps card0 with the unknown card initially at slot0; every other card has its own index. Actions conjugate by that same slot relabeling. After gauge, support is approximately **2^11174.209 EN /2^12414.046 FI**. [Exact formulas and numerical receipt](../results/known_plaintext_ladder_20261029/KEY_SPACES.json). These gauges do not assert that all finite-data or all-word equivalences have been enumerated.

## Stage1: sound model, pilot and residual freedom

The single-thread Z3 model tracks each observed card from reset through its last observation. Cycle3 uses distinct initial positions, legal independent readers and identity/oriented3-cycle actions in the canonical ring. XGAK uses complete inverse-permutation functions with all83 values bounded and distinct, distinct nonzero heads and the fixed-zero canonical deck. Observations constrain exact card positions; there is no truncated-distance or prefix-only anchoring relaxation. The inverse-action formulation preserves every common-reset observation and permits exactly the declared law. A SAT model would be materialized as a complete key and checked independently by moving each physical card, rather than reusing the historical deck-array implementation.

Two development known-key packets, one per family, pass SAT and independent physical replay; both fixed-key contradictory resets are UNSAT. An extra **unknown-key** cycle3 reset-conflict diagnostic caps at15.189s; it does not supply a contradiction certificate, and its XGAK companion was not run after that diagnostic stopped. [Development controls](../results/known_plaintext_ladder_20261029/MODEL_CONTROLS.json), [unresolved diagnostic](../results/known_plaintext_ladder_20261029/UNKNOWN_MODEL_CONTROLS.json). This weak propagation is a solver limitation.

| Family / source | Known / bodies | Unknown-key result | Seconds (build) | Exact gauge key / replay | Fixed-key model control |
| --- | --- | --- | --- | --- | --- |
| cycle3_en | 200 / 2 | unknown | 180.720 (3.469) | 0 / 0 | SAT in 3.938s |
| cycle3_fi | 200 / 2 | unknown | 180.716 (3.526) | 0 / 0 | SAT in 3.985s |
| full_xgak_en | 200 / 2 | unknown | 180.262 (1.321) | 0 / 0 | SAT in 27.183s |
| full_xgak_fi | 200 / 2 | unknown | 180.261 (1.336) | 0 / 0 | UNKNOWN in 60.170s |

The full pilot supplied-key model controls are **3/4 SAT**, with one Finnish XGAK UNKNOWN at60.170s. All **4/4 original generated physical keys** independently replay all800 characters; three returned control keys also independently replay. The fourth control timeout is not UNSAT, a false generated key or a recovery result. Both unknown-key family pilots are **0/2 exact gauge keys and0/2 complete re-encrypting witnesses**. [All results, independent audit and compact replacement-action certificates](../results/known_plaintext_ladder_20261029/PILOT.json).

The tiny-to-full character ratio is1027/200=5.135. No successful tiny solve exists from which to establish the required **≤600s full-shape projection**. Merely multiplying the180s caps gives924.3s, but that is not a valid runtime lower bound or forecast: more observations can help propagation and solver cost is nonlinear. The correct outcome is **projection UNKNOWN; pilot fails**.

| Family / source | Unused names | Certified key lower bound after gauge | log2 lower bound |
| --- | --- | --- | --- |
| cycle3_en | M, Q, Z | (55441)^3 | 47.276 |
| cycle3_fi | B, C, D, G, X, Z, Å | (46853)^7 | 108.611 |
| full_xgak_en | M, Q, Z | (82!)^3 | 1222.573 |
| full_xgak_fi | B, C, D, G, X, Z, Å | (82!)^7 | 2852.670 |

The bounds are certified, not exhaustive feasible-key totals. Hold the complete deck, readers/base cycle where applicable, and all used-letter actions fixed. For each unused cycle3 letter, identity or any oriented3-cycle supported wholly outside the read bank is legal: **55,441 EN /46,853 FI choices per unused letter**. For each unused XGAK letter, its original head plus any tail gives **82! choices**. No unused action is invoked, so all choices reproduce every supplied character. Equal complete decks with distinct labels force a possible gauge map h to be identity; a changed named action is therefore outside the declared gauge. Each case saves one explicit changed legal action and independently re-encrypts all200 characters. These answer-aware witnesses diagnose non-identification; they are **not solutions found by the unknown-key solver**, withheld predictions or plaintext-recovery credit. Other used-letter entries may also be free; no exhaustive global freedom count is claimed.

## Stages2–4: not run

| Family | Full-shape known-plaintext recovery | Residual freedom / time | Smallest successful crib |
| --- | --- | --- | --- |
| cycle3 | NOT_RUN;0 full plants evaluated | unavailable | not established |
| full XGAK | NOT_RUN;0 full plants evaluated | unavailable | not established |

| Family | Supplied prefixes | ≥98% plus certified equivalence | Pooled accuracy / feasible completions / time | Wrong natural cribs |
| --- | --- | --- | --- | --- |
| cycle3 | openings /32 /64 /96 | NOT_RUN at every level | unavailable | NOT_RUN; rejection rate unavailable |
| full XGAK | openings /32 /64 /96 | NOT_RUN at every level | unavailable | NOT_RUN; rejection rate unavailable |

**Equality uplift: NOT_RUN for both families**, including the random-wrong-equality control. No level reaches6/8 because no dose level was run. The initial protocol records only a conditional dose plan; no completed frozen suffix solver, wrong-crib sample or detector constraint system is claimed. There is **no smallest tested crib that works**, rather than evidence that every listed crib fails. [Stop receipt](../results/known_plaintext_ladder_20261029/NOT_RUN.json).

The strict pilot target was exact key recovery under a predeclared gauge. The owner's broader plaintext-equivalence rule remains active and unchanged: ≥98% correct text, every difference inside a certified ciphertext-equivalence class, exact all-message re-encryption, matched clean nulls and a fresh sealed success rule. Same-plaintext unused-key alternatives are harmless for that rule, but cannot be silently added to the narrower pilot's declared position gauge after seeing the plants. Neither a key-completion success nor the owner recovery gate was achieved. No cipher SIGNAL, Tier2 promotion or Eye-run authorization follows.

## Checkpoints, housekeeping and reproduction

| Checkpoint | UTC | Measured seconds from start |
| --- | --- | --- |
| stage1 protocol frozen | 2026-10-29T04:05:41.517401+00:00 | 484.517 |
| stage1 protocol frozen | 2026-10-29T04:06:00.403684+00:00 | 503.404 |
| stage1 fixed batch0 checkpoint | 2026-10-29T04:06:05.946011+00:00 | 508.946 |
| stage1 fixed batch1 checkpoint | 2026-10-29T04:07:06.537035+00:00 | 569.537 |
| stage1 unknown batch0 checkpoint | 2026-10-29T04:10:22.629530+00:00 | 765.630 |
| stage1 unknown batch1 checkpoint | 2026-10-29T04:13:23.317496+00:00 | 946.317 |
| stage1 evaluated checkpoint | 2026-10-29T04:14:11.351835+00:00 | 994.352 |

At most two single-thread solver children run concurrently. Controllers wait on their own children and stop them on exceptions; V8 pool and numerical library thread limits are1. There are no subagents, installs, network fetches, global writes, game/saves/login access, contact, external research post, unrelated-process intervention, settings or power/event-log access. Temp/cache/bulk artifacts remain in task `generated/`. No private fixture or historical Eye answer is searched, read or hashed. AGENTS.md has no new Completed section. Pending idea rows are folded if present; this run finds none. Ledger and map integration, required checks, staged artifact budget and publication are recorded in closeout receipts.

Compact scripts, protocols and receipts are committed. Bulk keys, texts, logs and selected-output files remain ignored and hash-manifested. [Reproduction](../results/known_plaintext_ladder_20261029/REPRODUCE.md), [bulk manifest](../results/known_plaintext_ladder_20261029/GENERATED_MANIFEST.json), [preservation and source audit](../results/known_plaintext_ladder_20261029/SOURCE_AUDIT.json). No historical source or result was rewritten or regraded.

NEXT: Recover cycle3 perturbations on fresh full-size known-plaintext plants with the common cycle and read bank supplied, targeting legal equivalent keys.
