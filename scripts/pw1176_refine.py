"""Spend spare control budget on exact brackets; no new Eye recovery call."""
from pw1176_common import *
def main():
 clock('stage4_refinement_start');original=read(R/'W_EYE1176.json');cfg=read(R/'W_MODEL1176.json');todo=[r for r in original.get('controls',[]) if r['result'].get('first_death_cell') is None];end=START+dt.timedelta(seconds=10200)
 write(R/'CONTROL_REFINEMENT_FREEZE1176.json',dict(original=pin(R/'W_EYE1176.json'),model=pin(R/'DECODER_FREEZE1176.json'),targets=[dict(kind=r['kind'],seed=r['seed'],bracket=r['result'].get('first_death_bracket')) for r in todo],rule='Resume exact bisection from retained bracket using same frozen binary; each synthetic prefix call600s. One900s retry if a prefix caps and time remains. Stop launching when its fullcap+30s would cross START+10200s. No new Eye recovery or source/model adjustment; original caps remain recorded.',only_synthetic_controls=True));checkpoint('stage4 freeze exact synthetic horizon refinements')
 rows=[];extensions=[]
 for r in original.get('controls',[]):
  rr=dict(r);res=dict(r['result']);rr['result']=res
  if res.get('first_death_cell') is not None:rows.append(rr);continue
  base={'iid':1176600300,'opening_conditioned':1176600400,'parent':1176300000}[r['kind']];i=r['seed']-base;seal=read(R/f'SEAL_w_eye_control_{r["kind"]}_{i}.json');spec=read(ROOT/seal['input']['path']);out=read(ROOT/res['output']['path']) if res.get('output') else {};bracket=out.get('first_death_bracket',[1,1027]);lo=bracket[0]-1;hi=bracket[1];trace=[]
  while hi-lo>1:
   h=(hi+lo)//2;cap=600
   if (end-dt.datetime.now(dt.timezone.utc)).total_seconds()<cap+30:break
   sp=dict(config=cfg,name=cfg['base'],ct=prefix(spec['ct'],h));v=call(sp,cap,f'w_refine_{r["kind"]}_{i}_{h}',True)
   if v['status']=='CAPPED' and (end-dt.datetime.now(dt.timezone.utc)).total_seconds()>930:v=call(sp,900,f'w_refine_{r["kind"]}_{i}_{h}_retry',True)
   trace.append(dict(horizon=h,result=v))
   if v['status']=='SAT':lo=h
   elif v['status']=='UNSAT':hi=h
   else:break
  res.update(first_death_cell=hi if hi-lo==1 else None,first_death_bracket=[lo+1,hi],refined=True);extensions.append(dict(kind=r['kind'],seed=r['seed'],initial_bracket=bracket,final_bracket=[lo+1,hi],trace=trace,exact=hi-lo==1));rows.append(rr)
 vals=[r['result']['first_death_cell'] for r in rows];e=original['eye']['first_death_cell'];rank=dict(less=sum(v<e for v in vals),equal=sum(v==e for v in vals),greater=sum(v>e for v in vals),total=len(vals)) if all(v is not None for v in vals) else None
 known_lower=[r['result'].get('first_death_cell') or (r['result'].get('first_death_bracket') or [1])[0] for r in rows];label='NO_EXCESS' if any(v>=e-19 for v in known_lower) else 'SURVIVAL_EXCESS' if rank and e>=max(vals)+20 else 'UNRESOLVED'
 write(R/'W_EYE_REFINED1176.json',original|dict(controls=rows,rank=rank,label=label,extensions=extensions,original=pin(R/'W_EYE1176.json'),scope='Extra synthetic control horizon budget only; exact original Eye call unchanged; all original capped/bracket receipts preserved.'));clock('stage4_refinement_complete',refined=len(extensions),remaining_unresolved=sum(v is None for v in vals));checkpoint('stage4 refined synthetic first-death horizons')
if __name__=='__main__':main()
