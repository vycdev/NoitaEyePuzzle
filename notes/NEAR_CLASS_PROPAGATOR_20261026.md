# Near-class direct propagator — October 26, 2026

**Supplied-key propagation is fast; unknown-key recovery is still not demonstrated.** All 10 full-size supplied-key controls pass in **0.126–0.275 awake seconds** each. The eight fresh complete-plaintext cases recover **0/8 legal keys** and **0/8 exact plaintexts** at 240 seconds per case. The opening/32/64/96 partial grids recover 0/8, 0/8, 0/8, 0/8 complete keys at 120 seconds per case. These are solver timeouts, not cipher exclusions or zero consistent-key counts. No Eye input is read, hashed or fitted, and no recovery-gate credit is earned.

## Scope, timing and freshness

Start **2026-10-26T15:54:26+00:00**; cap **14,400 measured awake elapsed seconds**, including preparation, orchestration and closeout. UTC and Windows `QueryUnbiasedInterruptTime` are sampled before and after each stage/case. Temporary execution-state wake requests reset on exit. Four native/controller workloads overlap during part of the run; native limits measure awake elapsed time under this shared load, not per-worker CPU. No power/event logs are consulted. Research completion uses 4609.138 awake seconds, with 0.000 seconds UTC-minus-awake gap at that checkpoint. Final closeout timing is in CLOSEOUT_CHECKS.json. [Scope](../results/near_class_propagator_20261026/SCOPE.json), [clock](../results/near_class_propagator_20261026/CLOCK.jsonl).

The source, binary, budgets, fresh seed and success rules are frozen **before generating the eight benchmark cases**. There are four English and four Finnish cases, new source/key draws from the same public development books as the previous task, with the unchanged all-template character/.12 Poisson substitution source law. This tests new draws under that law, not new-book generalization. Solver inputs contain only ciphertext and explicitly supplied plaintext; evaluator keys/continuations are in separate task-owned storage and never read by the native solver. Outputs are sealed before each evaluation. This exploratory diagnostic is not an all-case-blind recovery gate; no gate is claimed. Independent seed replay reproduces every new key/plaintext and all 40 solver packets byte-for-byte, plus the four RNG-coupled English wrong-crib packets. [Protocol](../results/near_class_propagator_20261026/PROTOCOL.json), [input commitments](../results/near_class_propagator_20261026/INPUTS.json), [regeneration audit](../results/near_class_propagator_20261026/INPUT_REGENERATION_AUDIT.json), [seals](../results/near_class_propagator_20261026/seals/).

Bodies have lengths 98, 102, 117, 101, 136, 123, 118, 119, 113, totaling 1,027 characters, in E1/W1/E2/W2/E3/W3/E4/W4/E5 order. These are declared geometry constants; no Eye file is used. c0 is excluded. Every body resets to the same initial absorbed deck; output precedes update.

## Direct inverse-action solver

The exact model is:

```
D = identity                    # the one initial-deck / slot-coordinate gauge
output = D[read[a]]
Dnext[p] = D[S(T_a(p))]
Q = inverse(S)
position_next = T_a(Q(position))
```

There are 83 cards, 27 English or 30 Finnish letters, distinct read sites, an unknown common permutation Q, and an identity or single unordered transposition per letter. No extra read-coordinate fixing or planted hints are used in unknown-key runs. The common shuffle maps the read bank outside itself; each letter's inverse action on its own read site must also lie outside the complete read bank, enforcing the model's universal no-adjacent-repeat restriction. The .5 swap activity is the generation prior, not an exact half-active key constraint.

The [C++ solver](../scripts/near_class_propagator_20261026.cpp) stores 83-bit position domains and partial permutation cells. A prefix trie memoizes shared state/card paths. Union-find merges each known output position with its letter's read cell before solving. Each transition has direct Q lookup and transposition lookup constraints, with support filtering in both directions. A forced output excludes its value from impossible preimage cells; a forced input intersects the selected table cell. Singleton and complete-permutation hidden-single propagation handle Q; singleton exclusions handle distinct reads and tracked card positions in each shared state.

The transposition propagator computes exactly the identity/single-swap options compatible with all its current row domains, enforces involution, and removes unsupported cells. At most two rows can exclude their own diagonal. Zero supported swaps/identity, empty cells, duplicate forced permutation values and unequal-cell collisions are conflicts. Branching chooses a smallest non-singleton **key cell**, with constraint degree breaking ties, then tries its lowest value versus exclusion. Domain changes are trailed for backtracking. There is no conflict learning, matching-based Hall pruning, repair penalty or language term.

**Partial-plaintext limitation:** only known-prefix trajectories propagate before a full key is assigned. Every complete-key leaf then decodes **all** ciphertext, rejecting missing reads or a crib mismatch. Thus any SAT result is a full legal witness; this is a weaker search than propagating the latent suffix at every node. It must not be described as an efficient general latent-letter propagator. Prefix solutions are never substituted for full-ciphertext keys. [Model audit](../results/near_class_propagator_20261026/SOURCE_AND_MODEL_AUDIT.json).

## Supplied-key prerequisite and correctness

The two pre-benchmark full-size controls pass in approximately 0.16 seconds each with the final frozen solver, before unknown-key generation begins. Eight additional fresh benchmark witnesses also pass, for **10 full-size controls / 10,270 characters / 90 bodies**, all under 0.28 seconds per case. Every supplied ciphertext and complete decoded plaintext agrees with independent Python physical-deck replay. The former full-key equality bottleneck is removed. This does not demonstrate unknown-key recovery. [Prerequisite](../results/near_class_propagator_20261026/SUPPLIED_KEY_CONTROLS.json), [final-source revalidation](../results/near_class_propagator_20261026/REVALIDATION_v2.json), [eight fresh witnesses](../results/near_class_propagator_20261026/COMPONENT_AND_RENAMING_PROBES.json).

Twelve tiny unknown-key cases match an independently enumerated physical oracle. A further 24-case audit examines every legal four-card/two-letter key per case, including twelve random no-double ciphertexts with consistent distinct reset anchors. It gives twelve SAT and twelve UNSAT outcomes, all matching the propagator. Partial cases also exercise rejection of complete prefix-compatible keys that cannot decode their suffix. These finite controls validate implementation behavior; they do not extrapolate recovery power to 83 cards. [Tiny controls](../results/near_class_propagator_20261026/TINY_EXHAUSTIVE_CONTROLS.json), [24-case exhaustive audit](../results/near_class_propagator_20261026/RANDOM_TINY_EXHAUSTIVE_AUDIT.json).

A separate [domain audit](../results/near_class_propagator_20261026/FULL_SIZE_DOMAIN_AUDIT.json) explicitly enumerates every identity/single swap against 512 random partial row-domain systems at 4, 6, 64 and 83 cards. Feasibility and every supported output cell agree with the frozen transposition propagator. This checks broad domains and the 64-bit boundary, which supplied-key controls alone do not exercise.

The initial geometry transcription omitted one of 36 pair counts; its source assertion failed before a control input was created, and it was corrected before any benchmark. A pre-freeze inverse-singleton enhancement receives new controls under unique names. Exact old/frozen source bytes and build hashes are retained; the pre-enhancement task binary was replaced, not a historical artifact. [Development log](../results/near_class_propagator_20261026/DEVELOPMENT_LOG.json).

## Eight fresh complete-plaintext cases

| Case | Alphabet | Result | Awake seconds | Search nodes |
| --- | --- | --- | --- | --- |
| en_01 | 27 | UNKNOWN | 240.002 | 8,568 |
| en_02 | 27 | UNKNOWN | 240.003 | 9,252 |
| en_03 | 27 | UNKNOWN | 240.002 | 14,960 |
| en_04 | 27 | UNKNOWN | 240.002 | 10,173 |
| fi_01 | 30 | UNKNOWN | 240.003 | 13,817 |
| fi_02 | 30 | UNKNOWN | 240.001 | 11,325 |
| fi_03 | 30 | UNKNOWN | 240.001 | 24,473 |
| fi_04 | 30 | UNKNOWN | 240.002 | 29,091 |

Total **1920.017 native awake seconds**, **121,659 search nodes**, 0 recovered legal keys. All 1,027 plaintext letters and ciphertext labels are supplied in every case. The absence of a found key does not dispute the supplied-key existence witnesses. These runs establish a practical search limit for this particular propagator and branching rule. [Results](../results/near_class_propagator_20261026/BENCHMARK_FULL.json).

Two cases receive three component-oracle probes each to separate evaluation from search. Each has a 30-second cap and grants true components of the fresh key; these are easier diagnoses, not recovery credit:

| Supplied components | English result / seconds | Finnish result / seconds |
| --- | --- | --- |
| Common Q | UNKNOWN / 30.003 | UNKNOWN / 30.009 |
| Reads and swaps | UNKNOWN / 30.004 | UNKNOWN / 30.008 |
| Common Q and reads | UNKNOWN / 30.003 | UNKNOWN / 30.004 |

Fast evaluation alone therefore does not solve inference of the missing permutation/swap components. The current factorized lookup propagation and chronological backtracking still leave a large search tree. An action-table formulation with stronger cross-cell inference and learned conflicts is the next concrete solver direction; simply launching a larger crib bank is not supported by these results.

A separate post-answer development probe changes only swap-cell value ordering to prefer the diagonal, motivated by the sparse-swap prior. Its two supplied-key controls remain fast; its English/Finnish known-plaintext probes both time out at 60 seconds. The original frozen source/binary are unchanged. These reused cases are development diagnoses with no fresh-validation or gate credit, and are not added to the eight-case benchmark. The exact source transformation, source/binary pins and outcomes are in [development protocol](../results/near_class_propagator_20261026/IDENTITY_ORDER_DEVELOPMENT_PROTOCOL.json) and [results](../results/near_class_propagator_20261026/IDENTITY_ORDER_DEVELOPMENT_RESULTS.json).

## Partial cribs and language continuation

The real-length opening geometry supplies 24/24/24/5/9/5/20/20/20 known characters: 151 positions, only 42 distinct shared-prefix events. Uniform widths 32, 64 and 96 mean that many **total known characters per body**, not additional characters after the opening; they supply 288, 576 and 864 positions.

| Known characters per body | Known positions | Full keys / 8 | Exact continuation / 8 | Total awake seconds | Token-oracle exact / 8 |
| --- | --- | --- | --- | --- | --- |
| opening | 151 | 0 | 0 | 960.086 | 0 |
| 32 | 288 | 0 | 0 | 960.009 | 1 |
| 64 | 576 | 0 | 0 | 960.012 | 5 |
| 96 | 864 | 0 | 0 | 960.019 | 7 |

No exact continuation from the actual key solver is demonstrated. When it supplies no full key, language-based extension is not reached. No supplied/evaluator key is inserted into the recovery path. Actual total numbers of consistent keys remain **UNKNOWN**. All search results and per-case times are in [partial benchmark](../results/near_class_propagator_20261026/BENCHMARK_PARTIAL.json).

Independently of search, full-ciphertext-consistent lower bounds can be certified with the evaluator witness. Fix Q and the read bank; trace every required card through every full known output, and enumerate all identity/single swaps agreeing at every demanded position and satisfying legality. Their Cartesian product preserves every full output. Permuting letters absent from the crib, and their corresponding reads/actions, gives disjoint additional key families. If u names are unanchored and v of them appear later, this gives u! key permutations and u!/(u-v)! distinct complete texts. This counts explicit legal factor tuples after D=id, not probabilities or unique effective ciphers.

| Crib width | Smallest certified key lower bound | Largest certified key lower bound |
| --- | --- | --- |
| opening | 5,298,048,000 | 2.4786e+33 |
| 32 | 5,808 | 1.1463e+27 |
| 64 | 242 | 6.8234e+23 |
| 96 | 242 | 5.6862e+22 |

Opening detail:

| Case | Read names absent after opening | Distinct full plaintexts, at least | Full-ciphertext-consistent keys, at least |
| --- | --- | --- | --- |
| en_01 | 11 | 39,916,800 | 5.9824e+19 |
| en_02 | 11 | 39,916,800 | 9,659,865,600 |
| en_03 | 11 | 39,916,800 | 8.9141e+13 |
| en_04 | 10 | 3,628,800 | 5,298,048,000 |
| fi_01 | 14 | 87,178,291,200 | 1.8781e+25 |
| fi_02 | 14 | 87,178,291,200 | 1.8174e+24 |
| fi_03 | 14 | 43,589,145,600 | 2.4786e+33 |
| fi_04 | 14 | 87,178,291,200 | 1.9656e+26 |

The same-plaintext invisible-swap subfamily is present even with complete known plaintext. Each bound and several independently replayed simultaneous witnesses are in [consistent-key bounds](../results/near_class_propagator_20261026/CONSISTENT_KEY_BOUNDS.json). Larger **prefix-only** swap counts are explicitly separate; they are not full-ciphertext counts. Exact exhaustiveness is available only in tiny controls, not full-size cases.

The separate language test grants the **entire correct abstract token sequence**, hiding only names absent from the supplied cribs. It reuses the frozen noisy character-four-gram model and unchanged 24 × 2,400 name-swap search. All 32 outputs are sealed before any are scored. Exact rates are **0/8, 1/8, 5/8, 7/8** at opening/32/64/96 widths. Total oracle awake time is 80.176 seconds. Every oracle output has an evaluator-constructed legal re-encryption, but none is a recovered cipher key. This stronger-oracle test cannot fill in a failed key search or satisfy the owner's gate. The failure at opening lengths persists despite much more information than an actual attack would have. [Protocol](../results/near_class_propagator_20261026/TOKEN_ORACLE_PROTOCOL.json), [all sealed](../results/near_class_propagator_20261026/TOKEN_ORACLE_ALL_SEALED.json), [results](../results/near_class_propagator_20261026/TOKEN_ORACLE_RESULTS.json).

## Wrong-crib discrimination

Eight deliberate reset conflicts are all UNSAT in **0.0030–0.4229 seconds**, median **0.0056 seconds**, including construction and scheduling. The slowest observation is retained; timings are under shared system load. These contradict distinct reads at the identical reset state and are easy controls.

The eight plausible natural-language guesses preserve the required shared-opening geometry. English uses bounded distinct draws from its development source; Finnish uses an explicitly allowlisted different public Kalevala source because the development book has one opening root. **0/8 are rejected, 8/8 remain UNKNOWN at 30 seconds.** A post-hoc equality-pattern audit finds that none is merely a whole-alphabet renaming of the planted crib. This establishes no population false-acceptance/rejection rate. [Source](../results/near_class_propagator_20261026/WRONG_SOURCE_ADDENDUM.json), [inputs](../results/near_class_propagator_20261026/WRONG_INPUTS.json), [renaming audit](../results/near_class_propagator_20261026/WRONG_RENAMING_AUDIT.json), [results](../results/near_class_propagator_20261026/WRONG_CRIBS.json).

Eight whole-alphabet renamings additionally have explicit full legal acceptance witnesses; the supplied-witness propagator confirms SAT. These adversarial controls are not a sample of plausible language. They show why an arbitrary wrong opening cannot always be rejected by cipher consistency. Their evaluator keys must not be counted as solver-recovered keys. [Witnesses](../results/near_class_propagator_20261026/COMPONENT_AND_RENAMING_PROBES.json).

## Viability, cost and the retained gate

**A crib-driven Eye attack is not currently demonstrated viable.** Supplied-key evaluation is now comfortably fast, but full known-plaintext recovery still fails, plausible wrong cribs still cannot be screened at the tested budget, and even the stronger token oracle fails all opening-only exact continuations. No Eye campaign, source-bank enumeration on Eye data, or new gate is launched.

Charging the observed 30-second plausible-crib budget means **8.3 worker-hours per 1,000 guesses**, or **34.7 worker-days per 100,000**, with no established rejection yield. At the 120-second partial-search limit those figures become 33.3 worker-hours / 138.9 worker-days; 240-second complete-plaintext attempts would cost 66.7 hours / 277.8 days. These are serialized charged-budget illustrations, not optimized lower bounds, extrapolated throughput under arbitrary parallelism, or an estimate of time to success. Candidate coverage, sufficient crib length and successful recovery cost remain unmeasured. The subsecond supplied-key control is verification throughput, not attack throughput.

Before a real attack can be considered, the next solver must first recover unknown full-size synthetic keys/complete plaintexts and support credible continuation from the information a real crib campaign would use. A later exact-plaintext gate must freeze model, framing, corpus/crib banks, solver, language model, budgets, source/null generation and success rule before generating four new planted cases and matched nulls. Seal all selected outputs before answers; require **at least 3/4 entire planted plaintexts exactly**, independently verified complete re-encryption and reserved predictions, and no valid readable null message. Equivalent decrypting keys count. Only a pass could authorize one actual-input run under the same frozen settings; this task expressly permits no Eye access even on success. These diagnostic results earn zero credit.

## Preservation and closeout

Historical source/receipt commitments are checked unchanged. Only exact allowlisted public corpora/models and this task's new synthetic answers are read. All task/temp/cache/binary/output writes remain repository-local under the ignored generated tree; no package is installed, globally or locally, and nothing is downloaded. No private fixture/historical answer, game/save/login/contact/external research post, unrelated-process intervention, persistent setting change or power/event-log access occurs. Requested commit/push is repository closeout. No new independent cipher SIGNAL or Tier 2 promotion follows. The retired suppression-counter task stays retired.

The [generated manifest](../results/near_class_propagator_20261026/GENERATED_MANIFEST.json) commits sizes/hashes, and [reproduction](../results/near_class_propagator_20261026/REPRODUCE.md) gives exact commands, local prerequisites and seeds. Map/tests, staged artifact budget, whitespace and historical-preservation checks are recorded in [closeout checks](../results/near_class_propagator_20261026/CLOSEOUT_CHECKS.json). [Summary](../results/near_class_propagator_20261026/SUMMARY.json).

**NEXT:** Build composed per-letter action tables with permutation matching and conflict learning, starting with fresh supplied-Q/read synthetic controls.
