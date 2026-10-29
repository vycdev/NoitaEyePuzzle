#!/usr/bin/env python3
"""Passage windows and bounded timed-graph witnesses from anonymous labels."""
from itertools import combinations
from prep284 import bij

SPECIAL={(6,7,67,70,34),(7,8,33,32,33),(7,8,67,65,33),(1,2,28,33,28),(6,8,67,68,30)}
def find(bodies):
 cuts=[]
 for j,b in enumerate(bodies):
  lengths=[]
  for a in bodies[:j]:
   n=0
   while n<min(len(a),len(b)) and a[n]==b[n]:n+=1
   lengths.append(n)
  cuts.append(max(lengths,default=0))
 out=[]
 for i,j in combinations(range(len(bodies)),2):
  a,b=bodies[i],bodies[j]
  # Every diagonal, every maximal consistent interval. Each start is examined;
  # left-maximal test excludes windows contained in a larger bijection.
  for x in range(cuts[i],len(a)):
   for y in range(cuts[j],len(b)):
    f={};r={};z=0;literal=0
    while x+z<len(a) and y+z<len(b):
     v,w=a[x+z],b[y+z]
     if (v in f and f[v]!=w) or (w in r and r[w]!=v):break
     f[v]=w;r[w]=v;literal+=v==w;z+=1
    if z<24 or z-len(f)<3 or 4*literal>z:continue
    if x>cuts[i] and y>cuts[j] and bij(a[x-1:x+z],b[y-1:y+z]):continue
    out.append({'i':i,'j':j,'x':x,'y':y,'n':z,'map':sorted(f.items())})
 return out

def validate(bodies,hit):
 i,j,x,y,n=(hit[k] for k in ('i','j','x','y','n'));a=bodies[i][x:x+n];b=bodies[j][y:y+n]
 assert i<j and len(a)==len(b)==n and n>=24
 assert all((a[p]==a[q])==(b[p]==b[q]) for p in range(n) for q in range(p))
 assert n-len(set(a))>=3 and sum(v==w for v,w in zip(a,b))*4<=n
 assert sorted(dict(zip(a,b)).items())==[tuple(p) for p in hit['map']]

def graph(bodies,hits,limit=69,node_budget=5000000):
 edges=[]
 for idx,h in enumerate(hits):
  d=dict(h['map']); edges.append((h['i'],h['j'],h['x'],h['y'],h['n'],d,idx))
  edges.append((h['j'],h['i'],h['y'],h['x'],h['n'],{v:k for k,v in d.items()},idx))
 bysrc={i:[] for i in range(len(bodies))}
 for e in edges:bysrc[e[0]].append(e)
 # cycles represented by smallest vertex and one orientation; intervals track
 # which original source coordinates remain simultaneously present.
 witnesses=[]; nodes=0; exhausted=False
 def search(root,node,visited,offset,lo,hi,path):
  nonlocal nodes,exhausted
  nodes+=1
  if nodes>node_budget:exhausted=True;return True
  for e in bysrc[node]:
   a,b,x,y,n,mp,idx=e
   if path and idx==path[-1][6]:continue
   low=max(lo,x-offset);high=min(hi,x+n-offset)
   if low>=high:continue
   newoff=offset+y-x
   if b==root:
    if len(path)+1<2 or newoff!=0:continue
    seq=path+[e]
    if len(seq)>2 and seq[0][1]>seq[-1][0]:continue
    if len(seq)==2 and seq[0][6]>seq[-1][6]:continue
    witnesses.append({'edges':[(z[6],z[0],z[1]) for z in seq],'interval':[low,high]})
    if len(witnesses)>=limit:return True
   elif b>root and b not in visited and len(path)+1<8:
    if search(root,b,visited|{b},newoff,low,high,path+[e]):return True
  return False
 capped=False
 for root in range(len(bodies)):
  if search(root,root,{root},0,-10**6,10**6,[]):capped=True;break
 # two-order comparisons of canonical label maps; only jointly-defined labels
 maps=[dict(h['map']) for h in hits];noncomm=[]
 for i,j in combinations(range(len(hits)),2):
  a,b=maps[i],maps[j]
  if (hits[i]['i'],hits[i]['j'],hits[i]['x'],hits[i]['y'],hits[i]['n']) in SPECIAL and (hits[j]['i'],hits[j]['j'],hits[j]['x'],hits[j]['y'],hits[j]['n']) in SPECIAL:continue
  for x in a.keys()&b.keys():
   if a[x] in b and b[x] in a and b[a[x]]!=a[b[x]]:
    noncomm.append((i,j,x));break
 # Triangles enumerate actual timed aligned positions.
 tri_max=0;tri_bad=0;tri_witness=None;tri_failure_witness=None
 for i,j,k in combinations(range(len(bodies)),3):
  for e in bysrc[i]:
   if e[1]!=j:continue
   for f in bysrc[j]:
    if f[1]!=k:continue
    for g in bysrc[k]:
     if g[1]!=i or (e[3]-e[2]+f[3]-f[2]+g[3]-g[2])!=0:continue
     off=e[3]-e[2];off2=off+f[3]-f[2]
     lo=max(e[2],f[2]-off,g[2]-off2);hi=min(e[2]+e[4],f[2]+f[4]-off,g[2]+g[4]-off2)
     if lo>=hi:continue
     labels=set()
     for t in range(lo,hi):
      a=bodies[i][t]; b=e[5].get(a);c=f[5].get(b);ret=g[5].get(c)
      if ret!=a:
       tri_bad+=1;tri_failure_witness={'edges':[(z[6],z[0],z[1]) for z in (e,f,g)],'position':t,'label':a,'returned':ret}
      else:labels.add(a)
     if len(labels)>tri_max:
      tri_max=len(labels);tri_witness={'edges':[(z[6],z[0],z[1]) for z in (e,f,g)],'interval':[lo,hi],'labels':sorted(labels)}
 pairs={}
 for h in hits:pairs.setdefault((h['i'],h['j']),set()).add(h['y']-h['x'])
 return {'passages':len(hits),'extras':sum((h['i'],h['j'],h['x'],h['y'],h['n']) not in SPECIAL for h in hits),'offsets':max(map(len,pairs.values()),default=0),'closures':{'status':'UNKNOWN' if exhausted else ('AT_LEAST' if capped else 'EXACT'),'count':len(witnesses),'witnesses':witnesses},'noncommuting':len(noncomm),'noncommuting_witnesses':noncomm,'triangle_agreements':tri_max,'triangle_failures':tri_bad,'triangle_witness':tri_witness,'triangle_failure_witness':tri_failure_witness}
