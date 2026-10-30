#!/usr/bin/env python3
import itertools, math, json, time, hashlib, os, sys, collections, pathlib
P=pathlib.Path(__file__).resolve().parent
NAMES=['E1','W1','E2','W2','E3','W3','E4','W4','E5']
L=[98,102,117,101,136,123,118,119,113]
V=[24,24,2,2,2,2,2,2,24,2,2,2,2,2,2,2,2,2,2,2,2,5,5,5,5,5,5,9,9,9,5,5,5,20,20,20]
M=[[0]*9 for _ in range(9)]
for (i,j),v in zip(itertools.combinations(range(9),2),V): M[i][j]=M[j][i]=v
for i in range(9): M[i][i]=L[i]
def geometry():
 # Partitions at distinct LCP depths. A node is a maximal equivalence class at that depth.
 nodes={(0,tuple(range(9)))}
 for d in sorted(set(V)):
  for i in range(9):
   g=tuple(j for j in range(9) if M[i][j]>=d)
   if len(g)>1: nodes.add((d,g))
 nodes={(d,g) for d,g in nodes if d==0 or not any(h==g and e>d for e,h in nodes)}
 for i in range(9): nodes.add((L[i],(i,)))
 nodes=sorted(nodes,key=lambda x:(x[0],x[1])); parent={}
 for n in nodes[1:]:
  candidates=[p for p in nodes if p[0]<n[0] and set(n[1])<=set(p[1])]
  parent[n]=max(candidates,key=lambda p:p[0])
 children={n:[] for n in nodes}
 for n,p in parent.items(): children[p].append(n)
 return nodes,parent,children

def paths_constraint():
 # Independent pair constraints: every leaf owns prefixes indexed by depth; union
 # endpoints exactly when every pair is required to agree through that depth.
 paths=[]
 for i in range(9):
  path=[]
  for d in range(1,L[i]+1): path.append((d,tuple(j for j in range(9) if M[i][j]>=d)))
  paths.append(path)
 return paths

def derive():
 nodes,par,ch=geometry(); paths=paths_constraint()
 for i,j in itertools.combinations(range(9),2):
  assert sum(a==b for a,b in zip(paths[i],paths[j]))==M[i][j]
 for n in nodes:
  if len(n[1])>1:
   assert len(ch[n])>=2 or n[0]==0
 for i in range(9): assert len(paths[i])==L[i]
 scaled=lambda d:(d+3)//4
 forks=[n for n in nodes if len(ch[n])>1]
 # each branch must have a position available to express the required divergence
 for n in forks:
  for c in ch[n]: assert scaled(c[0])>scaled(n[0]), (n,c)
 edges=[(n,c) for n in nodes for c in ch[n]]
 forkedges=[(n,c) for n,c in edges if len(ch[n])>1]
 return nodes,par,ch,forks,edges,forkedges

def counters(A,ch,forks):
 # Independent direct product and pairwise inequalities.
 sizes=[len(ch[n]) for n in forks]; starts=[]; t=0
 for s in sizes: starts.append(t); t+=s
 brute=set()
 for v in itertools.product(range(A),repeat=t):
  ok=True
  for st,k in zip(starts,sizes):
   for i in range(k):
    for j in range(i+1,k):
     if v[st+i]==v[st+j]: ok=False
  if ok: brute.add(v)
 # Independent recursive enumeration of injective choices.
 out=[]
 def visit(k,prefix):
  if k==len(sizes): out.append(prefix); return
  for labels in itertools.permutations(range(A),sizes[k]): visit(k+1,prefix+labels)
 visit(0,())
 product=math.prod(math.prod(range(A-k+1,A+1)) if k<=A else 0 for k in sizes)
 assert brute==set(out) and len(out)==len(brute)==product
 return sorted(brute),product,t

def compose(p,q): return tuple(p[q[i]] for i in range(len(p)))
def parity(p): return sum(p[i]>p[j] for i in range(len(p)) for j in range(i+1,len(p)))%2
def swap(n,i,j): return tuple(j if k==i else i if k==j else k for k in range(n))
def factor(p,n):
 # deterministic BFS by depth, enumerate exactly four swaps
 for ss in itertools.product(list(itertools.combinations(range(n),2)),repeat=4):
  q=tuple(range(n))
  for a,b in ss:q=compose(swap(n,a,b),q)
  if q==p:
   s8=ss+((0,1),(0,1),(0,1),(0,1))
   for s in (ss,s8):
    q=tuple(range(n))
    for a,b in s:q=compose(swap(n,a,b),q)
    assert q==p
   return ss,s8
 raise ValueError(p)
def legal_actions(n,A):
 out=[]
 for a in range(A):
  row=[p for p in itertools.permutations(range(n)) if not parity(p) and all(p[b]!=a for b in range(A))]
  assert row
  out.append(row)
 return out

def encode(labels,actions,n):
 deck=list(range(n)); out=[]
 for a in labels:
  out.append(deck[a]); p=actions[a]; deck=[deck[p[i]] for i in range(n)]
 return out
def decode(stream,actions,n,A):
 deck=list(range(n)); out=[]
 for c in stream:
  a=next((i for i in range(A) if deck[i]==c),None)
  if a is None: raise ValueError('not a reader')
  out.append(a); p=actions[a]; new=[None]*n
  for i in range(n):new[i]=deck[p[i]]
  deck=new
 return out

def labels_for(v,geom,scaled=True):
 nodes,par,ch,forks,edges,fe=geom; assignment=dict(zip(fe,v)); paths=[[] for _ in range(9)]
 D=(lambda d:(d+3)//4) if scaled else (lambda d:d)
 for n,c in edges:
  length=D(c[0])-D(n[0]); assert length>=0
  lab=assignment.get((n,c),0)
  for i in c[1]: paths[i].extend([lab]*length)
 return paths

def check(v,geom,actions,n):
 for scaled in (False,True):
  paths=labels_for(v,geom,scaled); streams=[encode(x,actions,n) for x in paths]
  for i in range(9):
   assert len(paths[i])==((L[i]+3)//4 if scaled else L[i])
   assert decode(streams[i],actions,n,3)==paths[i]
   assert all(a!=b for a,b in zip(streams[i],streams[i][1:]))
  for i,j in itertools.combinations(range(9),2):
   k=0
   while k<min(len(streams[i]),len(streams[j])) and streams[i][k]==streams[j][k]:k+=1
   assert k==((M[i][j]+3)//4 if scaled else M[i][j]), (i,j,k,M[i][j],scaled)
 return sum(L)+sum((x+3)//4 for x in L)

def main():
 g=derive(); nodes,par,ch,forks,edges,fe=g
 print('geometry',len(nodes),len(edges),[len(ch[n]) for n in forks],len(fe),flush=True)
 print('scaled',[(n[0],(n[0]+3)//4,len(ch[n])) for n in forks],sum(L),sum((x+3)//4 for x in L),sum(c[0]-n[0] for n,c in edges),sum((c[0]+3)//4-(n[0]+3)//4 for n,c in edges),flush=True)
 for A in (2,3):
  a,p,t=counters(A,ch,forks); print('counter',A,len(a),p,t,flush=True)
 for n in (4,5):
  acts=legal_actions(n,3);print('actions',n,list(map(len,acts)),[x[0] for x in acts],flush=True)
if __name__=='__main__':main()
