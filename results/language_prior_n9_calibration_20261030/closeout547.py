"""Post-seal report formatting and provenance; no scientific decisions change."""
from common import *
import platform,sys
import numpy,scipy

def main():
    stamp=clock('editorial_closeout_before');s=read('STAGE3.json');p=read('POWER.json');v=read('VERDICT.json');assert v['verdict']=='INCOMPLETE'
    save('ENVIRONMENT.json',dict(python=sys.version,numpy=numpy.__version__,scipy=scipy.__version__,platform=platform.platform(),machine=platform.machine(),workers=1,numerical_threads=1))
    report_path=REPO/'notes/LANGUAGE_PRIOR_N9_CALIBRATION_20261030.md';raw=report_path.read_text();(ROOT/'generated/finalizer_raw_report.md').write_text(raw)
    next_task='Build and independently validate a faster exact N9 enumerator so a fresh calibration can retain at least 30 material ties within its catalogue budget.'
    base='../results/language_prior_n9_calibration_20261030/'
    report=f'''# N9 language-prior calibration — step 547

**Verdict: INCOMPLETE.** The frozen two-hour collection cutoff produced eight material ties, below the required 30. No power verdict or sealed rung is authorized. No literal readable text appeared; all plaintexts use three anonymous vowel/consonant/space classes. Synthetic inputs only: no Eye input was read, hashed or fitted.

Owner/orchestrator Tier 1, lane 2. Start **2026-10-30T06:45:16Z**; hard cap 10,800 measured monotonic seconds on the never-sleep Mac. Collection stopped at **08:45:16.025188 UTC**, 7,200.004 charged seconds. One computational worker and one thread per numerical library. The sandbox denied the lower-priority request; the single-worker limit was retained. All new writes are repository-local.

## Freeze and controls

The operative [PROTOCOL.json]({base}PROTOCOL.json) predates every oracle and calibration case. N=9, L=13, nine resets and 125 characters; seeds start at 547100000. The complete step-531 N9 enumerator is byte-identical. A uses unchanged exact Fraction key-class masses and correlated uniform-source weights. B2 uses the byte-pinned pooled order-5 model and unchanged latent-geometry/six-naming marginalization.

The calibration source is **POS**, drawing latent B2 Markov strings with the same source geometry, fork tree, motif rules, 12% edits and TC key prior as 531, with N changed to 9. This directly compares with 531's 26/40 POS result. It does not repeat 436's closed ball-oracle design or 448's discovery-limited prior-fit design, and it does not measure REAL held-out-book performance.

A material tie requires truth in the exact A maximum set and a rival differing by more than 2% under **every** global naming. Full tie width includes all A-maximal classes. Each A-only output was sealed before evaluator membership/distance screening. B2 was absent from selection. All attempted candidates and reasons are retained in [STAGE2_SELECTION.json]({base}STAGE2_SELECTION.json). All candidate A snapshots and retained-case B2 outputs were [sealed together]({base}STAGE2_SEAL.json) before B2 grading. Separation is procedural within one executor, not OS-enforced blinding.

All final verdict branches and budget/chance boundaries passed through the actual finalizer. Additional score-to-power fixtures construct uniquely B2-best and uniquely B2-worst truth; they respectively produce POWERED_N9 and PRIOR_TOO_WEAK_N9. The original two 531 oracle fixture generators were rerun at N9 against an independent card-position scatter decoder: **31 classes, zero class-set or integer coefficient-count mismatches**. Every native control covered all 10,160,640 reader/shuffle blocks and 125,117,395,200 legal tuples before ciphertext pruning. [STAGE1]({base}STAGE1.json), [score-to-power controls]({base}SCORE_TO_POWER_CONTROLS.json).

A pre-case finalizer rehearsal initially raised a fixture-only rendering KeyError for missing descriptive fields. No verdict comparison returned and no oracle or calibration case existed. The renderer was corrected before the operative freeze; the earlier protocol and exception are preserved under ignored `generated/precase_harness_attempt/`, with [repair receipt]({base}PRECASE_HARNESS_REPAIR.json). No scientific model or decision rule changed.

## Calibration

**25 packets attempted: 24 complete and one time-capped.** Complete cases contain **8 material ties, 16 untied cases, 0 nonmaterial ties and 0 strict A misses**. The capped catalogue is ungraded and excluded from the complete-packet denominator. Truth belongs to the exact A maximum in every complete case.

| Metric | Fresh N9 POS | Step 531 N7 POS |
|---|---:|---:|
| Material ties / complete packets | 8/24 (33.333%) | 40/88 (45.455%) |
| Tie-width distribution | width 2: 8 | width 2: 36; width 3: 4 |
| B2 truth wins | 7/8 | 26/40 |
| Exact chance expectation | 4 | 19.3333333 |
| Inclusive Poisson-binomial p | 9/256 = 0.03515625 | 0.024520303 |
| Mean truth-minus-best-A-tied-rival margin | +0.562232154 bits | +0.645841173 bits |
| Mean full-catalogue truth-posterior gain/tie | +0.152247733 bits | +0.219582628 bits |

Retained width schedule, in generation order: **[2, 2, 2, 2, 2, 2, 2, 2]**. The same eight-width schedule repeats cyclically for prospective power calculations.

N9 margin min / Q1 / median / Q3 / max: **−2.028574557 / +0.440301532 / +0.627456186 / +1.141852246 / +2.015941147 bits**. N7 values: −1.38535435 / −0.221893335 / +0.730647967 / +1.67298272 / +2.54686859. Quantiles use linear interpolation. B2 wins require exact global class-MAP truth; a choice outside the A tie is a loss. Margins compare A-tied rivals, while posterior gains normalize over the full catalogue.

The observed win rate is **p̂ = 7/8 = 87.5%**, with exact two-sided **Clopper–Pearson 95% interval [47.3490329%, 99.6840276%]**. Endpoint brackets of width 2⁻⁵⁶ are certified by rational binomial-tail inversion. The lower endpoint is below the 50% chance rate. The higher observed win fraction comes from only eight ties; mean margin and posterior gain are both below the N7 point estimates. [STAGE3.json]({base}STAGE3.json) contains per-case grades and margins.

## Exact prospective power and decision

For each future n, the critical count is the smallest k whose exact inclusive 1/w Poisson-binomial null tail is **strictly below .01**. Alternative power is the exact Binomial(n,p) upper tail, using the common-p assumption from 531. Every earlier critical-count plateau maximum is checked exactly; monotonicity within a plateau rules out earlier n. This is a plug-in forecast for the POS calibration law.

| Alternative probability | Smallest n* with at least 80% power | Compute hours |
|---|---:|---:|
| p̂ = 7/8 | **17 ties** | **3.831545** |
| CP lower bound ≈ 0.473490329 | **No finite n*** | **No finite budget suffices** |

At n=17, the critical count is **14 wins**; null tail **417/65536 ≈ 0.006362915** and alternative power **238056298569999/281474976710656 ≈ 84.574587%**. At the confidence lower bound, every alternative Bernoulli probability is below the scheduled null probability 1/2, so stochastic dominance bounds the test's power below .01 for every n. This is a proof of no finite 80%-power n* at that lower bound, not a censored search result. [POWER.json]({base}POWER.json).

Mean complete-packet enumeration time is **270.454417 s** (range 250.216–295.452); end-to-end packet time is **270.461988 s**. At the measured one-third tie rate, each retained tie costs **811.385964 s**, or 0.225385 hours. Compute conversion uses complete end-to-end packet time divided by tie rate; setup, controls and separately measured post-selection B2 scoring are excluded. The 3.83 hours estimate covers one n*-tie cohort, not three POS/NEG/REAL cohorts.

The plug-in forecast meets the 60-tie/eight-hour limit, but its confidence lower bound is below chance. **The fewer-than-30-ties rule takes precedence: INCOMPLETE, no POWERED_N9/MARGINAL_N9/PRIOR_TOO_WEAK_N9 verdict.** Rung (c) is not authorized by this sample. No sealed rung or null cohort was generated. Every calibration tie remains permanently excluded from future rung evidence.

## Audit and preservation

[FINAL_AUDIT]({base}FINAL_AUDIT.json): **PASS**, 24 planted witnesses and all 39 complete catalogue representatives independently re-encrypt exactly. All 100 stage-seal files and A-only snapshots match. [INDEPENDENT_REPLAY]({base}INDEPENDENT_REPLAY.json) reproduces N7's exact chance/power numbers, N9's grouped Poisson-binomial tail, the n=17 threshold/power and all 13 earlier plateau certificates. Byte/AST checks confirm unchanged enumerator, sampler, scorer, coefficient, physical replay and grading code; SciPy independently checks the CP inversion.

Compact receipts and task-local code are under `results/language_prior_n9_calibration_20261030/`. [REPRODUCE.md]({base}REPRODUCE.md) gives commands. [GENERATED_MANIFEST.json]({base}GENERATED_MANIFEST.json) hashes ignored catalogues, inputs, answers, binaries, model and fixture outputs. Final formatting and the next-task recommendation are editorial additions after grading; frozen scientific outputs and verdict are unchanged.

No private fixture, historical Eye answer, game/save/login, external research post/contact, installation, unrelated-process intervention, system/power setting or event-log access occurred. Historical files and other clones were read-only. Shared IDEAS, README, AGENTS and research-map files are untouched; only `notes/pending/step547_IDEAS_ROWS.md` is supplied for lane 1. No cipher SIGNAL, Tier 2 promotion, model-weight change or owner recovery-gate credit follows. The 98% plus proven-equivalence owner gate is unchanged. All own helper processes have finished.

Research/replay checkpoint: **7,231.882 charged seconds**, **2026-10-30T08:45:47.903337Z**. Report, artifact-budget validation, commit and push remain charged to the same three-hour cap. Editorial checkpoint: **{stamp['awake_seconds']:.3f} seconds**, **{stamp['utc']}**.

NEXT: {next_task}
'''
    report_path.write_text(report)
    v['next']=next_task;save('VERDICT.json',v)
    pending=f'''| Step 547 / Tier 1 | Does B2 gain enough on exact N9 material ties for an affordable rung (c)? | Frozen N9/L13 POS source; exhaustive catalogues, exact A weights and 1/w chance/power. | INCOMPLETE: 24 complete + 1 capped packet; 8 ties, all width 2; B2 7/8 vs 4 chance, p=.03515625; p̂=.875, CP95% [.473490329,.996840276]; mean margin +.562232154 bits vs N7 +.645841173; plug-in n*=17 / 3.831545 h, lower-bound n* not finite. | [Report](../LANGUAGE_PRIOR_N9_CALIBRATION_20261030.md); fewer than 30 ties, no rung authorization or owner-gate credit. |

We completed 24 fresh synthetic N9 catalogues and found eight material ties; the frozen language prior selected truth in seven, but the sample is below the required 30 ties. The verdict is INCOMPLETE, no literal readable text appeared, and the next useful task is a faster independently validated exact enumerator before another calibration.
'''
    (REPO/'notes/pending/step547_IDEAS_ROWS.md').write_text(pending)
    save('EDITORIAL_CLOSEOUT.json',dict(verdict_unchanged='INCOMPLETE',scientific_outputs_unchanged=True,raw_finalizer_report_sha256=digest(ROOT/'generated/finalizer_raw_report.md'),report_sha256=digest(report_path),next=next_task,checkpoint=clock('editorial_closeout_checkpoint')))
    print('Editorial closeout complete',flush=True)
if __name__=='__main__':main()
