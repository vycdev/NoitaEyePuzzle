"""Alternative stack-based exhaustive path enumeration, with explicit timeout."""
import time
from collections import defaultdict

def enumerate_cycles(H,seconds=10):
 adj=defaultdict(list)
 for i,h in enumerate(H):
  adj[h['i']].append((h['j'],h['start'],h['end'],h['offset'],2*i))
  adj[h['j']].append((h['i'],h['other_start'],h['other_end'],-h['offset'],2*i+1))
 deadline=time.monotonic()+seconds;count=nodes=0
 for root in range(9):
  stack=[(e[0],frozenset((root,e[0])),e[3],e[1],e[2],e[4],e[4],1) for e in adj[root] if e[0]>root]
  while stack:
   cur,seen,shift,lo,hi,first,last,depth=stack.pop();nodes+=1
   if nodes%8192==0 and time.monotonic()>deadline:return dict(status='UNKNOWN',lower_bound=count,nodes=nodes)
   for nxt,a,b,d,code in adj[cur]:
    if code==(last^1):continue
    l=max(lo,a-shift);r=min(hi,b-shift)
    if l>=r:continue
    if nxt==root:
     if 2<=depth+1<=8 and shift+d==0 and first<(code^1):count+=1
    elif depth+1<8 and nxt>root and nxt not in seen:stack.append((nxt,seen|{nxt},shift+d,l,r,first,code,depth+1))
 return dict(status='EXACT',count=count,nodes=nodes)

def audit_structure(S,H):
 from itertools import combinations
 special={(6,7,67,70,34),(7,8,33,32,33),(7,8,67,65,33),(1,2,28,33,28),(6,8,67,68,30)}
 def is_special(h):return tuple(h[k] for k in ('i','j','start','other_start','length')) in special
 offset=defaultdict(set)
 for h in H:offset[(h['i'],h['j'])].add(h['offset'])
 nc=0
 for a,b in combinations(H,2):
  if is_special(a) and is_special(b):continue
  f=dict(a['arrows']);g=dict(b['arrows'])
  for x in range(83):
   if x in f and x in g and f[x] in g and g[x] in f:nc+=g[f[x]]!=f[g[x]]
 edges=[]
 for h in H:
  f=dict(h['arrows']);edges.append((h['i'],h['j'],h['start'],h['end'],h['offset'],f));edges.append((h['j'],h['i'],h['other_start'],h['other_end'],-h['offset'],{v:k for k,v in f.items()}))
 adj=defaultdict(list)
 for e in edges:adj[e[0]].append(e)
 best=failures=0
 for a in range(9):
  for e in adj[a]:
   for f in adj[e[1]]:
    if f[1]==a:continue
    for g in adj[f[1]]:
     if g[1]!=a or e[4]+f[4]+g[4]:continue
     left=max(e[2],f[2]-e[4],g[2]-e[4]-f[4]);right=min(e[3],f[3]-e[4],g[3]-e[4]-f[4]);labels=set(S[a][left:right]) if left<right else set()
     if not labels:continue
     bad=sum(g[5][f[5][e[5][x]]]!=x for x in labels);failures+=bad
     if not bad:best=max(best,len(labels))
 return dict(passages=len(H),extras=sum(not is_special(h) for h in H),max_offsets=max((len(x) for x in offset.values()),default=0),noncommuting=nc,triangle_agreements=best,triangle_failures=failures)
