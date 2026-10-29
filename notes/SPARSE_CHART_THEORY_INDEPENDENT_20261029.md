# Independent sparse-chart finite law — October 29, 2026

No readable Eye text appeared or was sought. Under the declared synthetic law, all nine exposed main target fractions agree exactly, and the two independently coded representations agree on all 20 preselected cases. These are conditional finite sums, not an 83-site natural-source probability or a blind prediction; the targets were supplied before this study. Twenty selected cases do not establish agreement with all 171 historical rows.

## Frozen law and exact results

[Protocol](../results/sparse_chart_theory_independent_20261029/PROTOCOL.md) specifies the pull orientation, prefix processing, previous-label guard, rotations and lag clock. Allowed within-reservoir unordered swaps touch a reader; each letter's ordered tape is independently uniform with replacement and reused. For `k=0` there is one empty tape; for an empty allowed-swap set and `k>0` there is no key distribution. Deterministic state includes both persistent decks, padded histories and previous emissions, plus a live partial injection and its inverse. Every common-input arrow extends that injection or kills the path. This is equivalent to equality of all pairwise output-equality relations. Exact integer masses are summed separately for each fixed key; the non-killed process separately measures every guarded-bank occupancy. Averaging one-step matrices would redraw the key and is invalid here.

At N=7, r=2, one reservoir, w=3, M=11, with alternating copied word starting at zero, tape denominators are 1, 121, 14,641. The 18 lengths are exactly those in the task. The three occupancy columns below are full-bank fixed sites, fixed reader sites, and equality at the current reader, each the same-key `k=0` expectation subtracted. Early averages use lags 1–4 and late averages 17–32. All counts are expectations, so a reader-bank change is not normalized by the number of readers.

| k | Mean 18-length survival | Early full / reader / current | Late full / reader / current |
|---|---|---|---|
| 0 | 1 | 0 / 0 / 0 | 0 / 0 / 0 |
| 1 | 30/121 | 83/242 / 49/242 / 43/484 | 43/242 / 14/121 / 15/242 |
| 2 | 1957/14641 | 23555/58564 / 437/2662 / 103/1331 | 2261/29282 / 1583/29282 / 965/29282 |

Every supplied survival and reader-occupancy fraction matches. [Main raw sums](../results/sparse_chart_theory_independent_20261029/main.json), [all per-tick fractions](../results/sparse_chart_theory_independent_20261029/comparison.json), and [raw seal](../results/sparse_chart_theory_independent_20261029/seal.json) give the full evidence, including all 34 horizons and 32 lag endpoints. The sealed key denominators count tape descriptions, including repeated products, not unique permutations.

The written source does not uniquely specify rotation sign or the treatment of prefix-derived state. Before calculations, this run fixed `U0` to pull from site `i+1`, `U1` from `i-1`, and actually processed each prefix from reset to obtain its deck, history and last label. The one-reader second prefix is empty; lag 1 is before the first common input's update. Alternative conventions are different conditional laws and were not selected or rejected by matching target values. The requested labelled alternative-convention table was not frozen before target evaluation; this is a protocol gap, so agreement is limited to the one declared convention and does not resolve the source ambiguity. The user-directed path for the written theory and guard, and the named isomorph note, were read; an identical local copy of the theory was also inadvertently displayed during the initial read. No predecessor implementation or numerical exports were read or hashed.

## Validation and limits

The sorted deduplicated design has 171 cases; indices `floor(170*i/19)` for `i=0..19` were fixed without outcomes. [Selection](../results/sparse_chart_theory_independent_20261029/selection.json) and [results](../results/sparse_chart_theory_independent_20261029/selected.json) cover 27,619 keys, 440,074 four-symbol copied words and 939,046 periodic-path ticks. A separately implemented label-to-site card simulator checks the pull engine's complete guarded banks every tick, and a pairwise equality-kernel checker independently checks the injection survival; discrepancies: **0**. The main cases are also compared in both engines, including their short words. The independent exact rational audit recomputes all reported main fractions and target judgments from sealed sums. A clean full regeneration produced byte-identical tables and independently passed the audit.

Before the final freeze, 24 tiny exhaustive controls checked both engines, prefix/sentinel boundaries, noncommuting chart order, guard activation and ephemeral versus persistent guard, empty tapes and key counts. A disjoint N4/r2/k2/w2 full-length pilot examined 625 keys and 10,000 short words, found survival 146/625 at length 34, and ran in 2.60 seconds; the largest selected case took 80.53 seconds in the first run. The pilot projected adequate time for main and regeneration. Exact exporter, comparator and audit were exercised with artificial targets, omission, duplication, denominator, clock and fraction corruption; self-consistently resealed corrupted sums require clean regeneration for detection. A simple artificial report was exercised, but the final prose report itself was manually written rather than generated by the tested artificial report helper. A first launch was interrupted during selected-case enumeration because this end-to-end gate was incomplete; it produced no main sum or target comparison. After the gate passed, the code and protocol were frozen and the full run restarted. Supplemental tests after main check a 34-tick globally relabelled physical trajectory, first conflict at emission 3, and identity-chart probability 1 for reused versus 1/3 for redrawn single-swap tapes. The abstract injection and tape-reuse controls were already run before main; these more explicit trajectory witnesses were checked afterward, a sequencing limitation.

Start 20:25:02 UTC, final freeze 20:27:34, main complete 20:31:33 and clean regeneration 20:36:05; the owner-described Mac does not sleep. Four-hour or larger previous budgets do not apply: this task's limit is 10,800 measured awake seconds, with 1,200 seconds reserved for delivery. One worker and numerical pools set to one were used. No Eye data, corpus, private fixture, historical answer, game, login, download, external contact or power/system settings were accessed. There is no fitted key, family exclusion, prior-weight change, new cipher signal or recovery-gate credit.

Reproduction (from repository root, with Python 3.12):

```sh
export PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
/Users/vycdev/eyeloop/venv/bin/python results/sparse_chart_theory_independent_20261029/preflight.py
/Users/vycdev/eyeloop/venv/bin/python results/sparse_chart_theory_independent_20261029/study.py pilot
/Users/vycdev/eyeloop/venv/bin/python results/sparse_chart_theory_independent_20261029/study.py main results/sparse_chart_theory_independent_20261029/generated/clean_destination
/Users/vycdev/eyeloop/venv/bin/python results/sparse_chart_theory_independent_20261029/audit.py results/sparse_chart_theory_independent_20261029/generated/clean_destination
/Users/vycdev/eyeloop/venv/bin/python results/sparse_chart_theory_independent_20261029/supplement.py
```

Use an empty destination: the seal enumerates JSON files present there. Bulk files and exact size/hash records are in [manifest](../results/sparse_chart_theory_independent_20261029/GENERATED_MANIFEST.json); [checkpoints](../results/sparse_chart_theory_independent_20261029/CHECKPOINTS.jsonl) record the interrupted launch and stages. NEXT: independently test alternative prefix and rotation conventions on a predeclared small synthetic table, without Eye inputs.
