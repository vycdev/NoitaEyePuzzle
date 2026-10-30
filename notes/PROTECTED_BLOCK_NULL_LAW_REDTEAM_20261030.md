# Protected-block null law: independent replay and small-state audit — step 428

**STOPPED AT THE FROZEN PILOT GATE. No unknown readable text appeared or was sought.** The answer-free 64-pair input was authenticated and exported, and all six artificial distribution oracles were completed before pilot. The first historical pair passed independent Python reconstruction of its entire random trace, S, P and every null-receipt field, and its independent null invariants. An additional, incorrect assertion in this run's frozen harness then required the saved null's H metadata to equal the original's H. It failed: trial **393100002**, en, has **19 original H entries and 21 saved-null H entries**, with changed label arrows. The failed correctness-gate rule prohibits enlargement or a scientific patch/regrade in this study. Consequently **only 1/64 pairs has the independent replay substage completed; this is not a completed four-pair pilot or full audit**. The other three pilot JS traces were generated but were not independently interpreted; 63 Python pair replays remain unperformed.

This is a harness failure, not a detected violation of the null's fixed-position, histogram, block or adjacency invariants. The null construction uses the original H. Equality with the null record's H is not a construction invariant: arrows change under common relabelling, and the saved record can contain a different detected-block list. No source factory or detector was opened to investigate that metadata. The erroneous assertion remains unchanged in the frozen code. No historical packet, null, conclusion or shared ledger was altered.

## Inputs, authorization and execution

Owner/orchestrator Tier 1; lane 5; one sequential computational worker, numerical and Node pools of one. Conservative UTC start **2026-10-30 02:13:26**, four-hour charged-awake deadline **06:13:26** on the nonsleeping Mac. Stage clock receipts are in `CLOCK.jsonl`. Development completed at 02:27:55; freeze at 02:28:50; pilot began at 02:28:53. The failed pilot did not reach its binding runtime forecast. Full-size enlargement and full-size empty reconstruction were therefore not attempted. This stopped checkpoint is delivered under the frozen failure rule, rather than claiming that a missing implementation or unavailable data prevented the audit.

The exact allowlist was the seven requested step393 files in lane6, and only their authorized packet file. `SOURCE_PINS.json` records their sizes and SHA-256 hashes. Imports were inventoried as `block_null.cjs -> ./encoders.cjs -> node:crypto`; there are no other module dependencies in that closure. The null file was copied byte-for-byte, and only the RNG function was extracted from the encoder module. Neither the encoder factory nor source/corpus machinery was executed. The two named completed reports supplied context; no generated scores, running415/416/420–426 material or uncommitted418 continuation was accessed.

`generated/main/main_packets.jsonl` in lane6 matches the producer manifest: **3,441,960 bytes**, SHA-256 **802682b1920d81671edc9429f295fdb2d20e5b57f05623d79ce7611780b144f4**. The export has **64 original/own-null pairs**, **32 en / 32 fi**, retaining only trial/id/control identity, language, S, H and null_receipt. Parsing projects these fields without inspecting or retaining pt/key/scores. Reauthentication and a second export during closeout produced identical bytes. The producer clone was read-only throughout.

No Eye input, plaintext fixture, historical answer, game data, login, install, external research post/contact, other-process intervention, system setting or power/event log was accessed. The recovery gate remains unchanged and untested. This run supplies no family p-values, odds, joint-corner recomputation, historical regrade, cipher exclusion or SIGNAL.

## Precisely what the null does

Indices are zero-based. Production fixes **t <= OPEN[i]**, with **OPEN=[24,24,24,5,9,5,20,20,20]**: respectively 25/25/25/6/10/6/21/21/21 fixed positions, 160 total for these packet lengths. It protects the union of both half-open windows `[start,start+length)` and `[other_start,other_start+length)` in every original H entry. Overlaps count once. Every source label appearing at a position that is both fixed and protected must stay fixed globally.

P maps an old label v to **P[v]**. A proposal swaps P's images at domain indices a,b. A base uses the source value at fixed positions, P[v] at other protected positions, and null elsewhere. Feasibility only checks that known values do not exceed the original per-body histogram and that two adjacent known values are unequal. It does **not** test existence of a legal complete residual filling.

Starting at identity, the implementation makes **2,048 ordered proposals**, always consuming two `below(83)` calls, including self proposals, must-touching proposals and rejected infeasible proposals. Accepted nonself proposals increment `accepted`. It then visits bodies in index order, creates the ascending-label residual multiset, and repeatedly copies and Fisher–Yates shuffles that pool, descending j=m−1,...,1 with `below(j+1)`. Free positions receive values in ascending position order. Any adjacent double rejects the whole attempt. The first success is used. **100,000 attempts per body** is a hard cap: exhaustion throws; subsequent bodies are not visited and no packet is returned. There is no cap restart or replacement distribution.

The RNG hashes `JSON.stringify([370000000,"block-null",trial,id])` with SHA-256, takes the first little-endian uint32, and runs the pinned Mulberry32 update. `below(n)=floor(word*n/2^32)`. Python independently implements both initialization and every word/bound/value check. The production JS source is unmodified inside the trace harness; fixture-only substitutions of alphabet, body count, OPEN, steps, cap and explicitly forced initial P are recorded in each serialized job.

## Exact small-state targets and probability scope

The literal tagged PRNG is deterministic. Exact replay validates those saved paths; it does not establish a random-seed population law. For a mathematical transition audit, two stochastic surrogates are explicitly separate: independent uniform `below(n)` indices, and independent uniform 32-bit words followed by the implemented floor conversion. Neither treats successive literal PRNG outputs as independent.

For either surrogate the ordered transposition proposals are symmetric, and rejected/self moves remain diagonal mass. Thus the feasible-P transition matrix is symmetric and uniform P satisfies detailed balance **within each communicating component**. Rejection is not conditioning on acceptance: the diagonal probabilities are retained. These facts do not prove connectivity or 2,048-step convergence. Exact rational matrices, ordered proposal counts and components were enumerated, with a second derivation from unordered swaps and an independent partial-feasibility predicate.

For body i at P, let c_i(P) be the number of legal distinct residual fillings, d_i(P) the number of all distinct residual multiset orders, and M(P)=product_i c_i(P). Under ideal independent uniform indices, q_i=c_i/d_i, and with cap C:

`A_C(P) = product_i [1 - (1-q_i(P))^C]`.

If mu_h is the finite-horizon P law, successful output conditions P to mass proportional to `mu_h(P) A_C(P)`. Conditional on success, each annotated `(P,completed packet)` then receives that normalized mass divided by M(P). Distinct-packet probabilities sum over every compatible P. Uniform feasible P, uniform annotated pairs and uniform completed packets are consequently separate candidate laws. For floor-word indices, the oracle enumerates every Fisher–Yates index path with its exact rational mass: conditional legal filling mass is w/q, and q is the sum of legal masses. Exact floor conversion introduces a small additional departure from uniform residual orders even under independent words.

Every legal completion count was independently checked by Cartesian enumeration over the whole body alphabet, rather than another residual-pool implementation. Enumerated packet products were bounded at 200,000 per carrier. All six main carriers finished exactly; a forced bound of one exercised `UNKNOWN_PRODUCT_CAP` without estimating a packet distribution.

## Six complete frozen artificial carriers

These are scaled masks and explicit windows on three short artificial bodies, **not literal N83 graphs**. Exact bodies, masks, windows, recipes and all selected candidates are in `construction.py`, the freeze and generated receipts. The bounded ternary identical-body/single-site search considered lengths 2–4, selecting the first zero-filling and positive-multiplicity examples. A disjoint `random.Random(428000000)` search tested 4,626 candidates before the first disconnected graph. The other menu entries were explicit constructions. No production data selected the menu.

| Carrier | Alphabet / lengths | Feasible P / component sizes | Positive M values | Zero M states | Annotated count | Distinct packets |
|---|---|---|---|---:|---:|---:|
| no_blocks | 3 / 4,4,4 | 6 / [6] | 216 | 0 | 1,296 | 216 |
| zero_fill_boundary | 3 / 3,3,3 | 4 / [4] | 1 | 2 | 2 | 1 |
| positive_weight_variation | 3 / 4,4,4 | 6 / [6] | 6,96 | 0 | 216 | 108 |
| overlapping_windows | 4 / 6,6,6 | 6 / [6] | 2 | 0 | 12 | 12 |
| fixed_block_intersections | 5 / 6,6,6 | 6 / [6] | 24 | 0 | 144 | 144 |
| disconnected_histograms | 3 / 4,4,4 | 2 / [1,1] | 1 | 0 | 2 | 2 |

In total the exact oracles cover **30 feasible permutations, seven components, 1,672 annotated outputs and 483 distinct packets**, counting each carrier separately. Identity reaches its entire feasible support in the first five carriers and one of two singleton components in the sixth. The packet annotation multiplicities are respectively **6, 2, 2, 1, 1, 1**, constant within each carrier; this does not remove the nonconstant M(P) weighting problem.

The smallest verified zero-filling counterexample in the bounded identical-body/single-window search is alphabet 3, three copies of **010**, OPEN=-1 on each body, and a protected first position in bodies 0 and 1. Swapping images 0 and 1 is a legal accepted move: base **1??** passes histogram and known-adjacency checks, but its residual **00** cannot be filled without an adjacent double. The move has one-step probability **2/9** under ideal indices. Two of four feasible states have no completed output. The infinite-cap stationary success probability is 1/2; at finite cap C it is exactly `1/2*(1-2^-C)^2*(1-(2/3)^C)` under ideal indices. This is not merely a very slow rejection sampler; those two bases cannot succeed at any cap.

The first positive completion-weight counterexample in that same bounded search is three copies of **0102**, the same one-site H and OPEN=-1. All six P are feasible and connected. P[0]=0 has body counts **[4,4,6]**, so M=96; P[0]=1 or 2 has **[1,1,6]**, so M=6. Uniform P gives the three protected-label groups equal mass 1/3, whereas uniform completed packets gives the first group 96/108=8/9. The exact reachable stationary, infinite-cap ideal packet TV is **5/9**. This disproves the hypothetical inference “symmetric P proposals imply uniform completed packets”; step393 itself already disclaimed a mixing certificate. Minimality here is only within the stated bounded construction, not all possible carriers or N83.

The disconnected example has feasible P **[0,1,2]** and **[1,2,0]** only. No single transposition connects them. Starting at identity, TV to the reachable uniform-P law is zero at every horizon, while TV to global uniform P and global uniform completed packets is **1/2** forever.

## Finite horizons and numerical allowance

Horizons **0,1,16,256,2048** were propagated for both stochastic surrogates. Graphs, counts, rational one-step probabilities, completion weights and stationary infinite-cap ideal TV are exact. Horizon values are floating point. Sequential vector multiplication and independent binary matrix powers agreed to maximum L1 **8.233e-14** across these carriers; mass and nonnegativity checks passed. The declared TV allowance is **1e-10**. With at most six feasible states here and h<=2048, a conservative probability-vector propagation roundoff allowance is below 3e-12 before packet normalization. The larger declared allowance covers that normalization and summation. All positive ideal per-body q are at least 1/720, so a 100,000-attempt positive-body failure is below **4.81e-61**; zero-q bodies fail certainly. Exact q and floor-word q are retained.

Selected ideal-index packet TV to uniform on the identity-reachable completed support:

| Carrier | h=0 | h=1 | h=16 | h=256 | h=2048 |
|---|---:|---:|---:|---:|---:|
| no_blocks | 0 | 0 | 0 | 0 | 0 |
| zero_fill_boundary, conditional on success | 0 | 0 | 0 | 0 | 0 |
| positive_weight_variation | .111111111111 | .333333333333 | .555555540069 | .555555555556 | .555555555556 |
| overlapping_windows | .833333333333 | .458333333333 | .000361400763 | 0 | 0 |
| fixed_block_intersections | .833333333333 | .593333333333 | .008263739492 | 0 | 0 |
| disconnected_histograms | 0 | 0 | 0 | 0 | 0 |

Displayed zeros are within the declared allowance. `TOY_AUDIT.json` and the generated scientific report include **both P and packet TV, global and reachable targets, cap success, all horizons and both index models**, so a zero in the last row does not hide the global 1/2 discrepancy. The exact maximum conditional body-shuffle floor-word deviation in the weight-variation carrier is **1/5726623062**. None of these finite-carrier observations is a production N83 mixing, uniformity or cap-success certificate. Full-size support/connectivity and convergence remain unproved.

## Rehearsal, pilot stop and reconstruction

Before freeze, the actual serialized route ran JS trace -> Python RNG/acceptance/base/residual/receipt reconstruction -> independent invariants -> oracle -> comparison -> numerical report -> empty rebuild. Eleven disjoint artificial jobs included an unmodified N83/nine-body production-code fixture, scaled fixtures, a forced no-completion base, a positive-completion one-attempt cap failure, and a non-involutory P direction fixture. Wrong inclusive opening endpoints, wrong permutation direction, omitted/repeated/altered RNG calls, histogram corruption and block corruption were rejected. A changed-and-rehashed summary and generated report passed the hash-only check but failed the same reconstruction comparison route used by the audit. The intentionally asymmetric proposal has an exact detailed-balance witness **2/9 forward versus 0 reverse**; the completion-weight intervention changes packet law by **5/9 TV**. These are instrument-sensitivity controls, not natural-family power.

The first pilot IDs were fixed as **393100002,393100003 en** and **393100000,393100001 fi**. All four copied-JS jobs emitted traces without cap errors. Python completed the first path's **7,116 calls**, **2,048 proposals**, **164 accepted moves**, matched S/P/all receipt fields, and passed independent original and null invariants. It then hit the erroneous saved-H equality assertion, before flushing a per-pair receipt or reaching the other Python jobs, the pilot oracle, forecast or pilot seal. The preserved raw traces and frozen source establish that partial execution; it is not a completed pilot receipt. **Zero differences and zero invariant failures refer to this one completed replay substage only.** The H assertion failure is recorded separately in `STOP.json`.

Pre-freeze artificial empty rebuild matched **26 deterministic products**, including all graphs, traces, counts, verdicts and generated numerical prose. Closeout reconstructed those same completed artificial products again in empty owned storage: **26/26 matched, zero byte differences**, and reauthenticated/re-exported the 64-pair input identically. It performed **zero additional historical replays**. Timing is separated in `DEVELOPMENT.json`, `COMPLETED_REBUILD.json` and `CLOCK.jsonl`. No binding forecast, complete production result or complete production reconstruction is claimed. The stop rule, rather than an external data shortage, forbids the remaining historical stage in this run.

Compact code, protocol, freeze, stop, source pins, full toy summaries, reconstruction receipts and actual bulk hashes are under `results/protected_block_null_law_redteam_20261030/`. `REPRODUCE.md` explains reconstruction of the completed subset without restarting the failed pilot. Only task-owned files and `notes/pending/step428_IDEAS_ROWS.md` were changed; shared ledgers, map, README and AGENTS remain untouched.

Single proposed NEXT: a fresh prospective 64-pair replay audit that freezes original H as the construction constraint and treats saved-null H as separate metadata, with the H-assumption fix rehearsed before a new pilot. Keep the producer null law and these six toy carriers unchanged.
