# Independent red-team lag replication — October 27, 2026

**Both published conclusions stand.** The independent encoder reproduces four supplied-key development packets exactly, and every one of the 135 published Eye spectrum rows agrees. Fresh power with the source choice reconstructed from supplied controls is **126/128 = 98.44%** for generic shuffles and **111/128 = 86.72%** for single 83-cycles, using the earlier Euler null definition. The Eye maximum remains nonsignificant: **p = 0.157715**, compared with the historical **0.175537**. Lag 83 remains a weak secondary lead: raw **p = 0.004089**, alias-merged **p = 0.029449**. The Eye adjacency ratio reproduces exactly, **D = 0.819683716**; fresh generic/single-cycle means are **0.603915/0.666332**. No encoder, framing, counting, or significance-verdict bug was found.

The numerical null ranks are fresh measurements, not a replay of the earlier RNG stream. The historical p-values remain historical; this run does not replace or regrade their receipts. [Compact summary](../results/red_team_lag_replication_20261027/SUMMARY.json).

## Scope and independent implementation

Owner/orchestrator-directed Tier 1 red-team replication, branch `side/replag`, dedicated worktree `C:/Users/Vycto/Documents/GitHub/NoitaEyePuzzle-wt/replag`. Conservative start **2026-10-27 20:20:00 UTC**, hard cap **10,800 measured awake elapsed seconds**, including closeout. Windows QueryUnbiasedInterruptTime supplies elapsed awake time; preparation before the initial sample is charged as wall time. Research and the complete physical audit finish at **20:32:27 UTC**, **747.338 awake seconds**; later verification and Git closeout remain within the same cap. [Clock journal](../results/red_team_lag_replication_20261027/CLOCK.jsonl), [scope and exact input pins](../results/red_team_lag_replication_20261027/SCOPE.json).

The implementation was written from the two requested notes, the near-class family/source definitions in the linked earlier notes and protocol receipts, and the supplied-key development controls. **No historical experiment script was opened, imported, AST-extracted, or copied.** Python uses only its standard library; the native implementation is new C++17. No installation, download, web research or external research posting occurs. At most two task-owned native computations overlap; each is single-threaded. Each native process requests wakefulness only during its own lifetime and resets the request on exit.

All writes, binaries, caches, temporary files and new synthetic keys/plaintexts stay under the owned paths in this worktree. Main-checkout ignored reads are exact named public corpora and public supplied-key development-control files. No private fixture, historical recovery answer, game/saves/login, other-process intervention, settings change, power/event logs, or contact occurs. All nine Eye messages were already exposed and their ciphertext statistics are expressly authorized here. There is **no key fitting, plaintext recovery attempt, gate credit, new cipher SIGNAL, or Tier 2 promotion**. Shared AGENTS/README/IDEAS/research-map files are unchanged; ledger material is in the requested pending file.

## Encoder and supplied-key checks

The independent deck implementation reads the output before updating:

```text
c_t = D[read[b_t]]
Dnext[p] = D[S(T_b_t(p))]
```

Thus it first forms `D[S[p]]` and then swaps the two resulting deck entries for an active letter. A separate label-to-position implementation applies `inverse(S)` to every card position and then the letter's transposition. Every body resets to the same initial deck before c1; c0 is excluded. A random initial deck merely relabels all outputs compared with the identity gauge and leaves every equality statistic unchanged.

Read sites are distinct. Generic S maps their set R injectively outside R, then fills the remaining permutation uniformly. Each letter independently has identity action with probability one half, otherwise a uniformly sampled transposition conditioned on `read[b]` not belonging to `S(T_b(R))`. This prevents doubles for every possible following letter. The single-cycle construction uniformly orders outsiders and assigns reads to distinct gaps, giving a uniform 83-cycle conditional on the same read legality.

Four historical supplied-key development packets—English and Finnish from both the hybrid and replication control receipts—match **4,108/4,108 ciphertext characters**, under both independent representations. Another 32 fresh random-key representation controls cover **12,800 characters**. The final physical audit covers **576 fresh packets / 591,552 characters** and finds no adjacent ciphertext repeats and **zero cross-body adjacent-time equalities whose two outputs are both clean since reset**. [Encoder controls](../results/red_team_lag_replication_20261027/ENCODER_CONTROLS.json).

The older Finnish control receipts contain reversibly misencoded human-readable string fields. The authoritative numeric plaintext arrays still re-encrypt exactly. Reversing that display encoding also allows exact reconstruction of the two replication controls' source text, **2,054/2,054 numeric characters**; it does not change any measured ciphertext statistic. [Source audit](../results/red_team_lag_replication_20261027/SOURCE_AUDIT.json).

## Eye spectrum: exact count replication

Times are zero-based from c1, separately reset in each body. Body order and lengths are:

```text
E1 W1 E2 W2 E3 W3 E4 W4 E5
98 102 117 101 136 123 118 119 113
```

Both endpoints must satisfy `t >= 24/24/24/5/9/5/20/20/20`. In particular the first fork character at the cutoff is included; the common opening before it is excluded. Each unordered same-label event pair is counted once by absolute time difference, with within-body and cross-body components retained separately. The independent Python event buckets, native implementation, and 64 direct body/time-pair controls agree.

| Lag | Within body | Cross body | Total |
| ---: | ---: | ---: | ---: |
| 82 | 1 | 13 | 14 |
| 83 | 3 | 23 | 26 |
| 84 | 2 | 14 | 16 |

**All 135 historical within/cross count rows match exactly.** Lag 83 uses 17 labels; quotienting pairs by `(lower reset time, upper reset time, label)` leaves **21 relations**, reproducing the alias count. This is an operational merging rule, not an estimate of independent sample size. [Full spectrum](../results/red_team_lag_replication_20261027/EYE_SPECTRUM.csv), [26 carrier pairs](../results/red_team_lag_replication_20261027/LAG83_CARRIERS.csv).

For each L=2..83 the primary score adds counts at L and 2L. The test uses the maximum standardized excess over all 82 candidates, with means and population standard deviations pooled symmetrically across the observed packet and all surrogates. Every surrogate receives its own maximum under those moments. Inclusive add-one upper ranks and the historical **.01** decision threshold are unchanged.

The first fresh 8,191-draw Euler bank ranks the Eye lags **83,49,16,9,67,68,35,18**, exactly the historical order, with corrected **p = 0.157959**. The 65,535-draw precision bank gives **10,336/65,536 = 0.157714844**. The simple null gives **0.276505** and swaps the second/third descriptive candidates, keeping 83 first. Neither null detects an Eye peak. [Initial replication](../results/red_team_lag_replication_20261027/EYE_REPLICATION.json), [precision bank](../results/red_team_lag_replication_20261027/EYE_PRECISION.json).

| Secondary lag-83 statistic | Eye | Historical Euler p | Fresh Euler p, 65,535 draws | Simple-null p |
| --- | ---: | ---: | ---: | ---: |
| Opening-excluded raw pairs | 26 | .004150391 | .004089355 | .006332397 |
| Same-time/label aliases merged | 21 | .029907227 | .029449463 | .042373657 |
| All positions, openings included | 32 | .371337891 | .362045288 | .417831421 |

The corrected historical p=.175537 is **not reproduced digit-for-digit** by fresh sampling. Independent Euler constructions give about .158–.166, and the adjacency lower-tail rank is about .053 rather than .062. Exact observed counts agree, and every relevant verdict is unchanged. This audit does not assign the rank differences to a particular historical implementation defect or claim identical RNG streams. Lag 83's secondary test still uses previously exposed data and does not undo the maximum-over-82 result or the history of exploratory selection.

## Null construction and fresh power

The simple null uniformly permutes each body's interior suffix, retaining the prefix through the cutoff and the endpoint, and rejects permutations with doubles. It preserves per-body frequencies and no-doubles, but not directed bigrams. The earlier null definition is implemented independently as exact-uniform Euler suffix trails: weighted Wilson walks select a rooted last-exit tree, all remaining exits are shuffled, and a complete trail is traversed. The prefix through the cutoff, endpoint and every directed bigram are checked for every draw.

A second uniform Euler construction shuffles all exit lists and rejects unless the walk consumes every edge. It uses no Wilson tree. Its **16,383-draw** Eye bank gives corrected **p=.165771**, raw lag83 **p=.004517**, merged **p=.028564**, and adjacency lower-tail **p=.053528**, agreeing with the main construction's conclusions. Six exhaustively enumerated Euler spaces have **15/6/2/1/15/10 trails**, including open trails; 360,000 combined draws give total-variation errors **0–.00809**. [Independent construction](../results/red_team_lag_replication_20261027/EULER_REJECTION_CHECK.json), [finite controls](../results/red_team_lag_replication_20261027/EXTENDED_NATIVE_CONTROLS.json).

The public development books are unchanged: Gutenberg 1400 English and 11940 Finnish, with 4/1 complete natural-opening roots. Natural fork words supply the exact 36-pair opening tree; a shared continuation follows, with independent Poisson `.12*min(110,mutable length)` different-character edit opportunities in the first 130 mutable characters. Source draws precede and are independent of the keys.

The first cohort chose a random unrelated word-start continuation, a reasonable interpretation of the prose. A source-provenance audit of the supplied controls then showed that the recorded generator chooses the continuation after one of the nine sampled natural fork words. **Both cohorts are retained.** The natural-base choice and fresh seeds were declared before generating the second cohort; no initial cases were regraded and no detector settings changed. The following principal table uses that reconstructed recorded choice, with **64 fresh cases per language/shuffle cell and 255 nulls of each kind per packet**.

| Shuffle | Language | Simple-null detections | Euler detections |
| --- | --- | ---: | ---: |
| Generic | English | 63/64 | 64/64 |
| Generic | Finnish | 62/64 | 62/64 |
| Generic | Pooled | **125/128 (97.66%)** | **126/128 (98.44%)** |
| Single 83-cycle | English | 62/64 | 63/64 |
| Single 83-cycle | Finnish | 51/64 | 48/64 |
| Single 83-cycle | Pooled | **113/128 (88.28%)** | **111/128 (86.72%)** |

Euler Wilson 95% intervals for packet detection rates are **94.48–99.57%** generic and **79.76–91.54%** single-cycle. These replicate the historical 63/64 and 54/64 results within sampling uncertainty. Thirty-two fresh ordinary no-double/opening-tree packets give **0/32 flags under both detectors**. [Case receipts](../results/red_team_lag_replication_20261027/NATURAL_BASE_POWER.json), [null controls](../results/red_team_lag_replication_20261027/NULL_CONTROLS.json).

Detection of **some** non-null lag peak must not be described as 98.4% correct cycle identification. The top Euler lag is a planted read-cycle length in only **88/128 generic** cases, and is exactly 83 in only **36/128 single-cycle** cases. Source correlations and unknown read-coordinate offsets can produce other maxima.

The preserved unrelated-common-continuation cohort gives Euler detection **124/128 generic** and **119/128 single-cycle**. A smaller independently continued-body sensitivity gives **29/32** and **25/32**. These are separate declared source variants, not replacements for the principal cohort. The marked English/Finnish single-cycle split and continuation sensitivity reinforce the limitation: power is conditional on a source/key law, not all language distributions. Both nulls destroy copied post-opening continuations, so a rejection need not diagnose a cycle alone. [All initial cases](../results/red_team_lag_replication_20261027/POWER.json).

## Adjacency result

Only cross-body pairs enter this diagnostic. At d>0 both time orientations are eligible; at d=0 each unordered pair is counted once. Divide each count by its actual eligible opportunity count, then define

```text
D = [count(d=1)/opportunities(d=1)]
    / [sum count(d=2..40)/sum opportunities(d=2..40)].
```

The Eye result is exactly **83 pairs at d=0**, **64/6,161** at d=1 and **2,634/207,842** pooled at d=2..40, hence **D=.81968371600968**. d=0 is never in the denominator.

| Population | Cases | Mean D | Central 95% packet interval |
| --- | ---: | ---: | ---: |
| Eyes | 1 | .819684 | — |
| Fresh natural-base generic plants | 128 | .603915 | .224459–.957166 |
| Fresh natural-base single-cycle plants | 128 | .666332 | .250055–1.148887 |
| Ordinary no-double/opening-tree nulls | 32 | .985254 | .824400–1.153521 |
| Eye Euler nulls | 65,535 | .999398 | .783362–1.229585 |

The earlier fresh means **.614360/.673416** and Euler mean **.998387** are reproduced closely. The new Euler lower-tail rank is **.052979**, a weak borderline deficit. Eye D remains inside both planted packet intervals. Since S(R) is disjoint from R, equal clean cards cannot appear across reset bodies at adjacent times; the independent position tracker verifies that necessity on all 576 fresh plants. Disturbance readily permits the observed matches. Adjacency therefore still **does not refute the legal near-class model or require implausibly universal disturbance**. The intervals describe packets, not confidence intervals for population means. [All d=0..40 cells](../results/red_team_lag_replication_20261027/ADJACENCY.csv).

## Assessment and closeout

The encoder, opening-excluded Eye counts, high generic-prior detection power, weak secondary lag83 excess and adjacency conclusion all replicate. The largest practical caveats are the narrow two-book edited-template source, the distinction between peak detection and cycle identification, the destruction of shared continuations by both nulls, and the strong opening sensitivity. An Eye non-detection under this high-power conditional prior is evidence about that prior, not a posterior model probability or a universal family exclusion. No actual-input recovery is authorized or attempted.

The pending Tier 1 rows and two-sentence summary are in [the requested pending ledger](pending/replag_IDEAS_ROWS.md). Compact receipts, exact seeds, commands, final verification and ignored-artifact hashes are under [this run's result folder](../results/red_team_lag_replication_20261027/REPRODUCE.md). Git closeout stages only owned paths, runs the required staged artifact-budget check, commits on `side/replag` and pushes that branch. Shared documentation/map rebuilding is deliberately left to the orchestrator as instructed.

**NEXT:** Orchestrator review and integration of this independent replication; preserve the source-law and discovery-versus-secondary distinctions.
