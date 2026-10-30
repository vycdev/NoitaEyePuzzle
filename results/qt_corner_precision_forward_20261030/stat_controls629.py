import json,math,pathlib
import numpy as np
from scipy.stats import beta
from stat629 import consume,power
D=pathlib.Path(__file__).resolve().parent
cases=[([256,0,0,0],True,'ADVANTAGE_UNRESOLVED'),([1,1,1,1],True,'ADVANTAGE_UNRESOLVED'),([0,0,8,0],True,'QT_CORNER_ADVANTAGE'),([0,8,0,0],True,'ADVANTAGE_UNRESOLVED'),([],True,'INVALID_INPUT'),([0,0,0,0],True,'EMPTY_INPUT'),(None,True,'MISSING_INPUT'),([1,0,0,0],False,'FAILED_CONTROL')]
for c,v,s in cases: assert consume(c,v)['status']==s
r=np.random.default_rng(629400000); out={}
for label,probs in [('alternative',[58/64,1/64,5/64,0]),('null',[58/64,3/64,3/64,0])]:
    n=10000; wins=0
    for c in r.multinomial(256,probs,size=n): wins+=consume([int(x) for x in c])['status']=='QT_CORNER_ADVANTAGE'
    lo=beta.ppf(.025,wins,n-wins+1) if wins else 0;hi=beta.ppf(.975,wins+1,n-wins) if wins<n else 1
    out[label]={'cohorts':n,'wins':wins,'rate':wins/n,'interval95':[float(lo),float(hi)]}
exact=power(5/64,1/64);null=power(3/64,3/64)
assert exact>=.8 and out['alternative']['rate']>=.8 and null<=.05
out.update(status='PASS',alternative_exact_power=exact,null_exact_size=null,cases=[{'counts':a,'valid':b,'expected':c} for a,b,c in cases],note='Each serialized cohort traverses the same JSON/Markdown producer and consumer as the verdict.')
(D/'STAT_CONTROLS.json').write_text(json.dumps(out,indent=2)+'\n');print(json.dumps(out,indent=2))
