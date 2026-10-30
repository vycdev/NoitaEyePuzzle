#!/usr/bin/env python3
import os
for key in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','NUMEXPR_NUM_THREADS'):
    os.environ[key]='1'
import json, sys, time, math, itertools, hashlib
from pathlib import Path
import numpy as np
from scipy.stats import binom, betabinom, beta
from scipy.integrate import quad
from scipy.special import betaln
D=Path(__file__).resolve().parent
G=D/'generated'
P=[.55,.60,.65,.70,.75]
PRIORS=[(27.,15.),(26.5,14.5)]
POINTS=[40,60,90,182,561]
def dump(path,obj):
    path.parent.mkdir(parents=True,exist_ok=True)
    path.write_text(json.dumps(obj,sort_keys=True,indent=2,allow_nan=False)+'\n')
def checkpoint(stage,start,detail):
    with (D/'CHECKPOINTS.jsonl').open('a') as f: f.write(json.dumps(dict(stage=stage,utc=time.strftime('%Y-%m-%dT%H:%M:%SZ',time.gmtime()),elapsed_s=round(time.monotonic()-start,3),detail=detail),sort_keys=True)+'\n')
def exact_tail(n,m,k):
    # denominator 2^(n-m) 3^m; integer numerator coefficients
    a=n-m; den=(2**a)*(3**m)
    num=sum(math.comb(a,i)*math.comb(m,j)*2**(m-j) for j in range(m+1) for i in range(max(0,k-j),a+1))
    return num,den
def exact_critical(n,m,k):
    while k<=n and 100*exact_tail(n,m,k)[0]>=exact_tail(n,m,k)[1]: k+=1
    while k>0 and 100*exact_tail(n,m,k-1)[0]<exact_tail(n,m,k-1)[1]: k-=1
    return k
def criticals(widths):
    dist=np.array([1.]); out=[]; near=0; m=0
    for n,w in enumerate(widths,1):
        m+=w==3; q=1./w
        dist=np.pad(dist,(0,1))*(1-q)+np.pad(dist,(1,0))*q
        tails=np.cumsum(dist[::-1])[::-1]
        eligible=np.flatnonzero(tails<.01)
        k=int(eligible[0]) if len(eligible) else n+1
        # Conservative floating-error envelope: far larger than n*machine epsilon
        # for <=1500 positive recurrence and summation steps. Exact integer fallback.
        if any(abs(tails[j]-.01)<1e-9 for j in (k-1,k) if 0<=j<=n):
            k=exact_critical(n,m,k); near+=1
        out.append(k)
    return out,near
def prepare(maxn):
    rows=[]
    for n in range(1,maxn+1):
        ks=np.arange(n+2); arr=[binom.sf(ks-1,n,p) for p in P]
        for a,b in PRIORS:
            pmf=betabinom.pmf(np.arange(n+1),n,a,b)
            tail=np.r_[np.cumsum(pmf[::-1])[::-1],0.]
            arr.append(tail)
        rows.append(np.stack(arr,axis=1))
    return rows
def summarize(schedules,rows):
    allout=[]; near=0
    for name,width in schedules:
        crit,c=criticals(width); near+=c
        powers=np.array([rows[i][k] for i,k in enumerate(crit)])
        first=[int(np.flatnonzero(powers[:,j]>=.8)[0]+1) if np.any(powers[:,j]>=.8) else None for j in range(7)]
        points={str(n):dict(critical=crit[n-1],power=powers[n-1].tolist(),reached_by=[bool(np.any(powers[:n,j]>=.8)) for j in range(7)]) for n in POINTS if n<=len(width)}
        allout.append(dict(name=name,critical=crit,power=powers.tolist(),first=first,points=points))
    return allout,near
def compact(out):
    labels=['p55','p60','p65','p70','p75','beta_uniform','beta_jeffreys']; fresh=out[:256]
    summary={}
    for j,label in enumerate(labels):
        v=[r['first'][j] for r in fresh if r['first'][j] is not None]
        summary[label]={'min':min(v) if v else None,'max':max(v) if v else None,'median':float(np.median(v)) if v else None,'censored':len(fresh)-len(v),'points':{str(n):{'mean_power':float(np.mean([r['points'][str(n)]['power'][j] for r in fresh])),'min_power':min(r['points'][str(n)]['power'][j] for r in fresh),'max_power':max(r['points'][str(n)]['power'][j] for r in fresh),'fraction_reached':sum(r['points'][str(n)]['reached_by'][j] for r in fresh)/len(fresh)} for n in POINTS}}
    return {'fresh':summary,'special':{r['name']:{'first':r['first'],'points':r['points']} for r in out[256:]}}
def original():
    records=json.loads((D.parent/'n7_tiebreak_independent_recount_20261030/RECORDS.json').read_text())['POS']
    tied=[r for r in records if r['material']]
    widths=[r['width'] for r in tied]; wins=[bool(r['win']) for r in tied]
    assert len(records)==88 and len(widths)==40 and widths.count(2)==36 and widths.count(3)==4 and sum(wins)==26
    return widths,wins
def controls(start):
    checks={}
    # Predeclared examples: n=1 width 2 or 3, and n=2 mixed; all have no strict .01 rejection.
    for ws in ([2],[3],[2,3],[2]*7,[3]*5):
        c,_=criticals(ws)
        probs=[sum(math.prod((1/w if x else 1-1/w) for w,x in zip(ws,bits)) for bits in itertools.product([0,1],repeat=len(ws)) if sum(bits)>=k) for k in range(len(ws)+2)]
        exact=[exact_tail(len(ws),ws.count(3),k)[0]/exact_tail(len(ws),ws.count(3),k)[1] for k in range(len(ws)+2)]
        assert np.allclose(probs,exact,atol=1e-14)
        assert c[-1]==next(k for k,p in enumerate(exact) if p<.01)
    checks['enumeration_and_hand_schedules']='PASS'
    assert exact_tail(2,2,2)==(1,9) and exact_tail(2,0,2)==(1,4) and exact_tail(2,1,2)==(1,6)
    # Exact threshold tie for alpha=1/4 at n=2: inclusive tail = 1/4; strict excludes k=2.
    assert 4*exact_tail(2,0,2)[0]==exact_tail(2,0,2)[1]
    assert not (4*exact_tail(2,0,2)[0]<exact_tail(2,0,2)[1])
    checks['inclusive_tail_strict_boundary']='PASS'
    w,_=original(); c,_=criticals(w); assert c[-1]==28
    assert abs(binom.sf(27,40,.65)-.314313740)<1e-9
    assert binom.sf(c[-1]-1,40,1)==1 and binom.sf(c[-1]-1,40,0)==0
    checks['n40_and_extremes']='PASS'
    for a,b in PRIORS:
        for n,k in [(40,28),(90,55),(112,68)]:
            direct=sum(math.exp(math.lgamma(n+1)-math.lgamma(i+1)-math.lgamma(n-i+1)+betaln(i+a,n-i+b)-betaln(a,b)) for i in range(k,n+1))
            integ=quad(lambda x:binom.sf(k-1,n,x)*beta.pdf(x,a,b),0,1,epsabs=1e-12)[0]
            assert abs(direct-integ)<1e-11 and abs(direct-betabinom.sf(k-1,n,a,b))<1e-11
    checks['beta_sum_quadrature']='PASS'
    rng=np.random.default_rng(578000000); n=112; k=criticals([2]*n)[0][-1]; vals=[]
    for p in (.5,.75):
        analytic=binom.sf(k-1,n,p); observed=float(np.mean(rng.binomial(n,p,20000)>=k)); se=math.sqrt(analytic*(1-analytic)/20000)
        assert abs(observed-analytic)<=max(.02,5*se); vals.append(dict(p=p,analytic=analytic,observed=observed))
    assert vals[1]['observed']-vals[0]['observed']>=.5
    checks['pilot_mc']=vals
    dump(D/'CONTROLS.json',checks); checkpoint('controls',start,checks)
def simulate(out,schedules,start):
    lookup=dict(schedules); settings=[]
    for t,name in enumerate(['fresh_000','all_two','all_three','alternating']):
        widths=lookup[name]; result=next(r for r in out if r['name']==name)
        for n in (40,90,561):
            k=result['critical'][n-1]; w=np.array(widths[:n]); expected=exact_tail(n,int(np.sum(w==3)),k); size=expected[0]/expected[1]; assert 100*expected[0]<expected[1]
            rng=np.random.default_rng(578100000+t*1000+n)
            # Grouped null binomials are exactly the independent per-width null law.
            m=int(np.sum(w==3)); n2=n-m
            configs=[('null',size,rng.binomial(n2,.5,20000)+rng.binomial(m,1/3,20000))]
            for j,p in enumerate(P): configs.append((f'p{p}',binom.sf(k-1,n,p),rng.binomial(n,p,20000)))
            for j,(a,b) in enumerate(PRIORS):
                ps=rng.beta(a,b,20000); configs.append((['beta_uniform','beta_jeffreys'][j],betabinom.sf(k-1,n,a,b),rng.binomial(n,ps)))
            for model,expected_val,draw in configs:
                obs=float(np.mean(draw>=k)); se=math.sqrt(expected_val*(1-expected_val)/20000); tolerance=5*se+.005
                assert abs(obs-expected_val)<=tolerance,(name,n,model,obs,expected_val,tolerance)
                settings.append(dict(schedule=name,n=n,k=k,model=model,analytic=float(expected_val),observed=obs,tolerance=tolerance,seed=578100000+t*1000+n))
    dump(D/'SIMULATIONS.json',settings); checkpoint('simulation',start,{'settings':len(settings),'status':'PASS'})
def main():
    start=time.monotonic(); mode=sys.argv[1]; G.mkdir(exist_ok=True)
    if mode=='controls': controls(start); return
    if mode=='pilot':
        schedules=[(f'pilot_{i}',(2+(np.random.default_rng(578001000+i).random(1500)<.1)).astype(int).tolist()) for i in range(8)]
        t=time.monotonic(); rows=prepare(1500); out,near=summarize(schedules,rows); elapsed=time.monotonic()-t
        dump(D/'PILOT.json',dict(status='PASS',seconds=elapsed,conservative_main_seconds=elapsed*40,near_boundaries=near,first=[x['first'] for x in out])); checkpoint('pilot',start,{'seconds':elapsed,'conservative_main_seconds':elapsed*40}); return
    if mode=='main':
        original_w,_=original(); schedules=[(f'fresh_{i:03}',(2+(np.random.default_rng(578010000+i).random(1500)<.1)).astype(int).tolist()) for i in range(256)]
        schedules += [('all_two',[2]*1500),('all_three',[3]*1500),('alternating',[2,3]*750),('original_repeated',(original_w*38)[:1500])]
        dump(G/'schedules.json',schedules); checkpoint('generation',start,{'schedules':len(schedules)})
    elif mode=='rebuild': schedules=json.loads((G/'schedules.json').read_text())
    else: raise ValueError(mode)
    rows=prepare(1500); out,near=summarize(schedules,rows)
    assert out[-1]['first'][:5]==[561,182,90,52,33]
    summary=compact(out)
    target=G/('rebuild' if mode=='rebuild' else 'main'); dump(target/'prefixes.json',out); dump(target/'summary.json',summary)
    checkpoint(mode,start,{'near_boundaries':near,'schedule_count':len(schedules)})
    if mode=='main':
        dump(D/'SUMMARY.json',summary); simulate(out,schedules,start)
    else:
        assert (G/'main/prefixes.json').read_bytes()==(target/'prefixes.json').read_bytes()
        assert (G/'main/summary.json').read_bytes()==(target/'summary.json').read_bytes()
        dump(D/'REBUILD.json',{'status':'PASS','byte_identical':['prefixes.json','summary.json'],'seconds':time.monotonic()-start}); checkpoint('rebuild_comparison',start,'PASS')
if __name__=='__main__': main()
