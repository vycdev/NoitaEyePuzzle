"""Derive the short lag fixture from explicit pair/index comparisons."""
import json, pathlib, datetime
from itertools import combinations
p=pathlib.Path(__file__).parent
seq=[[0,0,1,2,3,4],[0,0,4,2,9],[0,8,1]]
rows=[]
for i,j in combinations(range(3),2):
 a,b=seq[i],seq[j]; n=min(len(a),len(b)); fork=next((k for k in range(n) if a[k]!=b[k]),None)
 for lag in range(1,5):
  index=None if fork is None else fork+lag
  available=fork is not None and fork>0 and index<n
  rows.append(dict(pair=[i,j],fork=fork,lag=lag,index=index,available=available,equal=(a[index]==b[index]) if available else None))
hits=[sum(x['available'] and x['equal'] for x in rows if x['lag']==k) for k in range(1,5)]
opps=[sum(x['available'] for x in rows if x['lag']==k) for k in range(1,5)]
# Independently hand-enumerated eligible indices: (0,1): 3,4; (0,2): 2; (1,2): 2.
assert [(x['pair'],x['index'],x['equal']) for x in rows if x['available']]==[([0,1],3,True),([0,1],4,False),([0,2],2,True),([1,2],2,False)]
assert hits==[2,0,0,0] and opps==[3,1,0,0]
(p/'FIXTURE.json').write_text(json.dumps(dict(sequences=seq,rows=rows,hand_eligible_indices=['01:3 equal','01:4 unequal','02:2 equal','12:2 unequal'],hits=hits,opportunities=opps,utc=datetime.datetime.now(datetime.timezone.utc).isoformat()),indent=2)+'\n')
print('fixture derived:',hits,opps)
