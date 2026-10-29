"""Frozen synthetic training/power evaluator for weighted positional equalities.

No Eye message or historical map input is opened by any command in this file.
Synthetic known text is numerical only and is never printed as an Eye candidate.
"""
import os
for _key in ('OPENBLAS_NUM_THREADS', 'OMP_NUM_THREADS', 'VECLIB_MAXIMUM_THREADS', 'MKL_NUM_THREADS'):
    os.environ[_key] = '1'
import datetime as dt
import hashlib
import itertools
import json
import math
from pathlib import Path
import subprocess
import sys
import time
import numpy as np
from scipy.optimize import minimize
from scipy.special import expit

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'results/weighted_alignment_20261029'
GEN = OUT / 'generated'
EDGE = np.dtype([('i','<i4'),('j','<i4'),('a','<i4'),('b','<i4'),('w','<i4'),('f','<f4',(7,))])
GRID = [.5,.6,.7,.75,.8,.85,.9,.925,.95,.975,.99,.995,.999]


def read(p):
    return json.loads(Path(p).read_text())


def put(name, obj):
    (OUT / name).write_text(json.dumps(obj, indent=2, allow_nan=False) + '\n')


def checkpoint(stage):
    b = read(OUT/'CLOCK_BASE.json')
    elapsed = b['initial_seconds'] + time.monotonic() - b['monotonic']
    row = dict(stage=stage, utc=dt.datetime.now(dt.timezone.utc).isoformat(), awake_seconds=elapsed,
               remaining_seconds=b['cap_seconds']-elapsed)
    with (OUT/'CLOCK.jsonl').open('a') as f:
        f.write(json.dumps(row)+'\n')
    print(json.dumps(row), flush=True)
    if elapsed > b['cap_seconds']-b['delivery_reserve_seconds']:
        raise RuntimeError('research deadline; reserve delivery time')
    raw=(OUT/'PROTOCOL.json').read_bytes()
    assert hashlib.sha256(raw).hexdigest()==(OUT/'PROTOCOL.sha256').read_text().split()[0]
    return row


def packets(stage):
    return [json.loads(s) for s in (GEN/(stage+'_packets.jsonl')).read_text().splitlines()]


def intended(p):
    """Canonical explicit copy pairs, including in-body pairs at eligible lags."""
    groups = {}
    for e in p['events']:
        groups.setdefault(tuple(e['tokens']), []).append(e)
    result=[]
    for tokens, events in groups.items():
        for a,b in itertools.combinations(events,2):
            if (a['body'],a['at'])>(b['body'],b['at']):
                a,b=b,a
            i,j,s,t=a['body'],b['body'],a['at'],b['at']
            if i==j and t-s<8:
                continue
            L=len(tokens)
            assert p['pt'][i][s:s+L]==p['pt'][j][t:t+L]
            result.append(dict(i=i,j=j,s=s,e=s+L,off=t-s,L=L,short=bool(a.get('short'))))
    return result


def event_counts(x,y):
    x,y=np.asarray(x),np.asarray(y)
    c=np.zeros((4,4),dtype=np.int64)
    for d in range(2,min(32,len(x))):
        a=x[d:]==x[:-d]; b=y[d:]==y[:-d]
        z=np.where(a,np.where(b,1,2),np.where(b,3,0))
        k=0 if d<=3 else 1 if d<=7 else 2 if d<=15 else 3
        c[k]+=np.bincount(z,minlength=4)
    return c


def likelihood(plants):
    all_counts={}
    for mi in (3,4):
        true=np.zeros((4,4),dtype=np.int64);null=true.copy()
        for p in plants:
            if p['mi']!=mi:
                continue
            for h in intended(p):
                true+=event_counts(p['S'][h['i']][h['s']:h['e']],
                                   p['S'][h['j']][h['s']+h['off']:h['e']+h['off']])
            rng=np.random.default_rng(202610290329+p['trial'])
            accepted=0
            for _ in range(100000):
                i,j=sorted(rng.integers(0,9,2).tolist());L=int(rng.integers(12,41))
                s=int(rng.integers(p['cuts'][i],len(p['S'][i])-L+1))
                t=int(rng.integers(p['cuts'][j],len(p['S'][j])-L+1))
                if i==j and abs(t-s)<8:
                    continue
                if np.mean(np.asarray(p['pt'][i][s:s+L])==p['pt'][j][t:t+L])>=.5:
                    continue
                null+=event_counts(p['S'][i][s:s+L],p['S'][j][t:t+L]);accepted+=1
                if accepted==256:
                    break
            assert accepted==256
        tp=(true+.5)/(true.sum(axis=1,keepdims=True)+2)
        np_=(null+.5)/(null.sum(axis=1,keepdims=True)+2)
        all_counts[str(mi)]=dict(true_counts=true.tolist(),unrelated_counts=null.tolist(),
                                true_probability=tp.tolist(),unrelated_probability=np_.tolist(),
                                llr=np.log(tp/np_).tolist())
    pooled=np.mean([all_counts[str(i)]['llr'] for i in (3,4)],axis=0)
    put('LIKELIHOOD.json',dict(mechanisms=all_counts,pooled_llr=pooled.tolist(),
                               fit_trials=[p['trial'] for p in plants]))
    return pooled


def scan(p,weights,mode):
    prefix=GEN/f"scan_{p['trial']}_{mode}"
    inp=prefix.with_suffix('.input')
    with inp.open('w') as f:
        f.write('9\n')
        for s,cut in zip(p['S'],p['cuts']):
            f.write(f'{len(s)} {cut} '+' '.join(map(str,s))+'\n')
        f.write(' '.join(map(str,np.asarray(weights).ravel()))+'\n')
    result=subprocess.run([str(GEN/'scan'),str(inp),str(prefix),str(mode)],check=True,capture_output=True,text=True)
    e=np.fromfile(str(prefix)+'.edges',dtype=EDGE)
    file=Path(str(prefix)+'.windows')
    w=np.loadtxt(file,ndmin=2) if file.stat().st_size else np.empty((0,10))
    assert len(w)==json.loads(result.stdout)['windows'] and len(e)==json.loads(result.stdout)['edges']
    return w,e


def labels(p,e):
    starts=np.r_[0,np.cumsum([len(s) for s in p['S']])]
    flat=np.concatenate(p['pt'])
    a=starts[e['i']]+e['a'];b=starts[e['j']]+e['b']
    return flat[a]==flat[b],a*starts[-1]+b


def reference(p):
    starts=np.r_[0,np.cumsum([len(s) for s in p['S']])];N=starts[-1]
    keys=set();old=set()
    for h in p['H']:
        for t in range(h['length']):
            old.add(int((starts[h['i']]+h['start']+t)*N+starts[h['j']]+h['other_start']+t))
    keys.update(old)
    for h in intended(p):
        for s in range(max(h['s'],p['cuts'][h['i']],p['cuts'][h['j']]-h['off']),h['e']):
            keys.add(int((starts[h['i']]+s)*N+starts[h['j']]+s+h['off']))
    flat=np.concatenate(p['pt'])
    truth={k for k in keys if flat[k//N]==flat[k%N]}
    return truth,old


def refind(p,w):
    count=0
    for h in p['H']:
        q=w[(w[:,1]==h['i'])&(w[:,2]==h['j'])&(w[:,5]==h['offset'])]
        if len(q) and np.any((np.minimum(q[:,4],h['end'])-np.maximum(q[:,3],h['start'])>=.95*h['length']) &
                            (q[:,4]-q[:,3]<=2*h['length'])):
            count+=1
    return count,len(p['H'])


def fit(X,y):
    mean=X.mean(axis=0);scale=X.std(axis=0);scale[scale<1e-8]=1
    Z=np.column_stack([np.ones(len(X)),(X-mean)/scale])
    def objective(beta):
        t=Z@beta
        loss=np.logaddexp(0,t).sum()-y@t+.5*np.dot(beta[1:],beta[1:])
        grad=Z.T@(expit(t)-y);grad[1:]+=beta[1:]
        return loss,grad
    answer=minimize(objective,np.zeros(8),jac=True,method='L-BFGS-B',options={'maxiter':300,'ftol':1e-11})
    assert answer.success,answer.message
    return dict(mean=mean.tolist(),scale=scale.tolist(),beta=answer.x.tolist(),rows=len(X),
                positives=int(y.sum()),optimizer=str(answer.message),iterations=int(answer.nit))


def posterior(e,model):
    return expit(model['beta'][0]+((e['f'].astype(float)-model['mean'])/model['scale'])@np.asarray(model['beta'][1:]))


def edge_metrics(p,e,prob,threshold):
    y,keys=labels(p,e);truth,old=reference(p)
    keep=prob>=threshold
    hit=np.isin(keys,list(truth),assume_unique=False)
    flat=np.concatenate(p['pt']);N=len(flat)
    oldtp=sum(flat[k//N]==flat[k%N] for k in old)
    return dict(predictions=int(keep.sum()),correct=int(y[keep].sum()),
                precision=float(y[keep].mean()) if keep.any() else None,
                recovered=int((keep&hit).sum()),reference_true=len(truth),
                recall=float((keep&hit).sum()/len(truth)) if truth else None,
                detector_predictions=len(old),detector_correct=int(oldtp),
                detector_recovered=len(old&truth))


def combine(rows):
    fields=['predictions','correct','recovered','reference_true','detector_predictions','detector_correct','detector_recovered']
    r={k:sum(x[k] for x in rows) for k in fields}
    r['precision']=r['correct']/r['predictions'] if r['predictions'] else None
    r['recall']=r['recovered']/r['reference_true'] if r['reference_true'] else None
    r['detector_precision']=r['detector_correct']/r['detector_predictions'] if r['detector_predictions'] else None
    r['detector_recall']=r['detector_recovered']/r['reference_true'] if r['reference_true'] else None
    return r


def alignment_rows(p,w,e,prob):
    """Score candidate windows using the best-source posterior of each physical edge."""
    _,keys=labels(p,e);starts=np.r_[0,np.cumsum([len(s) for s in p['S']])];N=starts[-1]
    order=np.argsort(keys);ks=keys[order];ps=prob[order];targets=intended(p)
    result=[]
    for row in w:
        wid,i,j,s,end,off,score,both,bad,ident=row.tolist()
        wid,i,j,s,end,off=map(int,(wid,i,j,s,end,off))
        k=(starts[i]+np.arange(s,end))*N+starts[j]+np.arange(s,end)+off
        ix=np.searchsorted(ks,k);assert np.all(ks[ix]==k)
        post=float(ps[ix].mean())
        truth=any(h['i']==i and h['j']==j and h['off']==off and
                  min(end,h['e'])-max(s,h['s'])>=.8*h['L'] and
                  min(end,h['e'])-max(s,h['s'])>=.8*(end-s) for h in targets)
        result.append(dict(wid=wid,i=i,j=j,s=s,e=end,off=off,score=score,posterior=post,true=truth))
    # Greedy IoU clustering is a deterministic output de-duplication rule.
    result.sort(key=lambda h:(-h['posterior'],-h['score'],h['i'],h['j'],h['s'],h['e']))
    kept=[];by={}
    for h in result:
        group=by.setdefault((h['i'],h['j'],h['off']),[])
        if any(max(0,min(h['e'],q['e'])-max(h['s'],q['s']))/
               (max(h['e'],q['e'])-min(h['s'],q['s']))>=.5 for q in group):
            continue
        kept.append(h);group.append(h)
    return kept


def short_recall(p,alignments,line):
    rows=[]
    for h in intended(p):
        if not h['short']:
            continue
        hit=any(q['posterior']>=line and q['i']==h['i'] and q['j']==h['j'] and q['off']==h['off'] and
                min(q['e'],h['e'])-max(q['s'],h['s'])>=.8*h['L'] and
                min(q['e'],h['e'])-max(q['s'],h['s'])>=.8*(q['e']-q['s']) for q in alignments)
        rows.append(dict(length=h['L'],detected=hit))
    return rows


def train():
    checkpoint('1_training_before')
    plants=packets('training');weights=likelihood(plants)
    attempts=[];mode=None
    for attempt in (0,1):
        rows=[]
        for p in plants:
            w,e=scan(p,weights,attempt);a,b=refind(p,w)
            rows.append(dict(trial=p['trial'],mi=p['mi'],refound=a,detector_passages=b,windows=len(w),edges=len(e)))
        a=sum(x['refound'] for x in rows);b=sum(x['detector_passages'] for x in rows)
        attempts.append(dict(mode=attempt,refound=a,detector_passages=b,recall=a/b if b else None,rows=rows))
        print(json.dumps({k:v for k,v in attempts[-1].items() if k!='rows'}),flush=True)
        if b and a/b>=.95:
            mode=attempt;break
    put('STAGE1.json',dict(pass_=mode is not None,attempts=attempts,mode=mode))
    checkpoint('1_candidate_refind_after')
    if mode is None:
        return
    xx=[];yy=[]
    for p in plants:
        _,e=scan(p,weights,mode);y,_=labels(p,e)
        index=np.arange(len(e))
        if len(index)>200000:
            index=np.random.default_rng(p['trial']+202610290329).choice(index,200000,replace=False)
        xx.append(e['f'][index].astype(float));yy.append(y[index].astype(float))
    model=fit(np.concatenate(xx),np.concatenate(yy));put('CALIBRATION.json',model)
    del xx,yy
    metrics={t:{mi:[] for mi in (3,4)} for t in GRID};alignments=[]
    for p in plants:
        w,e=scan(p,weights,mode);prob=posterior(e,model)
        for t in GRID:
            metrics[t][p['mi']].append(edge_metrics(p,e,prob,t))
        alignments+=alignment_rows(p,w,e,prob)
    table={str(t):{str(mi):combine(metrics[t][mi]) for mi in (3,4)} for t in GRID}
    feasible=[t for t in GRID if all(table[str(t)][str(mi)]['recall']>=.5 for mi in (3,4))]
    strong=[t for t in feasible if all(table[str(t)][str(mi)]['precision'] is not None and table[str(t)][str(mi)]['precision']>=.92 for mi in (3,4))]
    tau=strong[0] if strong else max(feasible,key=lambda t:(min(table[str(t)][str(mi)]['precision'] or 0 for mi in (3,4)),-t)) if feasible else .9
    fdr=[]
    for t in GRID:
        chosen=[a for a in alignments if a['posterior']>=t]
        fdr.append(dict(threshold=t,n=len(chosen),true=sum(a['true'] for a in chosen),precision=sum(a['true'] for a in chosen)/len(chosen) if chosen else None))
    lines=[r['threshold'] for r in fdr if r['precision'] is not None and r['precision']>=.9]
    line=lines[0] if lines else .999
    selection=dict(tau=tau,FDR_line=line,mode=mode,selection_trials=[p['trial'] for p in plants],
                   table=table,alignment_table=fdr,weights_sha256=hashlib.sha256((OUT/'LIKELIHOOD.json').read_bytes()).hexdigest(),
                   calibration_sha256=hashlib.sha256((OUT/'CALIBRATION.json').read_bytes()).hexdigest(),
                   selection_utc=dt.datetime.now(dt.timezone.utc).isoformat())
    put('TRAINING_SELECTION.json',selection)
    (OUT/'TRAINING_SELECTION.sha256').write_text(hashlib.sha256((OUT/'TRAINING_SELECTION.json').read_bytes()).hexdigest()+'  TRAINING_SELECTION.json\n')
    print(json.dumps(dict(tau=tau,FDR_line=line,training=table[str(tau)])),flush=True)
    checkpoint('1_training_after')


def reliability(stats,bootstrap=2000):
    # Trial clusters, never independent-edge binomial intervals.
    rng=np.random.default_rng(202610290329)
    a=np.asarray(stats,float) # trial x decile x [n,sumP,correct]
    out=[]
    for d in range(10):
        v=a[:,d,:].sum(axis=0);precision=[]
        for _ in range(bootstrap):
            b=a[rng.integers(0,len(a),len(a)),d,:].sum(axis=0)
            if b[0]:precision.append(b[2]/b[0])
        ci=np.quantile(precision,[.025,.975]).tolist() if precision else [None,None]
        out.append(dict(decile=d,n=int(v[0]),predicted=v[1]/v[0] if v[0] else None,
                        observed=v[2]/v[0] if v[0] else None,cluster_CI95=ci))
    return out


def component_stats(p,e,prob,tau):
    starts=np.r_[0,np.cumsum([len(s) for s in p['S']])];N=starts[-1];par=list(range(N))
    def root(a):
        while par[a]!=a:
            par[a]=par[par[a]];a=par[a]
        return a
    for row in e[prob>=tau]:
        a=int(starts[row['i']]+row['a']);b=int(starts[row['j']]+row['b']);par[root(a)]=root(b)
    groups={}
    for a in range(N):groups.setdefault(root(a),[]).append(a)
    groups=[g for g in groups.values() if len(g)>1];flat=np.concatenate(p['pt']);by={}
    for g in groups:
        k=str(len(g));v=by.setdefault(k,dict(classes=0,entirely_correct=0,transitive_pairs=0,correct_pairs=0))
        v['classes']+=1;v['entirely_correct']+=int(np.all(flat[g]==flat[g[0]]))
        for a,b in itertools.combinations(g,2):v['transitive_pairs']+=1;v['correct_pairs']+=int(flat[a]==flat[b])
    return by


def evaluate(stage):
    checkpoint('2_pilot_before' if stage=='pilot' else '3_validation_before')
    selection=read(OUT/'TRAINING_SELECTION.json');model=read(OUT/'CALIBRATION.json')
    assert hashlib.sha256((OUT/'TRAINING_SELECTION.json').read_bytes()).hexdigest()==(OUT/'TRAINING_SELECTION.sha256').read_text().split()[0]
    assert hashlib.sha256((OUT/'CALIBRATION.json').read_bytes()).hexdigest()==selection['calibration_sha256']
    if stage=='validation':assert read(OUT/'PILOT.json')['pass']
    weights=read(OUT/'LIKELIHOOD.json')['pooled_llr'];tau,line=selection['tau'],selection['FDR_line']
    rows=[];rel=[];ranking={3:[],4:[]};curves=[]
    for p in packets(stage):
        w,e=scan(p,weights,selection['mode']);prob=posterior(e,model);y,keys=labels(p,e);truth,_=reference(p)
        a=alignment_rows(p,w,e,prob);short=short_recall(p,a,line);em=edge_metrics(p,e,prob,tau)
        chosen=[h for h in a if h['posterior']>=line]
        row=dict(trial=p['trial'],mi=p['mi'],variant=p['variant'],windows=len(w),candidate_edges=len(e),edges=em,
                 short=short,selected_alignments=len(chosen),true_alignments=sum(h['true'] for h in chosen),
                 classes=component_stats(p,e,prob,tau))
        rows.append(row)
        rel.append([[int(((prob>=d/10)&(prob<(d+1)/10 if d<9 else prob<=1)).sum()),
                     float(prob[(prob>=d/10)&(prob<(d+1)/10 if d<9 else prob<=1)].sum()),
                     int(y[(prob>=d/10)&(prob<(d+1)/10 if d<9 else prob<=1)].sum())] for d in range(10)])
        if p['variant']!='control':
            hit=np.isin(keys,list(truth));ranking[p['mi']].append((prob,y,hit))
        if len(rows)%8==0:print(json.dumps(dict(stage=stage,complete=len(rows),last_trial=p['trial'])),flush=True)
    plants=[r for r in rows if r['variant']!='control'];controls=[r for r in rows if r['variant']=='control']
    per={str(mi):combine([r['edges'] for r in plants if r['mi']==mi]) for mi in (3,4)}
    eq={}
    for mi in (3,4):
        pred=np.concatenate([a[0] for a in ranking[mi]]);y=np.concatenate([a[1] for a in ranking[mi]]);hit=np.concatenate([a[2] for a in ranking[mi]])
        order=np.argsort(-pred,kind='stable');count=int(per[str(mi)]['detector_recovered']);c=np.cumsum(hit[order])
        at=int(np.searchsorted(c,count)) if count else -1
        eq[str(mi)]=dict(target_recovered=count,target_recall=per[str(mi)]['detector_recall'],
                         attainable=bool(count and len(c) and c[-1]>=count),
                         predictions=at+1 if at<len(c) else None,
                         precision=float(y[order[:at+1]].mean()) if 0<=at<len(c) else None,
                         detector_precision=per[str(mi)]['detector_precision'])
    detected=[s for r in plants for s in r['short'] if 16<=s['length']<=23]
    sr=sum(s['detected'] for s in detected)/len(detected) if detected else None
    pc=sum(r['selected_alignments'] for r in plants)/len(plants)
    cc=sum(r['selected_alignments'] for r in controls)/len(controls)
    fdr=cc/(pc+cc) if pc+cc else None
    plant_n=sum(r['selected_alignments'] for r in plants);plant_t=sum(r['true_alignments'] for r in plants)
    gates=dict(a=sr is not None and sr>=.8 and fdr is not None and fdr<=.1,
               b=all(per[str(mi)]['precision'] is not None and per[str(mi)]['precision']>=.9 and per[str(mi)]['recall']>=.5 for mi in (3,4)),
               c=all(eq[str(mi)]['attainable'] and eq[str(mi)]['precision']>.903 and eq[str(mi)]['precision']>eq[str(mi)]['detector_precision'] for mi in (3,4)))
    bins={}
    for lo,hi in [(12,15),(16,19),(20,23)]:
        v=[s for r in plants for s in r['short'] if lo<=s['length']<=hi]
        bins[f'{lo}-{hi}']=dict(n=len(v),detected=sum(s['detected'] for s in v),recall=sum(s['detected'] for s in v)/len(v) if v else None)
    result=dict(stage=stage,gates=gates,tau=tau,FDR_line=line,
                n_plants=len(plants),n_controls=len(controls),per_mechanism=per,equal_recall=eq,
                short_16_23=dict(n=len(detected),detected=sum(s['detected'] for s in detected),recall=sr),
                short_bins=bins,control_FDR=fdr,plant_alignments=plant_n,plant_true_alignments=plant_t,
                within_plant_FDR=1-plant_t/plant_n if plant_n else None,
                mean_control_alignments=cc,mean_plant_alignments=pc,
                reliability_curve=reliability(rel),reliability_scope='fresh pilot diagnostic, not stage3 validation' if stage=='pilot' else 'held-out stage3',
                rows=rows)
    result['pass']=all(gates.values())
    put('PILOT.json' if stage=='pilot' else 'VALIDATION.json',result)
    print(json.dumps({k:v for k,v in result.items() if k not in ('rows','reliability_curve')}),flush=True)
    checkpoint('2_pilot_after' if stage=='pilot' else '3_validation_after')


def main():
    stage=sys.argv[1]
    if stage=='clock':checkpoint(sys.argv[2])
    elif stage=='training':train()
    elif stage in ('pilot','validation'):evaluate(stage)
    else:raise ValueError(stage)


if __name__=='__main__':main()
