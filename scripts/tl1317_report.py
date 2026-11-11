"""Compact TCLAYOUT closeout from sealed, independently audited receipts."""
from tl1317_common import *
def pair(row):
    g=row['grade'];return f"{g['readers']}/{g['names']}"
def make():
    clock('report_before')
    s=read(R/'STAGE1.json');audit=read(R/'AUDIT.json');assert audit['status']=='PASS'
    if s['status']!='FAIL_STOP':raise RuntimeError('Successful estimator requires the authorized warm-start pilot before closeout.')
    dump('NOT_RUN',dict(stage2='NOT_RUN_BY_STAGE1_STOP_RULE',stage3='NOT_RUN_NO_STAGE2_PASS',reason='No common cutoff reaches>=20readers and>=30names in>=3/4 plants.',fresh_cohort=False,owner_gate_credit=0,eye_run=False))
    selected=[]
    for i in range(4):
        rr=[r for r in s['rows'] if r['arm']=='whole' and r['plant']==i]
        best=max(rr,key=lambda r:r['objective']/r['edge_weight']-35/r['edges'])
        selected.append(dict(plant=i,cutoff=best['cutoff'],criterion=best['objective']/best['edge_weight']-35/best['edges'],grade=best['grade']))
    dump('SELECTED_CUTOFFS',dict(rows=selected,selection_uses_truth=False,rule='weighted_inlier_fraction -35/number_of_unique_relations; fixed in PROTOCOL'))
    Ts=[16,32,64,None];table=[];masks=[];nulls=[];noise=[]
    pass_counts=', '.join(str(v['passed'])+'/4 at '+str(v['cutoff'] or 'all') for v in s['passes_by_cutoff'])
    for T in Ts:
        label='all' if T is None else str(T)
        row=lambda arm,i:next(v for v in s['rows'] if v['arm']==arm and v['plant']==i and v['cutoff']==T)
        table.append('|'+label+'|'+'|'.join(pair(row('whole',i)) for i in range(4))+'|')
        masks.append('|'+label+'|'+'|'.join(', '.join(pair(row(arm,i)) for i in range(4)) for arm in ('mask0','mask1'))+'|')
        nulls.append(label+': '+', '.join(pair(row('shifted',i)) for i in range(4)))
        noise.append(label+': '+', '.join(f"{100*v['clean_fraction']:.1f}%" for v in s['true_relation_diagnostics'] if v['cutoff']==T))
    chance=s['chance_after_rotation'];baselines=s['baselines']
    fixed=', '.join(str(b['even_readers']['reader_marginal_max']) for b in baselines)
    selectedpairs=', '.join(f"P{r['plant']} {r['cutoff'] or 'all'}={r['grade']['readers']}/{r['grade']['names']}" for r in selected)
    whole=[r for r in s['rows'] if r['arm']=='whole'];best_r=max(r['grade']['readers'] for r in whole);best_n=max(r['grade']['names'] for r in whole)
    diag=read(R/'TRUE_CLOCK_OBJECTIVES.json')['rows']
    outrank=sum(v['selected_minus_true']>0 for v in diag)
    note=f'''# TCLAYOUT — step 1317, lane 2

**The robust early-clock estimator fails the layout threshold, so no warm-start rescue of step1313's 0/4 was tested.** Stage1 stops before solver calls. No new readable text appeared; Stage0 only replays supplied synthetic practice text. This is a development search/estimation failure, not a family exclusion or owner-gate result.

Stage 0: **4/4 exact known-key/native round trips, 4,108 characters**, with all nine messages re-encrypted exactly. All eight frozen 1313 source pins and the unchanged native source match. Saved supplied/unknown outputs reproduce **YES/NO**, **1027/191** forced-position hits and **27/3** readers after rotation. For zero-based time, the pull update is `D_next[u]=D[T_a(u)+1]`; an untouched emitted card obeys **N(g)−r(a)=t mod43**. Identity-move sign/offset checks pass at all 4,108 positions.

Estimator: normalized complex phase synchronization, Hungarian refinement from 13 deterministic starts, then single-worker CP-SAT weighted modular consensus (90 seconds whole text; 30 seconds masked/control). Card positions form a permutation; readers are distinct. Set reader 0 to zero and exclude position 42 from the bank, preserving the identity-letter rule. Weights are `max(1,round(1000 exp(−4t/43)))`; duplicate (glyph,letter,time) triples count once. Fitting uses supplied letters and ciphertext, with no answer coordinates or move tables. Estimates are sealed before grading. Counts below are **reader hits out of 27 / name hits out of 43**, under one shared rotation maximizing total hits; marginal maxima remain in STAGE1.

|Cutoff t<T|P0 EN|P1 EN|P2 FI|P3 FI|
|---|---|---|---|---|
{chr(10).join(table)}

No cutoff reaches 20 readers/30 names on 3/4 plants ({pass_counts}). The predeclared cutoff selection, using observations only, gives {selectedpairs}. The 1313 annealer remains unchanged; no new annealing calls were entered.

Correctness/controls: **4/4 identity-move controls containing every letter recover 27/27 readers and 43/43 names exactly**. Original prose uses only 23/23/21/20 letters: absent readers have no clock equation. The original-text identity precheck recovers all 23 observed readers and 43 names; its 23/27 result is retained. Full-coverage controls use uniform synthetic letters and are equation diagnostics, outside the no-double L1249 gate. Historical evenly spaced readers score {fixed} out of 27 at their marginal best rotation. Shifted-text control pairs: {'; '.join(nulls)}. Over 1,000 random layouts, *shared best-rotation* chance means are {chance['readers']['mean']:.2f} readers/{chance['names']['mean']:.2f} names (95th percentiles {chance['readers']['q95']:g}/{chance['names']['q95']:g}); choosing a rotation raises chance above the fixed-rotation expectation of roughly one each.

Two independent random 75% masks each expose **770/1027** letters; measurements only:

|T|Mask0: P0,P1,P2,P3 (readers/names)|Mask1: P0,P1,P2,P3|
|---|---|---|
{chr(10).join(masks)}

True-key diagnostic fraction of unique clock equations still correct: {'; '.join(noise)}. Low cutoffs have limited coverage; later observations accumulate sparse-move disturbances. Selected coordinates outscore true coordinates on the clock objective in {outrank}/16 cases; capped CP fits remain heuristic. Support, bounds and grades are in STAGE1/TRUE_CLOCK_OBJECTIVES. Stage 2 warm-start/control calls and Stage 3 75% solver/baseline calls are **not run by the Stage 1 stop rule**; 1313's pilot result remains 0/4, with zero new pilot calls. No fresh cohort or owner-gate credit.

|Date|Step|Solver|Family version|Known letters needed|Budget/status|
|---|---|---|---|---|---|
|2026-11-11|1317|Joint clock layout: phase/Hungarian/CP-SAT|L1249, A27,43cards, random unknown readers/names|Not established; whole1027 estimator fails3/4 threshold;75% measurement only|90s fit;1200s solver pilot not entered;≤2workers; no tracked-number improvement|

Start **2026-11-11T11:41:52Z**; disk **86.2 GiB**, launch floor 6 GiB. Independent audit replays **{audit['estimates']} estimates / {audit['independent_relation_replays']:,} weighted relations**; every child timed/reaped. Bulk/temp/cache only `generated/tl1317`; 1313 storage read only. No Eye access/fit, private fixture, restricted other-lane storage, installs, external posts/contact, game/accounts, other-process intervention or settings changes. Shared ledgers untouched. Receipts: `results/tclayout_1317_20261111/`; commands/hashes in BULK_MANIFEST; closeout time in CLOSEOUT.

NEXT: Test joint reader-and-move repair on fresh 43-card synthetic plants with card names supplied and exact disturbed-card path constraints.
'''
    (ROOT/'notes/TCLAYOUT_20261111.md').write_text(note)
    pending=f'''# Step1317 pending Tier1 rows

The joint clock estimator failed its required 20-reader/30-name threshold on all four historical synthetic plants, so the warm-start pilot was not entered and step 1313's 0/4 remains unchanged. Noiseless controls recover every coordinate when every letter is present, but sparse moves rapidly corrupt clock relations; no new readable text or owner-gate credit appeared.

|Date / Tier / ID|Hypothesis and test|Result and numerical line|
|---|---|---|
|2026-11-11 /Tier1 /1317-TCLAYOUT|Estimate reset card positions and unknown readers together from known-letter clock equations, T16/32/64/all; whole text, two75% masks and shifted alignment controls.|NOTHING for this estimator:{pass_counts}; best readers{best_r}/27 and best names{best_n}/43 (separate fits); noiseless4/4 exact; Stage2/3not run by stop rule. [Report](TCLAYOUT_20261111.md).|
|2026-11-11 /Tier1 /1317-CLOCK-CORRECTNESS|Derive sign/offset from1313 pull update and replay selected pass/fail.|PASS mechanics:4/4 key/native round trips /4108characters; saved supplied pass1027hits, unknown fail191hits/3readers;8historical pins preserved. No cipher SIGNAL.|

|Date|Step|Solver|Family version|Known letters needed|Budget/status|
|---|---|---|---|---|---|
|2026-11-11|1317|Joint clock layout phase/Hungarian/CP-SAT|L1249 A27 p43 unknown readers/names|Not established; all1027 fails layout threshold;75% measurement only|90s whole fit,30s controls;1200s pilot not entered; no tracked-number improvement|
'''
    (ROOT/'notes/pending/step1317_IDEAS_ROWS.md').write_text(pending)
    dump('CLOSEOUT',dict(utc=utc(),charged_awake_seconds=(dt.datetime.now(dt.timezone.utc)-START).total_seconds(),status='STAGE1_FAIL_STOP',stage0='PASS',stage1='FAIL_STOP',stage2='NOT_RUN_BY_STOP_RULE',stage3='NOT_RUN_BY_STOP_RULE',new_solver_pilots=0,prior_unknown_pilot='0/4',readable_new_text=False,owner_gate_credit=0,selected_cutoffs=selected,report_words=len(note.split()),no_other_lane_writes=True))
    checkpoint('report_complete')
if __name__=='__main__':make()
