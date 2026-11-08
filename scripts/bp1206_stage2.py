"""Ordered fresh R pilots, with an explicit complete-budget gate check."""
from bp1206_common import *
from bp1206_campaign import freeze,batch,verifyfreeze
from bp1206_stage0 import watch

def gate_budget(name,f):
 cap=f['gate']['cap_by_design'].get(name);ready=name in f['gate']['gate_ready_designs'];available=(DEADLINE-dt.timedelta(minutes=75)-dt.datetime.now(dt.timezone.utc)).total_seconds()
 # All eight calls receive their complete frozen cap; no partially allocated
 # owner gate is generated. Reserve the requested75min for the Eye stage/closeout.
 enough=ready and cap is not None and available>=8*cap+30
 row=dict(name=name,utc=utc(),full_sweep_ready=ready,cap_each=cap,required_gate_seconds=8*cap if cap is not None else None,seconds_until_gate_deadline=available,can_fit=enough,deadline=(DEADLINE-dt.timedelta(minutes=75)).isoformat(),gate_plants_generated=False,reason='Complete8call gate allocation fits'if enough else('Incomplete full-sweep qualification'if not ready else'Full frozen8call gate allocation cannot fit before deadline minus75min'))
 dump('GATE_ALLOCATION_'+name,row);return enough

def main():
 clock('stage2_start');f=freeze();rows=[]
 for cfg in f['designs']:
  assert remaining()>2*1800+120,'TIME_LIMIT: a complete fresh pilot pair cannot fit'
  result=batch(cfg,'pilot',f);rows.append(result);dump('PILOT1206',dict(rows=rows,powered=[r['name']for r in rows if r['status']=='POWERED'],cap_each=1800,Eye_imports=0))
  if result['status']=='POWERED':
   if gate_budget(cfg['name'],f):
    gate=batch(cfg,'gate',f)
    if gate['status']=='PASS':
     from bp1206_eye import main as eye
     eye(cfg['name'])
   else:checkpoint('stage3 deferred '+cfg['name']+' gate allocation; no gate plants generated')
 clock('stage2_pilots_complete');watch();checkpoint('stage2 fresh sealed pilots and gate allocation decisions')
if __name__=='__main__':main()
