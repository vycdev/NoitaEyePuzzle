"""Complete finite mechanical enumeration and exact naming-domain matching.

For a held four-bit mechanical key, a glyph's inverse coordinate belongs to
all occupied-site sets at its occurrences; crib cells give singletons. The
remaining constraint is exactly one83-by83perfect matching. No language score
or source assumption is required. A witness is accepted only after literal
physical replay. An infeasible Hall matching is an exact puzzle impossibility.
"""
from m101_1175_models import *
ALL=(1<<83)-1

def matching(dom):
 owner=[-1]*83;assign=[-1]*len(dom)
 def augment(g,seen):
  d=dom[g]
  while d:
   bit=d&-d;d-=bit;x=bit.bit_length()-1
   if seen[x]:continue
   seen[x]=True
   if owner[x]<0 or augment(owner[x],seen):owner[x]=g;assign[g]=x;return True
  return False
 for g in sorted(range(len(dom)),key=lambda g:(dom[g].bit_count(),g)):
  if not augment(g,[False]*83):return None
 return assign

def domains(name,key,ct,crib=None,sigma=None):
 dom=[ALL]*83;count=0
 if sigma is not None:
  for x,g in enumerate(sigma):dom[g]=1<<x
 for b,row in enumerate(ct):
  for t,g in enumerate(row):
   count+=1;T=table(name,key,b,t)
   a=crib[b][t] if crib is not None and b<len(crib) and t<len(crib[b]) else None
   allow=sum(1<<x for x in T) if a is None else 1<<T[a]
   dom[g]&=allow
   if not dom[g]:return dom,count
 return dom,None

def decode(name,ct,crib=None,sigma=None,supplied=None,seconds=295,all_keys=False,restricted=None,first_death=False):
 tick=time.monotonic();keys=list(range(16)) if supplied is None else [supplied]
 if restricted is not None:keys=[k for k in keys if k in restricted]
 found=[];deaths=[];hall=[];evaluations=0
 for k in keys:
  if time.monotonic()-tick>seconds:return dict(status='CAPPED',solved_horizon=0,complete=False,seconds=time.monotonic()-tick,evaluated_keys=evaluations)
  dom,death=domains(name,k,ct,crib,sigma);evaluations+=1
  if death is not None:deaths.append(death);continue
  q=matching(dom)
  if q is None:hall.append(k);continue
  sig=[q.index(x) for x in range(83)];pt=[[table(name,k,b,t).index(q[g]) for t,g in enumerate(row)] for b,row in enumerate(ct)]
  assert physical(name,k,sig,pt)==ct
  if crib is not None:assert all(a is None or a==pt[b][t] for b,row in enumerate(crib) for t,a in enumerate(row) if b<len(pt) and t<len(pt[b]))
  found.append(dict(key=k,sigma=sig,plaintext=pt,domains=[str(d) for d in dom],singleton_glyphs=sum(d.bit_count()==1 for d in dom)))
  if not all_keys:break
 out=dict(status='SAT' if found else 'UNSAT',complete=True,seconds=time.monotonic()-tick,evaluated_keys=evaluations,solved_horizon=sum(map(len,ct)) if found else 0,key_witnesses=len(found),all_keys=all_keys,domain_empty_deaths=deaths,hall_infeasible_keys=hall,exact_reencryption=bool(found))
 if found:out.update(found[0]);out['witnesses']=found if all_keys else None
 if not found and first_death:
  lo=0;hi=sum(map(len,ct));trace=[]
  while hi-lo>1:
   h=(hi+lo)//2;pp=prefix(ct,h);pc=None if crib is None else [crib[b][:len(row)] for b,row in enumerate(pp)];r=decode(name,pp,pc,sigma,supplied,seconds=max(.1,seconds-(time.monotonic()-tick)),restricted=restricted)
   trace.append(dict(horizon=h,status=r['status']))
   if r['status']=='SAT':lo=h
   elif r['status']=='UNSAT':hi=h
   else:break
  out.update(first_death_cell=hi if hi==lo+1 else None,first_death_bracket=[lo+1,hi],solved_horizon=lo,first_death_trace=trace)
 return out
if __name__=='__main__':write(sys.argv[2],decode(**read(sys.argv[1])))
