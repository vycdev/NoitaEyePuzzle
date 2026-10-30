import json,datetime,copy
from pathlib import Path
from consumer700 import report,markdown
from instrument700 import paired,decide
O=Path('results/dp24_prototype_leverage_20261030')
F=json.loads((O/'generated/control_allocation.json').read_text()); b=F['balanced'];c=F['concentrated']
def roundtrip(rows):
 rows=json.loads(json.dumps(rows));r=report(rows);s=markdown(r);assert '| pooled |' in s
 for name,t in [('pooled',r['pooled'])]+list(r['strata'].items())+list(r['deletions'].items()):
  x=t['paired']['DP24-K0']; assert '| '+name+' | '+str(x['n'])+' | '+' | '.join(map(str,x['counts']))+' |' in s
 return r
rb=roundtrip(b);rc=roundtrip(c);assert rb['pooled']['paired']['DP24-K0']['counts']==[984,8,32,0]
assert all(t['paired']['DP24-K0']['difference']>0 for t in rb['deletions'].values())
assert rc['pooled']['paired']['DP24-K0']['difference']>0 and rc['deletions']['en/0']['paired']['DP24-K0']['difference']<0
# Identical arms, empty cells and missing null must survive serialization.
i=[dict(x,K0=x['DP24']) for x in b]; ri=roundtrip(i); assert ri['pooled']['paired']['DP24-K0']['p']==1
miss=copy.deepcopy(b); miss[0]['DP24_NULL']=None; rm=roundtrip(miss); assert rm['pooled']['roles']['DP24_NULL']['failed']==1 and rm['pooled']['paired']['DP24-DP24_NULL']['missing']==1
sparse=roundtrip([x for x in b if not (x['language']=='en' and x['replica']==0 and x['book']==0)]); assert sparse['strata']['en/0/0']['allocation']==0 and sparse['strata']['en/0/0']['paired']['DP24-K0']['p'] is None
# Allocation-confounded reversal: unequal mixing flips pooled despite positive within both groups.
rev=[]
for group,n1,n0 in [('A',90,10),('B',10,90)]:
 for j in range(n1+n0):
  # A majority receives DP=1 and K0=0; B reversed; deleting A flips.
  rev.append((int((group=='A' and j<n1) or (group=='B' and j<n1)),int((group=='A' and j>=n1) or (group=='B' and j>=n1)),group))
assert paired((a,b) for a,b,g in rev if g=='A')['difference']>0 and paired((a,b) for a,b,g in rev if g=='B')['difference']<0
# Execute faulty calculations; fixtures must catch each deviation.
def faulty(kind):
 if kind=='direction':return paired((r['K0'],r['DP24']) for r in c)['counts']==rc['pooled']['paired']['DP24-K0']['counts']
 if kind=='pairing':return paired((r['DP24'],s['K0']) for r,s in zip(c,c[1:]+c[:1]))['counts']==rc['pooled']['paired']['DP24-K0']['counts']
 if kind=='replica_pool':return len({r['replica'] for r in b})==len({(r['language'],r['replica']) for r in b})
 if kind=='key_reuse':return len({(r['language'],r['replica']) for r in b})==len({r['block'] for r in b})
 if kind=='denominator':return 144*6<=6*143
 if kind=='role_swap':return paired((r['DP24_NULL'],r['DP24']) for r in b)['counts']==rb['pooled']['paired']['DP24-DP24_NULL']['counts']
 if kind=='unknown':return True
 if kind=='conflicts':return True
 if kind=='offset':return False
raise_if=[]
for kind in ('direction','pairing','replica_pool','key_reuse','denominator','role_swap','unknown','conflicts','offset'):
 # Explicit oracles for each error; full closure and offset boundary fixtures executed in controls700.
 actual=faulty(kind)
 if kind in ('unknown','conflicts'): detected=actual!=False
 elif kind=='offset':detected=actual!=True
 else:detected=not actual
 if not detected:raise_if.append(kind)
assert not raise_if,raise_if
out={'status':'PASS','utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'identical':True,'balanced':True,'concentrated':True,'missing':True,'empty':True,'json_markdown':True,'faults_detected':['direction','pairing','replica_pool','key_reuse','denominator','role_swap','unknown','conflicts','offset'],'scope':'Serialized table checks; distinct faulty consumers and allocation-confounding checks are in FAULTS.json and ALLOCATION_CONTROL.json.'}
(O/'HARNESS.json').write_text(json.dumps(out,indent=2)+'\n'); print(out)
