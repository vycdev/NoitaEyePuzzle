"""Pins, frozen prefix-only development and sealed answer grading."""
from pf1275_puzzle import *
def setup():
    clock('stage0_pins')
    paths=['scripts/rd1256_solver.py','scripts/rd1256_soft.py','scripts/rx1254_soft.py','scripts/tc1245_model.py','scripts/tc1245_sat.py','scripts/tc1245_fold.py','scripts/pt1270_puzzle.py','scripts/pt1270_common.py','scripts/cg1268_exact.py','results/editcells_1267_20261110/REPAIRED_CONTRACT.json','results/tcwall_1249_20261110/PROTOCOL1249.json','notes/TCROUND_20261110.md','notes/TCPARTIAL_20261110.md','results/tcpartial_1270_20261110/FREEZE.json','results/tcround_1256_20261110/FREEZE1256.json']
    for x in read(ROOT/'results/tcround_1256_20261110/PINS1256.json')['pins']:
        if x['path'].startswith('scripts/'):assert sha((ROOT/x['path']).read_bytes())==x['sha256']
    dump('PINS',dict(utc=utc(),pins=[pin(ROOT/v) for v in paths],prior1256_code_pins_verified=True,selected_branch=[[6,70],[7,83]],initial_free_kib=16040000,start=START.isoformat(),deadline=DEADLINE.isoformat(),no_width_law=True,no_shared_base=True))
    dump('NOVELTY',dict(utc=utc(),prior1256='Whole supplied text K; L100 keeps full ciphertext with missing letters, not truncated prefixes.',prior1270='Whole1027ciphertext with joint missing-letter soft posterior; no truncated-prefix certificate.',new='Whole-known truncated766-character puzzle into1256; certified candidate then exact forward suffix and retractable extension.',no_prior_truncated_certificate=True,development_inputs=['generated/pt1270/inputs/pilot_EN_true.json','generated/pt1270/inputs/pilot_FI_true.json'],scope='Already graded development only; no freshness or recovery-gate credit.'))
    out,row=launch('stage0_checks',dict(cap=60),mode='checks');assert out['status']=='PASS',out
    dump('STAGE0',dict(utc=utc(),result=out,call=row));checkpoint('STAGE0',status='PASS',checks=pin(R/'STAGE0.json'))

def freeze():
    clock('stage1_freeze');assert read(R/'STAGE0.json')['result']['status']=='PASS'
    dump('FREEZE',dict(utc=utc(),before_development=True,law='1249 TC/K0 reset83, A27, emit then advance then identity/3-cycle/two swaps; T0 identity; reader exclusions',names='supplied q; fixed read bank0,3,...,78',branch=[[6,70],[7,83]],ties='selected S3 background126+copy360; never combine punctures',known_counts=[73,76,87,75,102,92,88,89,84],known_total=766,hidden_total=261,budget=dict(inclusive_per_plant=900,prefix_ceiling=840,soft=120,soft_seed=1254,max_iterations=240,ambiguity_queries_seconds=30,extension='remaining inclusive time minus10seconds; at most128 core retractions/2048 exact rounds'),prefix='Pinned1256 soft tables, legal rounding top8/beam64, moved-row assumptions into pinned1245; no suffix observations in prefix fit',extension='Literal full forward decoder; absent-prefix action/tie/no-emission contradiction then full1245 with decoded suffix and candidate rows retractable; conservative causal-letter releases; no letter posterior',ambiguity='Exact alternate-whole-move query; UNSAT alone pins; timeout counts unproved',development_gate='At least1/2 >=98% characters plus legal full re-encryption',ladder=dict(fractions=[.75,.5,.25,.10],per_rung='fresh EN+FI with ties and one ciphertext shuffle',pass_rule='both >=98% and legal full reencryption; shuffle no legal key',stop='first rung below1/2; 10% only if25% passes',ablation='lowest passing rung both without ties'),cohort='4fresh plants+shuffle+wrongties at lowest passing rung; report n/4',sealing='Outputs and diagnostics sealed before evaluator answers; procedural separation only',code=[pin(v) for v in sorted((ROOT/'scripts').glob('pf1275_*.py'))],sources='Development and Stage0 only use1270public source bodies; fresh sources if gated require new alias reservations through1274',no_eye_run=True,max_solver_workers=1))
    checkpoint('FREEZE',status='FROZEN',freeze=pin(R/'FREEZE.json'))
def verify_freeze():
    for x in read(R/'FREEZE.json')['code']:assert pin(ROOT/x['path'])==x,('FROZEN_CHANGED',x['path'])
    for x in read(R/'PINS.json')['pins']:assert pin(ROOT/x['path'])==x
def dev():
    verify_freeze();clock('stage1_development');calls=[]
    for lang in ('EN','FI'):
        p=read(ROOT/f'generated/pt1270/inputs/pilot_{lang}_true.json');p.update(cap=900)
        out,row=launch('dev_'+lang,p);calls.append(row);dump('DEV_CALLS',dict(utc=utc(),calls=calls))
    files=[pin(v) for v in sorted((G/'outputs').glob('dev_*')) if v.is_file()]
    dump('SEAL_DEV',dict(utc=utc(),before_evaluator_answer_read=True,files=files,calls=calls));grades=[]
    for lang in ('EN','FI'):
        tag='dev_'+lang;p=read(G/'inputs'/(tag+'.json'));out=read(G/'outputs'/(tag+'.json'))
        aa=read(ROOT/f'generated/pt1270/answers/pilot_{lang}.json');model.verify(p,aa)
        r=dict(language=lang,status=out['status'],prefix_status=out.get('prefix_status'),prefix_seconds=out.get('prefix_seconds'),prefix_certificates=out.get('prefix_key_count',0),absent_letters=sorted(set(range(27))-{v for rr in p['crib'] for v in rr if v is not None}),suffix_total=261,suffix_correct=None,full_correct=None,passes=False)
        po=Path(str(G/'outputs'/tag)+'.json.prefix.json');mo=Path(str(po)+'.marginals.npy')
        if mo.exists():
            import numpy as np
            prob=np.load(mo);moved=[(j,i) for j,row in enumerate(aa['T']) for i,v in enumerate(row) if i!=v]
            r['moved_rows']=len(moved);r['moved_top1_correct']=sum(int(np.argmax(prob[j,i]))==aa['T'][j][i] for j,i in moved)
            r['moved_top5_correct']=sum(aa['T'][j][i] in np.argsort(-prob[j,i],kind='stable')[:5] for j,i in moved)
        if out.get('prefix_key_count'):
            pk=read(po)['keys'][0];model.verify(truncated(p),pk)
            r['prefix_legal_moved_rows_correct']=sum(pk['T'][j][i]==aa['T'][j][i] for j,row in enumerate(aa['T']) for i,v in enumerate(row) if i!=v)
            r['not_proved_pinned']=out.get('ambiguity',{}).get('not_proved_pinned');ext=out.get('extension',{})
            r.update(contradictions=ext.get('contradictions',[]),backtracks=ext.get('backtracks',0))
        else:r.update(not_proved_pinned=None,contradictions=None,backtracks=None,anatomy='Prefix failed; extension gated off; no suffix prediction graded.')
        for k in out.get('keys',[]):
            model.verify(p,k);unknown=[(b,t) for b,row in enumerate(p['crib']) for t,v in enumerate(row) if v is None]
            residuals=[[b,t,aa['plaintext'][b][t],x] for b,row in enumerate(k['plaintext']) for t,x in enumerate(row) if x!=aa['plaintext'][b][t]]
            right=sum(k['plaintext'][b][t]==aa['plaintext'][b][t] for b,t in unknown)
            r.update(suffix_correct=right,full_correct=1027-len(residuals),residuals=residuals,passes=len(residuals)<=20,legal_reencryption=True,equivalence='Planted and recovered legal key/text pairs independently re-encrypt the identical ciphertext.')
        grades.append(r)
    n=sum(v['passes'] for v in grades);out=dict(utc=utc(),passes=n,plants=2,grades=grades,calls=calls,gate_passes=n>=1)
    dump('DEV',out);checkpoint('STAGE1',passes=n,plants=2,status='PASS' if n else 'STOP_PREFIX_FAILURE');return n>=1
if __name__=='__main__':
    if sys.argv[1]=='setup':setup();freeze()
    elif sys.argv[1]=='dev':
        passed=dev();print('DEVELOPMENT_GATE',passed,flush=True)
