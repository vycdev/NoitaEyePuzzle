"""Finite calibration pilot, followed by a hash-pinned heldout freeze."""
from sj1042_common import *
from sj1042_model import load,NAMES
import numpy as np
from scipy.optimize import minimize
from scipy.special import expit
FAMILIES=['long_only','long_lexical','long_interactions']
LAMBDAS=[.001,.01,.1,1.]
def expand(z,family):
    if family=='long_only':return z[:8]
    if family=='long_lexical':return z
    return np.r_[z,[z[i]*z[j] for i in range(8) for j in range(i,8)]]
def freeze_design():
    clock('stage2_design_freeze_before_new_features')
    x=dict(utc=dt.datetime.now(dt.timezone.utc).isoformat(),
       model='Word order5, function/suffix-tag order7, distance3..15 content association and recurrence4..100; models train only on first60% calibration books. No sentence punctuation is supplied or inferred from book annotations.',
       features=NAMES,families=FAMILIES,L2=LAMBDAS,
       contrast='At each length, center and scale each feature by the32S4+32S5 calibration reference emissions; scales floored at.05. Fit class-balanced L2 logistic contrast on separate reference P vsS1..S6, pooled across lengths. S7 never trains classifier.',
       thresholds='At each length, accept at or above the third-lowest of32pilotP scores (retains30 absent ties), and above the third-highest of64referenceS4/S5 scores (empirical upper-tail rank<=3/65). Minimum8closed tokens. No heldout score is used.',
       selection='Choose a1027pilot passingP>=30and eachS1..S6<=1. Tie: most acceptedP, fewest accepted salads, simpler family, then stronger L2. If none pass, recordLOW_POWER and do not generate/score heldout packets.',
       stop='English and Finnish are independent arms. Failed arm has no heldout scoring and no acceptance authorization. A failed1027pilot also bars110/300heldout validation for that arm.',
       operational='Even a pilotPASS remains UNVALIDATED until frozen heldout targets and retained-emission checks pass.110/300report only; no Eye run or gate amendment in this task.',
       code=[pin(ROOT/'scripts'/n) for n in ['sj1042_model.py','sj1042_fit.py','sj1042_common.py']],
       classes=pin(R/'CLASSES_FREEZE1042.json'),no_new_judge_features_scored=True)
    write(R/'DESIGN1042.json',x)
def features(A,phase):
    model=load(A);p=G/'packets'/f'{phase}_A{A}.jsonl';rows=[]
    for line in p.open():
        r=json.loads(line);f=model.features(r['text'])
        rows.append({k:v for k,v in r.items() if k!='text'}|dict(features=f,closed_tokens=len([w for w in r['text'].split(' ')[1:-1] if w])))
    q=G/f'{phase}_A{A}_features.jsonl'
    with q.open('w') as out:
        for r in rows:out.write(json.dumps(r,ensure_ascii=False)+'\n')
    return rows,pin(q)
def score(row,rule):
    N=str(row['length']);c=rule['contrast'][N]
    z=(np.array(row['features'])-c['mean'])/c['scale'];x=expand(z,rule['family'])
    v=float(x@np.array(rule['weights'])+rule['intercept'])
    refs=c['reference_decoder_scores'];rank=(1+sum(q>=v for q in refs))/(len(refs)+1)
    passed=v>=rule['thresholds'][N] and rank<=3/65 and row['closed_tokens']>=8
    return dict(score=v,decoder_salad_tail_rank=rank,accepted=bool(passed))
def counts(rows,rule):
    out=[]
    for N in [110,300,1027]:
        for kind in ['P','S1','S2','S3','S4','S5','S6','S7']:
            sub=[r for r in rows if r['length']==N and r['kind']==kind];n=len(sub);k=sum(score(r,rule)['accepted'] for r in sub)
            out.append(dict(length=N,kind=kind,accepted=k,n=n,acceptance=k/n,wilson95=wilson(k,n)))
    return out
def fit(A):
    clock('stage2_pilot_begin',A=A)
    design=read(R/'DESIGN1042.json')
    assert all(sha(p['path'])==p['sha256'] for p in design['code'])
    ref,refpin=features(A,'reference');pilot,pilotpin=features(A,'pilot');contrast={}
    for N in [110,300,1027]:
        arr=np.array([r['features'] for r in ref if r['length']==N and r['kind'] in ['S4','S5']])
        contrast[str(N)]=dict(mean=arr.mean(axis=0).tolist(),scale=np.maximum(arr.std(axis=0),.05).tolist())
    use=[r for r in ref if r['kind']!='S7'];y=np.array([r['kind']=='P' for r in use],float)
    sample=np.where(y, .5/sum(y), .5/sum(1-y));grid=[];rules=[]
    for family in FAMILIES:
        X=np.array([expand((np.array(r['features'])-contrast[str(r['length'])]['mean'])/contrast[str(r['length'])]['scale'],family) for r in use]);X=np.c_[X,np.ones(len(X))]
        for lam in LAMBDAS:
            def loss(b):
                v=X@b;reg=.5*lam*float(b[:-1]@b[:-1]);grad=X.T@(sample*(expit(v)-y));grad[:-1]+=lam*b[:-1]
                return float(sample@(np.logaddexp(0,v)-y*v)+reg),grad
            opt=minimize(loss,np.zeros(X.shape[1]),jac=True,method='L-BFGS-B',options=dict(maxiter=1000,gtol=1e-9,ftol=1e-12))
            assert opt.success,(family,lam,opt.message)
            rule=dict(A=A,family=family,L2=lam,weights=opt.x[:-1].tolist(),intercept=float(opt.x[-1]),contrast=json.loads(json.dumps(contrast)),thresholds={})
            def raw(r):
                c=rule['contrast'][str(r['length'])];return float(expand((np.array(r['features'])-c['mean'])/c['scale'],family)@opt.x[:-1]+opt.x[-1])
            for N in [110,300,1027]:
                ps=sorted(raw(r) for r in pilot if r['length']==N and r['kind']=='P')
                ns=sorted(raw(r) for r in ref if r['length']==N and r['kind'] in ['S4','S5'])
                rule['contrast'][str(N)]['reference_decoder_scores']=ns
                rule['thresholds'][str(N)]=max(ps[2],math.nextafter(ns[-3],math.inf))
            table=counts(pilot,rule);long={r['kind']:r['accepted'] for r in table if r['length']==1027}
            passed=long['P']>=30 and all(long[k]<=1 for k in ['S1','S2','S3','S4','S5','S6'])
            deficits=max(0,30-long['P'])+sum(max(0,long[k]-1) for k in ['S1','S2','S3','S4','S5','S6'])
            rank=(not passed,deficits,-long['P'],sum(long[k] for k in ['S1','S2','S3','S4','S5','S6']),FAMILIES.index(family),-lam)
            grid.append(dict(family=family,L2=lam,pilot1027=long,passes=passed,deficits=deficits,rank=list(rank),objective=float(opt.fun)))
            rules.append((rank,rule,table))
    rank,rule,table=min(rules,key=lambda x:x[0]);passed=not rank[0]
    selected=next(g for g in grid if g['family']==rule['family'] and g['L2']==rule['L2'])
    write(R/f'PILOT_A{A}_1042.json',dict(status='PILOT_PASS' if passed else 'LOW_POWER',A=A,grid=grid,selected=selected,summaries=table,reference_features=refpin,pilot_features=pilotpin,
       pilot_rule='>=30/32P and<=1/32 eachS1..S6 at1027',heldout_scores_seen=0))
    freeze=dict(A=A,status='FROZEN_FOR_HELDOUT' if passed else 'LOW_POWER_FROZEN_DIAGNOSTIC_ONLY',pilot_pass=passed,
       rule=rule,utc=dt.datetime.now(dt.timezone.utc).isoformat(),model=pin(G/'models'/f'judge_A{A}.pkl.gz'),
       model_metadata=pin(R/f'MODEL_A{A}_1042.json'),design=pin(R/'DESIGN1042.json'),pilot=pin(R/f'PILOT_A{A}_1042.json'),
       code=[pin(ROOT/'scripts'/n) for n in ['sj1042_model.py','sj1042_fit.py','sj1042_judge.py','sj1042_common.py']],
       heldout_scores_seen=0,adoption_authorized=False)
    write(R/f'FREEZE_A{A}_1042.json',freeze)
    scored=[]
    for r in pilot:scored.append(dict(id=r['id'],A=A,length=r['length'],kind=r['kind'],register=r['register'],**score(r,rule)))
    q=G/f'pilot_A{A}_selected_scores.jsonl'
    with q.open('w') as out:
        for r in scored:out.write(json.dumps(r)+'\n')
    write(R/f'PILOT_A{A}_OUTPUT_SEAL1042.json',dict(scores=pin(q),rows=len(scored),freeze=pin(R/f'FREEZE_A{A}_1042.json')))
    clock('stage2_pilot_complete',A=A,status=freeze['status'],selected=selected['pilot1027'])
if __name__=='__main__':
    if sys.argv[1]=='design':freeze_design()
    else:fit(int(sys.argv[1]))
