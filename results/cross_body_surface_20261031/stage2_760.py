print('760_SCRIPT_ENTERED',flush=True)
import faulthandler;faulthandler.enable();faulthandler.dump_traceback_later(80,repeat=True)
import sys,pathlib
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent))
from common760 import *
from detector760 import own_map
SPECS=[('PROSE',PROSE/'packets.jsonl',False),('PROSE_NULL',PROSE/'nulls.jsonl',True),('MAP',MAP/'packets.jsonl',False)]
def accept(p,s,null_counts=None):
 if s=='MAP':return not p.get('control')and p['id']in('K0','R_6_3','IRREG_R6_3')and p.get('w')==2
 if s=='PROSE':return not p.get('control')and p['id']in('K0','K0_LOW','R_6_3','SWAP_CROSS_025','SHUFFLE_LEAK_020')
 return p.get('control',True)and p['id'].removesuffix('_NULL')in('K0','K0_LOW','R_6_3','SWAP_CROSS_025','SHUFFLE_LEAK_020')
def main():
 t=time.monotonic();clock('stage2_before');rows=[];meta=[];counts=collections.Counter();audit=collections.Counter();samplekeys=[]
 partial=G/'surface_partial_before_null_fix.jsonl';prior=list(stream(partial))if partial.exists()else[];prior_index=0
 with(G/'surface_rows.jsonl').open('w')as f:
  for s,path,isnull in SPECS:
   start=time.monotonic();n=0
   for p in stream(path):
    if not accept(p,s):continue
    arm=p['id']
    if isnull and counts[s,arm]>=256:continue
    if prior_index<len(prior):
     r=prior[prior_index];assert(r['stream'],r['trial'],r['id'])==(s,p['trial'],p['id']);prior_index+=1
    else:
     z=surface(p['S'],own_map(p));r=dict(z,stream=s,arm=arm,id=p['id'],trial=p['trial'],language=p['language'],fold=fold(p['trial']))
    rows.append(r);f.write(json.dumps(r,separators=(',',':'))+'\n');counts[s,arm]+=1;n+=1
    if audit[s,arm,p['language']]<8:samplekeys.append((s,p['trial'],p['id']));audit[s,arm,p['language']]+=1
    if n%256==0:print(json.dumps(dict(stream=s,rows=n,seconds=time.monotonic()-start)),flush=True)
   meta.append(dict(stream=s,path=str(path),bytes=path.stat().st_size,n=n,seconds=time.monotonic()-start));clock(s+'_surface_checkpoint')
 assert rows[:len(prior)]==prior;save('NULL_NO_VALUE_REPLAY.json',dict(status='PASS',preserved_original_rows=len(prior)))
 validate_rows(rows)
 assert all(counts['PROSE',m]==1024 for m in ('K0','K0_LOW','R_6_3','SWAP_CROSS_025','SHUFFLE_LEAK_020'))
 assert all(counts['MAP',m]==2048 for m in ('K0','R_6_3','IRREG_R6_3'))
 tab=summarize(rows);save('SURFACE_TABLES.json',dict(status='FROZEN_PRIMARY',groups=tab,bin_order='distance-major then lag',d_bins=DB,lag_bins=LB,intervals='Central95/99 empirical nearest-rank; exact distribution-free95 median order-statistic intervals; conditional on saved key/source law.'))
 gate=source_gate(tab);sl=[p for p in PR if gate[p]['source_light']];save('SOURCE_GATE.json',dict(primaries=gate,source_light=sl,pass_gate=bool(sl)))
 save('STREAMS.json',dict(inputs=meta,counts={s+'/'+a:n for(s,a),n in counts.items()},slow_keys=[list(k)for k in samplekeys],slow_rule='First8 EN and8 FI per stream and arm; no outcome selection. Read lane3 only, never copy packets.'))
 seal_state(source_light=sl);checkpoint('stage2',t,status='DONE',rows=len(rows),source_light=sl,raw_eye_opens=0)
if __name__=='__main__':main()
