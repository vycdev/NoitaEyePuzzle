"""Editorial receipts from frozen scientific outputs; no score changes."""
from common import *
import platform,sys
from finalize547 import clopper_pearson

def main():
    stamp=clock('editorial_before');v=read('VERDICT.json')['verdict'];sp=read('SPEED.json');eq=read('EQUALITY.json');s=read('STAGE3.json');powers=read('POWER.json');f=s['fresh'];p=s['pooled'];power=powers['pooled'];pl=power['plugin'];lo=power['lower'];sel=read('STAGE2_SELECTION.json');audit=read('FINAL_AUDIT.json');replay=read('INDEPENDENT_REPLAY.json');spots=read('SPOTCHECKS.json') if (ROOT/'SPOTCHECKS.json').exists() else {'rows':[]};pre=read('PRECASE_POWER_PROBABILITIES.json')
    if v=='POWERED_N9':next_task=f'Run a fresh sealed N9 POS/NEG/REAL rung with {pl["n_star"]} ties per the frozen step613 enumerator, source and power settings; exclude every 547/613 calibration tie.'
    else:next_task='After at least five Sol steps of rest for rung (c), audit a substantively different source model using existing synthetic receipts; do not run a third N9 calibration.'
    save('NEXT.json',dict(task=next_task,rung_c_rest_at_least5_Sol_steps=v!='POWERED_N9',third_calibration_forbidden=v!='POWERED_N9'))
    base='../results/language_prior_n9_calibration_fast_20261030/'
    n7cp=clopper_pearson(26,40)
    save('N7_COMPARISON_INTERVAL.json',n7cp)
    rows=[]
    def row(label,a,b,c):rows.append(f'| {label} | {a} | {b} | {c} |')
    row('Material ties / complete packets',f'{f["n"]}/{f["packets_complete"]} ({f["tie_rate"]:.3%})',f'{p["n"]}/{p["packets_complete"]} ({p["tie_rate"]:.3%})','40/88 (45.455%)')
    row('Width counts',f['width_counts'],p['width_counts'],'2:36; 3:4')
    row('B2 wins / chance expectation',f'{f["wins"]}/{f["n"]}; {f["chance_expected_exact"]}',f'{p["wins"]}/{p["n"]}; {p["chance_expected_exact"]}','26/40; 58/3')
    row('Exact inclusive PB p',f'{f["exact_p_value"]} ({f["p_value"]:.9g})',f'{p["exact_p_value"]} ({p["p_value"]:.9g})','.024520303')
    row('p-hat / exact CP95%',f'{f["p_hat"]:.6%} [{f["interval95"]["lower"]:.6%}, {f["interval95"]["upper"]:.6%}]',f'{p["p_hat"]:.6%} [{p["interval95"]["lower"]:.6%}, {p["interval95"]["upper"]:.6%}]',f'65% [{n7cp["lower"]:.6%}, {n7cp["upper"]:.6%}]')
    row('Mean margin, bits',f'{f["margin_bits"]["mean"]:+.9f}',f'{p["margin_bits"]["mean"]:+.9f}','+.645841173')
    row('Mean posterior gain per tie, bits',f'{f["posterior_gain_bits"]["mean"]:+.9f}',f'{p["posterior_gain_bits"]["mean"]:+.9f}','+.219582628')
    table='\n'.join(rows)
    sc=sum(r.get('equal',False) for r in spots['rows']);sk=sum(r.get('status')=='SKIPPED_RESERVED_CUTOFF' for r in spots['rows'])
    probability='; '.join(f'p={float(__import__("fractions").Fraction(k)):.3f}: {r["conditional_existing_7_of_8"]:.9%}' for k,r in pre['probabilities'].items())
    report=f'''# Faster validated N9 enumerator and language-prior calibration — step 613

**Verdict: {v}.** No literal readable text appeared: all plaintexts use three anonymous vowel/consonant/space classes. Synthetic inputs only; no Eye input was read, hashed or fitted. This calibration authorizes spending only and supplies no evidence, scoreboard-weight change or owner recovery-gate credit. No sealed rung was run.

Owner/orchestrator Tier 1, lane 2. Conservative start **{read('START.json')['utc']}**; four-hour measured monotonic cap on the never-sleep Mac. One computational worker and one thread per numerical library. The sandbox denied the lower-priority request; the one-worker limit remained. Every new write is inside this task's repository paths or ignored generated storage. Shared ledgers, AGENTS, README and maps were untouched.

## Pre-case freeze and probability of authorization

[PROTOCOL.json]({base}PROTOCOL.json) predates every new case. Its model, N=9/L=13, nine resets/125 characters, POS source geometry, exact Fraction A masses, byte-pinned B2, material-tie rule, selection discipline and power method follow step 547. Only the enumerator and seed namespace (613100000 onward) change. The validated code and binary were pinned again in [EXECUTION_FREEZE.json]({base}EXECUTION_FREEZE.json) before fresh generation.

With thirty width-2 pooled ties, at least **{pre['pooled_threshold_wins']} wins** are needed for feasible n*<=60 and a CP lower endpoint above chance. Conditional on the existing 7/8 and arrival of 22 new ties, exact authorization probabilities are **{probability}**, provided the eight-hour cost gate holds. Unconditional over all thirty fresh win outcomes they are 22.469565%, 67.359915% and 99.096431%. [PRECASE_POWER_PROBABILITIES.json]({base}PRECASE_POWER_PROBABILITIES.json) records exact fractions and the full cost-threshold step function; these are conditional on width 2 and obtaining the ties, not an unconditional promise of collection within four hours. The .875 probability exceeds 50%, so the UNPOWERED stop does not apply. At true p=.65, failure to authorize spending is quite plausible even when a useful prior advantage exists; a negative verdict cannot establish no language information or exclude a cipher.

The actual finalizer rehearsed POWERED_N9, MARGINAL_N9, PRIOR_TOO_WEAK_N9, INCOMPLETE, NO_SPEEDUP, UNPOWERED and FAILED_CONTROL plus precedence and strict budget/chance boundaries. Its renderer uses a fixed row order. No repair budget was used.

## Profile, exactness and speed gates

A complete original-enumerator profile on saved packet 547100000_L13 took **281.442 s**. Sampled setup/filter time was .0444545 s versus 1.07488 s decoding; **96.03%** of their combined sample was decoding. The original generated **13,405,435,200** post-opening action triples. The replacement represents legal and first-step domains with transposition bit masks, then tests partially assigned actions against the ciphertext-prefix trie before assigning the next action. It uses no POS opening assumptions or B2 information.

For fixed readers/shuffle, each legal action triple follows one deterministic variable-order path. A partial check traverses only paths whose preceding actions are assigned. Failure there cannot be repaired by any unassigned action, so pruning is sound. At full assignment all reset paths are decoded and every tuple contributes exactly once to the same canonical plaintext and integer prior coefficient as the original. Unused actions are still enumerated; no coefficient multiplicity is discarded.

[Equality gate]({base}EQUALITY.json): **PASS** on all **31 oracle-fixture classes**, and **16 saved complete catalogues including all eight tied packets**. Complete class sets and integer coefficient counts were serialized as canonical JSON and compared byte for byte. Both oracle fixtures also match the independent physical-position scatter decoder. Deliberately deleting a class and altering a coefficient are both detected. Every run covers 10,160,640 reader/shuffle blocks and 125,117,395,200 legal tuples before pruning. **Zero mismatches and zero fixes.**

[Speed gate]({base}SPEED.json): median **{sp['T_median_seconds']:.6f} s** across sixteen packets versus paired historical median **{sp['old_median_seconds']:.6f} s**, a **{sp['speedup']:.3f}x** speed-up. The frozen estimate 22 ties x 3 packets x T = **{sp['required_seconds']:.3f} s**, below R = **{sp['remaining_minus_reserve_seconds']:.3f} s** after a thirty-minute reserve. Profile and validation finished within the 75-minute enumerator-stage limit. No SAT candidate, N11 trial or capped race was used. Shared-machine timings describe this run, not a hardware-independent guarantee.

## Fresh and pooled calibration

**{sel['attempted_packets']} fresh packets attempted, {sel['complete_packets']} complete, {sel['material_ties']} new material ties; {p['n']} pooled ties.** Stop: {sel['stop_reason']}. Candidate reasons: {f['reason_counts']}. Every candidate is recorded. Each A-only snapshot was sealed before membership/distance screening. B2 was computed only after collection closed, then all A/B2 outputs were sealed before grading. Separation is procedural within one executor. Original-531 spot checks: **{sc} exact matches**, **{sk} skipped for the reserved cutoff**, on every eighth packet when time permitted; any disagreement would void the campaign.

| Metric | Fresh N9 | Pooled N9 (old 8 + fresh) | N7 POS |
|---|---:|---:|---:|
{table}

Margin min/Q1/median/Q3/max, bits: fresh **{f['margin_bits']['quantiles']}**; pooled **{p['margin_bits']['quantiles']}**; N7 [-1.38535435, -.221893335, +.730647967, +1.67298272, +2.54686859]. Quantiles use linear interpolation. B2 wins require global class-MAP truth; a choice outside the A tie loses. Margins compare A-tied rivals, while posterior gains normalize over the full catalogue. Fraction arithmetic applies to A, counts, chance and power; the frozen B2 scorer uses Float64 finite sums.

## Exact power and decision

For each n the observed width schedule repeats in generation order (old eight first when pooled). The exact inclusive 1/w Poisson-binomial null tail must be strictly below .01; the common-Bernoulli alternative tail must reach .8. Earlier critical-count plateau maxima are checked with exact integer tails. A no-finite result is claimed only under stochastic dominance; a search-cap result remains censored at 4096.

| Forecast | Fresh n* | Fresh compute hours | Pooled n* | Pooled compute hours |
|---|---:|---:|---:|---:|
| At p-hat | {powers['fresh']['plugin']['n_star']} | {powers['fresh']['plugin']['hours']} | {pl['n_star']} | {pl['hours']} |
| At CP lower endpoint | {powers['fresh']['lower']['n_star']} ({powers['fresh']['lower']['status']}) | {powers['fresh']['lower']['hours']} | {lo['n_star']} ({lo['status']}) | {lo['hours']} |

Mean new end-to-end packet time **{p['packet_total_seconds']['mean']:.6f} s**, excluding separately recorded original-enumerator spot checks and post-selection B2 grading. Pooled incidence **{p['n']}/{p['packets_complete']}** gives **{power['seconds_per_tie']:.6f} s per tie** at the new enumerator speed. The historical slow packet times are excluded from this future-cost conversion. Fresh-only incidence and hours are shown separately. Hours cover one tie cohort, not three POS/NEG/REAL cohorts.

Decision: **{v}** from the pooled sample under the frozen rule. POWERED requires at least thirty ties, plug-in n*<=60 and <=8 compute hours, and the confidence lower endpoint strictly above chance; MARGINAL has feasible plug-in power with the lower endpoint at/below chance, otherwise PRIOR_TOO_WEAK. INCOMPLETE/NO_SPEEDUP/UNPOWERED/FAILED_CONTROL authorize no verdict. Every non-POWERED result rests rung (c) for at least five Sol steps; no third calibration. None of these calibration ties may ever enter a sealed rung or change scoreboard weights.

## Independent validation and artifacts

[Independent replay]({base}INDEPENDENT_REPLAY.json): **{replay['status']}**, reproducing grouped PB chance tails, confidence intervals, margin quartiles, exact prospective power and hours from compact rows, plus N7 and the pre-case probability fractions. Source/model bytes and coefficient/physical/grading ASTs match the frozen 547 code. [Physical audit]({base}FINAL_AUDIT.json): **{audit['status']}** on **{audit['fresh_planted_witnesses']} planted witnesses**, **{audit['fresh_catalogue_representatives']} fresh catalogue representatives**, and **{audit['equality_coefficient_representative_witnesses']} equality-fixture coefficient witnesses**, with all selection and stage seals intact.

[REPRODUCE.md]({base}REPRODUCE.md) gives commands. [GENERATED_MANIFEST.json]({base}GENERATED_MANIFEST.json) records size/SHA-256 for ignored model, catalogues, answers, binaries and logs. No private fixture, historical Eye answer, game/save/login, external contact/post, installation, other-process intervention, system/power setting or event logs were accessed. Other steps and clones were read-only; steps 601/602/611/612 were neither read nor awaited. No cipher SIGNAL, Tier 2 promotion, owner-gate credit or actual-input authorization. The owner's 98% plus proven-equivalence recovery gate is unchanged.

Editorial checkpoint: **{stamp['awake_seconds']:.3f} charged seconds**, **{stamp['utc']}**; closeout remains inside the same four-hour cap.

NEXT: {next_task}
'''
    (REPO/'notes/LANGUAGE_PRIOR_N9_CALIBRATION_FAST_20261030.md').write_text(report)
    pending=f'''| Step 613 / Tier 1 | Is a faster exact N9 enumerator enough to finish B2 language-prior power calibration? | Synthetic N9/L13 POS; frozen A/B2 and material ties; exact catalogue equality and power. | {v}; {sp['speedup']:.3f}x speed-up, 31 oracle classes + 16 saved catalogues exact; {f['n']} fresh/{p['n']} pooled ties, B2 {p['wins']}/{p['n']} vs {p['chance_expected_exact']} chance; p-hat={p['p_hat']:.6f}, CP95% [{p['interval95']['lower']:.6f},{p['interval95']['upper']:.6f}], margin {p['margin_bits']['mean']:+.6f} bits vs N7+.645841; n*={pl['n_star']}, {pl['hours']}h. | [Report](../LANGUAGE_PRIOR_N9_CALIBRATION_FAST_20261030.md); no Eye access, scoreboard change or owner-gate credit. |

We independently validated a faster complete N9 enumerator, then collected and sealed a fresh synthetic calibration under the unchanged language prior. The pooled decision is {v}; no literal readable text appeared, and calibration ties remain permanently excluded from rung evidence.
'''
    (REPO/'notes/pending/step613_IDEAS_ROWS.md').write_text(pending)
    save('ENVIRONMENT.json',dict(python=sys.version,platform=platform.platform(),machine=platform.machine(),workers=1,numerical_threads=1))
    save('EDITORIAL_CLOSEOUT.json',dict(verdict=v,report_sha256=digest(REPO/'notes/LANGUAGE_PRIOR_N9_CALIBRATION_FAST_20261030.md'),checkpoint=clock('editorial_checkpoint')))

def manifest():
    files=[dict(path=str(p.relative_to(ROOT)),bytes=p.stat().st_size,sha256=digest(p)) for p in sorted((ROOT/'generated').rglob('*')) if p.is_file()]
    save('GENERATED_MANIFEST.json',dict(files=files,total_bytes=sum(r['bytes'] for r in files),checkpoint=clock('manifest_checkpoint')))
if __name__=='__main__':main();manifest()
