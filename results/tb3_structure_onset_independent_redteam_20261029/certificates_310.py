"""Independent certificate checking and slow equality-kernel scanner."""
from collections import Counter,defaultdict
from itertools import combinations
from rebuild_310 import AE

def slow_scan(S):
 cuts=[]
 for i,a in enumerate(S):
  cut=0
  for b in S[:i]:
   d=next((t for t,(x,y) in enumerate(zip(a,b)) if x!=y),min(len(a),len(b)))
   cut=max(cut,d)
  cuts.append(cut)
 result=[]
 for i,j in combinations(range(len(S)),2):
  a,b=S[i],S[j]
  for off in range(1-len(a),len(b)):
   lo=max(cuts[i],cuts[j]-off,0,-off);hi=min(len(a),len(b)-off)
   if hi-lo<24:continue
   last=-1
   for start in range(lo,hi-23):
    f={};r={};end=start
    while end<hi:
     x,y=a[end],b[end+off]
     if (x in f and f[x]!=y) or (y in r and r[y]!=x):break
     f[x]=y;r[y]=x;end+=1
    if end>last:
     length=end-start
     if length>=24 and 4*sum(a[t]==b[t+off] for t in range(start,end))<=length and length-len(f)>=3:
      result.append((i,j,start,end,off,tuple(sorted(f.items()))))
     last=end
 return result

def verify(S,H,g):
 edges=[]; counts=Counter()
 for h in H:
  i,j=h['i'],h['j'];s=h['start'];e=h['end'];d=h['offset']; f=dict(h['arrows']);a=S[i];b=S[j]
  assert i<j and h['other_start']==s+d and h['other_end']==e+d and e-s==h['length']>=24
  assert 0<=s<e<=len(a) and 0<=s+d<e+d<=len(b)
  assert len(f)==len(set(f.values())) and set(f)==set(a[s:e])
  assert all(f[a[t]]==b[t+d] for t in range(s,e))
  assert h['distinct']==len(f) and h['strength']==e-s-len(f)>=3
  assert h['literal_equalities']==sum(a[t]==b[t+d] for t in range(s,e)) and 4*h['literal_equalities']<=e-s
  counts[i,j,d]+=1
  edges.append((i,j,s,e,d,f));edges.append((j,i,s+d,e+d,-d,{v:k for k,v in f.items()}))
 assert g['passages']==len(H)
 assert g['extras']==sum((h['i'],h['j'],h['start'],h['other_start'],h['length']) not in AE for h in H)
 assert g['max_offsets']==max((len({h['offset'] for h in H if (h['i'],h['j'])==(i,j)}) for i,j in combinations(range(len(S)),2)),default=0)
 maps=[dict(h['arrows']) for h in H]; nc=0
 for i,j in combinations(range(len(H)),2):
  a,b=H[i],H[j]
  if (a['i'],a['j'],a['start'],a['other_start'],a['length']) in AE and (b['i'],b['j'],b['start'],b['other_start'],b['length']) in AE:continue
  f,m=maps[i],maps[j]
  for x in range(83):
   if x in f and x in m and f[x] in m and m[x] in f:nc+=m[f[x]]!=f[m[x]]
 assert nc==g['noncommuting']
 certs=g['closure_certificates']; assert len(certs)==len(set(map(tuple,certs)))==g['closures']
 for path in certs:
  assert 2<=len(path)<=8 and len(set(path))==len(path)
  es=[edges[c] for c in path];root=es[0][0]; assert all(es[t][1]==es[(t+1)%len(es)][0] for t in range(len(es)))
  assert len({e[0] for e in es})==len(es) and root==min(e[0] for e in es)
  assert all(path[(i+1)%len(path)]!=(path[i]^1) for i in range(len(path))) and path[0]<(path[-1]^1)
  offset=0; low=-10**9; high=10**9
  for e in es:
   low=max(low,e[2]-offset);high=min(high,e[3]-offset);offset+=e[4]
  assert low<high and offset==0
 assert (g['closure_status']=='AT_LEAST' and len(certs)>=69) or (g['closure_status']=='EXACT' and len(certs)<69) or (g['closure_status']=='UNKNOWN' and len(certs)<69)
 # Re-enumerate every oriented timed triangle without using the production traversal.
 tri_best=tri_bad=0
 for c,e in enumerate(edges):
  for d,z in enumerate(edges):
   if e[1]!=z[0] or e[0]==z[1]:continue
   for f,w in enumerate(edges):
    if z[1]!=w[0] or w[1]!=e[0] or e[4]+z[4]+w[4]:continue
    lo=max(e[2],z[2]-e[4],w[2]-e[4]-z[4]);hi=min(e[3],z[3]-e[4],w[3]-e[4]-z[4])
    if lo>=hi:continue
    labels=set(S[e[0]][lo:hi]); failure=sum(w[5][z[5][e[5][x]]]!=x for x in labels)
    tri_bad+=failure
    if not failure:tri_best=max(tri_best,len(labels))
 assert (tri_best,tri_bad)==(g['triangle_agreements'],g['triangle_failures'])
 return True
