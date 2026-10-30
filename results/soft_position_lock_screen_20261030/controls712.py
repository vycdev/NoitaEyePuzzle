import collections,json,math
from pathlib import Path
from instrument712 import dense,sparse,score,calc,rank,fixture
from report712 import make,render,placement
D=Path(__file__).resolve().parent
b,e,_=fixture(71242)
for p in range(2,13):
 a=dense(b,p);assert a==sparse(b,p);assert [sum(r[j] for r in a) for j in range(p)]==[sum((len(x)+p-1-j)//p for x in b) for j in range(p)]
# Actual faulty consumers must disagree against truth.
checks={}
truth=dense(b,5);concat=dense([sum(b,[])],5);checks['concatenated_clock']=truth!=concat
rot=[x[1:]+x[:1] if i==0 else x for i,x in enumerate(b)];checks['body_specific_shift_can_change']=dense(rot,5)!=truth
# Dropping zero observations changes Pearson; selected period is not the menu maximum.
toy=[[2,0],[0,2]];bad=sum((n-1)**2 for row in toy for n in row if n);checks['dropped_zero_cells']=bad!=score(toy)[0]
z=[score(dense(b,p))[1] for p in range(2,13)];checks['selected_period']=max(z)!=z[0]
checks['rank_denominator']=rank(2,[1,2,2,3])!=sum(x>=2 for x in [1,2,2,3])/4
checks['strict_instead_of_ties']=rank(2,[1,2,2,3])!=(1+sum(x>2 for x in [1,2,2,3]))/5
rows=[]
for arm in ('K0','R_6_3','R_6_3_NULL'):
 for lang,vals in [('en',[1,2]),('fi',[8,9,10])]:
  for v in vals:rows.append({'id':arm,'language':lang,'T':v,'Z':[v]*11})
checks['pooled_language_rank']=rank(8,[1,2,8,9,10])!=rank(8,[8,9,10])
checks['row_key_swap']=make(rows)['K0/en']['T']['n']!=make(rows)['K0/fi']['T']['n']
assert all(checks.values()),checks
# All-undefined and constant-zero summary semantics and serialized consumer rehearsal.
rr=[{'id':'K0','language':'en','T':None,'Z':[None]*11},{'id':'R_6_3','language':'fi','T':0,'Z':[0]*11}]
s=make(rr);assert s['K0/en']['T']['band95']==[None,None] and s['K0/en']['T']['undefined']==1
assert s['R_6_3/fi']['T']['variance_zero'] and s['R_6_3/fi']['T']['zeros']==1
assert json.loads(json.dumps(s))==s and render(s)==render(json.loads(json.dumps(s)))
assert placement({'T':8},rows)['K0/en']['rank']==1/3
(D/'CONTROLS.json').write_text(json.dumps({'status':'PASS','faults_detected':checks,'undefined_and_zero_variance':'PASS','summary_and_placement_rehearsal':'PASS'},indent=2)+'\n')
print('PASS',checks)
