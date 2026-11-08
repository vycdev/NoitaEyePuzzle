"""Sealed exact calls, independent returned-key checking, and boundary search."""
from fd1194_model import *
from fd1194_harness_v2 import child

def call(spec,cap,tag):
 ip=G/f'inputs/solver_{tag}.json';op=G/f'outputs/{tag}.json';assert not op.exists();write(ip,spec|dict(seconds=cap))
 mon=child(['scripts/fd1194_solver.py',ip,op],cap+3,tag)
 out=read(op)if op.exists()and mon['reason']=='EXIT'else dict(status='CAPPED',external_reason=mon['reason'],seconds=mon['seconds'])
 if not spec.get('mutant'):
  for w in out.get('witnesses',[]):assert independent(spec['model'],w['key'],w['plaintext'])==spec['ct']
 rec=dict(input=pin(ip),output=pin(op)if op.exists()else None,status=out['status'],seconds=out.get('seconds'),monitor=pin(G/f'logs/{tag}.monitor.json'),outputs_sealed_before_grading=True)
 write(R/f'SEAL_{tag}.json',rec)
 return out|dict(receipt=rec)

def death(m,ct,cap,tag,first=254):
 tick=time.monotonic();n=sum(map(len,ct));lo=0;hi=n+1;trace=[];last=None
 def cut(d):
  out=[]
  for r in ct:
   if d<=0:break
   out.append(r[:d]);d-=len(out[-1])
  return out
 def probe(d):
  nonlocal lo,hi,last
  rem=cap-(time.monotonic()-tick)
  if rem<4:return 'CAPPED'
  o=call(dict(model=m,ct=cut(d)),max(.1,rem-3),f'{tag}_p{d}')
  trace.append(dict(cells=d,status=o['status'],receipt=o['receipt']))
  if o['status']=='SAT':lo=max(lo,d);last=o['receipt']
  elif o['status']=='UNSAT':hi=min(hi,d)
  return o['status']
 z=probe(min(first,n))
 if z=='SAT':
  d=min(n,max(first+1,first*2))
  while lo<n and probe(d)=='SAT':d=min(n,d*2)
 elif z=='CAPPED':
  # No proved upper is inferred from a cap. The pilot determines admission.
  pass
 if z!='CAPPED':
  while hi-lo>1 and hi<=n:
   if probe((lo+hi)//2)=='CAPPED':break
 return dict(interval=[lo+1,hi if hi<=n else None],last_SAT=lo,first_death=hi if hi-lo==1 else None,trace=trace,last_witness=last,seconds=time.monotonic()-tick,status='EXACT'if hi-lo==1 else'FULL_SAT'if lo==n else'UNRESOLVED')
