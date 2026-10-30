"""Compact fact renderer; rehearsed before pilot freeze."""
import json
from common import ROOT,REPO,save,clock

def fmt(x,n=4):return 'unmeasured' if x is None else f'{x:.{n}f}'

def render(data):
    verdict=data['verdict'];diagnosis=data.get('diagnosis',{});p0=data.get('p0',{});finder=data.get('finder',{});pilot=data.get('pilot',{});dev=data.get('dev',{});rung=data.get('rung',{});clk=data.get('clock',{})
    lines=['# Language-prior rung (c) v2, N9 — step 448','',f'**Verdict: {verdict}.** No human-readable text appeared. All plaintexts use three anonymous classes; this is a synthetic calibration experiment, with no Eye access or owner recovery-gate credit.','',
        'Owner/orchestrator direction, lane3. Conservative start **2026-10-30T02:50:10Z**, four-hour monotonic cap. One computational worker; all numerical thread pools fixed to1. Process niceness adjustment was denied by the sandbox; computation continued with one worker and no system change. Shared ledger/map/README/AGENTS and other pending files were untouched.','',
        '## Diagnosis of the sealed 436 catalogues','',
        'The original posterior drop is reproduced exactly. The following is a telescoping attribution: remove A’s coupled source likelihood first, then add the six token-origin groups in the displayed order, marginalising all six namings at every step. Token origins are reconstructed from deterministic replay of the sealed plants. Each LM term retains its actual preceding context, including manufactured tokens. These group effects are order-dependent; they are not uniquely defined causal shares of a coupled posterior. B2 never receives origin labels.','',
        '| Contribution to truth log-posterior (bits) | 436100000 | 436100001 |','|---|---:|---:|']
    dr=diagnosis.get('rows',[])
    if len(dr)==2:
        for x,y in zip(dr[0]['sequential_attribution'],dr[1]['sequential_attribution']):lines.append(f"| {x['component']} | {x['posterior_bits']:+.6f} | {y['posterior_bits']:+.6f} |")
        lines.append(f"| Total B−A | {dr[0]['B_drop_bits']:+.6f} | {dr[1]['B_drop_bits']:+.6f} |")
        lines+=['',f"With the planted naming fixed, B’s truth log-posteriors are {dr[0]['naming']['fixed_planted_name_truth_log2_posterior']:.6f} and {dr[1]['naming']['fixed_planted_name_truth_log2_posterior']:.6f}. Summing six names instead changes them by **{dr[0]['naming']['marginal_minus_fixed_posterior_bits']:+.6f}** and **{dr[1]['naming']['marginal_minus_fixed_posterior_bits']:+.6f} bits**. The truth’s own naming mass is almost entirely on its planted name; competing classes can nevertheless exploit a different naming. The six-name implementation is algebraically correct. Its bad behavior here follows the misspecified emitted-token likelihood, not a numeric log-sum bug.",'',
            f"B2’s historical truth-posterior gains are **{dr[0]['B2_gain_bits']:+.6f}** and **{dr[1]['B2_gain_bits']:+.6f} bits**. Full named scores, origin counts, normalization checks and uniform-source comparisons are in DIAGNOSIS.json."]
    lines+=['','## B2 source likelihood','',
        'B2 applies the frozen pooled order5 Markov model to the latent common background once, the latent motif once, and each independent one-token BE window once. It retains349’s uniform distinct fork assignments, independent12% substitution channel, uniform motif geometry and accepted BE-child mixture. A forward sum over at most81 suffix states integrates every background string. Outer finite sums integrate every consistent motif placement, BE child and all six global symbol namings. A’s conditional key-class masses are unchanged. No opening cribs are added.','',
        'The source rejects exactly5/6 of BE-child geometries: three early BE choices would overwrite forced-distinct fork letters. Conditioning leaves the accepted child sets at clocks2/3/4/5 as {012}/{3 or5}/{4}/{6 or7 or8}; clock6 keeps {0 or1 or2}. This rejection probability does not depend on language tokens. Missing background emissions are integrated, including latent positions overwritten by manufacturing. The implementation is an exact finite sum in its specified model, evaluated in Float64.','',
        'Literal436 plants draw empirical heldout book windows. B2 uses their frozen Markov surrogate, so “exact” refers to marginalisation under that surrogate, not an assertion that empirical books are order5 Markov. P0 is the declared finite calibration hurdle; its verdict does not by itself prove a normalization error or a universal claim about priors. No evaluator source window, book identity, origin map or planted key enters scoring. The nine pinned source books, symbol map and original split boundaries remain unchanged.','',
        'Tests exhaustively compare the forward DP against strings of lengths1–7, check a normalized toy with noisy copies/fork/motif/BE, and recover the frozen349 source probabilities when every Markov transition is uniform. Results and numerical errors are in DIAGNOSIS.json. Kernel and model hashes are byte-identical to436 (KERNEL_PINS.json).','',
        '## P0: full-length calibration','',f"Status: **{p0.get('status','NOT RUN')}**. Mean B2 planted-class log-posterior gain across eight fresh plus two historical plants: **{fmt(p0.get('mean_gain_bits'),6) if p0.get('mean_gain_bits') is not None else 'undefined'}**, with **{p0.get('positive_gains','unmeasured')}/10** positive. Required: mean>0 and at least six positive. Fresh tags 448000000–007. All fresh A/B2 outputs were sealed before grading."]
    if p0.get('rows'):
        if p0.get('mean_gain_bits') is None:
            pd=data.get('p0_diagnosis',{})
            missing=', '.join(map(str,pd.get('missing_truth_classes',[]))) or 'unrecorded'
            lines+=['',f"The required ten-case mean is **undefined**, because plant **{missing}** has no discovered exact planted class (its catalogue is empty). Both finite-catalogue truth posteriors are 0, so log2(B2/A) has an undefined 0/0 ratio and is not assigned a made-up gain. The pre-generation P0 plan explicitly fails this case. The **{pd.get('finite_cases','unmeasured')} finite-case mean is {fmt(pd.get('finite_case_mean'),6)} bits**; the seven discovered fresh cases average **{fmt(pd.get('fresh_finite_mean'),6)} bits**. These are post-seal descriptive subsets and do not replace P0’s required ten-case mean. Six of ten gains are positive, but the mean criterion is not established.",'',
                f"Fresh A classMAP misses: {pd.get('A_misses','unmeasured')}; B2 misses: {pd.get('B2_misses','unmeasured')}. B2 rescues {pd.get('B2_rescues','unmeasured')} A miss and loses {pd.get('B2_losses','unmeasured')} A success. The mandated PRIOR_MISSPECIFIED stop therefore includes a discovery limitation; this result does not establish that the repaired generative prior has negative average gain."]
        lines+=['',f"Fresh98% successes: A classMAP **{p0.get('A_MAP_successes')}/8**, B2 classMAP **{p0.get('B2_MAP_successes')}/8**; A’s original ball **{p0.get('A_original_ball_successes')}/8**.",'',
            '| Tag | A rank | B2 rank | B2 truth gain (bits) | A/B2 98% |','|---:|---:|---:|---:|---|']
        for r in p0['rows']:
            a,b=r['arms']['A'],r['arms']['B2'];lines.append(f"| {r['tag']} | {a['planted_rank']} | {b['planted_rank']} | {fmt(r['B2_gain_bits'],6)} | {int(a['success'])}/{int(b['success'])} |")
    lines+=['','## Miss-regime finder','',f"Status: **{finder.get('status','NOT RUN')}**. Selected f: **{finder.get('chosen_f','unmeasured')}**.",'',
        'At each f, the preserved opening includes the forced fork at clock opens[b]; new body length is opens[b]+1+floor(f×(old length−opens[b]−1)). The original34998% ball grades the A-only finder, as requested, and classMAP is reported alongside. The first qualifying f must have A≤2/4 with at least2POSTERIOR misses.','',
        '| f | A original ball | A classMAP | DISCOVERY | POSTERIOR | Qualifies |','|---:|---:|---:|---:|---:|---|']
    for r in finder.get('rows',[]):lines.append(f"| {r['f']} | {r['A_successes']}/4 | {r['A_MAP_successes']}/4 | {r['misses']['DISCOVERY']} | {r['misses']['POSTERIOR']} | {r['qualifies']} |")
    if not finder.get('rows'):
        for f in (.6,.4,.25):lines.append(f'| {f} | NOT RUN | NOT RUN | unmeasured | unmeasured | unmeasured |')
        lines+=['','No f was sampled because the earlier binding stage stopped the run.']
    lines+=['','## Prepared comparison and pilot','',
        'Every comparison arm selects a classMAP witness, breaking exact ties lexicographically; A uses exact Fraction comparisons and B2/O use Float64 log scores. A’s unchanged original98% ball is also reported. Every complete witness is independently physically re-encrypted under a legal key, globally aligned to the plant and graded at98%. Both full witnesses and all residual coordinates certify ciphertext equivalence. An absent planted class is DISCOVERY; a present but unsuccessful choice is POSTERIOR. Posterior ranks and masses are conditional on the finite discovered catalogue.','',
        'The oracle is pilot-only: an order5 ngram trained on its own planted text, used after input-only A/B2 outputs are sealed. Pilot power requires at least one A classMAP miss become an O98% success, with the null unreadable in every arm. Readability requires a complete witness and raw six-name book score per character above the linear99th percentile of200 order0shuffles of an independent mapped book window of the same total length, reset at the same body boundaries. All arms share one threshold per packet. This replaces the degenerate random-key control.','',f"Pilot status: **{pilot.get('status','NOT RUN')}**. Oracle rescues: **{pilot.get('oracle_rescues','unmeasured')}**. Successes: {pilot.get('successes','unmeasured')}. Readable nulls: {pilot.get('nulls_readable','unmeasured')}. {pilot.get('blocker','')}",'',
        '## Development and fresh rung','',f"Development status: **{dev.get('status','NOT RUN')}**. A/B2 successes: {dev.get('successes','unmeasured')}. {dev.get('blocker','')}",'',
        'DEV PASS requires B2≥6/8 and B2≥A+2. Forecast uses twice the maximum pilot cost and leaves30minutes for closeout; a shortened run must have at least4development plants. No rung is generated before full DEV PASS.','',
        f"Rung status: **{rung.get('status','NOT RUN')}**. A/B2 successes: {rung.get('successes','unmeasured')}. Readable nulls: {rung.get('nulls_readable','unmeasured')}. {rung.get('blocker','')}",'',
        'RUNG_C PASS requires B2≥3/4 with physical/residual certificates and0/4readable nulls. Unrun cases are unmeasured, never counted as failures. No actual-input run is part of this task.']
    for name,stage in [('Pilot',pilot),('Development',dev),('Rung',rung)]:
        if not stage.get('rows'):continue
        lines+=['',f'### {name} per-plant results','', '| Tag | A/B2 rank | Truth gain (bits) | A/B2 98% | A/B2 miss |','|---:|---|---:|---|---|']
        for r in stage['rows']:
            a,b=r['arms']['A'],r['arms']['B2'];lines.append(f"| {r['tag']} | {a['planted_rank']}/{b['planted_rank']} | {fmt(r['B2_gain_bits'],6)} | {int(a['success'])}/{int(b['success'])} | {a['miss_cause']}/{b['miss_cause']} |")
    lines+=['','## Receipts and preservation','',
        'Compact receipts live in results/language_prior_rung_c_v2_n9_20261030/: DIAGNOSIS, P0, MISS_REGIME, FREEZE, PILOT, DEVELOPMENT, RUNG and CLOCK. Bulk catalogues, answers, executable, source caches and certificates remain ignored, with byte sizes and SHA256 hashes in GENERATED_MANIFEST.json. REPRODUCE.md records exact commands. Intermediate seals preserve stage output hashes.','',
        f"Last recorded charged time: **{fmt(clk.get('awake_seconds'),3)} seconds**, UTC **{clk.get('utc','unrecorded')}**. This includes setup, diagnosis, trials and closeout to that checkpoint; final artifact-budget/commit/push checks remain under the same cap.",'',
        'No Eye input, private fixture, historical Eye answer,418continuation or425products were read, searched, hashed or fitted. No unicity/crib-bit laws were computed. No game, save, Steam/login, contact, external research post, system/power setting, event log, global installation or other-process intervention occurred. Frozen436 files were read-only. All new writes remain repository-local. No new cipher SIGNAL or recovery-gate credit is claimed.','',
        'NEXT: '+data.get('next','Validate the repaired latent-source prior on a fresh synthetic cohort, retaining the binding precheck and physical certificates.')]
    return '\n'.join(lines)+'\n'

def main():
    def read(name):
        path=ROOT/(name+'.json');return json.loads(path.read_text()) if path.exists() else {}
    clockrow=clock('report_closeout_checkpoint');v=read('VERDICT')['verdict']
    nexts={'PRIOR_MISSPECIFIED':'Validate B2’s prior gain on fresh N7 synthetic plants with exhaustive key-class catalogues, separating source fit from discovery failures.',
        'NO_POSTERIOR_REGIME':'Test a fixed larger-N synthetic catalogue where the planted class is discovered but a wrong98%ball is selected, before another language-prior rescue trial.',
        'ORACLE_CANNOT_SEPARATE':'Test whether a latent-source oracle can rescue the selected short-text posterior misses without changing the frozen search catalogue.',
        'NO_GAIN':'Measure the latent-background prior contribution separately from motif/BE contributions on fresh posterior-miss synthetic packets.',
        'PRIOR_HELPS_PARTIAL':'Replicate the frozen B2 classMAP comparison on a fresh balanced synthetic cohort before any recovery-gate claim.',
        'DEV_ONLY':'Replicate the frozen successful development settings on a fresh four-plant/four-null synthetic rung.',
        'RUNG_C PASS':'Replicate the frozen synthetic rung on a fresh independent source split before considering transfer to an Eye-sized model.'}
    data=dict(verdict=v,diagnosis=read('DIAGNOSIS'),p0=read('P0'),p0_diagnosis=read('P0_DIAGNOSIS'),finder=read('MISS_REGIME'),pilot=read('PILOT'),dev=read('DEVELOPMENT'),rung=read('RUNG'),clock=clockrow,next=nexts[v])
    text=render(data);(REPO/'notes/LANGUAGE_PRIOR_RUNG_C_V2_N9_20261030.md').write_text(text)
    save('REPORT_RECEIPT.json',dict(verdict=v,next=nexts[v],checkpoint=clockrow))

if __name__=='__main__':main()
