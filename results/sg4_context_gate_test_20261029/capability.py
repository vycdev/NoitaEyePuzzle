"""Step248: unchanged GX-S0 score-level alternative, single-arm exact tests."""
from common import *
import stats
import numpy as np
from scipy.stats import beta, binom
from fractions import Fraction
import itertools

B=4096
SEED=248900001
SAVED=Path('/Users/vycdev/code/NoitaEyePuzzle/results/joint_corner_encoder_20261029/generated/pilot_scores.jsonl')

def sign_ps(d):
    pos=(d>1e-12).sum(axis=1);neg=(d< -1e-12).sum(axis=1)
    return binom.sf(pos-1,pos+neg,.5)

def lower(k,n):return float(beta.ppf(.05,k,n-k+1)) if k else 0.

def load_proxy():
    manifest=ROOT/'results/joint_corner_encoder_20261029/GENERATED_MANIFEST.json'
    got=pin(SAVED);want=next(x for x in json.loads(manifest.read_text())['files'] if x['path']==str(SAVED))
    assert all(got[k]==want[k] for k in ['bytes','sha256'])
    by={(s['id'],s['trial']):s for s in rows(SAVED) if not s['control']}
    tt=sorted(t for a,t in by if a=='GX-S0');assert len(tt)==32
    a=np.array([[by['TB3-S0',t]['S2'],by['TB3-S0',t]['E8'],by['GX-S0',t]['S2'],by['GX-S0',t]['E8'],sum(by['GX-S0',t]['bin_opportunities'][:2]),sum(by['GX-S0',t]['bin_opportunities'][2:4]),int(by['TB3-S0',t]['language']=='fi')] for t in tt],float)
    return a,by,tt,[got,pin(manifest)]

def magnitude_decision(ds):
    """Certify the exact rational sign-flip tail decision, without Monte Carlo.

    Tail = P(subset(abs(d)) <= sum(negative abs(d))). Floor weights on
    an integer grid. Every subset's rounding remainder is in [0,R].
    Exact integer DP counts bound the inclusive rational tail. Refine until
    both bounds give the same strict alpha=.01 decision. No approximate p
    or randomized tie breaking is used. The original E8 differences remain
    exact fractions; only a bounding grid is introduced.
    """
    ds=[Fraction(d) for d in ds if d]
    if not ds:return False,dict(lower=1.,upper=1.,scale=0)
    weights=[abs(d) for d in ds];target=sum(-d for d in ds if d<0);den=1<<len(ds)
    for scale in [100,1000,10000,100000,1000000]:
        w=[int(x*scale) for x in weights]
        R=sum(x*scale-v for x,v in zip(weights,w));T=target*scale
        # Guaranteed included if integer sum + total remainder <= T;
        # possibly included only if integer sum <= T.
        lo=math.floor(T-R);hi=math.floor(T)
        if hi<0:return True,dict(lower=0.,upper=0.,scale=scale)
        dp=np.zeros(hi+1,dtype=object);dp[0]=1
        for v in w:
            if v==0:dp*=2
            elif v<=hi:dp[v:]=dp[v:]+dp[:-v]
        L=int(sum(dp[:max(0,lo+1)]));U=int(sum(dp))
        if U*100<den or L*100>=den:
            return U*100<den,dict(lower=L/den,upper=U/den,scale=scale,lower_count=L,upper_count=U,denominator=den)
    if len(ds)<=20:
        observed=sum(ds)
        num=sum(sum(s*d for s,d in zip(signs,ds))>=observed for signs in itertools.product([-1,1],repeat=len(ds)))
        return num*100<den,dict(lower=num/den,upper=num/den,scale=scale,exact_enumeration=True)
    raise RuntimeError('Exact permutation decision not certified at fixed refinement cap')

def run():
    clock('Stage1 before single-arm capability')
    plan=dict(replications=B,seed=SEED,sample_sizes=[48,64],alternative=dict(E8_decrease=.10,S2_increase=15),proxy='unchanged saved GX-S0 versus TB3-S0',integer_rounding='same as238; S2 stochastic rounding then early stochastic rounding; no clipping',balance='equal EN/FI with replacement within strata',binding='E8 positive mean and exact inclusive paired sign p<.01; one-sided95 CP power lower>=.80',S2='sign diagnostic and joint power also reported; not binding',magnitude='exact rational paired sign-flip permutation decisions certified by integer-DP bounds; diagnostic only',code_pin=pin(__file__),frozen_before_power_utc=dt.datetime.now(dt.timezone.utc).isoformat())
    save('CAPABILITY_PLAN.json',plan)
    base,by,tt,pins=load_proxy();save('SAVED_PINS.json',dict(pins=pins))
    d0=np.column_stack([base[:,3]-base[:,1],base[:,2]-base[:,0]])
    floors=stats.paired_shift([float(x) for x in -d0[:,0]]);floors.pop('attainable_Holm3_floor')
    byn={};chosen=None
    for n in [48,64]:
        clock(f'Stage1 before n{n} power')
        r=np.random.default_rng(SEED+n);en=np.where(base[:,6]==0)[0];fi=np.where(base[:,6]==1)[0]
        ix=np.column_stack([r.choice(en,(B,n//2)),r.choice(fi,(B,n//2))]).reshape(B,2,n//2).transpose(0,2,1).reshape(B,n)
        a=base[ix];sadd=15-float((base[:,2]-base[:,0]).mean());eadd=float((base[:,1]-base[:,3]).mean())-.1
        assert np.all((base[:,3]+eadd>=0)&(base[:,3]+eadd<=1))
        newS=a[:,:,2]+math.floor(sadd)+(r.random((B,n))<sadd%1)
        target=(a[:,:,3]+eadd)*newS;early=np.floor(target)+(r.random((B,n))<target%1)
        assert np.all(newS>0) and np.all(early>=0) and np.all(early<=newS)
        assert np.all(early<=a[:,:,4]) and np.all(newS-early<=a[:,:,5])
        dE=a[:,:,1]-early/newS;dS=newS-a[:,:,0];pE=sign_ps(dE);pS=sign_ps(dS)
        hitE=(pE<.01)&(dE.mean(axis=1)>0);hitS=(pS<.01)&(dS.mean(axis=1)>0)
        # Same 4096 planted replicates; exact-test decisions on rational E8.
        decisions=[];certs=[];started=time.monotonic()
        for j in range(B):
            ds=[Fraction(round(a[j,k,1]*a[j,k,0]),int(a[j,k,0]))-Fraction(int(early[j,k]),int(newS[j,k])) for k in range(n)]
            reject,cert=magnitude_decision(ds);decisions.append(reject and sum(ds)>0);certs.append(cert)
            if (j+1)%512==0:clock(f'Stage1 n{n} exact magnitude {j+1}/{B}')
        k=int(hitE.sum());joint=int((hitE&hitS).sum());km=sum(decisions)
        z=dict(n=n,E8_detections=k,E8_power=k/B,lower95=lower(k,B),pass_power=lower(k,B)>=.8,S2_detections=int(hitS.sum()),S2_power=float(hitS.mean()),joint_detections=joint,joint_power=joint/B,joint_lower95=lower(joint,B),mean_E8_decrease=float(dE.mean()),mean_S2_increase=float(dS.mean()),planted_ties=dict(min=int((abs(dE)<=1e-12).sum(axis=1).min()),max=int((abs(dE)<=1e-12).sum(axis=1).max())),magnitude=dict(detections=km,power=km/B,lower95=lower(km,B),all_exact_decisions_certified=True,replications=B,max_scale=max(c['scale'] for c in certs),seconds=time.monotonic()-started),integer_counts_and_opportunity_caps=True)
        byn[str(n)]=z
        np.savez_compressed(GEN/f'power_n{n}.npz',ix=ix,S2=newS,early=early,sign_p=pE,magnitude=np.array(decisions),magnitude_lower=np.array([c['lower'] for c in certs]),magnitude_upper=np.array([c['upper'] for c in certs]))
        if chosen is None and z['pass_power']:chosen=n
        clock(f'Stage1 n{n} checkpoint power={k/B} lower={z["lower95"]}')
    z=dict(status='PASS' if chosen else 'CAPABILITY FAIL',pass_capability=chosen is not None,pilot_n=chosen,by_n=byn,actual_tied_floor=floors,TB3_self_floor=stats.paired_shift([0.]*32)['attainable_raw_floor'],proxy_variance=dict(E8=float(np.var(d0[:,0],ddof=1)),S2=float(np.var(d0[:,1],ddof=1)),sample_n=32,orientation='GX-S0 minus TB3-S0'),scope='conditional score-level proxy planning, no fresh physical packets')
    save('CAPABILITY.json',z);clock('Stage1 capability complete checkpoint');return z

if __name__=='__main__':run()
