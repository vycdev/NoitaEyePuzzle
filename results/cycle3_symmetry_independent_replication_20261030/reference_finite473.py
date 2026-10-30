import json,sys,os,itertools,hashlib,time
from pathlib import Path
from independent473 import *
R=Path(__file__).resolve().parent; G=R/'generated'; sys.path.insert(0,str(G/'reference'))
import experiment as ref

def norm(key): return (tuple(key['deck']),tuple(tuple(t) for t in key['actions']))
start=time.monotonic(); summary=[]
for n,words in [(4,[[0,1],[1,0]]),(5,[[0],[1]])]:
    rows=json.loads((G/f'finite_n{n}.json').read_text()); total=[0,0]
    for row in rows:
        p={'n':n,'reads':[0,2],'shuffle':list(range(1,n))+[0],'words':words,'cipher':row['cipher']}
        for i,(arm,field) in enumerate([('baseline','baseline'),('variant','symmetry')]):
            got={norm(json.loads(s)) for s in ref.projected_fiber(p,arm)}
            expected={(tuple(x[0]),tuple(map(tuple,x[1]))) for x in row[field]}
            assert got==expected;total[i]+=len(got)
    summary.append({'n':n,'packets':len(rows),'reference_baseline':total[0],'reference_canonical':total[1],'all_projected_fibres_equal':True})
(R/'REFERENCE_FINITE.json').write_text(json.dumps({'after_count_seal':True,'results':summary,'elapsed_s':time.monotonic()-start,'n4_published_baseline':600,'n4_published_canonical':552,'n5_published_domain':'452 used N3/A1 instead; no N5 publication to compare'},indent=2)+'\n')
print(summary)
