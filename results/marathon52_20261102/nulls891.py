from source891 import *
clock('nulls_before');tic=time.monotonic();sel=read(D/'SELECTION.json')['selected'];out={};pairs=[]
with(G/'null_preflight.jsonl').open('w')as f:
 for law in sel:
  records=[]
  for i in range(64):
   s=source(law,891100000+sel.index(law)*100000+i,i)
   if law.startswith('T'):n=textnull(s,891140000+i);validate_pair(s,n)
   else:n=dict(s,null_of=digest(s['pt']),changed=0,null_mode='mechanism_disabled');assert geometry(s['pt'])==geometry(n['pt'])
   records.append(dict(index=i,source_hash=digest(s['pt']),null_hash=digest(n['pt']),source_map=digest(geometry(s['pt'])),null_map=digest(geometry(n['pt'])),MAPW=maprow(s)['MAPW'],source_attempts=s['attempts'],null_attempts=n.get('null_attempts',1),changed=n.get('changed',0),depth4plus_removed=n.get('depth4plus_removed',[0]*5)));f.write(canon(dict(source=s,null=n))+'\n')
  out[law]=dict(accepted=64,legal_nulls=64,all_geometry_equal=all(r['source_map']==r['null_map']for r in records),records=records,null='independent public fields conditional on fixed complete source repeat map and borders'if law.startswith('T')else'disable only added machine mechanism; identical plaintext and source map',mean_changed=statistics.mean(r['changed']for r in records),mean_depth4plus_removed=[statistics.mean(r['depth4plus_removed'][b]for r in records)for b in range(5)])
  checkpoint('null_'+law+'_complete',accepted=64,legal_nulls=64)
write(D/'NULLS.json',dict(passed=True,proposals=out,definition_frozen_before_machine=True,geometry='complete maximal shifted literal source windows, as885 NULL_MAP_CHECK; outputs independently observed',openings='verbatim',lengths=L,no_adjacent_doubles='required of every encoded parent/null; source letters may repeat',null_selection='geometry/opening only; no card outcome',safety_cap_per_text_null=256,seconds=time.monotonic()-tic))
checkpoint('nulls_complete',seconds=time.monotonic()-tic)
