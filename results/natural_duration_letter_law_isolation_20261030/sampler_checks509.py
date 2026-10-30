from law509 import inject,shared,validate_tuple
from preflight509 import probs,F,checkpoint,HERE
from collections import Counter
import json, math

def main():
    checkpoint('sampler_checks_start'); p=[.1,.2,.3,.4]; n=40000;rows=[]
    for g in range(1,5):
        tuples=[inject(p,g,509200000,i) for i in range(n)]
        assert tuples==[inject(p,g,509200000,i) for i in range(n)]
        one,two=probs([F(1,10),F(2,10),F(3,10),F(4,10)],g)
        c=Counter(t[0] for t in tuples)
        err=max(abs(c[a]/n-float(one[a])) for a in range(4));assert err<.015
        if g>1:
            cc=Counter(tuple(t[:2]) for t in tuples);err2=max(abs(cc[a,b]/n-float(two[a][b])) for a in range(4) for b in range(4));assert err2<.015
        else:err2=None
        rows.append({'g':g,'max_one_marginal_error':err,'max_two_marginal_error':err2})
    for t,g in [([0,0],2),([0],2),([0,4],2)]:
        try:validate_tuple(t,g,4)
        except ValueError:pass
        else:raise AssertionError('accepted illegal tuple')
    x=Counter(shared(p,509200001,i) for i in range(n));assert max(abs(x[i]/n-p[i]) for i in range(4))<.015
    (HERE/'SAMPLER_CHECKS.json').write_text(json.dumps({'status':'PASS','diagnostic_only':True,'samples_per_class_count':n,'rows':rows,'illegal_repeat_missing_class_and_range':'rejected','shared_marginal':'PASS','tags':'SHA256(seed,tick,subset/index,shuffle/index,shared/0); uniform and weighted arms receive identical tag values','limitation':'Sampling verification is synthetic and is not a pilot or a test of the complete pipeline'},indent=2)+'\n')
    checkpoint('sampler_checks_complete')
if __name__=='__main__':main()
