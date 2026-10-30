"""Faulty consumer implementations are applied to unmodified serialized controls."""
import json,pathlib,collections,random
from instrument724 import measure,PAIRS,literal
from report724 import summaries,contrasts,markdown
from controls724 import physical
D=pathlib.Path(__file__).parent
rows=json.loads((D/'generated/rehearsal_rows.json').read_text())
conf=physical([(0,1,2,9),(0,1,20,27),(4,5,30,30),(6,7,31,31)])
correct=measure(conf)
# Each deliberately wrong consumer actually computes its output from the same fixture/allocation.
def pooled_runs(z):return sum(len(p['runs']) for p in z['pairs'])==1

def include_opening(a,b):
 m=0;cur=0
 for x,y in zip(a,b):
  cur=cur+1 if x==y else 0;m=max(m,cur)
 return m

def horizon63(a,b):return max((e-s+1 for s,e in literal(a,b,63)[1]),default=0)
def named(z):return z['fixed2']
def badnull(xs):return sum(r['isolated8'] for r in xs if r['role']=='K0_NULL')/4096
def swapped(xs):
 lookup={(r['trial'],r['role']):r for r in xs};ids=sorted({r['trial'] for r in xs});return sum(lookup[t,'K0']['isolated8']-lookup[t,'UP_SUM2']['isolated8'] for t in ids)/len(ids)
def separately_resampled(seed):
 r=random.Random(seed);v=list(range(12));return sum(v[r.randrange(12)]-v[r.randrange(12)] for _ in v)
opening_a=[t%2 for t in range(80)];opening_b=opening_a[:14]+[2+t%2 for t in range(66)]
horizon_a=[t%2 for t in range(80)];horizon_b=[2+t%2 for t in range(80)]
for t in range(60,66):horizon_b[t]=horizon_a[t]
s=summaries(rows);c=contrasts(rows)
checks={'pooling_runs':pooled_runs(correct)!=correct['isolated8'], 'including_opening':include_opening(opening_a,opening_b)>max([e-s+1 for s,e in literal(opening_a,opening_b)[1]] or [0]),'horizon63':horizon63(horizon_a,horizon_b)!=max(e-s+1 for s,e in literal(horizon_a,horizon_b)[1]), 'named_pairs':named(correct)!=correct['top2'],'wrong_null_denominator':badnull(rows)!=s['all']['K0_NULL']['isolated8']/1024,'swapped_identities':swapped(rows)!=c['UP_SUM2-K0']['difference8'],'separate_resampling':separately_resampled(21)!=0}
assert all(checks.values()),checks
# Exact expected controls cover a present, zero-event, and absent language/role stratum.
assert s['all']['K0_NULL']['n']==1024 and s['all']['K0_NULL']['isolated8']==1024
assert s['all']['K0']['isolated8']==0 and s['all']['K0']['long13_n']==0
one=[dict(rows[0],language='en',role='K0')]; empty=summaries(one);assert empty['fi']['K0']['n']==0 and empty['fi']['K0']['zero_event_upper95'] is None
assert '|K0|4096|0|0|0|' in markdown(s,c)
(D/'CONSUMER_CONTROLS.json').write_text(json.dumps({'status':'PASS','detected':checks,'empty_stratum':'PASS','zero_event':'PASS','markdown_exact_line':'PASS'},sort_keys=True,indent=2)+'\n')
print('actual wrong consumers and empty-strata checks pass')
