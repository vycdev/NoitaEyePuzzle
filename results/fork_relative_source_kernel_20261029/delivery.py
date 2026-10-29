"""Export compact report, ledger, current brief and existing map-node evidence."""
from common import *
def fmt(x):return f'{x:.3f}'
def main():
    clock('Stage5 before report, ledger and map closeout')
    val=read('EXTERNAL_VALIDATION.json');held=read('HELDOUT_VALIDATION.json')['groups'];model=read('MODEL_FREEZE.json');audit=read('INDEPENDENT_AUDIT.json');mechanism=read('MECHANISM.json');cal=read('CALIBRATION.json');drift=read('DRIFT.json');fold=read('LEDGER_FOLD.json')
    repro=json.loads((GEN/'reproduction/REPRODUCTION.json').read_text());save('REPRODUCTION.json',repro)
    table=[]
    for c,z in val['cells'].items():
        s,e=z['S2'],z['E8'];p=z['cell_spec']
        table.append(f'|{c}|{p["e"]}/{p["L"]}/{p["d"]}|{s["observed"]["median"]:g}/{s["predicted"]["median"]:.3f}|{e["observed"]["median"]:.3f}/{e["predicted"]["median"]:.3f}|{e["median_error"]:+.3f}|'+('PASS' if z['both'] else 'fail')+'|')
    ht=[]
    for key in ['heldout','heldout:229','heldout:234','heldout:en','heldout:fi']:
        z=held[key];ht.append(f'|{key}|{z["n"]}|{z["S2"]["observed"]["median"]:g}/{z["S2"]["predicted"]["median"]:.3f}|{z["E8"]["observed"]["median"]:.3f}/{z["E8"]["predicted"]["median"]:.3f}|')
    drift_table=[]
    for stage in ['pilot','main']:
        for z in drift[stage]['summaries']:
            drift_table.append(f'|{stage}|{z["e"]}|{z["changed_windows"]}/{z["pair_windows"]}|'+ '/'.join(f'{100*x:+.3f}' for x in z['agreement_bin_delta_means'])+f'|{z["late_share_median_delta"]:+.6f}|')
    lines=[]
    for z in mechanism['S0']:
        if z['agree'] is None:lines.append(f'|{z["bin"][0]}–{z["bin"][1]}|{z["agreement_rate"]:.3f}|{z["j_pre_mean"]:.3f}|{z["F_mean"]:.3f}|{z["F_R_mean"]:.3f}|{36*z["return_rate"]:.3f}|')
    report=f'''# Fork-relative source kernel — October 29, 2026

**KERNEL FAIL: 9/28 external cells pass both frozen tolerances; 22/28 were required. No readable Eye text appeared or was sought.** Total-return prediction passes in26/28 cells, but the first-eight share E8 passes in only10/28. The source-only kernel transfers to held-out S0 groups and fails under the changed source laws. This completed binding stop prevents source inversion, the burst8 capability trial, fresh cells and the32-pair pilot. No source law, cipher exclusion, recovery credit or new cipher SIGNAL follows.

## Scope, timing and freeze

Owner/orchestrator step260, lane1, namespace260000000. Start **2026-10-29T19:02:06Z**; hard cap12,600 measured-awake seconds. UTC elapsed is conservatively charged as awake on the owner-described never-sleep Mac. [CLOCK](../results/fork_relative_source_kernel_20261029/CLOCK.jsonl) checks before and after every executed stage; scientific audit completed at392.502 seconds and clean regeneration at507.359 seconds. One serial worker and numerical pools1; the sandbox denied `nice +10`, so work remained serial without settings changes.

Exact synthetic inputs:239's32 TB3-S0 study packets, saved in229's packet stream in this clone;234's256 TB3 packets in lane8, read-only;252's28x16 main candidates and five L12 drift contrasts in its corrected pilot/main streams. [INPUTS](../results/fork_relative_source_kernel_20261029/INPUTS.json) checks full generated/path suffixes against producer manifests and pins sizes/SHA256. No books or additional research datasets were needed. Only supplied published Eye scalars were permitted; no Eye arrays, hashes or key fits occurred. No step256 output content was opened, hashed or used. An initial nonrecursive filename inventory of lane8's results directory was broader than necessary; subsequent research reads used exact named paths. No private fixture, historical Eye answer, game/save/login, installation/download, external research post/contact, unrelated-process action, power/event logs, settings or other-clone write occurred. All bulk/temp/cache writes stay under this task's ignored generated directory. AGENTS.md and the98%-plus-certified-equivalence recovery gate are unchanged.

[PROTOCOL](../results/fork_relative_source_kernel_20261029/PROTOCOL.json), SHA256 `{sha((OUT/'PROTOCOL.json').read_bytes())}`, precedes fitting. Within each study/language stratum, groups are hash-ordered using namespace260; the first half trains and the rest is held out. All36 pairs and their positions remain in their source/key group. The split is144/144 groups,72/72 EN/FI in each half, with no identical physical key or plaintext across halves. These are saved, previously studied data; historical aggregates were exposed. The28-cell test is prospective to this fit and forecast seal, not a technically blind new draw.

## Kernel and clocks

Let d be a pair's first plaintext divergence. Reset and injective keyed readers make it the ciphertext divergence as well. Only0<d<end contributes; lag ell=t−d is1–32. j_pre counts disagreements at d..t−1, including the fork. j_current additionally includes the current mismatch. At an agreeing position gap is time since the last earlier disagreement; at a mismatch gap=0. Every opportunity exports these values, agreement, global fixed count F, fixed reader-bank count F_R and return indicator. F_R counts fixed sites among the27/30 keyed reader sites. Both F and F_R are diagnostics and never enter the predictor.

With logistic function sigma, the frozen six-parameter kernel is:

`h(disagree)=sigma(b_diff)`

`h(agree)=q+(1-q)*sigma(b_early-exp(b_decay)*(j_pre-1)+b_gap*log1p(gap)+b_lag*log(ell))`, with `q=sigma(b_samefloor)`.

One deterministic bounded maximum-likelihood fit uses165,888 training opportunities, fixed weak ridge and no model menu, restart selection or refit. The fitted coefficients are `{', '.join(f'{x:.6f}' for x in model['coefficients'])}` in protocol order. Disagree/agree floors are{model['effective']['disagree_floor']:.6f}/{model['effective']['agree_floor']:.6f}; per-disagreement decay is{model['effective']['disagreement_decay']:.6f}. [MODEL_FREEZE](../results/fork_relative_source_kernel_20261029/MODEL_FREEZE.json) records the fit. The public forecast API accepts only plaintext and these coefficients, with no key, state, reader, ciphertext or saved scalar input.

Per-packet S2 and bins sum hazards; E8 is first-eight expected mass divided by total expected mass. Cell forecasts are medians across16 packet expectations. A ratio of expectations need not equal the median or expectation of a dependent random ratio. This approximation is part of the frozen tested forecast, not a post-failure adjustment. All448 external forecasts and the model were [sealed](../results/fork_relative_source_kernel_20261029/PREDICTION_SEAL.json) before external outcome aggregation. No later diagnostic changes the model.

## Held-out S0 and external validation

Observed/predicted medians:

|S0 held-out stratum|Groups|S2|E8|
|---|---:|---|---|
{chr(10).join(ht)}

All five reported S0 aggregate comparisons meet both numerical tolerances. These overlapping summaries are not five independent replications. [HELDOUT_VALIDATION](../results/fork_relative_source_kernel_20261029/HELDOUT_VALIDATION.json) includes packet error distributions and mean absolute errors.

Binding external rule: median S2 within±20% **and** median E8 within±.05 in at least22/28 cells. The following includes every valid252 main cell, with no dropped misses. e/L/d denote mask occupancy, run length and body-relative drift; IDs24/25 were uninstantiable historical definitions and are outside the28-cell denominator. [CSV](../results/fork_relative_source_kernel_20261029/VALIDATION.csv) contains full precision.

|Cell|e/L/d|Observed/predicted S2|Observed/predicted E8|E8 error|Both|
|---|---|---|---|---|---|
{chr(10).join(table)}

**9/28 both;26/28 S2;10/28 E8.** E8 is overpredicted in all28 cells. The worst total miss is cell26,24.483 predicted versus18 observed (+36.0%); cell23 also exceeds the20% tolerance. E8 error reaches+.115 in cell18 (.424 versus.308). It is not enough to capture total mass while putting it at the wrong lags.

The conditional transfer error is visible before packet median aggregation: among agreeing positions with j_pre=2, held-out S0 observed/predicted hazards are.225/.236, but the external cells give.370/.239. Their mean fixed reader fractions are similar (.207 versus.209). At j_pre=3 the external observed/predicted hazards are.069/.119, and at j_pre>=9 they are.0238/.0168. These are dependent, pooled post-gate diagnostics, not extra tests. They show that disagreement count, gap and lag alone do not transport this conditional law across the source intervention. Reader-letter orientation, ordered action history and packet-level dependence are possible missing variables; no particular explanation is established or refitted here. See [CALIBRATION](../results/fork_relative_source_kernel_20261029/CALIBRATION.json).

## What conjugation does and does not preserve

The working hypothesis is only partly correct. Agreeing actions conjugate the discrepancy and preserve **global** F in every checked step. They need not preserve F_R:66,627/177,332 agreeing S0 steps (37.57%) and90,714/225,689 external steps (40.19%) change it. One saved witness keeps F=45 while F_R changes13→11. A disagreeing witness gains F1→2 while F_R falls1→0. In the external cells138,645/290,407 disagreements lower F,66,792 raise it and84,970 leave it unchanged. Thus disagreements are not a monotonically destructive counter, and global conjugacy does not freeze reader relevance.

Combined S0 diagnostics, with return rate multiplied by36 to express mean returns per lag per packet:

|Lag bin|Agreement fraction|Mean prior disagreements|Global F|Reader-bank F_R|Returns per lag|
|---|---:|---:|---:|---:|---:|
{chr(10).join(lines)}

The drop from mean F20.680 to1.715 is reproduced, while source agreement itself rises and then falls over these fork-relative bins. F_R/A is an orientation average over reader sites, not a guaranteed hazard for the next actual natural letter. The supplied-key deterministic equality identity remains a replay identity and is not substituted for the failed forecast.

## Direct answer to252's zero drift response

The intervention changed body-relative masks, but usually did not change the fork-relative32-position pair windows. Only58/720 pilot windows and289/2880 main windows differ across the five L12 drift contrasts. All pilot first-four agreement fractions are exactly unchanged. Mean pilot late agreement changes by only **+0.573 percentage points** across e levels; the effect is inconsistent in sign. Main mean late agreement changes by+0.499 percentage points. Sixteen of20 pilot packet pairs retain identical return-bin vectors; all five pilot median late-share contrasts remain exactly zero.

Agreement differences below are negative drift minus zero drift, in **percentage points** for lags1–4/5–8/9–16/17–32. The final column is the packet-median late-share difference:

|Cohort|e|Changed pair windows|Agreement-bin changes (pp)|Late-share change|
|---|---:|---|---|---:|
{chr(10).join(drift_table)}

Even at e=.7 in the main cohort, cumulative disagreements through lag32 fall by only.352 per pair on average. The pilot's early disagreement burst was almost untouched, and it did not create sustained late agreement. This directly explains why the earlier control could fail despite many changes elsewhere in the bodies; it does not prove that every source drift intervention is powerless. [DRIFT](../results/fork_relative_source_kernel_20261029/DRIFT.json) retains per-packet histories, gap differences and exact return bins.

## Conditional stages and verdict

|Stage|Status|What is available|
|---|---|---|
|1 Kernel|KERNEL FAIL|9/28 external validation; held-out and physical diagnostics complete.|
|2 Inversion / realizability|NOT_RUN under previous-stage gate|No defensible minimum burst length or late agreement level can be inferred from this failed kernel. No claim that all source laws are infeasible.|
|3 Burst8 capability|NOT_RUN under previous-stage gate|No8-pair magnitude result. The direction was predeclared downward E8; planned main n32 has attainable exact sign floor2^-32≈2.33e-10<.01, but this arithmetic is not a capability pass.|
|4 Fresh cells / binding pilot|NOT_RUN under previous-stage gate|0 laws,0 fresh packets, no S2/E8/b/C6/floor/doubles/repeat-map/X² cell table or32-pair pilot. Unrun outcomes are unavailable, not zero successes.|
|5 Ledger / publication|Completed scientific record|Pending handoffs folded with caveats; map, artifact checks and Git delivery recorded separately.|

The task states that stages are gated on the previous stage; the failed Stage1 criterion is the precise scientific stop. The predeclared later family and source plausibility bands remain in PROTOCOL but were not evaluated: repeat positions290–436, classes89–133 (±20% rounded outward around363/111), plaintext X²/N.3–3 as a broad natural-language guard, not an unknown Eye plaintext statistic. No physical packet was drawn. **Verdict: KERNEL FAIL**, not INFEASIBLE BY KERNEL and not a source/cipher family exclusion.

## Audit, reproduction and ledger

All736 saved packets replay byte-exactly and independently scatter-decode across755,872 characters;847,872 fork clocks and hazard sums independently agree. Every action table is a permutation and satisfies the universal no-double condition; all packets have zero doubles. The independent summation discrepancy is at most{audit['max_independent_float_sum_error']:.3g}. The first supplemental audit used bit equality for Python3.12 compensated summation versus NumPy-scalar summation, saw1.95e-14, and corrected only that audit tolerance to1e-10; all model/protocol/forecast seals stayed unchanged. [INDEPENDENT_AUDIT](../results/fork_relative_source_kernel_20261029/INDEPENDENT_AUDIT.json) and [PRECHECK](../results/fork_relative_source_kernel_20261029/PRECHECK.json) include independent clocks, derivative checks and scope.

Clean regeneration reproduces all model coefficients, opportunity streams, packet forecasts,28-cell results, drift tables and verdict exactly. [REPRODUCTION](../results/fork_relative_source_kernel_20261029/REPRODUCTION.json), [REPRODUCE](../results/fork_relative_source_kernel_20261029/REPRODUCE.md) and the generated manifest preserve the command and bulk hashes. No helper remains running.

Lane1 integrated **{len(fold['entries'])} pending handoffs /{fold['new_rows']} new rows**, preserving original limitations and unsuccessful or incomplete stages, including the SG4 NONE decision and unfinished long-return preparation. Full text and content hashes remain in [LEDGER_FOLD](../results/fork_relative_source_kernel_20261029/LEDGER_FOLD.json). No new Completed section is added to AGENTS.md.

NEXT: Validate a source-only return kernel that accounts for reader-letter orientation and ordered fork history on untouched source/key groups before attempting source inversion.
'''
    (ROOT/'notes/FORK_RELATIVE_SOURCE_KERNEL_20261029.md').write_text(report)
    ledger=ROOT/'notes/IDEAS.md';old=ledger.read_text()
    summary='\n'.join([
        'On October 29, 2026, we tested whether the timing of shared text after a split predicts later repeated symbols in the leading deck model.',
        'The frozen prediction passed both checks in only nine of twenty-eight source settings, so the required gate failed.',
        'The earlier drift experiment changed few of the relevant pair windows and left its early agreement almost untouched.',
        'All saved artificial messages passed physical replay and the calculation reproduced exactly, while eight pending handoffs retained their original caveats in the ledger.',
        'No readable Eye text appeared, and a better validated prediction of reader paths is needed before testing new source laws.'
    ])
    section='''## Fork-relative source kernel step260 — October 29, 2026

Synthetic Tier1; **KERNEL FAIL**, no Eye read/hash/fit or recovery credit. [Report](FORK_RELATIVE_SOURCE_KERNEL_20261029.md), [all28 cells](../results/fork_relative_source_kernel_20261029/VALIDATION.csv), [decision](../results/fork_relative_source_kernel_20261029/DECISION.json).

| Date / tier / ID | Hypothesis / expected observation | Test | Result / numerical line | Limit |
|---|---|---|---|---|
|2026-10-29 / Tier1 / S2-260-source-kernel|Agreement, cumulative disagreements and last-disagreement gap forecast return timing across source laws.|Frozen6-parameter source-only fit on144 groups,144 held out; seal then28x16 saved252 cells.|NOTHING /KERNEL FAIL9/28 both tolerances versus22 required; S2 26/28, E8 10/28; all28 E8 predictions high.|S0 held-out medians pass; saved external aggregates were historically exposed; no refit, source inversion, capability or fresh draw.|
|2026-10-29 / Tier1 / S2-260-conjugation|Agreeing actions preserve useful fixed reader paths while disagreements monotonically destroy them.|736 synthetic physical packets; global and reader-bank fixed-count transitions.|UNCLEAR /global F preserved on403,021 agreeing steps; reader F changes37.57% S0/40.19% external;66,792/290,407 external disagreements increase global F.|Conjugacy preserves global cycle structure, not reader relevance; no general monotone disagreement law.|
|2026-10-29 / Tier1 / S2-260-drift-clock|252 negative drift produces a post-fork disagreement burst then sustained agreement.|Five L12 contrasts on4 pilot and16 main groups each; exact fork histories and return-bin recount.|NOTHING /only58/720 pilot and289/2880 main pair windows change; pilot first-four agreement unchanged; mean late agreement+0.573pp; five median late-share responses0.|Body-relative masks changed elsewhere; this is a weak relevant-window manipulation, not a refutation of every source intervention.|
|2026-10-29 / Tier1 / S2-260-audit|The failed forecast is reproducible with exact physical and source-clock accounting.|736 packets /755,872 characters /847,872 opportunities; independent clocks, no-double legality, clean regeneration.|NOTHING /all checks pass, maximum independent sum difference2.31e-13; all coefficients, opportunity streams, forecasts and verdict reproduce.|Numerical/physical validity does not validate the statistical kernel or earn recovery-gate credit.|

'''
    if '## Fork-relative source kernel step260' not in old:ledger.write_text(summary+'\n\n'+section+old.split('\n\n',1)[1])
    mp=ROOT/'data/research-map.json';data=json.loads(mp.read_text());node=next(n for n in data['nodes'] if n['id']=='fingerprint-catalogue')
    marker=' Step260:'
    if marker not in node['observed']:
        node['observed']+=' Step260: source-only6-parameter fork-history kernel fits144 S0 groups and validates144 held-out S0 groups, then passes only9/28 changed-source cells (S2 26/28,E8 10/28; required22). Global conjugation preserves F but reader-bank F changes37.57%/40.19% of agreeing steps; disagreements can gain fixed sites. Drift changes58/720 pilot pair windows, early agreement unchanged, mean late agreement+.573pp. KERNEL FAIL stops inversion/capability/fresh draws;736 saved packets replay and exact regeneration passes.'
        node['limits']+=' Step260 is a prospective-to-fit test on saved historically exposed aggregates, not a blind new cohort. Cell and pair dependence is retained; expected hazards and dependent-ratio medians differ. Failure rejects this small forecasting model, not all fork-relative sources or TB3. No Eye fit, decryption, family exclusion or recovery credit.'
    node['next']='Validate a source-only return kernel with reader-letter orientation and ordered fork history on untouched synthetic source/key groups before any source inversion.'
    evidence=[('notes/FORK_RELATIVE_SOURCE_KERNEL_20261029.md','Step260 frozen kernel9/28 failure and binding stops'),('results/fork_relative_source_kernel_20261029/VALIDATION.csv','Step260 all28 external cells'),('results/fork_relative_source_kernel_20261029/INDEPENDENT_AUDIT.json','Step260 physical/source-clock checks'),('results/fork_relative_source_kernel_20261029/DRIFT.json','Step260 fork-relative drift diagnosis'),('results/fork_relative_source_kernel_20261029/LEDGER_FOLD.json','Step260 pending-handoff hashes and preserved caveats')]
    known={e['path'] for e in node['evidence']}
    for target,label in evidence:
        if target not in known:node['evidence'].append(dict(path=target,label=label));known.add(target)
    mp.write_text(json.dumps(data,indent=2,ensure_ascii=False)+'\n')
    (ROOT/'README.md').write_text(f'''# Noita Eye Messages

**Unsolved; no readable Eye text or key recovered.** [Step260](notes/FORK_RELATIVE_SOURCE_KERNEL_20261029.md) tested a frozen source-only model of return timing after a shared-text fork. It passed both prediction tolerances in **9/28** changed-source cells, below22 required: total returns passed26/28, early share10/28. Verdict: **KERNEL FAIL**; the gated source inversion, capability trial and fresh tests did not run.

The earlier drift control changed only58/720 relevant pilot pair windows and left first-four agreement unchanged. All736 saved synthetic packets physically replayed, and the full calculation reproduced exactly. No Eye input or key fitting occurred.

Lane1 folded{len(fold['entries'])} pending handoffs /{fold['new_rows']} research rows with their caveats and stops preserved in the [ledger](notes/IDEAS.md), [fold receipt](results/fork_relative_source_kernel_20261029/LEDGER_FOLD.json) and [research map](research-map.html). The owner's [98% plus certified-equivalence recovery gate](AGENTS.md) remains unchanged and unpassed. Generated bulk is ignored with SHA256/size manifests.

Build the map with `python scripts/build_research_map.py` and check it with `node tests/test_research_map.cjs`.
''')
    save('CODE_PINS.json',dict(utc=dt.datetime.now(dt.timezone.utc).isoformat(),qualification='Final implementation pins; protocol/model/forecast had their own earlier seals. Supplemental audit tolerance correction is disclosed in INDEPENDENT_AUDIT.',files=[pin(p) for p in sorted(OUT.glob('*.py'))]))
    save('GENERATED_MANIFEST.json',dict(status='SEALED',files=[pin(p) for p in sorted(GEN.rglob('*')) if p.is_file()],regenerate='See REPRODUCE.md; no new synthetic draws; exact saved input pins in INPUTS.json.'))
    clock('Stage5 report, ledger and map closeout checkpoint')
if __name__=='__main__':main()
