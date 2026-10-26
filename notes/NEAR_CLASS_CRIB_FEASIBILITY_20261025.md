# Near-class crib feasibility — October 25–26, 2026

**Known-plaintext key recovery is not demonstrated at full size: all eight completed cases time out after approximately 240 awake seconds each. Opening-length cribs do not provide reliable exact continuation.** This is an exact-solver feasibility failure, not a near-class cipher exclusion or a recovered Eye message. No Eye file is opened, searched or hashed. The owner's exact-plaintext gate is unchanged and earns no credit here.

The useful distinction is between two obstacles. The exact constraint encoding remains expensive even with the complete plaintext supplied, so language scoring cannot be the only practical obstacle. Separately, the frozen synthetic source law creates genuine uncertainty in the names of rare letters introduced by its uniform edit channel. A language model cannot reliably remove that uncertainty from the opening cribs, even when given much more information than a real attack would have.

## Scope, clock and source

Start: **2026-10-25 21:27:46 UTC**. Budget: **14,400 seconds of measured awake elapsed time**, including preparation, orchestration and closeout. UTC and Windows `QueryUnbiasedInterruptTime` are sampled before stages and at checkpoints; this is elapsed time excluding system suspension, not summed CPU time across parallel workers. Background solver children run concurrently on the same machine, so reported time limits are under shared load. [Scope](../results/near_class_crib_feasibility_20261025/SCOPE.json), [clock](../results/near_class_crib_feasibility_20261025/CLOCK.jsonl).

Two large UTC-minus-awake gaps total approximately **62,772.586 seconds**. No cause is inferred, and no power/event logs are consulted. An initial emergency watchdog incorrectly used elapsed wall time and stopped two task-owned children on resume. Both ERROR outputs remain preserved and uncredited. Two new English draws replace them in the balanced eight-completed-case summary; neither old case is rerun or regraded. The watchdog now uses the awake clock. Only task-owned processes are affected. [Timing correction](../results/near_class_crib_feasibility_20261025/TIMING_CORRECTION.json), [interruption addendum](../results/near_class_crib_feasibility_20261025/INTERRUPTION_ADDENDUM.json), [replacement protocol](../results/near_class_crib_feasibility_20261025/REPLACEMENT_PROTOCOL.json).

Fresh keys, source selections and edits use the English/Finnish public development corpora from the [replication task](NEAR_CLASS_REPLICATION_AND_RECOVERY_PLAN_20261025.md). They reuse those books; this is not a new-source generalization test. The generator repeats the frozen all-template character/.12 source law from the [failed recovery gate](NEAR_CLASS_RECOVERY_GATE_20261025.md). No historical answer file is read. New evaluator answers and solver inputs occupy separate task-owned directories. Supplied-text diagnostics and stronger-oracle experiments are exploratory, not a blind gate. [Inputs and seeds](../results/near_class_crib_feasibility_20261025/INPUTS.json), [replacement inputs](../results/near_class_crib_feasibility_20261025/REPLACEMENT_INPUTS.json).

## Exact model and implementation

There are 83 cards, 27 English or 30 Finnish plaintext symbols, distinct read sites, and one common permutation `S`. Every letter has a fixed identity or single unordered transposition `T`. Output precedes update:

```
output = D[read[a]]
Dnext[p] = D[S(T_a(p))]
```

The common shuffle maps the complete read bank outside itself. Every letter action satisfies the universal no-adjacent-repeat restriction. Initial deck absorption spends the declared single slot-coordinate gauge, setting `D = identity`; there is no additional gauge fixing or planted-key hint in the recovery benchmarks. Identity transpositions have one canonical representation.

The exact solver tracks card positions. With `Q = inverse(S)`, the position update is `position_next = T_a(Q(position))`. Every required ciphertext card is propagated through the preceding plaintext actions and constrained to end at its letter's read site. Shared plaintext prefixes and repeated card paths are memoized. `Q` is an explicitly bounded permutation, reads are distinct, swap endpoints are bounded and ordered, and both structural restrictions are asserted. **There are no repairs, soft violations or language terms in this key solver.** The Z3 implementation uses finite bit vectors and uninterpreted functions; array, fixed-read coordinates, explicit multiplexers, an action-function formulation, incremental addition, SMT, and CP-SAT receive separately labelled small probes. [Solver](../scripts/near_class_crib_solver_20261025.py), [action alternative](../scripts/near_class_crib_actions_20261025.py), [Z3 array semantics](https://microsoft.github.io/z3guide/docs/theories/Arrays/), [CP-SAT time limits](https://developers.google.com/optimization/cp/cp_tasks).

Every message resets to the same absorbed deck. c0 is excluded; all body symbols are ordinary input. Lengths are 98, 102, 117, 101, 136, 123, 118, 119 and 113, totaling 1,027 characters. Names/order are E1, W1, E2, W2, E3, W3, E4, W4, E5.

Two completely unknown six-card/three-letter controls recover re-encrypting keys in **0.089 and 0.068 seconds**. All eight supplied-key encoding controls pass for six/83 cards and both alphabet sizes, across UF/array representations. CP-SAT and both action alternatives also recover the tiny unknown-key control. These successes do not extrapolate to 83 cards. A small latent-letter supplied-key control passes; its unknown-key version caps. [Encoding controls](../results/near_class_crib_feasibility_20261025/CONTROLS.json), [small unknown-key results](../results/near_class_crib_feasibility_20261025/SMALL_UNKNOWN_CONTROLS.json), [alternative controls](../results/near_class_crib_feasibility_20261025/ALTERNATIVE_CONTROLS.json), [latent correctness](../results/near_class_crib_feasibility_20261025/LATENT_KNOWN_KEY_CONTROL.json).

The initial benchmark source is reconstructed byte-for-byte against its commitment. An audit verifies identical ordered SMT assertions between that frozen source and the final UF branch on full/opening English and Finnish inputs. Early seals record the source hash at completion, which can name a later revision after an unused backend was added; they are not exact startup-byte attestations. Scientific constraints are independently audited; the corrected launcher snapshots source before starting the child. [Scientific source audit](../results/near_class_crib_feasibility_20261025/SCIENTIFIC_SOURCE_AUDIT.json).

## Complete plaintext: eight completed cases, zero recovered keys

| Case | Alphabet | Exact constraint result | Awake seconds |
| --- | ---: | --- | ---: |
| en_01 | 27 | UNKNOWN / timeout | 240.312 |
| en_04 | 27 | UNKNOWN / timeout | 240.429 |
| en_05 | 27 | UNKNOWN / timeout | 240.305 |
| en_06 | 27 | UNKNOWN / timeout | 240.285 |
| fi_01 | 30 | UNKNOWN / timeout | 240.347 |
| fi_02 | 30 | UNKNOWN / timeout | 240.301 |
| fi_03 | 30 | UNKNOWN / timeout | 240.237 |
| fi_04 | 30 | UNKNOWN / timeout | 240.298 |

Total native awake time: **1,922.516 seconds**. Small timeout-return overhead is included. Original en_02/en_03 interrupted records are additional failed attempts, not successful or complete 240-second cases. Each solver receives all 1,027 plaintext and ciphertext characters, but no key component. [Protocol](../results/near_class_crib_feasibility_20261025/BENCHMARK_PROTOCOL.json), [original results](../results/near_class_crib_feasibility_20261025/BENCHMARK_FULL.json), [replacement results](../results/near_class_crib_feasibility_20261025/REPLACEMENT_BENCHMARK.json).

Separate 90-second probes supplying `Q`, or supplying all reads and swaps, also cap on one English and one Finnish case. Supplying `Q` and reads still caps at 120 seconds. Importantly, even full-size probes with **all key components supplied as equalities** cap at 30 seconds in the UF backend and at 60 seconds in the SMT probe. Thus these timings do not isolate a pure combinatorial key-search cost: symbolic lookup/trajectory propagation itself has a severe scaling problem in this encoding. Direct independent inverse-position witness evaluation and physical replay nevertheless satisfy every planted path equation. The formula is exact; this implementation is not a demonstrated practical recovery engine. [Component probes](../results/near_class_crib_feasibility_20261025/ORACLE_DIAGNOSTICS.json), [independent replay](../results/near_class_crib_feasibility_20261025/INDEPENDENT_REPLAY.json).

## Opening cribs and continuation

The supplied prefix lengths are **24, 24, 24, 5, 9, 5, 20, 20, 20**. This is 151 character positions but only **42 distinct prefix events**: the shorter 2/5/9 starts are already contained in the two longer shared chains. It is much less information than 151 independent observations.

Two exact tests are kept distinct. The prefix filter constrains only the known opening outputs. The full-ciphertext partial test introduces **876 alphabet-bounded latent letters**, shares their read/action functions, and requires every one of the 1,027 ciphertext outputs to fit. **Both return zero SAT keys in eight cases, all timeouts**, with 120 seconds per case. Total native awake time is 960.409 seconds for the prefix filter and 962.368 seconds for the full-ciphertext test. Their per-case outcomes are in the [prefix benchmark](../results/near_class_crib_feasibility_20261025/BENCHMARK_OPENING.json) and [full-ciphertext latent benchmark](../results/near_class_crib_feasibility_20261025/LATENT_BENCHMARK.json). No operational minimum crib length is established by these capped solvers.

There are exact, constructive ambiguity bounds independent of search performance:

| Case | Unnamed letters after opening | Distinct complete plaintexts with identical full ciphertext, at least | Full-ciphertext-consistent keys, at least |
| --- | ---: | ---: | ---: |
| en_01 | 9 | 362,880 | 7,983,360 |
| en_02 | 9 | 362,880 | 196,945,136,640 |
| en_03 | 12 | 479,001,600 | 14,163,380,253,543,628,800 |
| en_04 | 10 | 3,628,800 | 20,936,376,115,200 |
| fi_01 | 14 | 87,178,291,200 | 6.606 × 10^31 |
| fi_02 | 14 | 87,178,291,200 | 1.330 × 10^25 |
| fi_03 | 14 | 87,178,291,200 | 4.145 × 10^27 |
| fi_04 | 14 | 87,178,291,200 | 1.157 × 10^31 |

Permuting letter names absent from the crib, and permuting the corresponding read/action entries, preserves all ciphertext and all supplied characters. If `u` names are unanchored and `v` occur later, there are `u!/(u-v)!` distinct plaintexts in this orbit. Independent alternatives in the **full-trace** invisible-swap subfamily multiply the key count: different renamings have distinct read banks, so those families are disjoint. These are certified lower bounds, not exhaustive solution counts or probabilities. [Full-ciphertext key witnesses](../results/near_class_crib_feasibility_20261025/FULL_CONSISTENT_WITNESSES.json).

An additional fixed-`S`/read subfamily has approximately **2^260.50–2^306.52 opening-consistent keys**. That larger count preserves the prefixes only; it is **not** a count of keys decoding the full ciphertext. No numeric key fields are proved unique by the unknown-key solver. Supplied letters anchor only part of the letter naming. [All crib grids and exact subfamily counts](../results/near_class_crib_feasibility_20261025/WITNESSES.json).

To separate language inference from key inference, a stronger oracle supplies the **entire correct abstract token sequence**, hiding only names absent from the crib. A fixed noisy character-four-gram model assigns those names bijectively with 24 × 2,400 swap proposals. It receives no answer or key. All 80 selected outputs are sealed before comparison. Every output admits an independently checked complete legal re-encryption via the corresponding renamed evaluator key; those are evaluator witnesses, not recovered keys.

| Uniform known prefix on every message | Exact complete plaintexts / 8 |
| --- | ---: |
| Original 24/20/9/5 openings | 1 |
| 24 | 1 |
| 32 | 2 |
| 48 | 4 |
| 64 | 6 |
| 80 | 6 |
| 96 | 8 |
| 112, 128, full | 8 each |

At opening length, correct characters are 1,015/1,023/1,021/1,027 for English and 1,002/991/994/1,004 for Finnish. High character accuracy still fails exact plaintext. **64 is only the first tested grid point reaching six of eight in this much easier oracle experiment; 96 reaches eight of eight. Neither is a validated minimum or a crib-attack gate pass.** They require 576/864 supplied positions, versus 151 for the real-length opening geometry. [Oracle protocol](../results/near_class_crib_feasibility_20261025/ORACLE_LANGUAGE_PROTOCOL.json), [results](../results/near_class_crib_feasibility_20261025/ORACLE_LANGUAGE.json), [all seals](../results/near_class_crib_feasibility_20261025/ORACLE_LANGUAGE_ALL_SEALED.json).

The exact source-channel limit is stronger than a weak scorer result. Condition even on the entire unedited natural template. A permutation of letters absent from that template and the crib commutes with the symmetric Poisson substitution channel. The legal-key prior is invariant under the same letter renaming. Consequently those named plaintexts have equal probability, including with the template and key modulo those names supplied. The opening cases have **2, 6 or 24** equiprobable English alternatives and **362,880–39,916,800** Finnish alternatives. Conditional exact-success upper bounds are 1/2–1/24 and approximately 2.76 × 10^-6–2.51 × 10^-8 respectively. Replaying the original fresh RNG streams reproduces every source and key before this audit. This is a conditional obstruction in the synthetic edit law, **not a claim about actual Eye plaintext**. [Noise symmetry proof and witnesses](../results/near_class_crib_feasibility_20261025/NOISE_SYMMETRY.json).

Uniform cribs of 30–108 characters, depending on the case, remove that particular noise-name obstruction. Removing every structural letter-renaming orbit takes 44–133 characters in these samples. Neither condition guarantees key recovery. An actual reliable minimum remains UNKNOWN. [Case-wise bounds](../results/near_class_crib_feasibility_20261025/MIN_CRIB_BOUNDS.json).

## False cribs

| Wrong-guess class | Proven contradiction | Certified legal acceptance | Unresolved |
| --- | ---: | ---: | ---: |
| Conflicting letters at an identical reset state | 8/8 | 0 | 0 |
| Whole-alphabet bijections of the planted openings | 0 | 32/32 | 0 |
| Fresh corpus openings with the required shared-start geometry | 0 | 0 | 8/8 at 30 seconds |

The easy contradictions take **0.104–0.143 seconds**, including construction. Renaming acceptance is proved by explicit complete keys and full physical replay; these adversarial controls are not selected for readable language. The plausible corpus controls have neither a SAT witness nor an UNSAT proof. **No population false-acceptance or rejection rate for plausible English/Finnish guesses is established.** A timeout cannot reject a guess or certify it.

The Finnish development source has only one natural opening root, so drawing another source packet repeatedly cannot necessarily produce a new crib. The initial resampling loop is stopped in its own task-owned controller after this is recognized; it produces no Finnish result. A bounded continuation uses a different, already-local public Finnish book with natural roots. All earlier receipts remain. [Stratified results](../results/near_class_crib_feasibility_20261025/FALSE_CRIBS.json), [distinct Finnish source](../results/near_class_crib_feasibility_20261025/FALSE_FINNISH_SOURCE.json).

## Conditional attack design and cost

**The condition for a viable crib-driven Eye attack is not met. No Eye campaign or gate is launched, and no source-bank search is run on Eye data.** At current performance, even the supplied-plaintext feasibility prerequisite fails. The opening geometry also fails the stronger token-oracle continuation test under the synthetic source law.

If a future solver first clears that prerequisite, the staged design would be: pin independent English/Finnish books and a published game-text export; enumerate candidate 24/20 openings satisfying the complete 2/5/9 shared-start tree; apply exact consistency filtering; retain timeouts as unresolved; extend using a fixed language/source model; require complete legal re-encryption and exact plaintext on fresh synthetic controls. The source model must address the demonstrated rare-letter ambiguity through justified structure or additional information, while keeping the owner's exact-plaintext requirement. Changing the success rule is not a repair.

Before any actual-input authorization, freeze model, framing, candidate banks, solver, budgets, case/null generation and verdict. Generate four new plants and matched nulls, seal every output before evaluation, require at least three complete exact plaintexts and no readable valid nulls. This run supplies zero credit toward that gate. Its exploratory oracle grid cannot substitute for it.

At the measured **30–120 seconds per timed-out consistency attempt**, 1,000 guesses consume approximately **8.3–33.3 worker-hours**; 100,000 consume **34.7–138.9 worker-days**, before extension. Those are charged-budget illustrations, not optimized lower bounds or a throughput forecast. There is no demonstrated full-key recovery rate from which to estimate a successful campaign's total cost. Candidate-bank coverage and extension cost remain unmeasured.

## Preservation and closeout

All deliberate task/temp/cache writes stay inside this repository's ignored task-generated tree. Z3 and OR-Tools with dependencies are installed only there from public packages; nothing is installed globally. Historical sources, tables and receipts remain unchanged. No Eye/private fixture/historical answer, game/save/login/contact/external research post, unrelated-process intervention, power/event-log access or persistent setting change occurs. Commit/push are requested closeout. [Historical pins](../results/near_class_crib_feasibility_20261025/PRESERVATION.json), [ignored-artifact manifest](../results/near_class_crib_feasibility_20261025/GENERATED_MANIFEST.json), [reproduction](../results/near_class_crib_feasibility_20261025/REPRODUCE.md).

Final timing, complete partial-test counts and verification are recorded in the [summary](../results/near_class_crib_feasibility_20261025/SUMMARY.json) and [closeout checks](../results/near_class_crib_feasibility_20261025/CLOSEOUT_CHECKS.json). No new cipher SIGNAL or Tier 2 promotion follows from these synthetic diagnostics. The suppression-counter task remains retired as UNKNOWN.

**NEXT:** Build a direct inverse-action propagator, requiring fast full-size supplied-key witness propagation before another fresh known-plaintext recovery benchmark.
