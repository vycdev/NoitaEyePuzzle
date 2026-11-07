"""Exact body-by-body mechanical schedule propagation with Hall pruning.

The puzzle key chooses a period, a rank schedule, a source-site multiplier,
and independent post-opening phase offsets. Shared symbol naming stays hidden.
No language score, plaintext source or copy equality enters this decoder.
"""
from pw1176_common import *
class Cap(Exception):pass
def legal(config,key):
 return key['period'] in config['periods'] and key['rank'] in range(16) and key['multiplier'] in config['multipliers'] and key.get('power',5) in config.get('powers',[5]) and len(key['offsets'])==9 and all(o in config.get('body_offsets',[config['offsets']]*9)[b] for b,o in enumerate(key['offsets']))
def draw_key(seed,config):
 r=random.Random(seed);out=dict(period=r.choice(config['periods']),rank=r.randrange(16),multiplier=r.choice(config['multipliers']))
 if 'powers' in config:out['power']=r.choice(config['powers'])
 out['offsets']=[r.choice(config.get('body_offsets',[config['offsets']]*9)[b]) for b in range(9)];return out
def phase_w(key,b,t):return (t if t<49 else t-ALIGN[b]+key['offsets'][b])%key['period']
def rawperm(name,h,independent=False):
 P=DESIGNS[name];f=independent_permutation if independent else permutation;return f(name,h%P,h//P)
_TABLE_CACHE={}
def table_w(config,key,b,t,independent=False):
 j=phase_w(key,b,t);cachekey=(config['base'],key['period'],key['rank'],key['multiplier'],key.get('power',5),j,b if t>=49 else 0,t>=49,independent)
 if cachekey in _TABLE_CACHE:return _TABLE_CACHE[cachekey]
 p=rawperm(config['base'],j+key['period']*key['rank'],independent);C=chart(b)
 out=tuple((lambda z:z if t<49 else C[z])(p[(key['multiplier']*pow(a+1,key.get('power',5),83))%83]) for a in range(27))
 if len(_TABLE_CACHE)>=16384:_TABLE_CACHE.clear()
 _TABLE_CACHE[cachekey]=out;return out
def physical_w(config,key,sigma,pt):
 assert legal(config,key) and sorted(sigma)==list(range(83))
 # Separately implemented phase clock, rank evaluator and physical body chart.
 out=[]
 for b,row in enumerate(pt):
  rr=[]
  for t,a in enumerate(row):
   j=(t if t<49 else t-ALIGN[b]+key['offsets'][b])%key['period'];p=rawperm(config['base'],j+key['period']*key['rank'],True);z=p[key['multiplier']*pow(a+1,key.get('power',5),83)%83]
   if t>=49 and b:
    e=next(v for v in range(2*b+1,332) if math.gcd(v,82)==1);z=(pow((z+3*b)%83,e,83)+b*b)%83
   rr.append(sigma[z])
  out.append(rr)
 return out
def configure_source(src,config,key):
 # The unchanged finite-window constructor needs an indexable public map table.
 src.phase=lambda name,b,t:b*200+t
 def value0(name,site,x):
  b,t=site;j=phase_w(key,b,t);a=B.index(x);return rawperm(config['base'],j+key['period']*key['rank'])[key['multiplier']*pow(a+1,key.get('power',5),83)%83]
 src.value=value0
 src.encode=lambda name,sk,pt:[[table_w(config,key,b,t)[a] for t,a in enumerate(row)] for b,row in enumerate(pt)]
 src.independent_encode=lambda name,sk,pt:physical_w(config,key,list(range(83)),pt)
 return [(b,t) for b in range(9) for t in range(200)]
def propagate(dom,observations):
 d=dom.copy()
 for g,allow in observations:
  d[g]&=allow
  if not d[g]:return None
 return d if matching(d) is not None else None
def decode_w(config,ct,crib=None,sigma=None,supplied=None,seconds=895,first_death=False,name=None):
 start=time.monotonic();nodes=0;mechanical=0;key=None;q=None
 initial=[ALL]*83
 if sigma is not None:
  for x,g in enumerate(sigma):initial[g]=1<<x
 def check():
  if time.monotonic()-start>seconds:raise Cap
 def obs(k,b,lo,hi):
  out=[]
  for t in range(lo,hi):
   T=table_w(config,k,b,t);a=None if crib is None or b>=len(crib) or t>=len(crib[b]) else crib[b][t];out.append((ct[b][t],sum(1<<x for x in T) if a is None else 1<<T[a]))
  return out
 def visit(k,b,dom):
  nonlocal nodes
  check();nodes+=1
  if b==len(ct):return k.copy()|dict(offsets=k['offsets'].copy()),matching(dom)
  if len(ct[b])<=49:return visit(k,b+1,dom)
  for o in ([supplied['offsets'][b]] if supplied is not None else config.get('body_offsets',[config['offsets']]*9)[b]):
   k['offsets'][b]=o;dd=propagate(dom,obs(k,b,49,len(ct[b])))
   if dd is not None:
    found=visit(k,b+1,dd)
    if found is not None:return found
  return None
 try:
  gs=[(supplied['period'],supplied['rank'],supplied['multiplier'],supplied.get('power',5))] if supplied is not None else itertools.product(config['periods'],range(16),config['multipliers'],config.get('powers',[5]))
  for P,k,u,e in gs:
   check();mechanical+=1;kk=dict(period=P,rank=k,multiplier=u,offsets=[0]*9)
   if 'powers' in config:kk['power']=e
   # These cells do not depend on any local offset. Propagate them once.
   observations=[]
   for b,row in enumerate(ct):observations.extend(obs(kk,b,0,min(49,len(row))))
   dom=propagate(initial,observations)
   if dom is None:continue
   found=visit(kk,0,dom)
   if found is not None:key,q=found;break
 except Cap:return dict(status='CAPPED',complete=False,seconds=time.monotonic()-start,nodes=nodes,global_settings=mechanical,solved_horizon=0)
 out=dict(status='SAT' if key is not None else 'UNSAT',complete=True,seconds=time.monotonic()-start,nodes=nodes,global_settings=mechanical,solved_horizon=0)
 if key is not None:
  sig=[q.index(x) for x in range(83)];pt=[[table_w(config,key,b,t).index(q[g]) for t,g in enumerate(row)] for b,row in enumerate(ct)];assert physical_w(config,key,sig,pt)==ct
  if crib is not None:assert all(a is None or pt[b][t]==a for b,row in enumerate(crib) for t,a in enumerate(row) if b<len(ct) and t<len(ct[b]))
  out.update(key=key,sigma=sig,plaintext=pt,exact_reencryption=True,solved_horizon=sum(map(len,ct)))
 elif first_death:
  lo=0;hi=sum(map(len,ct));trace=[];last_sat=None
  while hi-lo>1:
   h=(hi+lo)//2;pp=prefix(ct,h);pc=None if crib is None else [crib[b][:len(row)] for b,row in enumerate(pp)];r=decode_w(config,pp,pc,sigma,supplied,seconds=max(.01,seconds-(time.monotonic()-start)))
   trace.append(dict(horizon=h,status=r['status'],seconds=r['seconds']))
   if r['status']=='SAT':lo=h;last_sat={k:r[k] for k in ('key','sigma','plaintext')}
   elif r['status']=='UNSAT':hi=h
   else:break
  if last_sat is not None:assert physical_w(config,last_sat['key'],last_sat['sigma'],last_sat['plaintext'])==prefix(ct,lo)
  out.update(first_death_cell=hi if hi-lo==1 else None,first_death_bracket=[lo+1,hi],first_death_trace=trace,solved_horizon=lo,prefix_witness=last_sat,seconds=time.monotonic()-start)
 return out
if __name__=='__main__':write(sys.argv[2],decode_w(**read(sys.argv[1])))
