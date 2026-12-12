"""Explain the gap between the all-split bound and observed savings."""
from splits import *

start=time.monotonic()
_,rows=load()
v=blocks(rows,RUNS)
s=json.loads((OUT/'splits.json').read_text())['main']
edges=[loc for w,loc in s['edges'] if len(set(j for j,i in loc))>=3]
assert len(edges)==1
records=[]
for order,(test,S,U,D,bound,_) in zip(ORDERS,s['splits']):
    assert list(order[6:])==test
    if bound==S: continue
    assert (bound,S)==(1,0)
    blob=b'\xfe'.join(v[i] for i in order)+b'\xff'
    trace=replay(blob)
    assert trace[:3]==[S,U,D]
    # Track each currently live token by the cells it occupies.
    seq=[[[ (rows[j][i],(i,)) for i in range(a,b)] for a,b in RUNS[j]] for j in order]
    blocked=[]
    for step,k in enumerate(range(3,len(trace),11)):
        x,y=trace[k:k+2]
        for j,runs in enumerate(seq):
            count=0
            for line in runs:
                i=0
                while i+1<len(line):
                    (a,u),(b,w)=line[i:i+2]
                    if (a,b)==(x,y):
                        joined=u+w
                        for panel,pos in edges[0]:
                            if panel==order[j] and ({pos,pos+1}&set(joined)):
                                blocked.append((step,panel,pos,list(rows[panel][joined[0]:joined[-1]+1])))
                        line[i:i+2]=[(83+step,joined)]
                        count+=1
                    i+=1
            assert count==trace[k+2+j]
    assert blocked
    records.append((test,blocked[0]))
assert len(records)==20
print(Counter((j,pos,tuple(w)) for t,(step,j,pos,w) in records),time.monotonic()-start)
save('losses.json',dict(records=records,seconds=time.monotonic()-start))
