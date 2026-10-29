"""Fixed 2048-replicate score-level power and null experiment, namespace 257000000."""
import json,random,time
from fractions import Fraction
from pathlib import Path
from scipy.stats import beta
from exact_tests_257 import test,holm,midranks
from math import comb
from collections import defaultdict
O=Path(__file__).resolve().parent
REPS=2048

def draw(seed,planted):
    rng=random.Random(seed); outputs=[]
    for k in range(9):
        strata=[]
        for n_on in (5,6):
            flags=[i<n_on for i in range(128)]
            if k<6:
                vals=[rng.random() < (.1 if planted and flag else .95) for flag in flags]
            else:
                raw=[rng.gauss(2 if planted and flag else 0,1) for flag in flags]
                # Decimal rounding creates ties while preserving a two-sigma
                # shift to within at most .05 per observation.
                vals=[round(x,1) for x in raw]
            strata.append((vals,flags))
        outputs.append(strata)
    return outputs

def alternate(data,binary):
    """Independent labelled-element DP and integer centered-tail check."""
    parts=[];obs=0;center=Fraction();den=1
    for vals,flags in data:
        n=len(vals);k=sum(flags)
        if binary: scores=[int(v) for v in vals]
        else:
            scores=[sum(y<x for y in vals)*2+sum(y==x for y in vals)+1 for x in vals]
        obs+=sum(x for x,f in zip(scores,flags) if f);center+=Fraction(k*sum(scores),n);den*=comb(n,k)
        dp=[defaultdict(int) for _ in range(k+1)];dp[0][0]=1
        for v in scores:
            for j in range(k,0,-1):
                for s,c in list(dp[j-1].items()):dp[j][s+v]+=c
        parts.append(dp[k])
    numer=0;dist=abs(obs*center.denominator-center.numerator)
    for a,x in parts[0].items():
        for b,y in parts[1].items():
            if abs((a+b)*center.denominator-center.numerator)>=dist:numer+=x*y
    assert sum(parts[0].values())*sum(parts[1].values())==den
    return Fraction(numer,den)

def interval(c,n,level=.95):
    a=(1-level)/2
    return [0 if c==0 else float(beta.ppf(a,c,n-c+1)),1 if c==n else float(beta.ppf(1-a,c+1,n-c))]

def main():
    started=time.monotonic();counts={'planted':[0]*9,'null':[0]*9};family={'planted':0,'null':0};fixed=[]
    for i in range(REPS):
        for mode,plant in (('planted',True),('null',False)):
            data=draw(257000000+2*i+(0 if plant else 1),plant)
            tests=[test(x,binary=k<6) for k,x in enumerate(data)]
            ps=[Fraction(t['numerator'],t['denominator']) for t in tests]
            adj,dec=holm(ps)
            counts[mode]=[a+int(b) for a,b in zip(counts[mode],dec)];family[mode]+=any(dec)
            if i in (0,1024):
                independent=[alternate(x,k<6) for k,x in enumerate(data)];assert ps==independent
                _,idec=holm(independent);assert dec==idec
                fixed.append({'replicate':i,'mode':mode,'p_exact':list(map(str,ps)),'decisions':dec,'independent':'PASS'})
        if (i+1)%256==0: print('pilot',i+1,flush=True)
    lower=[float(beta.ppf(.05,c,REPS-c+1)) if c else 0 for c in counts['planted']]
    out={'status':'PASS' if min(lower)>=.8 else 'FAIL','replicates':REPS,'seed_namespace':257000000,'planted_rejections':counts['planted'],'one_sided_95_power_lower':lower,'null_rejections':counts['null'],'null_95_exact_intervals':[interval(c,REPS) for c in counts['null']],'null_any_rejection':family['null'],'null_any_95_exact_interval':interval(family['null'],REPS),'fixed_independent':fixed,'raw_continuous_law':'independent N(2,1) on onset and N(0,1) elsewhere; null N(0,1) throughout, rounded to one decimal to retain ties','binary_law':'independent Bernoulli .10 onset vs .95 non-onset; null .95 throughout','elapsed_seconds':time.monotonic()-started}
    (O/'POWER_257.json').write_text(json.dumps(out,indent=2)+'\n');print(json.dumps(out),flush=True)
if __name__=='__main__':main()
