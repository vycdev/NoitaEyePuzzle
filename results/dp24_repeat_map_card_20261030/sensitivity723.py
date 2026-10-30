from common723 import *
import report723 as R
import reducers723 as P
def run():
    import numpy as np
    clock('sensitivity_before');t=time.monotonic();rng=np.random.default_rng(723040001);base=load(D/'EXPECTED_FIXTURES.json')['selector_base'];out={};g=G/'sensitivity';g.mkdir(exist_ok=False)
    truth=dict(base,E8=.2);no=dict(base,R=0,J=0,M=0,E8=.2)
    assert P.select(truth)['E'] and not P.select(no)['E']
    save(g/'TEMPLATES.json',dict(event=truth,nonevent=no,states='0=neither,1=K0-only,2=DP24-only,3=both; every expanded row runs real selector',n=4096))
    for name,probs in [('contrast',(.01,.001,0)),('symmetric',(.0055,.0055,0))]:
        path=g/(name+'.jsonl');dp,ko,both=probs
        with path.open('w') as f:
            for i in range(2000):
                states=rng.choice(4,size=4096,p=[1-dp-ko-both,ko,dp,both]).tolist();f.write(canonical(dict(draw=i,states=states)))
        detected=0;results=[]
        for v in rows(path):
            by={};states=v['states'];gains=losses=0
            for block,state in enumerate(states):
                gains+=state==2;losses+=state==1
                for arm,event in [('DP24',bool(state&2)),('K0',bool(state&1))]:
                    metric=truth if event else no;s=P.select(metric);assert not s['E'] or s['Q'] and s['C5'];assert metric['M']==metric['R']-metric['J']
                    by[block,arm]=dict(s,block=block,id=arm)
            x=R.paired(by,range(4096),'DP24','K0','E');p=x['p_one_sided'];n=gains+losses;independent=sum(math.comb(n,k) for k in range(gains,n+1))/2**n if n else 1.
            assert math.isclose(p,independent,rel_tol=1e-12,abs_tol=1e-15);detected+=p<.01;results.append(dict(draw=v['draw'],gains=gains,losses=losses,p=p))
        interval=R.cp(detected,2000);out[name]=dict(probabilities_DP_only_K0_only_both=probs,allocations=2000,blocks_per_allocation=4096,detected=detected,exact95=interval,serialized_states=pin(path));save(g/(name+'_tests.json'),results)
    out['status']='PASS' if out['contrast']['exact95'][0]>.80 else 'SENSITIVITY_FAILED';out['seconds']=time.monotonic()-t;out['scope']='Specified surrogate contrast only; not power for natural DP24, rates near.001, H, or individual rare strata.';save(D/'SENSITIVITY.json',out)
    assert out['status']=='PASS';clock('sensitivity_checkpoint')
if __name__=='__main__':run()
