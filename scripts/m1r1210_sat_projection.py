"""Support-filtered one-hot CNF of the same fixed-outer puzzle equations.

Used only in the Stage5 synthetic fallback. Incremental blocking enumerates
reduced keys; it is not a new Eye design or a claim of full-menu power.
"""
from m1r1210_verify import *
def necessary_domains(x):
 """Every legal inverse naming lies in each occurrence's support image.

 Union every allowed source letter, predecessor tau and body offset at each
 cell, then intersect over occurrences of a glyph. This is necessary only;
 it adds no word, corpus, source-geometry or actual-input constraint.
 """
 cfg=x['config'];k=x['key'];alpha=x.get('alphabet',list(range(27)));ct=x['ct'];domains={g:set(range(83))for g in set(sum(ct,[]))}
 @functools.lru_cache(None)
 def pre(h,a):
  site=(k['multiplier']*pow(a+1,k['power'],83)+k['shift'])%83;sc=score(cfg.get('base_name','PROUHET13'),h,site)
  return sum(score(cfg.get('base_name','PROUHET13'),h,y)<sc for y in range(83))
 @functools.lru_cache(None)
 def image(b,post,h):
  out=set()
  for a in alpha:
   q=pre(h,a)
   if post and b:
    e=2*b+1
    while math.gcd(e,82)!=1:e+=1
    q=(pow((q+3*b)%83,e,83)+b*b)%83
   out.add(q)
  return out
 for b,row in enumerate(ct):
  for t,g in enumerate(row):
   support=set()
   for o in cfg['body_offsets'][b]if t>=49 else[0]:
    for v in range(3)if t else[0]:
     h=((t if t<49 else t-ALIGN[b]+o)+v)%k['period']+k['period']*k['rank'];support.update(image(b,t>=49,h))
   domains[g].intersection_update(support)
 if x.get('sigma'):
  inverse={g:r for r,g in enumerate(x['sigma'])}
  for g in domains:domains[g].intersection_update({inverse[g]})
 return {g:sorted(v)for g,v in domains.items()}

def solve(x):
 from pysat.formula import IDPool
 from pysat.card import CardEnc,EncType
 from pysat.solvers import Solver
 pool=IDPool();clauses=[]
 def choices(name,domain):
  d={a:pool.id((name,a))for a in domain};v=list(d.values());clauses.append(v)
  if len(v)>1:clauses.extend(CardEnc.atmost(v,bound=1,vpool=pool,encoding=EncType.seqcounter).clauses)
  return d
 cfg=x['config'];k=x['key'];ct=x['ct'];alpha=x.get('alphabet',list(range(27)));sig=x.get('sigma');tf=x.get('tau');inverse={g:i for i,g in enumerate(sig)}if sig else None
 glyphs=sorted(set(sum(ct,[])));domains=necessary_domains(x);R={g:choices(('R',g),domains[g])for g in glyphs}
 for r in range(83):
  v=[d[r]for d in R.values()if r in d]
  if len(v)>1:clauses.extend(CardEnc.atmost(v,bound=1,vpool=pool,encoding=EncType.seqcounter).clauses)
 T={a:choices(('tau',a),[tf[a]]if tf and tf[a]>=0 else range(3))for a in range(27)}
 O={b:choices(('offset',b),cfg['body_offsets'][b])for b in range(9)}
 A={};Z={};ranks={}
 def rank(h,a):
  z=(k['multiplier']*pow(a+1,k['power'],83)+k['shift'])%83;sc=score(cfg.get('base_name','PROUHET13'),h,z)
  return sum(score(cfg.get('base_name','PROUHET13'),h,y)<sc for y in range(83))
 for b,row in enumerate(ct):
  for t,g in enumerate(row):
   A[b,t]=choices(('A',b,t),alpha);Z[b,t]=choices(('Z',b,t),range(3))
   for a,av in A[b,t].items():
    for v in range(3):
     if v in T[a]:clauses.append([-av,-T[a][v],Z[b,t][v]]);clauses.append([-av,-Z[b,t][v],T[a][v]])
     else:clauses.append([-av,-Z[b,t][v]])
   for a,av in A[b,t].items():
    for v in range(3)if t else [0]:
     for o,ov in O[b].items()if t>=49 else [(0,None)]:
      h=((t if t<49 else t-ALIGN[b]+o)+v)%k['period']+k['period']*k['rank'];kk=(h,a)
      if kk not in ranks:ranks[kk]=rank(h,a)
      q=ranks[kk]
      if t>=49 and b:
       e=2*b+1
       while math.gcd(e,82)!=1:e+=1
       q=(pow((q+3*b)%83,e,83)+b*b)%83
      clause=[-av]
      if t:clause.append(-Z[b,t-1][v])
      if ov:clause.append(-ov)
      if q in R[g]:clause.append(R[g][q])
      clauses.append(clause)
 solutions=[];enumerate_keys=x.get('enumerate',False)
 with Solver(name='glucose4',bootstrap_with=clauses)as solver:
  while solver.solve():
   model=set(v for v in solver.get_model()if v>0)
   value=lambda d:next(a for a,v in d.items()if v in model)
   tt=[value(T[a])for a in range(27)];kk=k|dict(offsets=[value(O[b])for b in range(9)],tau=tt);pt=[[value(A[b,t])for t in range(len(row))]for b,row in enumerate(ct)]
   if sig:ss=sig
   else:
    ss=[None]*83
    for g in glyphs:ss[value(R[g])]=g
    unused=iter(g for g in range(83)if g not in glyphs);ss=[next(unused)if g is None else g for g in ss]
   q=dict(key=kk,tau=tt,sigma=ss,plaintext=pt);verify(q,cfg,ct);solutions.append(q)
   if not enumerate_keys:break
   solver.add_clause([-T[a][tt[a]]for a in range(27)])
  stats=solver.accum_stats()
 return dict(status='SAT'if solutions else'UNSAT',solutions=solutions,clauses=len(clauses),variables=pool.top,solver_stats=stats)
def main():
 x=read(sys.argv[1]);start=time.monotonic();o=solve(x);o['seconds']=time.monotonic()-start;write(sys.argv[2],o)
if __name__=='__main__':main()
