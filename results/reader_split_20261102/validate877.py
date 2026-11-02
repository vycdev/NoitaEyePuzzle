from common877 import *
from pipeline877 import *
from tables877 import load,tables

def run():
 checkpoint('recount_before');tic=time.monotonic();counts={};total=0;corners=0
 for stage in ['pilot','main']:
  rr=load(stage,stage=='main');selected=set();by=collections.defaultdict(list)
  for r in rr:
   by[r['id'],r['language']].append(r)
   if r['CMm5']:selected.add((r['trial'],r['id']));corners+=1
  for (a,lang),rs in by.items():selected.update((r['trial'],r['id'])for r in sorted(rs,key=lambda r:r['trial'])[:8])
  seen=set();stat=collections.Counter()
  for slot in [0,1]:
   folder=G/stage/('part'+str(slot))
   paths=[folder/'packets.jsonl']+([folder/'null_packets.jsonl']if(folder/'null_packets.jsonl').exists()else[])
   for path in paths:
    for p in lines(path):
     key=p['trial'],p['id']
     if key not in selected:continue
     validate_packet(p,full=True);seen.add(key);stat[p['id']+'/'+p['language']]+=1;total+=1
  assert seen==selected,(stage,len(seen),len(selected));counts[stage]=dict(stat);checkpoint('recount_'+stage+'_complete',checked=len(seen))
 before={name:sha(D/name)for name in ['MAIN_COMPACT.json','MAIN_VERDICT.json','MAIN_CONTRASTS.json','MAIN_TABLES.json']};z=tables('main');after={name:sha(D/name)for name in before};assert before==after,'row rebuild changed tables'
 pins=read(D/'PRE_MAIN.json')['code'];changed={name:[h,sha(D/name)]for name,h in pins.items()if sha(D/name)!=h};assert not changed,changed
 write(D/'VALIDATION.json',dict(passed=True,counts=counts,packets=total,fresh_CMm5_corners=corners,rebuild_equal=before==after,table_hashes=after,pre_main_code_unchanged=True,seconds=time.monotonic()-tic,independence='Separately written inverse-location decoder and previous-occurrence/BFS/oriented-cycle recount, same author;shared definitions and historical observer recipes.'))
 checkpoint('recount_complete',packets=total,corners=corners,seconds=time.monotonic()-tic)
if __name__=='__main__':run()
