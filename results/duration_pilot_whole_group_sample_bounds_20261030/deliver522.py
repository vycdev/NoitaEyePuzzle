#!/Users/vycdev/eyeloop/venv/bin/python
import json, csv, math, copy, hashlib
from pathlib import Path
from instrument522 import OUT, BASE, read, summarize, tables, needed
R=read(OUT/'RESULT.json'); rows=R['records']; cells=R['cells']; B=R['bounds']
with (OUT/'ROWS.csv').open('w',newline='') as f:
 w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
old=list(csv.DictReader((BASE/'PILOT_TABLE.csv').open()));assert len(old)==48
for r in rows:
 o=next(x for x in old if x['family']==r['family'] and x['law']==r['law'] and int(x['group'])==r['group'])
 assert o['language']==r['language'] and int(o['lag1_4_hits'])==r['early_hits'] and int(o['lag5_8_hits'])==r['late_hits']
 assert abs(float(o['expected1_4'])-r['expected_early_hits'])<1e-11 and abs(float(o['expected5_8'])-r['expected_late_hits'])<1e-11
lines=[]
for i,n in enumerate(B['n']):lines.append('|'+str(n)+'|'+'|'.join(f"{x['at_n'][i]:.6f}" for x in B['gaps'])+f"|{B['precision_975_one_sided'][i]:.6f}|{B['D_precision_975_one_sided'][i]:.6f}|")
celllines=[]
for k,c in sorted(cells.items()):
 x=c['balanced']; e=c['strata']['en']; f=c['strata']['fi'];celllines.append(f"|{k}|{x['Z']:.6f}|{x['expected_Z']:.6f}|{x['D']:.6f}|{x['expected_D']:.6f}|{e['Z']:.6f}/{e['expected_Z']:.6f}|{f['Z']:.6f}/{f['expected_Z']:.6f}|")
report=f'''# Whole-group precision for the frozen duration pilot — step 522

**Conditional design bound; step 490 remains UNPOWERED. No readable text appeared or was sought.** The exact conditional-on-key, eight-plan K0 natural early mean is **{R['empirical_plan_mean']:.12f}**; its gap over the fixed scalar 4/144 is **{R['empirical_plan_gap']:.12f}**. The sufficient balanced total is **{needed(R['empirical_plan_gap'])} independent whole groups**, 1,082 per language, for the empirical-plan design and this fixed threshold, with one-sided size at most .025 and power at least .8. This is a mathematical guarantee under the stated synthetic assumptions, not a new run, a claim about an Eye population, or a change to the gate or scientific verdict.

Started 2026-10-30T05:59:26Z; every UTC second charged as awake on the stated nonsleeping Mac, with one numerical worker and one numerical thread. Stage checkpoints are in [CLOCK](../results/duration_pilot_whole_group_sample_bounds_20261030/CLOCK.txt). No random source, key, or group was drawn. This task used only the named 490 files and manifest-authenticated synthetic sources and packets. No Eye array/cache, private fixture, historical answer, game, external contact, installation, system settings or other processes were accessed. No shared ledger/map was edited.

## Estimands and boundaries

For a group, Z is the sum of 1–4 occupancy hits divided by 144; L is the analogous 5–8 rate, and D=L−Z. Z,L lie in [0,1], D in [−1,1]. The unit of replication is an entire nine-body group; 36 pairs and 144 opportunities are dependent within it. Each family/language uses its one frozen key across both laws and groups.

There are four distinct objects: (a) the original fresh-K population, with durations drawn from the frozen book-mixture law; (b) the eight realized duration plans, averaging their exact conditional letter expectations; (c) the explicitly hypothetical empirical-plan design, drawing a saved plan uniformly among the four within each language and independently regenerating letters, independently between groups; and (d) the 48 finite observed packets. The mean in (b) equals the design mean in (c), conditional on these particular keys, but does not establish the mean of (a). The fixed scalar is a reference, not a replicated Eye sampling distribution. The bound does not quantify unknown-key variation or uncertainty for the single Eye group.

## Derivation and bounds

With even total n, n/2 independent groups per stratum, the balanced mean is their ordinary mean. Conditional on fixed keys and the declared source law, bounded independent groups need not be identically distributed. Hoeffding gives P(mean−E mean ≥t) ≤ exp(−2nt²/R²), and the same lower-tail bound, where R is the group range width. If the null balanced mean is at most r=4/144 and a specified alternative mean is mu=r+delta>r, reject above r+delta/2. Both size and miss probability are at most exp(−n delta²/(2R²)). For Z, R=1; taking the larger logarithmic requirement max(log(1/.025),log(1/.2)) yields sufficient even n=2 ceil(log(40)/delta²). This guarantees power at least .975, hence at least .8. If delta≤0, the instrument returns NO_POSITIVE_GAP. For D, R=2 and the corresponding sufficient even n is 2 ceil(4 log(40)/delta²); it has no asserted reference or positive gap here. These are sufficient bounds, not exact or necessary sample sizes.

A one-sided 97.5% precision half-width for a group mean is R sqrt(log(40)/(2n)); it is a precision statement, not a discrimination power statement. Entries below are upper bounds on each tail error at the midpoint; values near 1 are uninformative. The last two columns are the one-sided half-widths for Z and D. The final gap column is specific to empirical-plan K0; the first three are assumed/proved population gaps and do not assert fresh-K means.

|n whole groups|gap .01|gap .02|gap .04|empirical gap|Z width|D width|
|---:|---:|---:|---:|---:|---:|---:|
{chr(10).join(lines)}

Sufficient even totals for gaps .01/.02/.04 are **{B['gaps'][0]['n']:,}/{B['gaps'][1]['n']:,}/{B['gaps'][2]['n']:,}**, respectively. For fresh-K, the applicable mean gap must be independently established or explicitly assumed before this formula can be used; no eight-plan value is substituted for it. No variance estimate or bootstrap is used to tighten this bound.

## Controls and saved rows

A separately structured N² mass-forward recurrence transports pairs of inverse action sites. For an unequal pair, its independent-letter transition removes the equal-letter diagonal and divides by A(A−1); the common-letter transition uses the same action on both sites. The reward reads the appropriate reader entries. Events are independently rebuilt as unions of saved split-duration intervals. This agrees with all saved expected lags 1–8 within **{R['max_moment_error']:.3g}** hits, and independent reductions of all 48 authenticated packets match the saved integer hit counts and the published table. Key, source, packet, paired group, plan, stratum, opportunities and ranges are checked. [ROWS.csv](../results/duration_pilot_whole_group_sample_bounds_20261030/ROWS.csv) gives each observed and expected Z/L/D; [RESULT.json](../results/duration_pilot_whole_group_sample_bounds_20261030/RESULT.json) gives language means and sample covariance matrices, both pooled and within strata. Pooling is descriptive and can include between-language effects.

|cell|observed Z|expected Z|observed D|expected D|EN observed/expected Z|FI observed/expected Z|
|---|---:|---:|---:|---:|---:|---:|
{chr(10).join(celllines)}

For K0 natural, the sample variance of Z is 0.007053813 pooled, versus 0.000659079 EN and 0.015347704 FI; pooled sample covariance of Z and L is −0.000859444. These eight rows show variation and shared-group structure, but cannot estimate population dependence precisely. The A3 physical toy explicitly enumerates all 54 legal source paths for three bodies, with three distinct initial symbols and two shared uniform symbols. Six pair-ticks have hit-total multiplicities 6,24,24 for 0,1,2; Z has mean 2/9. Its tick covariance includes 2/81 and −4/81, demonstrating both positive and negative dependence. At n=150 and threshold 1/9, exact group convolution has miss probability {R['toy']['exact_group_miss']:.4g}, versus {R['toy']['wrong_iid_tick_miss']:.4g} under the incorrect iid-tick model; the group Hoeffding miss bound is {R['toy']['hoeffding_miss_bound']:.6f}. A point-mass zero null has exact false-positive probability zero. A separate perfect-dependence control gives zero hits with probability 1/2 versus 1/64 for six incorrectly independent ticks; a constant group has zero variance. Full exact rational covariance and control details are in [TOY.json](../results/duration_pilot_whole_group_sample_bounds_20261030/TOY.json).

A preliminary two-row development precheck was run before the serialized semantic fixture was completed; it exposed no failure, but means the requested validation-before-any-pilot order was not strictly met. The serialized fixture then passed row, mean, n, stratum, table and report mutations after rehashing, and the binding two-row pilot was rerun before the census. Its maximum moment error was 1.78e−15, integer counts matched, and it projected about 31 seconds for census plus empty rebuild. The rehash mutations exercise semantic relations rather than digest checks. The full audit and rebuild ran after this pilot; the initial empty-rebuild comparison encountered a JSON integer-key/string-key representation mismatch and was corrected by normalizing JSON types before a successful complete replay. No scientific value was changed. These ordering and implementation qualifications limit the procedural claim; they do not turn the observed rows into fresh blind evidence.

## What the eight plans cannot establish

The empirical distribution placing mass 1/8 on each observed group and a distribution assigning almost all mass to an unobserved value while retaining positive mass at each observed row can both produce these same finite observations, yet have very different tails. Even fixing a mean does not fix tails: constant Z=mu and Bernoulli Z∈{{0,1}} with P(Z=1)=mu have the same mean and different variances and power. Likewise, an unknown-key population concentrated on the two used keys and another that gives those keys positive probability but assigns substantial mass to different keys are both compatible with these fixed-key observations. Neither eight rows nor conditional first moments identify fresh-K tail power or cross-key variability. H is a ratio of first-event and risk totals; Z/D first moments do not determine its joint numerator/denominator law or power. None of these calculations excludes a full source or cipher family, establishes SOURCE_REQUIRED, changes weights, grants recovery-gate credit, or justifies an owner-compute burst. No Eye replication was acquired.

Reproduction: run `instrument522.py pilot`, `instrument522.py census`, `instrument522.py rebuild`, then `deliver522.py` using the specified Python environment and the exact lane-2 inputs. Ignored bulk is enumerated by [MANIFEST.json](../results/duration_pilot_whole_group_sample_bounds_20261030/MANIFEST.json). Scientific equality of both replay outputs is checked after JSON normalization. The validation fixture is in [SEMANTIC_TEST.json](../results/duration_pilot_whole_group_sample_bounds_20261030/SEMANTIC_TEST.json). This is an analytical instrument and saved-row study, not a rerun of step 490.
'''
path=OUT.parent.parent/'notes/DURATION_PILOT_WHOLE_GROUP_SAMPLE_BOUNDS_20261030.md';path.write_text(report)
# Consume actual serialization, recompute all cross-field relations and exact report text.
def consume(obj,prose):
 rs=obj['records']; assert len(rs)==48 and len({(r['law'],r['family'],r['group']) for r in rs})==48
 for r in rs:
  assert r['language']==('en' if r['group']<4 else 'fi')
  assert r['Z']==r['early_hits']/144 and r['D']==(r['late_hits']-r['early_hits'])/144
  assert abs(r['expected_Z']-r['expected_early_hits']/144)<1e-15
 c=summarize(rs);assert c==obj['cells'];m=c['K0_natural']['balanced']['expected_Z']; assert obj['empirical_plan_mean']==m and obj['empirical_plan_gap']==m-4/144 and obj['bounds']==tables(m-4/144)
 assert prose==report
consume(read(OUT/'RESULT.json'),path.read_text())
fail=[]
for name in ('row','mean','n','stratum','report'):
 x=copy.deepcopy(R);p=report
 if name=='row':x['records'][0]['early_hits']+=1
 if name=='mean':x['empirical_plan_mean']+=.01
 if name=='n':x['bounds']['gaps'][3]['n']+=2
 if name=='stratum':x['records'][0]['language']='fi'
 if name=='report':p=p.replace('2164 independent','2165 independent')
 digest=hashlib.sha256((json.dumps(x,sort_keys=True)+p).encode()).hexdigest()
 try:consume(x,p)
 except AssertionError:fail.append({'mutation':name,'rehashed':digest,'semantic_consumer':'REJECTED'})
 else:raise RuntimeError(name)
(OUT/'ACTUAL_SEMANTIC_TEST.json').write_text(json.dumps({'status':'PASS','mutations':fail,'actual_table_490_match':True},indent=2)+'\n')
