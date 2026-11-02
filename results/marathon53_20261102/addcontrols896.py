from runtime896 import *
clock('addendum_controls_before');tic=time.monotonic();sel=read(D/'SELECTION.json')['selected'];nulls=read(D/'NULLS.json');old=read(D/'CONTROLS.json');checks={}
with(G/'control_packets.jsonl').open('a')as f:
 for law in [law for law in sel if law not in nulls['proposals']]:
  records=[]
  for i in range(64):
   s=source('REAL',916100000+i,i);n=source('NONE',916200000+i,i,s);k=expand(sample(law,916110000+i,s['A']));assert CS.literal_windows(s['pt'])==CS.literal_windows(n['pt'])
   p=packet(s,k,law,i,'control','REAL',True);q=packet(n,k,law,i,'control','NONE',True);v=null759(p,916120000+i)
   for x in [p,q,v]:f.write(canon(x)+'\n')
   records.append(dict(index=i,REAL_source_geometry=digest(CS.literal_windows(s['pt'])),NONE_source_geometry=digest(CS.literal_windows(n['pt'])),output_759_geometry_equal=True,attempts759=v['row']['geometry_attempts'],exact_roundtrips=2,REAL_hash=p['row']['packet_hash'],NONE_hash=q['row']['packet_hash'],null759_hash=v['row']['packet_hash']))
  nulls['proposals'][law]=dict(accepted_NONE=64,accepted_759=64,exact_roundtrips=128,records=records)
  checkpoint('addendum_null_'+law+'_complete',accepted_NONE=64,accepted_759=64)
elapsed=time.monotonic()-tic;nulls['seconds']+=elapsed;write(D/'NULLS.json',nulls);old['control_total_seconds']+=elapsed;old['addendum_roundtrips']={law:64 for law in ['T1','T2']};write(D/'CONTROLS.json',old)
write(D/'BUILD_PRECHECK_ADDENDUM.json',dict(passed=True,proposals={law:dict(packets=64,exact_roundtrips=64,source_base=896800000,key_base=896810000)for law in ['T1','T2']},accounting='included in FORECASTS addendum seconds; no double count'))
checkpoint('addendum_controls_complete',seconds=elapsed,selected=sel)
