"""Literal reference: enumerate banks/tables, then all label permutations."""
import itertools, math

def analyze(bank, trans, y):
 n=len(bank); a=len(bank[0]); perms=list(itertools.permutations(range(y)))
 def reach(s):
  todo=[s]; seen={s}; labels=set()
  for p in todo:
   labels.update(bank[p])
   for q in trans[p]:
    if q not in seen: seen.add(q); todo.append(q)
  return labels,seen
 if any(len(reach(s)[0])!=y for s in range(n)): return (0,0,0,0,0,0,None)
 def valid(s,t,p):
  seen=set(); todo=[(s,t)]
  for v,w in todo:
   if (v,w) in seen: continue
   seen.add((v,w))
   if any(p[bank[v][x]]!=bank[w][x] for x in range(a)): return False
   todo.extend((trans[v][x],trans[w][x]) for x in range(a))
  return True
 ident=tuple(range(y))
 if any(valid(s,t,ident) for s in range(n) for t in range(s)): return (1,0,0,0,0,0,None)
 maps=[]
 for s in range(n):
  for t in range(n):
   hits=[p for p in perms if valid(s,t,p)]
   if not hits:return (1,1,0,0,0,0,None)
   assert len(hits)==1
   maps.extend(hits)
 def mul(p,q):return tuple(p[q[i]] for i in range(y))
 non=any(mul(p,q)!=mul(q,p) for p in maps for q in maps)
 group=set(maps); todo=list(group)
 for p in todo:
  for q in maps:
   r=mul(p,q)
   if r not in group:group.add(r);todo.append(r)
 connected=all(len(reach(s)[1])==n for s in range(n))
 merging=any(trans[s][x]==trans[t][x] for s in range(n) for t in range(s) for x in range(a))
 return (1,1,1,int(non),int(connected),int(merging),len(group))

def census(n,y,a,observable=False):
 counts=[0]*7; hist={}
 for bank in itertools.product(list(itertools.permutations(range(y),a)),repeat=n):
  if observable:
   if any(bank[s][x]==s for s in range(n) for x in range(a)) or any(len({bank[s][x] for s in range(n)})!=n for x in range(a)):continue
   options=[(bank[s][x],) for s in range(n) for x in range(a)]
  else:options=[tuple(v for v in range(n) if bank[s][x] not in bank[v]) for s in range(n) for x in range(a)]
  for flat in itertools.product(*options):
   trans=tuple(tuple(flat[s*a+x] for x in range(a)) for s in range(n))
   if any(bank[s][x] in bank[trans[s][x]] for s in range(n) for x in range(a)):continue
   counts[0]+=1; result=analyze(bank,trans,y)
   for i,v in enumerate(result[:6],1):counts[i]+=v
   if result[6] is not None:hist[str(result[6])]=hist.get(str(result[6]),0)+1
 return counts,hist
