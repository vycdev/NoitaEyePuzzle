"""Knuth random-path tree forecasts on exposed synthetic pilot inputs only."""
from np1174_solver import *
def main():
 clock('wall_forecast_before');pilot=read(R/'PILOT1174.json');rows=[]
 if any(read(R/'LADDER1174.json')['Lstar'].values()):
  write(R/'WALL_HORIZONS1174.json',dict(status='FORECAST_NOT_REQUIRED_POWERED',Lstar=read(R/'LADDER1174.json')['Lstar'],forecasts=[],pilot=[dict(design=x['design'],rung=x['rung'],plant=x['plant'],status=x['status'],correct=x['grade'].get('correct')) for x in pilot['rows']]));clock('wall_forecast_complete',reason='At least one short-crib or R rung is powered; no unpowered-request forecast branch');checkpoint('stage3 powered route no long-job request');return
 for name in ('POLEFIX17','TRIADIC17'):
  for rung in ('C24','R'):
   tag=f'pilot_{name}_{rung}_0';binary=G/f'outputs/{tag}.bin';raw=G/f'outputs/forecast_{name}_{rung}.json'
   if not binary.exists():continue
   resources=native_run(binary,raw,90,'forecast');o=read(raw);f=o.get('forecasts',[]);rate=o.get('nodes',0)/max(o.get('seconds',1),.001);mean=sum(f)/len(f) if f else None;hours=mean/rate/3600 if mean is not None and rate else None
   rows.append(dict(design=name,rung=rung,complete_paths=len(f),tree_nodes_mean=mean,tree_nodes_min=min(f) if f else None,tree_nodes_max=max(f) if f else None,observed_node_rate=rate,forecast_hours_one_worker=hours,within48h=hours is not None and hours<=48,method='Knuth sum-of-products estimator from32uniform random viable phase choices; fixed seed1174. Identical exact propagation as solver. Estimates high variance and source conditioned; truncated runs are censored, not a runtime guarantee.',raw=pin(raw),resources=resources))
 write(R/'WALL_HORIZONS1174.json',dict(pilot=[dict(design=x['design'],rung=x['rung'],plant=x['plant'],status=x['status'],correct=x['grade'].get('correct')) for x in pilot['rows']],forecasts=rows));
 if not any(read(R/'LADDER1174.json')['Lstar'].values()):
  qualified=[r for r in rows if r['within48h'] and r['rung']!='AN']
  chosen=min(qualified,key=lambda r:r['forecast_hours_one_worker']) if qualified else None
  write(R/'REQUEST_DRAFT_1174_READY.json',dict(submitted=False,chosen=chosen,solver_freeze=pin(R/'DECODER_FREEZE1174.json'),forecast=pin(R/'WALL_HORIZONS1174.json'),budget_hours=48,workers=1,kind='Unsubmitted puzzle recovery request draft; no queued job launched',caveat='Exposed source-conditioned Knuth point forecast, high variance; no hard48hour completion guarantee'))
 clock('wall_forecast_complete');checkpoint('stage3 Knuth wall forecasts and unsubmitted request disposition')
if __name__=='__main__':main()
