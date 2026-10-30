#!/usr/bin/env python3
import hashlib,heapq,itertools,json,math,os,struct,sys
from collections import Counter,deque
from pathlib import Path
P=Path(__file__).resolve().parent

def unpack(x,n,a):
 r=[];p=[]
 for _ in range(a):r.append(x&7);x>>=3
 for _ in range(a):
  q=[]
  for j in range(n):q.append(x&7);x>>=3
  p.append(tuple(q))
 return tuple(r),tuple(p)
def rows(path,n,a):
 data=path.read_bytes();fmt=struct.Struct('<QI'+'I'*a)
 assert len(data)%fmt.size==0
 for v in fmt.iter_unpack(data):yield unpack(v[0],n,a),v[1],v[2:]
def physical(key,n,a):
 r,p=key; ident=tuple(range(n)); decks=[ident]; index={ident:0}; edges=[]; outputs=[]
 for d in decks:
  outputs.append(tuple(d[x] for x in r));es=[]
  for q in p:
   dd=tuple(d[q[i]] for i in range(n))
   if dd not in index:index[dd]=len(decks);decks.append(dd)
   es.append(index[dd])
  edges.append(es)
 colors=[0]*len(decks)
 while True:
  signatures=[(outputs[i],tuple(colors[j] for j in edges[i])) for i in range(len(decks))]
  ordered={s:i for i,s in enumerate(sorted(set(signatures)))};new=[ordered[s] for s in signatures]
  if new==colors:break
  colors=new
 # Canonical BFS from the initial state in minimized physical machine.
 states={};
 for i,c in enumerate(colors):states.setdefault(c,i)
 root=colors[0];seen={root:0};queue=[root]; result=[]
 for c in queue:
  i=states[c];targets=[]
  for j in edges[i]:
   v=colors[j]
   if v not in seen:seen[v]=len(seen);queue.append(v)
   targets.append(seen[v])
  result.append((outputs[i],tuple(targets)))
 return tuple(result)
def physical_check(n,a,chosen):
 groups={};rev={}; wanted=set(chosen)
 for i,(key,c,_) in enumerate(rows(P/'generated'/f'N{n}A{a}.bin',n,a)):
  if i not in wanted:continue
  s=physical(key,n,a)
  if c in groups:assert groups[c]==s
  if s in rev:assert rev[s]==c
  groups[c]=s;rev[s]=c
 return {'samples':len(chosen),'distinct':len(groups),'duplicate_representatives':len(chosen)-len(groups)}
def geometry(n,a):
 m=(n-1)//2;hole=1 if n<83 else 5;offset=1 if n<83 else 8;g=((0 if n<83 else 24)+offset)%m
 p=list(range(n));holes={(g+a//3+j)%m for j in range(hole)}
 active=[(g+hole+j)%m for j in range(m) if (g+hole+j)%m not in holes]
 for rail in range(2):
  v=[2*x+rail for x in active]; old=[p[x] for x in v]
  for i,x in enumerate(v):p[x]=old[(i+(1 if rail==0 else -1))%len(v)]
 return tuple(p)
def inv(p):
 q=[0]*len(p)
 for i,j in enumerate(p):q[j]=i
 return tuple(q)
def action(n,a,c):
 g=geometry(n,a);t=tuple(range(n)) if c==0 else g if c==1 else inv(g)
 return tuple((x+1)%n for x in t)
def wf(n,A):
 readers=tuple(2*i for i in range(A));reason=None
 if any(x>=n for x in readers):reason='reader out of range'
 options=[(0,) if a==0 else (1,) if a==1 else (2,) if a==2 else (1,2) for a in range(A)]
 actions=[[action(n,a,c) for c in opts] for a,opts in enumerate(options)]
 seen=set();legal=0;tuple_count=0
 alphas=range(1,83) if n==83 else [1];betas=range(83) if n==83 else [0]
 for alpha,beta,choices in itertools.product(alphas,betas,itertools.product(*[range(len(x)) for x in actions])):
  tuple_count+=1;U=[actions[a][c] for a,c in enumerate(choices)]
  if reason or any(U[a][r]==readers[a] for a in range(A) for r in readers):continue
  legal+=1
  # This is the complete observed reset/anchor-continuation signature: first
  # two reset outputs and the deck values after a then 0^k, k=0..n-1.
  sig=((beta%n,(2*alpha+beta)%n),tuple(tuple((alpha*U[a][k]+beta)%n for k in range(n)) for a in range(A)))
  seen.add(sig)
 return {'N':n,'A':A,'tuples':tuple_count,'legal':legal,'distinct_signatures':len(seen),'reason':reason or ('universal no-double' if not legal else None),'choice_actions_distinct':all(len(set(x))==len(x) for x in actions)}
def main():
 cmd=sys.argv[1]
 if cmd=='wf':
  result=[wf(n,3) for n in range(4,13)]+[wf(83,a) for a in (3,4,5)]
  (P/'generated'/'wf.json').write_text(json.dumps(result,indent=2)+'\n')
  print(json.dumps(result))
 elif cmd=='physical':
  result={}
  for n,a in [(3,2),(4,2),(4,3),(5,2),(5,3)]:
   count=(P/'generated'/f'N{n}A{a}.bin').stat().st_size//(12+4*a)
   if n<5:chosen=list(range(count))
   elif a==2:
    by={};chosen=list(range(128))
    for i,(_,c,_) in enumerate(rows(P/'generated'/f'N{n}A{a}.bin',n,a)):
     if c in by and i not in chosen:chosen.extend([by[c],i]);break
     by[c]=i
    chosen=sorted(set(chosen))
   else:
    smallest=heapq.nsmallest(4096,((key,i) for i,(key,_,_) in enumerate(rows(P/'generated'/f'N{n}A{a}.bin',n,a))))
    chosen=[i for _,i in smallest]
   result[f'{n},{a}']=physical_check(n,a,chosen);print(n,a,result[f'{n},{a}'],flush=True)
  (P/'generated'/'physical.json').write_text(json.dumps(result,indent=2)+'\n')
if __name__=='__main__':main()
