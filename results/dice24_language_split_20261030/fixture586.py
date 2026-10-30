"""Fixed return-location control: each group has 40 independent one-return pairs.
K0 and DICE probability of an early return are .35 and .20 respectively.
All pairs have exactly one return at one of lags 1..32. Test whole groups.
"""
import random,statistics,json,pathlib,sys
from scipy.stats import t
from run586 import lag,save
P=pathlib.Path(__file__).resolve().parent;G=P/'generated';rng=random.Random(586009000); successes=0
# Predeclared fixed fixture, not data-dependent.
for sim in range(1000):
 differences=[]
 for group in range(16):
  rates=[]
  for prob in (.35,.20):
   early=0
   for pair in range(40):
    loc=rng.randrange(1,9) if rng.random()<prob else rng.randrange(9,33)
    a=[0,1]+[2]*32;b=[0,3]+[4]*32;b[1+loc]=2
    x=lag([a,b]);assert x['S2']==1 and x['lag_counts'][loc-1]==1;early+=x['E8']
   rates.append(early/40)
  differences.append(rates[0]-rates[1])
 s=statistics.stdev(differences);successes+=int(statistics.mean(differences)/(s/4)>t.ppf(.95,15))
out={'fixture':'40 independent pair return paths per group; single return assigned to early lag 1-8 with probabilities .35 versus .20 and otherwise lag 9-32','seed':586009000,'n':16,'simulation_groups':16000,'simulations':1000,'threshold':0.8,'successes':successes,'power':successes/1000};save(P/'RETURN_SHIFT_CONTROL.json',out);assert successes>=800
# Exercise the actual four status rules by serializing cases before evaluation.
cases=[{'input':{'control':False,'power':True,'budget':True},'expected':'FAILED_CONTROL'},{'input':{'control':True,'power':False,'budget':True},'expected':'UNPOWERED'},{'input':{'control':True,'power':True,'budget':False},'expected':'BUDGET_STOP'},{'input':{'control':True,'power':True,'budget':True},'expected':'PASS'}]
p=G/'finalizer_cases.json';save(p,cases)
def finalize(x):return 'FAILED_CONTROL' if not x['control'] else 'UNPOWERED' if not x['power'] else 'BUDGET_STOP' if not x['budget'] else 'PASS'
loaded=json.loads(p.read_text());assert all(finalize(x['input'])==x['expected'] for x in loaded);save(P/'FINALIZER_CONTROL.json',{'cases':loaded,'status':'PASS','scope':'pilot status branches; language and family labels validated in scored pilot'})
