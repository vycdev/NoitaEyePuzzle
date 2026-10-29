"""Additional group linkage and clean pilot projection reconstruction."""
import sys,json,hashlib
sys.dont_write_bytecode=True
import study342 as s
s.clock('closeout_audit_start');p=json.loads((s.OUT/'PROTOCOL.json').read_text());result={}
for stage,key in [('pilot','pilot_ids'),('main','main_ids')]:
 ids=p[key]; data=s.rows(s.GEN/(stage+'_packets.jsonl')); got=s.validate(data,ids);changes=[]
 for t in ids:
  orig=[got[t,a,False] for a in s.ARMS]
  assert len({q['source_hash'] for q in orig})==1 and len({q['base_key_hash'] for q in orig})==1
  for a in s.ARMS:
   o=got[t,a,False]; n=got[t,a,True];assert n['source_hash']==o['source_hash'] and n['language']==o['language'] and n['book']==o['book']
   actual=sum(x!=y for r,z in zip(o['S'],n['S']) for x,y in zip(r,z));assert actual==n['null_receipt']['changed'] and n['null_receipt']['proposals']==2048;changes.append(actual)
 result[stage]={'groups':len(ids),'linked_groups':len(ids),'original_characters':len(ids)*4*1027,'nulls':len(changes),'changed_positions_min':min(changes),'changed_positions_max':max(changes),'unchanged_nulls':sum(v==0 for v in changes)}
clean=s.GEN/'empty_rebuild';scores=s.reload_scores(clean/'pilot_scores.json');new=s.power(p['pilot_ids'],scores,1000);old=json.loads((s.OUT/'PILOT_GATE.json').read_text())['projection'];assert new==old
result['pilot_projection_identical']=True
s.write(s.OUT/'CLOSEOUT_AUDIT.json',result);s.clock('closeout_audit_end')
