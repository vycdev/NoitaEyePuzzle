"""Report-only censored lognormal CPU scaling, whole-packet bootstrap."""
import math,random,statistics,time
from runtime744 import *

def regression(rows):
    xs=[r['N']-9 for r in rows];ys=[math.log(max(r['value'],1e-6)) for r in rows];mx=statistics.mean(xs);my=statistics.mean(ys);xx=sum((x-mx)**2 for x in xs)
    if xx==0:return (my,0.)
    slope=sum((x-mx)*(y-my) for x,y in zip(xs,ys))/xx;return my-slope*mx,slope

def aft(rows):
    import numpy as np
    from scipy.optimize import minimize
    from scipy.special import log_ndtr
    x=np.array([r['N']-9 for r in rows],float);y=np.log(np.maximum([r['value'] for r in rows],1e-6));c=np.array([r['censored'] for r in rows],bool)
    observed=[r for r in rows if not r['censored']];a,b=regression(observed or rows);res=[math.log(r['value'])-a-b*(r['N']-9) for r in observed];sigma=max(.2,statistics.pstdev(res) if len(res)>1 else 1.)
    def objective(q):
        aa,bb,ls=q;s=math.exp(ls);z=(y-aa-bb*x)/s
        # Exact density for observed events, survival probability for lower bounds.
        return float(np.sum((.5*z[~c]**2+ls+.5*math.log(2*math.pi)))-np.sum(log_ndtr(-z[c])))
    fit=minimize(objective,[a,b,math.log(sigma)],method='L-BFGS-B',bounds=[(-30,30),(-5,5),(-5,5)],options=dict(maxiter=300))
    aa,bb,ls=map(float,fit.x);boundary=any(abs(v-lo)<1e-4 or abs(v-hi)<1e-4 for v,(lo,hi) in zip(fit.x,[(-30,30),(-5,5),(-5,5)]))
    return dict(intercept_at_N9=aa,slope=bb,sigma=math.exp(ls),N13_median=math.exp(min(700,aa+4*bb)),success=bool(fit.success),numerical_boundary=boundary,objective=float(fit.fun))

def main():
    begin=clock('stage5_before');rows=[]
    for r in read('STAGE2_ROWS.json'):
        out=read(r['output']);p=read(f'generated/solver/packet{r["tag"]}.input.json');events=out['classes']
        rows.append(dict(tag=r['tag'],N=p['params']['n'],m=p['params']['m'],L=sum(p['params']['lengths']),first=min((x['found_cpu'] for x in events),default=None),exhaustion=out['cpu'] if out['complete'] else None,bound=r['cpu'],complete=r['complete'],empty=out['complete'] and not events))
    n9=read('N9_PILOT_ROWS.json') if (ROOT/'N9_PILOT_ROWS.json').exists() else []
    if (ROOT/'N9_SAVED_ROWS.json').exists():n9 +=[r for r in read('N9_SAVED_ROWS.json') if 'output' in r]
    n11=read('N11_ROWS.json') if (ROOT/'N11_ROWS.json').exists() else []
    for r in n9+n11:
        p=read(f'generated/solver/packet{r["tag"]}.input.json');rows.append(dict(tag=r['tag'],N=p['params']['n'],m=p['params']['m'],L=sum(p['params']['lengths']),first=r['first_class_cpu'],exhaustion=r['exhaustion_cpu'],bound=r['cpu'],complete=r['complete'],empty=r['complete'] and not r['classes']))
    outputs={};rng=random.Random(744500000)
    for event in ['first','exhaustion']:
        exact=[dict(**r,value=r[event],censored=False) for r in rows if r[event] is not None]
        censored=[dict(**r,value=r['bound'],censored=True) for r in rows if r[event] is None and not (event=='first' and r['empty'])]
        allrows=exact+censored;fit=aft(allrows);boot=[];raw=[]
        groups={n:[r for r in allrows if r['N']==n] for n in sorted({r['N'] for r in allrows})}
        for rep in range(500):
            if time.monotonic()-begin['awake_seconds']-read('START.json')['monotonic']>850:break
            sample=[rng.choice(g) for g in groups.values() for _ in range(len(g))];f=aft(sample);raw.append(dict(rep=rep,**f));boot.append(f['N13_median'])
        boot.sort();save(f'generated/scale_{event}_bootstrap.json',raw)
        bad=sum(not r['success'] or r['numerical_boundary'] for r in raw)
        outputs[event]=dict(exact=len(exact),censored=len(censored),empty_no_first_event=sum(r['empty'] for r in rows) if event=='first' else 0,Ns=sorted(groups),model='log(CPU) = a + b*(N-9) + Normal(0,sigma); right-censored observations enter as survival probabilities, never exact event times',fit=fit,N13_parametric_median=fit['N13_median'],bootstrap95=[boot[int(.025*len(boot))],boot[min(len(boot)-1,int(.975*len(boot)))]] if boot else None,bootstrap_replicates=len(raw),bootstrap_nonconverged_or_boundary=bad,cap_aware_upper='UNBOUNDED without the lognormal extrapolation model' if censored else 'finite descriptive bootstrap conditional on model',qualification='Parametric extrapolation and bootstrap ranges are conditional on pooled source/length/multiplicity geometry. N and geometry are confounded. No distribution-free finite upper completion bound follows from a cap; numerical boundary/optimizer failures are reported rather than removed.')
    from math import comb,factorial,log2
    checks=comb(8,2)*factorial(9)*comb(9,2)**3
    save('SCALE_FORECAST.json',dict(rows=rows,fits=outputs,N83='N83 lies72 sites beyond N11 and uses A27/30 rather than A3. No N83 runtime is inferred.',cheap_check_count=dict(N9_A3_m1_containing_first_reader=checks,log2=log2(checks),below_2pow40=checks<=2**40,derivation='choose remaining2 readers from8 *9! common shuffles *choose(9,2)^3 one-swap action recipes; ignores no-double pruning, recipe collisions and SAT overhead; not a new solver reduction',N13_m1_full_upper=comb(12,2)*factorial(13)*comb(13,2)**3),post_hoc=True,weights=0,checkpoint=clock('stage5_checkpoint')))
if __name__=='__main__':main()
