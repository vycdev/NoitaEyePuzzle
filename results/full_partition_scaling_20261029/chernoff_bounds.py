"""Additional nonasymptotic confidence tightening, without new observations.

For iid X in[0,1], convexity gives E exp(tX)<=1-mu+mu exp(t).
Chernoff optimization gives exp(-m*D_Ber(x||mu)) tails, for nonbinary X too.
Invert each tail at delta=1e-5 and intersect the frozen intervals. Coverage
is charged by union bound to both methods; no change to cohort or outputs.
"""
import copy
import json
import math
from common import ROOT,clock,save
from source_bounds import parameters,source_entropy

def kl(x,p):
    if p<=0:return 0. if x==0 else math.inf
    if p>=1:return 0. if x==1 else math.inf
    return (x*math.log(x/p) if x else 0.)+((1-x)*math.log((1-x)/(1-p)) if x<1 else 0.)

def interval(values,B,delta=1e-5):
    x=max(0.,min(1.,sum(values)/(len(values)*B)));target=math.log(1/delta)/len(values)
    lo,hi=0.,x
    if x>0:
        for _ in range(100):
            mid=(lo+hi)/2
            if kl(x,mid)>target:lo=mid
            else:hi=mid
        lower=lo
    else:lower=0.
    lo,hi=x,1.
    if x<1:
        for _ in range(100):
            mid=(lo+hi)/2
            if kl(x,mid)>target:hi=mid
            else:lo=mid
        upper=hi
    else:upper=1.
    return [max(0.,B*lower-1e-8),min(B,B*upper+1e-8)]

def intersect(a,b):
    out=[max(a[0],b[0]),min(a[1],b[1])]
    assert out[0]<=out[1]+1e-10
    return out

def main():
    clock('chernoff_tightening_before')
    prior=json.loads((ROOT/'POSTERIOR_SUMMARY.json').read_text());out=copy.deepcopy(prior['cells'])
    penalties=json.loads((ROOT/'SCALING.json').read_text())['key_penalties']
    for c in out:
        n,scale=c['N'],c['scale'];rows=[r for r in prior['rows'] if r['N']==n and r['scale']==scale]
        B=penalties[str(n)]['bits'];h=source_entropy(parameters(n,scale))
        hc=interval([r['H_conditional'] for r in rows],B)
        bs=interval([r['Bayes_class'] for r in rows],1)
        bl=interval([r['ball_lower'] for r in rows],1)
        bu=interval([r['ball_upper'] for r in rows],1)
        c['H_conditional']['interval']=intersect(c['H_conditional']['interval'],hc)
        c['Bayes_class']['interval']=intersect(c['Bayes_class']['interval'],bs)
        c['Bayes_98ball']=intersect(c['Bayes_98ball'],[bl[0],bu[1]])
        c['MI_full_bits']=[max(0.,h['H_P_lower']-c['H_conditional']['interval'][1]-1e-8),
                           h['H_P_upper']-c['H_conditional']['interval'][0]+1e-8]
        c['additional_KL_intervals']=dict(H=hc,class_success=bs,ball_lower=bl,ball_upper=bu)
    failure=prior['confidence_failure_upper']+len(out)*4*2e-5
    save('POSTERIOR_KL_BOUNDS.json',dict(cells=out,old_failure_upper=prior['confidence_failure_upper'],
       additional_failure_upper=len(out)*4*2e-5,combined_failure_upper=failure,
       simultaneous_coverage_lower=1-failure,
       scope='Posthoc mathematical confidence tightening only; all original frozen intervals and posteriors preserved, all additional tails explicitly charged. No new cases, tuning, gate credit or output changes.',
       checkpoint=clock('chernoff_tightening_checkpoint')))
    print({(c['N'],c['scale']):(c['MI_full_bits'],c['Bayes_class']['interval'],c['Bayes_98ball']) for c in out})

if __name__=='__main__':main()
