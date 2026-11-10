"""Stage1 failure closeout, compact report, ledger and existing map node."""
from sy1273_common import *

def main():
    clock('stage4_closeout');g=read(R/'GRADE1273.json')
    assert not g['gate_62_of_83_both'], 'PASS_REQUIRES_STAGE2_NOT_EARLY_CLOSE'
    assert read(R/'REPLAY1273.json')['status']=='PASS'
    plants=[r for r in g['rows'] if r['type']=='plant'];controls=[r for r in g['rows'] if r['type']!='plant']
    anatomy=read(R/'ANATOMY1273.json')['rows']
    a=read(R/'ALGEBRA1273.json');untouched=sum(r['untouched'] for r in a['rows'])
    table='|Input|Names /83, best rotation|Consensus /1027|Planted score|CP upper bound|\n|---|---:|---:|---:|---:|\n'
    for r in g['rows']:
        table+=f"|{r['language']} {r['type']}|{r['names_correct_up_to_rotation']}|{r['score']}|{r['planted_score']}|{r['upper_bound']:.0f}|\n"
    bands='|Depth|EN untouched / all|FI untouched / all|EN fit count; equation purity|FI fit count; equation purity|\n|---|---:|---:|---:|---:|\n'
    for k in sorted(plants[0]['bands'],key=lambda z:int(z.split('-')[0])):
        en,fi=[r['bands'][k] for r in plants]
        ak=k.replace('999','135');ae,af=[r['bands'][ak] for r in anatomy]
        bands+=f"|{ak}|{en['untouched']}/{en['observations']}|{fi['untouched']}/{fi['observations']}|{en['fitted_agrees']}; {ae['selected_equation_purity']:.1%}|{fi['fitted_agrees']}; {af['selected_equation_purity']:.1%}|\n"
    tracked='|2026-11-10|1273|Exact modular consensus → gated names hand-off|1249 TC/K0, names unknown, k26 diagnostic|1,027 supplied; no lower rung established|120s inclusive/consensus case; one worker; later600s paths not eligible|'
    next_task='Test reset-weighted consensus with the fixed reader-bank offsets enforced, against copied-prefix free-move controls, before another names-unknown hand-off.'
    text=f'''# TCSYNC — step1273, lane1

**Exact modular consensus fails the required name gate: {plants[0]['names_correct_up_to_rotation']}/83 EN and {plants[1]['names_correct_up_to_rotation']}/83 FI, versus 62/83 required on both.** No fresh k8/k26 certificate attempt, cohort or W(5) is eligible. No readable unknown text appeared. All practice letters were supplied; no Eye input was read, hashed or fitted and no owner recovery-gate credit is earned.

The untouched-card equation holds in all {untouched:,} untouched observations across ten independent 83-card keys (10,270 characters). With glyph-to-card map q, it is `q[y]=reader[a]+t (mod83)`. Two disjoint swaps touch four cards, so the universal touched-support bound is **4t**, not 3t. All 830 rotations re-encrypt all nine bodies with shifted readers and conjugated moves. With the pinned fixed readers only j=0 replays in each case: rotation is not a symmetry of this law. All 83 alignments would need consideration at hand-off; the true offsets are the fixed bank up to gauge, while free offsets relax that structure.

1260 already assigned weighted zero-move path votes `exp(-4m/83)`, applied fixed-prefix anchors, Sinkhorn normalization and Hungarian assignment, then updated projected name/move tables jointly. It did not solve the proposed exact modular maximum-consensus problem.

{table}
Every fit uses all equations with their multiplicities, bijective coordinates, distinct letter offsets and `pi[0]=0`; bank-seeded and random-restart assignment supplies an incumbent, then single-thread CP-SAT maximizes exact satisfaction. The 120s inclusive cap includes initialization; all six runs report {', '.join(sorted(set(r['status'] for r in g['rows'])))}. These are feasible scores with bounds, **not proved maxima**. Names on controls are compared with their paired/original planting only as a diagnostic.

{bands}
The fitted EN/FI consensuses contain {anatomy[0]['selected_false']}/{anatomy[1]['selected_false']} equations that the planted assignment does not satisfy; exact planted-equation purity is {anatomy[0]['selected_equation_purity']:.1%}/{anatomy[1]['selected_equation_purity']:.1%}. Previously touched cards can satisfy a planted equation after cancellation; `ANATOMY1273` separates this from untouched counts. With true names fixed, exact Hungarian maximization over all distinct offsets reaches {anatomy[0]['exact_best_score_with_true_names_and_free_distinct_offsets']}/{anatomy[1]['exact_best_score_with_true_names_and_free_distinct_offsets']}; the fitted wrong names score {anatomy[0]['fitted_minus_best_true_name_score']:+d}/{anatomy[1]['fitted_minus_best_true_name_score']:+d} above these bounds. The fixed-assignment expectation 1027/83=12.37 is not an optimized-null threshold: controls achieve {min(r['score'] for r in controls)}–{max(r['score'] for r in controls)} agreements. The proposed chance premise fails; copied/reset dependencies and fitted offsets matter.

Correctness: clean equations recover 83/83 names in 2/2 cases with proved optima. A noisy prime11 puzzle matches the entire brute-force optimum set over 10!=3,628,800 gauge-fixed namings (unique optimum 20/22). Input-only public-source/seed regeneration reproduces all six packets; independent integer scoring verifies every output, bound, seal and frozen pin. Every timed child is reaped. Capped optimization remains UNKNOWN for family exclusion.

Eight works were reserved before fresh recovery plants. The initial committed-only audit missed unpublished1272's Finnish reservation in lane3; exact read-only metadata checks found and replaced that work before any fresh pilot. Initial receipts are preserved. Final IDs/titles/linked aliases are checked through1272; no author/collection independence is claimed. Bulk and caches stay in `generated/sy1273/`; compact receipts are in `results/tcsync_1273_20261110/`. No other clone was written.

|Date|Step|Solver|Family version|Known letters needed|Budget|
|---|---|---|---|---|---|
{tracked}

Start2026-11-10T19:54:39Z; three-hour measured-awake cap, conservatively charged by UTC elapsed on the nonsleeping Mac. Closeout checkpoint {clock('report_write'):.1f}s; free disk checked before each batch, always above 6GiB. Historical pins, AGENTS and the 98% plus proven-equivalence owner gate are preserved.

NEXT: {next_task}
'''
    (ROOT/'notes/TCSYNC_20261110.md').write_text(text)
    (ROOT/'README.md').write_text(f'''# Noita Eye Messages

**No readable Eye text appeared.** TCSYNC recovered {plants[0]['names_correct_up_to_rotation']}/83 English and {plants[1]['names_correct_up_to_rotation']}/83 Finnish card names on supplied-text practice puzzles, below the required 62/83 on both. The untouched-card equation holds; rotating names also requires shifting the fixed readers. Fresh recovery pilots were not eligible.

[Report](notes/TCSYNC_20261110.md) · [Ledger](notes/IDEAS.md) · [Research map](research-map.html)

|Date|Step|Solver|Family version|Known letters needed|Budget|
|---|---|---|---|---|---|
{tracked}

NEXT: {next_task}
''')
    ledger=(ROOT/'notes/IDEAS.md').read_text();fold=[]
    for p in sorted((ROOT/'notes/pending').glob('*_IDEAS_ROWS.md')):
        b=p.read_bytes();ledger+='\n\n<!-- FOLDED1273_FINAL '+str(p.relative_to(ROOT))+' '+sha(b)+' -->\n'+b.decode().replace('(../','(');p.unlink();fold.append(dict(path=str(p.relative_to(ROOT)),sha256=sha(b)))
    summary=f'''Today we tested whether the regular advance of a practice deck can reveal its hidden card names.
The proposed equation held whenever earlier small moves had left the observed card untouched.
The exact consensus search recovered {plants[0]['names_correct_up_to_rotation']} and {plants[1]['names_correct_up_to_rotation']} of 83 names, below the required 62 in both examples.
Comparison puzzles also earned many agreements, so raw agreement counts cannot serve as a chance threshold.
No readable Eye text appeared, and the next proposed test will enforce the fixed read positions and give reset evidence more weight.'''
    ledger='<!-- BEGIN_DAILY_STEP1273 -->\n## Daily summary — November 10, 2026, step1273\n\n'+summary+'\n<!-- END_DAILY_STEP1273 -->\n\n'+ledger
    ledger+='''\n\n<!-- BEGIN_TCSYNC1273 -->
### TCSYNC — step1273

|Tier1 hypothesis and expected observation|Exact test|Result and numerical scope|
|---|---|---|
'''
    ledger+=f'|Untouched reads reveal cyclic coordinates; rotating names might remove a key gauge.|Ten fresh keys, all nine messages and all83 rotations; fixed and shifted readers checked separately.|UNCLEAR for recovery; algebra PASS{untouched}/{untouched}, shifted-reader830/830, fixed-reader10/830. Universal support bound4t. [Report](TCSYNC_20261110.md).|\n'
    ledger+=f"|Exact whole-text modular consensus recovers at least62/83 names on both graded k26 plants.|Bijective pi, distinct offsets, one gauge;120s inclusive/case, bank-seeded/random-restart voting starts then exact CP-SAT objective.|NOTHING for the hand-off gate: EN{plants[0]['names_correct_up_to_rotation']}/83, FI{plants[1]['names_correct_up_to_rotation']}/83; scores{plants[0]['score']}/{plants[1]['score']} versus planted{plants[0]['planted_score']}/{plants[1]['planted_score']}. Bounds remain open, no exclusion.|\n"
    ledger+=f"|Disturbed reads behave like independent chance equations.|Identical solver on2 paired shuffled-text controls and2 even free-move plants.|NOTHING for the raw-chance premise: optimized controls{min(r['score'] for r in controls)}–{max(r['score'] for r in controls)}/1027 versus fixed-assignment12.37; no selected significance threshold or cipher SIGNAL.|\n"
    ledger+='|The exact model implements the modular objective correctly.|Clean2/2; complete prime11 gauge-fixed brute-force optimum set and six input-only seed replays.|PASS:83/83 clean names,3,628,800 tiny permutations, unique20/22 optimum; all pins/seals/scores verify; zero fresh k8/k26/cohort/W5 attempts and zero owner-gate credit.|\n\n'
    ledger+='|Date|Step|Solver|Family version|Known letters needed|Budget|\n|---|---|---|---|---|---|\n'+tracked+'\n\nNEXT: '+next_task+'\n<!-- END_TCSYNC1273 -->\n'
    (ROOT/'notes/IDEAS.md').write_text(ledger)
    dump('LEDGER_FINAL1273',dict(utc=utc(),folded=fold))
    mp=ROOT/'data/research-map.json';data=read(mp)
    node=next(n for n in data['nodes'] if n['id']=='deck-shuffles')
    node['observed']+=f" Step1273, separate fixed-advance TC/K0 names diagnostic: untouched algebra{untouched}/{untouched};830 shifted-reader rotations replay but only10 fixed-reader rotations. Exact modular consensus120s/case recovers{plants[0]['names_correct_up_to_rotation']}/83 EN,{plants[1]['names_correct_up_to_rotation']}/83 FI, below62/83; controls{min(r['score'] for r in controls)}–{max(r['score'] for r in controls)} agreements. Fresh pilot/cohort/W5 not eligible; no Eye access."
    node['limits']+=' Step1273 uses supplied whole text and an exact bounded consensus model, not proved full-size optima or a physical key; free offsets relax the fixed reader bank. Fixed-assignment chance is not the maximized control law. No recovery-gate credit or family exclusion.'
    node['next']='For the step1273 TC/K0 naming branch, test reset-weighted fixed-bank consensus on synthetic plants and copied-prefix free-move controls before a new hand-off.'
    node['evidence'].append(dict(label='Step1273 exact cyclic naming consensus, controls and failed hand-off gate',path='notes/TCSYNC_20261110.md'))
    mp.write_text(json.dumps(data,indent=2,ensure_ascii=False)+'\n')
    dump('FINAL1273',dict(utc=utc(),stage1_gate=False,stages2_3='NOT_ELIGIBLE',fresh_k8='NOT_RUN',fresh_k26='NOT_RUN',cohort='NOT_RUN',W5='NOT_RUN',readable_unknown_text=False,tracked_number=tracked,next=next_task,elapsed=clock('stage4_checkpoint')))
    manifest=[pin(p) for p in sorted(G.rglob('*')) if p.is_file()]
    dump('BULK_MANIFEST1273',dict(utc=utc(),files=manifest,dependencies='Python3.12,numpy,scipy,ortools; one numerical thread',
        regeneration=[PY+' -B scripts/sy1273_replay.py --inputs-only --fetch-sources'],
        original_stage_commands=[PY+' -B scripts/'+n for n in ('sy1273_stage0.py','sy1273_reserve.py','sy1273_checks.py','sy1273_stage1.py','sy1273_anatomy.py','sy1273_replay.py')],
        seeds=dict(algebra='1273000000+i, i=0..9',clean=[1273001,1273002],tiny=1273011,free=[1273000200,1273000201],initialization=1273),fit_outputs_time_limited=True))
    print('Report, five-sentence summary, ledger and existing map node written',flush=True)
if __name__=='__main__':main()
