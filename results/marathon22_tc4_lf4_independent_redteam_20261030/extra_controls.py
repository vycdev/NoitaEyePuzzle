#!/Users/vycdev/eyeloop/venv/bin/python
import json,random,itertools
from mechanics import actions,gather,scatter,returns,opportunities
r=random.Random(383001)
words=[list(v) for n in range(7) for v in itertools.product(range(2),repeat=n)]
cases=0; noncommuting=0; guard=0
while noncommuting<120:
 deck=r.sample(range(5),5); S=r.sample(range(5),5); read=r.sample(range(5),2)
 tapes=[[r.sample(range(5),2) for _ in range(8)] for _ in range(2)]
 acts=actions(S,tapes,8)
 if [acts[0][acts[1][i]] for i in range(5)]==[acts[1][acts[0][i]] for i in range(5)]:continue
 noncommuting+=1
 for dose in (4,8):
  U=actions(S,tapes,dose)
  for w in words:
   c,g=gather(deck,read,U,w); assert scatter(deck,read,U,w)==(c,g)
   assert gather(deck,read,U,c,True)==scatter(deck,read,U,c,True)==(w,g)
   assert all(x!=y for x,y in zip(c,c[1:]));guard+=g;cases+=1
# A separate scan emits lag observations while traversing aligned positions.
fixtures=0
for n in range(7):
 for m in range(7):
  for a in itertools.product(range(2),repeat=n):
   for b in itertools.product(range(2),repeat=m):
    seen_equal=0;div=None;counts=[0]*64;ops=[0]*64
    for t,(x,y) in enumerate(zip(a,b)):
     if div is None:
      if x!=y: div=t
      else: seen_equal+=1
     elif div>0 and t-div<=64:
      ops[t-div-1]+=1; counts[t-div-1]+=int(x==y)
    assert counts==returns(a,b) and ops==opportunities(a,b);fixtures+=1
print(json.dumps(dict(seed=383001,distinct_noncommuting_key_draws=noncommuting,word_engine_cases=cases,active_guards=guard,exhaustive_pair_scans=fixtures),indent=2))
