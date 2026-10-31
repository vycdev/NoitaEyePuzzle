print('780_JOIN_AUDIT_ENTRY',flush=True)
import faulthandler
faulthandler.enable()
import sys,pathlib
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent))
from reduce780 import *
clock('late_data_join_before');out={};old_prefix=read(D/'NO_VALUE_REPAIR1_EQUIVALENCE.json')['old_completed_prefix_objects']
for stage in ['pilot','main','report']:
 folder=G/stage;expected=read(D/(stage.upper()+'_TIMING.json'))['expected'];rr=list(rows(folder/'rows.jsonl'));validate(rr,expected,stage);by={(r['trial'],r['id']):r for r in rr};sources={};count=collections.Counter();max_index=-1
 for s in rows(folder/'sources.jsonl'):
  independent_source(s);k=s['trial'],s['text_kind'];assert k not in sources;sources[k]=(s['source_hash'],s['plan_hash'],s['book'],s['language'])
 parents={}
 for q in rows(folder/'packets.jsonl'):
  r=by[q['trial'],q['id']];assert q['packet_hash']==r['packet_hash'];assert q['source_hash']==r['source_hash'];max_index=max(max_index,q['index'])
  if not q['control']:
   assert q['source_hash']==digest(q['pt']);assert q['key_hash']==digest(q['key']);assert sources[q['trial'],q['text_kind']]==(q['source_hash'],q['plan_hash'],q['book'],q['language']);key_geometry(q['key'],q['id']);assert q['packet_hash']==digest([q['trial'],q['id'],q['stage'],q['key_hash'],q['source_hash'],q['S']]);parents[q['trial'],q['id']]=q['packet_hash'];count['originals']+=1
  else:
   assert parents[q['trial'],q['id'].removesuffix('_NULL')]==q['parent_hash'];assert q['packet_hash']==digest([q['trial'],q['id'],q['stage'],q['parent_hash'],q['S']]);count['nulls']+=1
 assert sum(count.values())==len(rr);out[stage]=dict(passed=True,counts=dict(count),sources=len(sources),max_index=max_index,main_consumed_base_keys_all_in_old_replayed_prefix=max_index<old_prefix if stage in ['main','report']else None)
save('DATA_JOIN_AUDIT.json',dict(passed=True,groups=out,all_packet_source_key_and_parent_hashes_recomputed=True,all_packets_joined_to_independently_checked_planned_sources=True,old_completed_key_prefix=old_prefix,new_ciphers=0));checkpoint('late_data_join',passed=True)
