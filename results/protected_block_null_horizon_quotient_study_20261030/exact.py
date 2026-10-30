"""Full permutation enumeration, independent recursive completion and chain checks."""
import os
for v in ('OPENBLAS_NUM_THREADS','OMP_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS'):os.environ[v]='1'
import itertools as it, math, json, hashlib
from collections import Counter,defaultdict
from fractions import Fraction as F
import numpy as np
from carriers import menu
import quotient as Q

def partial(c,p):
 covered=[set() for _ in c['S']]
 for h in c['H']:
  covered[h['i']]|=set(range(h['start'],h['start']+h['length']));covered[h['j']]|=set(range(h['other_start'],h['other_start']+h['length']))
 fixed={v for i,s in enumerate(c['S']) for t,v in enumerate(s) if t in covered[i] and t<=c['OPEN'][i]}
 if any(p[v]!=v for v in fixed):return None
 T=[]
 for i,s in enumerate(c['S']):
  hist=Counter(s);row=[]
  for t,v in enumerate(s):
   a=v if t<=c['OPEN'][i] else p[v] if t in covered[i] else None;row.append(a)
   if a is not None:hist[a]-=1
  if any(x<0 for x in hist.values()) or any(a is not None and a==b for a,b in zip(row,row[1:])):return None
  T.append(row)
 return T

def complete(s,t):
 left=Counter(s);out=[]
 def rec(prefix):
  if len(prefix)==len(s):out.append(tuple(prefix));return
  a=t[len(prefix)];options=sorted(left) if a is None else [a]
  for v in options:
   if left[v] and (not prefix or prefix[-1]!=v):left[v]-=1;rec(prefix+[v]);left[v]+=1
 rec([]);return out

def floor_shuffle(s,t):
 # Independent exhaustive descending indexed Fisher-Yates paths. Integer word
 # preimage counts, exact rational masses, aggregate duplicate labels at the end.
 left=Counter(s)-Counter(v for v in t if v is not None)
 pool=[v for v in sorted(left) for _ in range(left[v])];result=defaultdict(F);total=F(0)
 bounds=list(range(len(pool),1,-1))
 for choices in it.product(*(range(n) for n in bounds)):
  a=pool[:];w=F(1)
  for n,j in zip(bounds,choices):
   a[n-1],a[j]=a[j],a[n-1]
   count=((j+1)*2**32+n-1)//n-(j*2**32+n-1)//n;w*=F(count,2**32)
  total+=w;stream=iter(a);word=tuple(next(stream) if v is None else v for v in t)
  if all(a!=b for a,b in zip(word,word[1:])):result[word]+=w
 assert total==1
 return result

def components(K):
 todo=set(range(len(K)));out=[]
 while todo:
  stack=[min(todo)];seen=set(stack)
  while stack:
   for j,v in enumerate(K[stack.pop()]):
    if v and j not in seen:seen.add(j);stack.append(j)
  todo-=seen;out.append(sorted(seen))
 return out

def law(K,h,origin):
 A=np.asarray(K,dtype=float);A/=sum(K[0]);v=np.zeros(len(K));v[origin]=1
 while h:
  if h&1:v=v@A
  h>>=1
  if h:A=A@A
 return v

def normalized(v,A):
 w=v*np.asarray(A);z=math.fsum(w);return (w/z if z else None),z

def tv(a,b):return float(sum(abs(x-y) for x,y in zip(a,b))/2)
def packetlaw(v,A,ps):
 w,z=normalized(v,A)
 if w is None:return None
 out=defaultdict(float)
 for a,words in zip(w,ps):
  if words:
   for word in words:out[word]+=float(a)/len(words)
 return out

def dicttv(a,b):
 if a is None or b is None:return None
 return math.fsum(abs(a.get(k,0)-b.get(k,0)) for k in a.keys()|b.keys())/2

def run(dst):
 results=[];maxerr=0;floor_witness=None
 for c in menu():
  N=c['N'];B,U,M=Q.setup(c);states=[p for p in it.permutations(range(N)) if partial(c,p) is not None];idx={p:i for i,p in enumerate(states)}
  K=[[0]*len(states) for _ in states]
  for i,p in enumerate(states):
   for a in range(N):
    for b in range(N):
     z=list(p)
     if a not in M and b not in M:z[a],z[b]=z[b],z[a]
     z=tuple(z);K[i][idx.get(z,i)]+=1
  assert all(sum(row)==N*N for row in K)
  assert all(K[i][j]==K[j][i] for i in range(len(K)) for j in range(len(K)))
  qs,L=Q.graph(c);qi={q:i for i,q in enumerate(qs)};fibers=[[i for i,p in enumerate(states) if tuple(p[u] for u in U)==q] for q in qs]
  lift=math.factorial(N-len(U));assert all(len(f)==lift for f in fibers)
  for q,fiber in enumerate(fibers):
   for i in fiber:
    assert [sum(K[i][j] for j in fj) for fj in fibers]==L[q]
  assert all(L[i][j]==L[j][i] for i in range(len(qs)) for j in range(len(qs)))
  fc=components(K);qc=components(L)
  assert sorted(map(len,fc))==sorted(len(comp)*lift for comp in qc)
  origin=idx[tuple(range(N))];q0=qi[tuple(U)];comp=next(a for a in fc if origin in a);cq=next(a for a in qc if q0 in a)
  ps=[];cs=[];ds=[]
  for q in qs:
   words,cnts,orders=Q.packets(c,q);p=states[fibers[qi[q]][0]];T=partial(c,p)
   recursive=[complete(s,t) for s,t in zip(c['S'],T)]
   assert words==set(it.product(*recursive)) and cnts==list(map(len,recursive))
   ps.append(words);cs.append(cnts);ds.append(orders)
  floorQs=[];floorTV=F(0)
  for j,q in enumerate(qs):
   T=Q.bases(c,q);fqs=[]
   for i,(s,t) in enumerate(zip(c['S'],T)):
    lawf=floor_shuffle(s,t);qf=sum(lawf.values());fqs.append(qf);assert bool(qf)==bool(cs[j][i])
    if qf:
     floorTV=max(floorTV,sum(abs(w/qf-F(1,cs[j][i])) for w in lawf.values())/2)
   floorQs.append(fqs)
  A3=[math.prod(1-(1-F(a,b))**3 for a,b in zip(aa,bb)) for aa,bb in zip(cs,ds)]
  A=[int(all(row)) for row in cs]
  minq=min((F(a,b) for aa,bb in zip(cs,ds) for a,b in zip(aa,bb) if a),default=F(1))
  caperr=len(c['S'])*math.exp(-100000*float(minq))
  # Check finite-cap formula against an independent first-success convolution.
  for cnts,orders,a3 in zip(cs,ds,A3):
   direct=F(1)
   for a,b in zip(cnts,orders):
    q=F(a,b);direct*=sum((1-q)**j*q for j in range(3))
   assert direct==a3
  targetP=np.array([1/len(comp) if i in comp else 0 for i in range(len(K))]);targetQ=np.array([1/len(cq) if i in cq else 0 for i in range(len(L))]);targetPackets=packetlaw(targetQ,A,ps)
  globalQ=np.full(len(qs),1/len(qs));allpack=set().union(*ps);uniformPackets={p:1/len(allpack) for p in allpack};hrows=[]
  rational_checks=[]
  fp=[0]*len(states);fp[origin]=1;qp=[0]*len(qs);qp[q0]=1
  for hh in range(3):
   den=N**(2*hh);assert [sum(fp[i] for i in f) for f in fibers]==qp
   mass=[F(x,den)*a for x,a in zip(qp,A3)];Z=sum(mass);out=defaultdict(F)
   if Z:
    for a,words in zip(mass,ps):
     if words:
      for word in words:out[word]+=a/Z/len(words)
    fullout=defaultdict(F)
    for i,p in enumerate(states):
     j=qi[tuple(p[u] for u in U)];words=ps[j]
     if words:
      for word in words:fullout[word]+=F(fp[i],den)*A3[j]/Z/len(words)
    assert dict(out)==dict(fullout) and sum(out.values())==1
   rational_checks.append(dict(h=hh,quotient_probabilities=[str(F(x,den)) for x in qp],C=3,success_mass=str(Z),packet_law_sha256=hashlib.sha256(repr(sorted((p,str(w)) for p,w in out.items())).encode()).hexdigest()))
   fp=[sum(fp[i]*K[i][j] for i in range(len(K))) for j in range(len(K))];qp=[sum(qp[i]*L[i][j] for i in range(len(L))) for j in range(len(L))]
  for h in [0,1,2,16,2048,8192]:
   mu=law(K,h,origin);nu=law(L,h,q0);agg=np.array([sum(mu[i] for i in f) for f in fibers]);err=max(abs(agg-nu));maxerr=max(maxerr,float(err));assert err<1e-9
   # Direct packet aggregation with full-P annotations must match quotient oracle.
   fullPS=[ps[qi[tuple(p[u] for u in U)]] for p in states];fullA=[A[qi[tuple(p[u] for u in U)]] for p in states]
   pl=packetlaw(mu,fullA,fullPS);ql=packetlaw(nu,A,ps);assert dicttv(pl,ql)<1e-9
   succ,z=normalized(mu,fullA);tar,zs=normalized(targetP,fullA);sq,zq=normalized(nu,A);tq,_=normalized(targetQ,A)
   # Roundoff enclosure: nonnegative binary products and normalization. Unit u=2^-52
   # is doubled IEEE unit roundoff. Conservative 128*h*n*u / min success mass.
   e=math.expm1(4*max(1,h)*(len(K)+2)*2**-52)
   zlower=min(z,zs,zq)-e-caperr
   assert zlower>0
   errbound=16*(e+caperr+len(set().union(*ps))*2**-52)/zlower
   assert errbound<1e-6
   hrows.append(dict(h=h,success_mass=z,TV_P=tv(mu,targetP),TV_quotient=tv(nu,targetQ),TV_successful_P=tv(succ,tar),TV_annotated=tv(succ,tar),TV_successful_quotient=tv(sq,tq),TV_packets=dicttv(ql,targetPackets),TV_uniform_distinct_packets=dicttv(ql,uniformPackets),certified_absolute_TV_error=errbound))
  # Floor-word indices have domain-specific weights; find exact nonlumpability.
  weights=[((j+1)*2**32+N-1)//N-(j*2**32+N-1)//N for j in range(N)]
  if floor_witness is None:
   for fi,f in enumerate(fibers):
    if len(f)<2:continue
    def row(i):
     r=[0]*len(qs);p=states[i]
     for a in range(N):
      for b in range(N):
       z=list(p)
       if a not in M and b not in M:z[a],z[b]=z[b],z[a]
       zi=idx.get(tuple(z),i);r[qi[tuple(states[zi][u] for u in U)]]+=weights[a]*weights[b]
     return r
    r=row(f[0])
    for j in f[1:]:
     rr=row(j)
     if rr!=r:
      k=next(k for k in range(len(r)) if r[k]!=rr[k]);floor_witness=dict(carrier=c['name'],U=U,P=list(states[f[0]]),P_prime=list(states[j]),q=list(qs[fi]),destination=list(qs[k]),probabilities=[str(F(r[k],2**64)),str(F(rr[k],2**64))],difference=str(F(r[k]-rr[k],2**64)));break
    if floor_witness:break
  annotations=sum(lift*len(p) for p in ps);multiplicities=Counter(p for words in ps for p in words)
  results.append(dict(floor_word_residual_q=[[str(q) for q in row] for row in floorQs],maximum_conditional_shuffle_floor_TV=str(floorTV),rational_horizons=rational_checks,name=c['name'],N=N,U=U,must=sorted(M),feasible_P=len(states),quotient_states=len(qs),lifts=lift,full_components=list(map(len,fc)),quotient_components=list(map(len,qc)),completion_products=sorted(set(map(len,ps))),zero_completion_q=sum(not p for p in ps),annotated_outputs=annotations,distinct_packets=len(allpack),packet_annotation_multiplicities=sorted(set(v*lift for v in multiplicities.values())),A3=[str(x) for x in A3],minimum_positive_q=str(minq),cap_approximation_error=caperr,stationary_TV_uniform_packets=dicttv(targetPackets,uniformPackets),stationary_TV_global_P=1-len(comp)/len(states),horizons=hrows))
 assert floor_witness
 from reference import RNG
 rr=RNG(506200900,'K0');literal=None
 for tick in range(100):
  state=rr.s;a,b=rr.below(3),rr.below(3)
  if (a==1) != (b==1):
   p=[0,1,2];pp=[2,1,0];z=p[:];zz=pp[:];z[a],z[b]=z[b],z[a];zz[a],zz[b]=zz[b],zz[a]
   assert z[1]!=zz[1]
   literal=dict(trial=506200900,id='K0',salt=370000000,proposal_tick=tick,rng_state_before=state,ordered_indices=[a,b],U=[1],P=p,P_prime=pp,q=[1],next_q=[z[1]],next_q_prime=[zz[1]],augmented_q_and_rng_not_lumpable=True);break
 assert literal
 result=dict(literal_PRNG_nonlumpability=literal,carriers=results,floor_word_nonlumpability=floor_witness,max_full_vs_quotient_error=maxerr,numerical_allowance=1e-6,exact_integer_detailed_balance=True,strong_iid_uniform_index_lumpability=True,literal_PRNG_claim=False)
 dst.write_text(json.dumps(result,indent=2,sort_keys=True)+'\n');return result
if __name__=='__main__':
 import sys
 from pathlib import Path
 z=run(Path(sys.argv[1]));print(json.dumps(dict(carriers=len(z['carriers']),max_error=z['max_full_vs_quotient_error'],floor_witness=z['floor_word_nonlumpability'])))
