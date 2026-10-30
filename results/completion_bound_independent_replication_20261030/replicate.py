#!/usr/bin/env python3
"""Independent synthetic completion bound construction; no producer code imports."""
import collections, functools, itertools, json, math, sys, hashlib
from fractions import Fraction as F
from pathlib import Path
sys.set_int_max_str_digits(0)
ROOT=Path(__file__).resolve().parent
SPEC=json.loads((ROOT/'SPECIFICATIONS.json').read_text())
def masks(s):
 out=[set() for _ in s['S']]
 for h in s['H']:
  out[h['i']].update(range(h['start'],h['start']+h['length']))
  out[h['j']].update(range(h['other_start'],h['other_start']+h['length']))
 return out

def base(s,q):
 masks_=masks(s); rows=[]
 for i,src in enumerate(s['S']):
  row=[x if t<=s['OPEN'][i] else q[x] if t in masks_[i] else None for t,x in enumerate(src)]
  counts=collections.Counter(x for x in row if x is not None); hist=collections.Counter(src)
  if any(v>hist[k] for k,v in counts.items()) or any(a is not None and a==b for a,b in zip(row,row[1:])): return None
  rows.append(row)
 return rows

def calc(src,row,M):
 hist=collections.Counter(src); hist.subtract(x for x in row if x is not None)
 labels=sorted(hist); initial=tuple(hist[x] for x in labels); m=sum(initial)
 @functools.lru_cache(None)
 def rec(t,r,prev):
  if t==len(row): return int(not any(r))
  if row[t] is not None: return 0 if row[t]==prev else rec(t+1,r,row[t])
  total=0
  for j,x in enumerate(labels):
   if r[j] and x!=prev:
    rr=list(r); rr[j]-=1; total+=rec(t+1,tuple(rr),x)
  return total
 k=rec(0,initial,None); d=math.factorial(m)
 for x in initial: d//=math.factorial(x)
 u=F(k,d); rho=eta=F(1); loss=F(0)
 for n in range(2,m+1):
  rho*=F(n*(M//n),M); eta*=F(n*((M+n-1)//n),M); rem=M%n; loss+=F(rem*(n-rem),n*M)
 low=max(F(0),rho*u,1-eta*(1-u),u-loss)
 return {'free':m,'legal':k,'orders':d,'uniform':u,'rho':rho,'eta':eta,'loss':loss,'lower':low}

def literal(src,row):
 remaining=collections.Counter(src); remaining.subtract(x for x in row if x is not None)
 seq=[]
 for x,n in sorted(remaining.items()): seq.extend([x]*n)
 # literal distinct multiset words; these short bodies have at most 560 words
 words=set(itertools.permutations(seq)); valid=0
 for w in words:
  it=iter(w); full=[next(it) if x is None else x for x in row]
  valid+=all(a!=b for a,b in zip(full,full[1:]))
 return len(words),valid

def weights(n,M): return [F(((j+1)*M+n-1)//n-(j*M+n-1)//n,M) for j in range(n)]
def eps(n,M):
 w=weights(n,M); return sum((abs(a*b-F(1,n*n)) for a in w for b in w),F(0))/2

def emit(x):
 if isinstance(x,F): return str(x)
 if isinstance(x,dict): return {str(k):emit(v) for k,v in x.items()}
 if isinstance(x,(list,tuple)): return [emit(v) for v in x]
 return x

def panel(s):
 ms=masks(s); U=sorted({s['S'][i][t] for i,mask in enumerate(ms) for t in mask if t>s['OPEN'][i]}); fixed={x for i,row in enumerate(s['S']) for t,x in enumerate(row) if t<=s['OPEN'][i]}
 # Every image must occur in each affected body's histogram. These intersections are necessary.
 cand=[]
 for x in U:
  options=set(range(s['N']))
  for i,row in enumerate(s['S']):
   if any(row[t]==x and t>s['OPEN'][i] for t in ms[i]): options &= set(row)
  if x in fixed: options &= {x}
  cand.append(sorted(options))
 placements=[]
 for vals in itertools.product(*cand):
  if len(set(vals))!=len(vals): continue
  q=dict(zip(U,vals))
  if any(q.get(x,x)!=x for x in fixed): continue
  # Fixed labels cannot be images of a different protected label.
  if any(x in fixed and q.get(x,x)!=x for x in U) or any(v in fixed and k!=v for k,v in q.items()): continue
  rows=base(s,q)
  if rows is None: continue
  cert=[calc(src,row,s['M']) for src,row in zip(s['S'],rows)]
  for src,row,c in zip(s['S'],rows,cert):
   d,k=literal(src,row); assert (d,k)==(c['orders'],c['legal'])
  placements.append({'q':list(vals),'base':rows,'body_bounds':cert})
 assert placements
 N,M=s['N'],s['M']; w=weights(N,M); alt=len(placements)-1 if len(U)==1 else 0
 escape_f=min(F(1),2*alt*w[U[0]]*max(w)) if len(U)==1 else None
 escape_i=min(F(1),F(2*alt,N*N)) if len(U)==1 else None
 comparisons=[]
 for h in s['h']:
  for C in s['C']:
   def product(p,key): return math.prod((1-(1-b[key])**C for b in p['body_bounds']),start=F(1))
   af=min(product(p,'lower') for p in placements); ai=min(product(p,'uniform') for p in placements)
   idf=idi=None
   if len(U)==1:
    ident=next(p for p in placements if p['q']==U)
    idf=(1-escape_f)**h*product(ident,'lower'); idi=(1-escape_i)**h*product(ident,'uniform'); af=max(af,idf); ai=max(ai,idi)
   alpha=min(af,ai)
   m=[sum(v is None for v in row) for row in placements[0]['base']]
   B=min(F(1),h*eps(N,M)+C*sum((sum((F((M%n)*(n-M%n),n*M) for n in range(2,t+1)),F(0)) for t in m),F(0)))
   upper=min(F(1),B/alpha) if alpha else None
   old=F(1,N**h)
   for t in m:
    for n in range(2,t+1): old*=F(M//n,M)
   comparisons.append({'h':h,'C':C,'B':B,'all_placement_floor_min':min(product(p,'lower') for p in placements),'identity_subset_floor_alpha':idf,'certified_floor_alpha':af,'certified_ideal_alpha':ai,'certified_common_alpha':alpha,'certified_conditional_upper':upper,'old_alpha':old})
 return {'name':s['name'],'U':U,'feasible_injections':len(placements),'zero_completion_placements':sum(any(c['legal']==0 for c in p['body_bounds']) for p in placements),'identity_subset_escape_floor':escape_f,'identity_subset_escape_ideal':escape_i,'placements':placements,'comparisons':comparisons}

if __name__=='__main__':
 raise SystemExit('FAILED_CONTROL: main census is disabled; see FAILURE.md')
