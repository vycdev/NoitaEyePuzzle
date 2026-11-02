"""Exact I_ARC unknown-key constraints, independent of the planted answers.

Array variables route physical card positions; all observations constrain a
single legal key. No language model, key hints, or answer access.
"""
from common916 import *
import z3 as Z

def solve(p,crib,cap=600,fixed=None,op=None):
 tic=time.monotonic();Z.set_param('parallel.enable',False);s=Z.Solver();s.set(threads=1)
 n,a=p['N'],p['A'];B=len(p['cipher']);I=Z.IntSort();acts=Z.Array('actions',I,I);readsites=Z.Array('readsites',I,I);side=Z.Array('side',I,I)
 nv=0
 def var(name,lo,hi):
  nonlocal nv
  nv+=1;v=Z.Int(name);s.add(v>=lo,v<=hi);return v
 origin=var('origin',0,n-1);delta=[Z.IntVal(0)]+[var('delta'+str(j),2*j,n-2*(a-j)) for j in range(1,a)]
 for j in range(1,a):s.add(delta[j]>=delta[j-1]+2)
 bank=[var('r'+str(j),0,n-1) for j in range(a)]
 for j in range(a):s.add(bank[j]==Z.If(origin+delta[j]>=n,origin+delta[j]-n,origin+delta[j]),Z.Select(readsites,j)==bank[j])
 s.add(Z.Distinct(bank));inbank=[Z.Or([v==q for v in bank]) for q in range(n)];sides=[]
 for q in range(n):
  sx=Z.And(inbank[q],Z.Sum([Z.If(v,1,0) for v in inbank[:q+1]])<=min(14,a))
  sy=Z.And(Z.Not(inbank[q]),Z.Sum([Z.If(v,0,1) for v in inbank[:q+1]])<=min(13,n-a))
  v=var('side'+str(q),0,2);s.add(v==Z.If(sx,1,Z.If(sy,2,0)),Z.Select(side,q)==v);sides.append(v)
 T=[]
 for letter in range(a):
  endpoints=[]
  for sid in [1,2]:
   e=[var('e%d_%d_%d'%(letter,sid,j),0,n-1) for j in range(6)];endpoints+=e
   s.add(Z.Distinct(e),e[0]<e[1],e[2]<e[3],e[4]<e[5],e[0]<e[2],e[2]<e[4])
   for v in e:s.add(Z.Select(side,v)==sid)
  for q in range(n):
   expr=Z.IntVal(q)
   for j in range(0,12,2):expr=Z.If(q==endpoints[j],endpoints[j+1],Z.If(q==endpoints[j+1],endpoints[j],expr))
   v=var('T%d_%d'%(letter,q),0,n-1);T.append(v);s.add(v==expr,Z.Select(acts,letter*n+q)==v)
 positions=[var('initial'+str(c),0,n-1) for c in range(n)];s.add(Z.Distinct(positions))
 if fixed:
  if 'read' in fixed:
   for j,v in enumerate(fixed['read']):s.add(bank[j]==v)
  if 'D' in fixed:
   for q,c in enumerate(fixed['D']):s.add(positions[c]==q)
  if 'swaps' in fixed:
   for v,c in zip(T,maps(fixed)):s.add(v==c)
 # Shared reset opening paths are exact same observations, independent of any
 # guessed later equality. No template equality constraints beyond the crib.
 known={}
 for b,cipher in enumerate(p['cipher']):
  for t,c in enumerate(cipher):
   if crib[b][t]>=0:
    k=tuple(cipher[:t+1])
    if k in known and known[k]!=crib[b][t]:s.add(False)
    known[k]=crib[b][t]
 shared={};plain=[];histories=[];histid={():0};parent={};driver={};nextstate=1;observations=0
 for b,cipher in enumerate(p['cipher']):
  row=[];history=();states=[0]
  for t,c in enumerate(cipher):
   # Ciphertext prefix uniquely identifies a reset observation path.
   k=tuple(cipher[:t+1])
   if k not in shared:shared[k]=Z.IntVal(known[k]) if k in known else var('p'+str(len(shared)),0,a-1)
   v=shared[k];row.append(v)
   if crib[b][t]>=0:s.add(v==crib[b][t])
   history=tuple(cipher[:t+1])
   if history not in histid:
    histid[history]=nextstate;parent[nextstate]=states[-1];driver[nextstate]=None if t<3 else row[t-3];nextstate+=1
   states.append(histid[history])
  plain.append(row);histories.append(states)
 # p_t(face) is shared by all identical reset histories. Only positions needed
 # by an observation are materialized, including their necessary ancestors.
 cache={};pathvars=0
 def pos(st,c):
  nonlocal pathvars
  key=(st,c)
  if key in cache:return cache[key]
  if st==0:return positions[c]
  # Iterative ancestry avoids a Python recursion dependency.
  todo=[];cur=st
  while cur and (cur,c) not in cache:todo.append(cur);cur=parent[cur]
  prev=cache.get((cur,c),positions[c])
  for state in reversed(todo):
   rot=Z.If(prev==0,n-1,prev-1);d=driver[state];expr=rot if d is None else Z.Select(acts,d*n+rot)
   v=var('path%d_%d'%(state,c),0,n-1);s.add(v==expr);cache[state,c]=v;prev=v;pathvars+=1
  return prev
 for b,cipher in enumerate(p['cipher']):
  for t,c in enumerate(cipher):
   ix=(plain[b][t]+sum([plain[b][j]+1 for j in range(max(0,t-3),t)]))%a
   s.add(pos(histories[b][t],c)==Z.Select(readsites,ix));observations+=1
 build=time.monotonic()-tic;remaining=max(.001,cap-build);s.set(timeout=int(remaining*1000));status=s.check() if build<cap else Z.unknown
 elapsed=time.monotonic()-tic;stats={str(k):v for k,v in s.statistics()};result=dict(status='SAT' if status==Z.sat else 'UNSAT' if status==Z.unsat else 'UNKNOWN',seconds=elapsed,build_seconds=build,solver_seconds=elapsed-build,variables=nv,path_variables=pathvars,observation_nodes=len(shared),assertions=len(s.assertions()),reason_unknown=s.reason_unknown() if status==Z.unknown else None,statistics=stats,plaintext=[],key=None)
 if status==Z.sat:
  m=s.model();value=lambda v:m.eval(v,model_completion=True).as_long();read=[value(v) for v in bank];D0=[0]*n
  for c,v in enumerate(positions):D0[value(v)]=c
  X=sorted(read)[:min(14,a)];Y=[q for q in range(n) if q not in read][:min(13,n-a)];sw=[]
  for j in range(a):
   row=[value(v) for v in T[j*n:(j+1)*n]];pairs=[[q,row[q]] for q in range(n) if row[q]>q];sw.append([p for p in pairs if p[0] in X]+[p for p in pairs if p[0] in Y])
  key=dict(N=n,A=a,read=read,D=D0,X=X,Y=Y,swaps=sw);PH.legal(key);pt=[[value(v) for v in row] for row in plain]
  assert all(PH.encrypt(key,b)==c for b,c in zip(pt,p['cipher']));assert all(v<0 or pt[b][t]==v for b,row in enumerate(crib) for t,v in enumerate(row))
  result.update(key=key,plaintext=pt)
 if op:write(op,result)
 return result

if __name__=='__main__':
 import argparse
 ap=argparse.ArgumentParser();ap.add_argument('input');ap.add_argument('output');ap.add_argument('--cap',type=float,default=600);args=ap.parse_args();p=read(args.input)
 z=solve(p,p['crib'],args.cap,p.get('fixed'),Path(args.output));print(canon({k:v for k,v in z.items() if k not in ('plaintext','key','statistics')}))
