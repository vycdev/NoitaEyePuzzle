from run701 import *

def main():
 clock('stage3_forecast_before');sel=load(D/'SELECTION.json');assert sel['status']=='SELECTED';kept=sel['kept'];n=4096;null_n=1024;ref_n=1024;changes=[]
 t=load(D/'PILOT_CHECKPOINT.json');detail=load(G/'pilot/packets.jsonl.TIMING.json');physical=load(D/'PHYSICAL_CHECKPOINT.json')
 sourcepre=t['source_prepass_seconds']/256;source=detail['source_seconds']/detail['blocks'];original=detail['original_seconds']/detail['originals'];null=detail['null_seconds']/detail['nulls'];scoretime=t['scoring_seconds']/t['packets'];validation=900
 def forecast():
  originals=n*(len(kept)+1)+ref_n;nulls=null_n*(len(kept)+1);packets=originals+nulls
  parts=dict(source_prepass=sourcepre*n,source_generation=source*n,originals=original*n*(len(kept)+1),reference=original*ref_n,nulls=null*nulls,scoring=scoretime*packets,setup=physical['generation_seconds'],validation=validation)
  return dict(components=parts,total_doubled=2*sum(parts.values()),original_packets=originals,null_packets=nulls)
 if forecast()['total_doubled']>clock('forecast_full_before'):
  ref_n=0;changes.append('drop R_6_3')
 if forecast()['total_doubled']>clock('forecast_after_reference'):
  null_n//=2;changes.append('halve nulls')
 while forecast()['total_doubled']>clock('forecast_after_null_or_main'):
  n//=2;null_n=min(null_n,n//4);changes.append('halve main')
  if n<256:raise TimeoutError('doubled forecast cannot fit n256')
 pw=load(D/'POWER.json')
 if (pw['n'],pw['null_n'])!=(n,null_n):
  from power701 import power
  pw=power(n,null_n,1000)
 save('RUNTIME_FORECAST.json',dict(status='FITS',allocation=dict(n=n,null_n=null_n,reference_n=ref_n),changes=changes,forecast=forecast(),remaining_seconds=clock('stage3_allocation_before'),one_worker=True))
 save('ALLOCATION.json',dict(kept=kept,n=n,null_n=null_n,reference_n=ref_n,changes=changes,power=pw['status'],descriptive_only=pw['status']=='DESCRIPTIVE_ONLY'))
 seal('MAIN_FREEZE.json');clock('stage3_checkpoint');clock('stage4_before')
 rs,_=generate('main',701200000,kept,n,null_n,ref_n)
 status='DESCRIPTIVE_ONLY' if pw['status']=='DESCRIPTIVE_ONLY' else None
 z,v=write_tables(rs,kept,prefix='MAIN_',status=status,kills={k:v for k,v in sel['kills'].items() if v})
 save('VERDICT.json',dict(status=v['all']['verdict'],scopes=v,main_n=n,power=pw['status'],positive_weights_allowed=pw['status']!='DESCRIPTIVE_ONLY',weights=v['all']['weights']))
 save('MAIN_STATUS.json',dict(status='COMPLETE',n=n,kept=kept,null_n=null_n,reference_n=ref_n,power=pw['status']))
 seal('NUMERICAL_SEAL.json');clock('stage4_checkpoint')
if __name__=='__main__':main()
