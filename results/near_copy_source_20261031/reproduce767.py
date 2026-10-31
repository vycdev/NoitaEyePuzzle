print('767_OBJECT_REPLAY_ENTRY',flush=True)
import faulthandler;faulthandler.enable()
from stages767 import *
def run():
 native();start=time.monotonic();targets=load(P/'OBJECT_REPLAY_TARGETS.json');sources={};records=[]
 with Node()as node:
  for v in targets['source_targets']:
   assert time.monotonic()-start<600;s=fresh_source(node,v['law'],v['trial'],next(i for i in range(64)if trial(767210000 if v['stage']=='source_audit'else 767220000 if v['stage']=='closure_screen'else 767230000,i)==v['trial']));assert digest(s)==v['source_hash'];sources[v['stage'],v['trial'],v['law']]=s
  keys={}
  for v in targets['packet_targets']:
   assert time.monotonic()-start<600;s=sources[v['stage'],v['trial'],v['law']]
   if v['trial']not in keys:keys[v['trial']]=node.call(dict(mode='keys',A=s['A'],trial=v['trial']))
   q=W.packet(s,keys[v['trial']][v['machine']],v['id'],v['stage']);r=measured(q);assert digest(q)==v['object_hash']and digest(r)==v['row_hash'];records.append(dict(stage=v['stage'],trial=v['trial'],id=v['id'],object_hash=digest(q),row_hash=digest(r)))
 save('OBJECT_REPLAY.json',dict(status='PASS',source_objects=len(targets['source_targets']),packet_and_row_objects=len(records),seconds=time.monotonic()-start,records=records))
