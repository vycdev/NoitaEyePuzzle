"""Frozen supplied-reader 43-card dev ablation; no Eye inputs."""
from ip1319_common import *
import numpy as np
TABLES={}
for lang in ('en','fi'):
    with np.load(G/f'lm_{lang}.npz') as z:TABLES[lang]={k:z[k] for k in z.files}
defs(ROOT/'scripts/tt1315_audit.py',{'score','replay'},globals())
def grade(p,ans,out):
    assert legal(out['key'],43);pr=replay(p,out['key'])
    for f in ('plaintext','reader_hits','crib_hits'):assert pr[f]==out[f]
    for f in ('objective','lm'):assert abs(pr[f]-out[f])<1e-7
    cert=certificate(p,out['key'],out['plaintext']);assert cert==out['certificate']
    if cert:assert physical(out['plaintext'],out['key'],43)==p['ciphertext']
    correct=sum(x==y for rr,tt in zip(ans['plaintext'],out['plaintext']) for x,y in zip(rr,tt))
    return dict(characters=correct,total=1027,**keycounts(out['key'],ans),objective=out['objective'],true_objective=score(ans['plaintext'],p['language'])+20*766,objective_gap=score(ans['plaintext'],p['language'])+20*766-out['objective'],certificate=cert,reader_hits=out['reader_hits'],crib_hits=out['crib_hits'],success=correct>=1007 and cert,residual_equivalence=cert,seconds=out['seconds'])
def freeze():
    clock('stage2_before');assert read(R/'STAGE0.json')['status']=='PASS';power=read(R/'POWER.json')
    if power['powered'] and power['eye']['range'] is not None:k=max(1,power['eye']['range'][1]);basis='powered Eye matched interval upper sampled count'
    else:k=3;basis='predeclared generator-agnostic fallback; no usable Eye count range'
    specs=[dict(tag='fi_control',language='fi',seed=1315004,k=k,arm='a'),dict(tag='en_a1',language='en',seed=1315001,k=k,arm='a'),dict(tag='en_a2',language='en',seed=1315002,k=k,arm='a'),dict(tag='en_b1',language='en',seed=1315001,k=1,arm='b_true_count_ceiling')]
    dump('DECODE_PROTOCOL',dict(frozen_utc=utc(),specs=specs,k=k,prior_basis=basis,seconds_per_call=1200,workers=1,readers='supplied unchanged43-card bank',known=766,total=1027,plants='same1292/1315 EN and FI dev plants; answers previously authorized, no fresh validation credit',proposal='unchanged seeded1315 prefix-only<=120s,480iterations; identical exhaustive1283 round with uniform unary identity penalty at the candidate-score line. Starting at0, double penalty until identity count<=k, then12fixed bisections; no proposal/candidate/annealer/objective changes.',success='at least1/2 EN arm(a) selected outputs certified with>=1007/1027, plus FI control certified>=1007; all legal, prefix consistent and exact independent all9 re-encryption; every residual has a constructive legal-key same-ciphertext witness',failure_interpretation='a fails,b passes: identity bias is real but cap is not enough. both fail: identity count is not the cause under this tested initialization intervention; neither finite failure excludes all identity-prior methods.',selection_sealing='native certificate-first unchanged; output seal before grading each reused dev case; no claim of blindness or owner-gate credit',stage3='only success admits fresh longjob tctime43b_1319 under same settings; otherwise do not generate fresh plants/nulls or submit request',pins=[pin(ROOT/p) for p in ['scripts/ip1319_search.cpp','scripts/ip1319_common.py','scripts/ip1319_prior.py','scripts/ip1319_child.py','scripts/ip1319_decode.py','scripts/nh1266_soft.py','scripts/rx1254_soft.py']],binary=pin(G/'search')))
    checkpoint('stage2_frozen',k=k)
def pilot():
    protocol=read(R/'DECODE_PROTOCOL.json');rows=[]
    for spec in protocol['specs']:
        tag=spec['tag'];ip=G/f'inputs/p43_{spec["language"]}_75.json';op=G/f'outputs/{tag}.json'
        elapsed=clock('stage2_call_before',solver=True,tag=tag);assert LIMIT-elapsed>1320
        if not op.exists():
            env=os.environ.copy();env['IP1319_STARTED_MONO']=str(time.monotonic())
            with (G/f'outputs/{tag}.log').open('w') as log:run_child([PY,'-B','scripts/ip1319_child.py',str(ip),str(op),'1200',str(spec['seed']),str(spec['k'])],1201,'call_'+tag,env=env,stdout=log)
        dump('SEAL_'+tag,dict(sealed_utc=utc(),output=pin(op)))
        p=read(ip);ans=read(G/f'answers/p43_{spec["language"]}_75.json');out=read(op);start=warmkey(op.with_suffix('.warm'),43)
        row=dict(**spec,start=keycounts(start,ans),**grade(p,ans,out));rows.append(row)
        dump('DECODE',dict(complete=False,rows=rows));checkpoint('stage2_'+tag,characters=row['characters'],certificate=row['certificate'],start_identities=row['start']['identities'])
    a=[r for r in rows if r['language']=='en' and r['arm']=='a'];b=next(r for r in rows if r['tag']=='en_b1');fi=rows[0]
    success=any(r['success'] for r in a) and fi['success']
    if success:verdict='STAGE2_SUCCESS'
    elif not any(r['success'] for r in a) and b['success']:verdict='IDENTITY_BIAS_REAL_CAP_NOT_ENOUGH'
    elif not any(r['success'] for r in a) and not b['success']:verdict='IDENTITY_COUNT_NOT_THE_CAUSE_UNDER_TESTED_STARTS'
    else:verdict='FI_CONTROL_FAILED'
    dump('DECODE',dict(complete=True,rows=rows,success=success,verdict=verdict,owner_gate_credit=0))
    checkpoint('stage2_complete',verdict=verdict)
if __name__=='__main__':globals()[sys.argv[1]]()
