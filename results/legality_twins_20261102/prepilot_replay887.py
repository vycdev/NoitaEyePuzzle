from common887 import *
from experiment887 import make,SOURCE_CACHE
from recount887 import recount
checkpoint('stage2_replay_before');checked=0;cells=0
for q in lines(G/'invariance_packets.jsonl'):
 p=q['packet'];z,k=make(p['stage'],p['setting'],p['text'],p['arm'],p['index'])
 assert z['S']==p['S']and z['source_hash']==p['source_hash']and z['key_hash']==p['key_hash'],'source reporting mask changed science'
 v=recount(p['S'])
 assert v.keys()==p['features'].keys(),(v.keys()-p['features'].keys(),p['features'].keys()-v.keys())
 for n,x in v.items():assert abs(float(x)-p['features'][n])<1e-8,(p['index'],n,x,p['features'][n]);cells+=1
 checked+=1
write(D/'PREPILOT_REPLAY.json',dict(passed=True,packets=checked,numeric_cells=cells,masked_unused_import_leaves_source_key_cipher_identical=True,independent_all_battery_recount=True));checkpoint('stage2_replay_complete',packets=checked)

# Source-sharing control through the same encoder, inverse decoder and observer.
pairs=0
for text in ['SB3L','FSL']:
 for arm in [0,1]:
  for index in [1024,1025]:
   SOURCE_CACHE.clear();a,_=make('pilot','NAT',text,arm,index);b,_=make('pilot','DOOR',text,arm,index);assert a['source_hash']==b['source_hash']and a['source_trial']==b['source_trial'];pairs+=1
write(D/'SOURCE_PAIR_CONTROL.json',dict(passed=True,pairs=pairs,packets=2*pairs,excluded_from_pilot=True,decoder_characters=pairs*2054))

checkpoint('stage2_source_pair_control_complete',pairs=pairs)
