"""Step 308 CNF construction, extracted verbatim except returning its key projection.

Source: encoding308.py, byte-identical copy of the tracked step 308 code.
No historical outputs or seed packets are imported.
"""
from reference_shim323 import actions, inv, reader
from pysat.formula import IDPool
from pysat.card import CardEnc, EncType


def build(p, key=None):
 n=p['n'];rs=p['reads'];f=next(i for i in range(n) if i not in rs);pool=IDPool();clauses=[]
 def v(*x):return pool.id(x)
 def exactly(xs):clauses.extend(CardEnc.equals(xs,bound=1,vpool=pool,encoding=EncType.seqcounter).clauses)
 ls=[actions(n,rs,a) for a in range(len(rs))]
 for a,rows in enumerate(ls):
  choices=[v('a',a,j) for j in range(len(rows))];exactly(choices)
  for x in range(n):
   maps=[v('m',a,x,y) for y in range(n)];exactly(maps)
   for j,t in enumerate(rows):clauses.append([-choices[j],maps[inv(t)[(x-1)%n]]])
 initial=[[v('i',c,x) for x in range(n)] for c in range(n)]
 for row in initial:exactly(row)
 for x in range(n):exactly([initial[c][x] for c in range(n)])
 if key is not None:
  for c,x in enumerate(inv(key['deck'])):clauses.append([initial[c][x]])
  for a,t in enumerate(key['actions']):clauses.append([v('a',a,ls[a].index(t))])
 for b,(word,ct) in enumerate(zip(p['words'],p['cipher'])):
  # Each output card is needed at its own emission and at the following guard query.
  states={}
  for c in set(ct):
   last=min(len(ct)-1,max(i for i,z in enumerate(ct) if z==c)+1);states[c]=[initial[c]]
   for tick in range(last):
    old=states[c][-1];new=[v('p',b,c,tick+1,x) for x in range(n)];exactly(new)
    for x in range(n):
     for y in range(n):clauses.append([-old[x],-v('m',word[tick],x,y),new[y]])
    states[c].append(new)
  h=[]
  for tick,(a,c) in enumerate(zip(word,ct)):
   r=reader(p,h,a);cur=states[c][tick]
   if tick==0:clauses.append([cur[r]])
   else:
    prev=states[ct[tick-1]][tick];clauses.extend([[-prev[r],cur[f]],[prev[r],cur[r]]])
   h=(h+[a])[-3:]
 return {'clauses':clauses,'pool':pool,'initial':initial,'actions':ls,'n':n}
