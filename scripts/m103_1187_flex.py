"""Timed exact first-death bisection, 60 seconds per elementary query."""
from m103_1187_solver import *
from m103_1187_engine import engine

def one(name,seed,conditioned,out,querycap=60):
 ct=random_packet(seed,conditioned);t0=time.monotonic();trace=[];witnesses=[];lo=0;hi=None
 def query(h):

  if os.environ.get('M103_STAGE_BOUNDARY') and dt.datetime.now(dt.timezone.utc).timestamp()+querycap+7>float(os.environ['M103_STAGE_BOUNDARY']):
   trace.append(dict(horizon=h,status='UNRUN_TIME_LIMIT'));save();return 'CAPPED'
  tag=f'a3_{name}_{seed}_{h}';ip=G/f'inputs/{tag}.json';op=G/f'outputs/{tag}.json';sp=model_spec(name,prefix(ct,h));write(ip,dict(native_spec=sp,seconds=querycap,tag=tag))
  cr=child('scripts/m103_1187_engine.py',[ip,op],querycap+5,tag)
  rr=read(op) if op.exists() else dict(status='CAPPED',reason=cr['reason']);assert rr['status'] in ('SAT','UNSAT','CAPPED')
  row=dict(horizon=h,status=rr['status'],seconds=rr.get('seconds'),input=pin(ip),output=pin(op) if op.exists() else None,monitor=cr['reason'])
  if rr['status']=='SAT':
   qq=rr['q'];key=dict(sigma=[qq.index(x) for x in range(83)]);pt=[[0]*len(row) for row in prefix(ct,h)]
   for loc,txt in zip(sp['locations'],rr['segments']):
    for (b,t),a in zip(loc,txt):pt[b][t]=a
   assert physical(name,key,pt)==prefix(ct,h);w=dict(horizon=h,key=key,plaintext=pt,ciphertext=prefix(ct,h));wp=G/f'outputs/{tag}_witness.json';write(wp,w);row['witness']=pin(wp);witnesses.append(str(wp))
  trace.append(row);save();return rr['status']
 def save():
  r=dict(name=name,seed=seed,conditioned=conditioned,status='SAT_THROUGH1027' if lo==1027 else 'EXACT_DEATH' if hi is not None and hi==lo+1 else 'CAPPED' if any(x['status']=='CAPPED' for x in trace) else 'IN_PROGRESS',last_sat=lo,first_unsat=hi,first_death=hi if hi is not None and hi==lo+1 else None,bracket=[lo+1,hi],trace=trace,seconds=time.monotonic()-t0,querycap=querycap,witnesses=witnesses,source='iid83' if not conditioned else 'openingtree49masknodoublesconditioned83')
  write(out,r)
 # Start at the scientific255 threshold; this changes no legality semantics.
 st=query(255)
 if st=='SAT':
  lo=255;st=query(1027)
  if st=='SAT':lo=1027
  elif st=='UNSAT':hi=1027
 elif st=='UNSAT':hi=255
 elif st=='CAPPED':
  st=query(1027)
  if st=='SAT':lo=1027
  elif st=='UNSAT':hi=1027
 if hi is not None:
  while hi-lo>1:
   h=(lo+hi)//2;st=query(h)
   if st=='SAT':lo=h
   elif st=='UNSAT':hi=h
   else:
    # Keep the exact bounds; try a shorter point once instead of converting
    # an UNKNOWN into a first-death observation.
    lower=(lo+h)//2
    if lower>lo:
     ls=query(lower)
     if ls=='SAT':lo=lower
     elif ls=='UNSAT':hi=lower;continue
    upper=(h+hi)//2
    if upper<hi:
     us=query(upper)
     if us=='SAT':lo=upper;continue
     elif us=='UNSAT':hi=upper
    break
 save()
if __name__=='__main__':
 out=Path(sys.argv[4]);claim=G/'claims'/out.name;claim.parent.mkdir(exist_ok=True)
 if out.exists():sys.exit(0)
 try:
  with claim.open('x') as f:f.write(str(os.getpid()))
 except FileExistsError:
  print('OWN_A3_CASE_ALREADY_CLAIMED',out,flush=True);sys.exit(0)
 one(sys.argv[1],int(sys.argv[2]),bool(int(sys.argv[3])),out,int(sys.argv[5]) if len(sys.argv)>5 else 60)
