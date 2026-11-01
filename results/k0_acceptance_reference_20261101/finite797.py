print('797_FINITE_ENTRY',flush=True)
import faulthandler
faulthandler.enable()
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from common797 import *
import itertools,csv,math
from collections import Counter
import observer797 as O,kernel797 as K
def sublists(xs):
    return [list(p) for k in range(len(xs)+1) for p in itertools.permutations(xs,k)]
def configs(n):
    return [(f,g) for f in sublists(list(range(0,n,2))) for g in sublists(list(range(1,n,2)))]
def parity(p):return sum(p[i]>p[j] for i in range(len(p)) for j in range(i+1,len(p)))%2
def run(mode,outdir):
    entry('finite_'+mode);require_controls();started=time.monotonic();outdir=Path(outdir);outdir.mkdir(parents=True,exist_ok=True)
    counts=Counter();by_n={};diff=[];endpoints=0;minimum_positive=None
    with (outdir/'verdicts.csv').open('w') as f:
      writer=csv.writer(f,lineterminator='\n');writer.writerow(['N','pool','S','readmask','domain','numerators_DEN_B24'])
      for n in range(6):
        nc=Counter();first5=False
        for ci,(wf,wn) in enumerate(configs(n)):
          w=wf+wn;valid=O.domain(n,wf,wn,w)
          if mode=='pilot' and n==5:
            if not valid or first5:continue
            first5=True
          if valid:
            dist=O.full_distribution(n,wf,wn,w);endpoints+=len(dist)
            assert all(parity(p)==0 for p in dist)
            assert sum(dist.values())==K.DEN
            # This is full-permutation propagation, then an endpoint census;
            # no one-card transition law is used on the physical side.
            phys={};marg={}
            for mask in range(2**n):
                r=[i for i in range(n) if mask>>i&1]
                phys[mask]=[sum(weight for cards,weight in dist.items() if cards.index(t) not in r) for t in range(n)]
                marg[mask]=K.probabilities(n,wf,wn,w,r)
                assert phys[mask]==marg[mask]
          for si,s in enumerate(itertools.permutations(range(n))):
            for mask in range(2**n):
                nc['frames']+=1
                if not valid:
                    nc['invalid']+=1;writer.writerow([n,ci,si,mask,'INVALID_DOMAIN','']);continue
                r=[i for i in range(n) if mask>>i&1]
                a=[marg[mask][s.index(v)] for v in r];b=[phys[mask][s.index(v)] for v in r]
                nc['valid']+=1;nc['letters']+=len(a);nc['zero']+=sum(v==0 for v in a);nc['positive']+=sum(v>0 for v in a)
                if a!=b:diff.append(dict(n=n,pool=ci,S=si,mask=mask))
                for v in a:
                    if v>0:minimum_positive=v if minimum_positive is None else min(minimum_positive,v)
                writer.writerow([n,ci,si,mask,'VALID',';'.join(map(str,a))])
        by_n[str(n)]=dict(nc);counts.update(nc);heartbeat()
    assert not diff
    # Fixed cross-mass sensitivity and zero/positive controls, before any full run.
    wf=[0,2];wn=[1,3];w=wf+wn;r=[0,2,4]
    d0=O.full_distribution(5,wf,wn,w);d1=O.full_distribution(5,wf,wn,w,K.B//2)
    v0=K.probabilities(5,wf,wn,w,r);v1=K.probabilities(5,wf,wn,w,r,K.B//2)
    for t in range(5):
        assert sum(m for p,m in d0.items() if p.index(t) not in r)==v0[t]
        assert sum(m for p,m in d1.items() if p.index(t) not in r)==v1[t]
    assert v0[4]==v1[4]==0 and v0[0]>0 and v1[0]>0 and v0[0]!=v1[0]
    elapsed=time.monotonic()-started
    totalframes=sum(len(configs(n))*math.factorial(n)*2**n for n in range(6))
    forecast=4*elapsed*totalframes/max(counts['frames'],1)+300
    passed=(not diff and forecast<3300 and forecast<9300-(time.time()-START))
    result=dict(mode=mode,passed=passed,counts=dict(counts),by_N=by_n,differences=diff,full_permutation_endpoints=endpoints,
       zero_positive_pilot=True,changed_cross_detected=True,changed_cross_exact=True,parity_even=True,
       minimum_positive_numerator=str(minimum_positive),denominator=str(K.DEN),elapsed_s=elapsed,forecast_full_plus_validation_s=forecast,
       expected_full_frames=totalframes,csv_sha256=sha(outdir/'verdicts.csv'),csv_bytes=(outdir/'verdicts.csv').stat().st_size)
    write(outdir/'summary.json',result);checkpoint('finite_'+mode+'_complete',counts=dict(counts),forecast_s=forecast);return result
if __name__=='__main__':
    mode=sys.argv[1];out=Path(sys.argv[2]) if len(sys.argv)>2 else G/mode
    if mode=='full':assert read(D/'PILOT.json')['passed']
    r=run(mode,out)
    write(D/('PILOT.json' if mode=='pilot' else 'FINITE.json'),r)
