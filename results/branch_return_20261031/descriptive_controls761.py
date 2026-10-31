print('DESCRIPTIVE_CONTROLS761',flush=True)
import faulthandler;faulthandler.enable()
import sys,pathlib
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent))
from common761 import *
clock('descriptive_controls_before')
checks=[]
for p in stream(LANE/'results/marathon38_20261031/generated/saved8/packets.jsonl'):
 a=basic(p['S']);assert a==slow(p['S'])and a['bins']==V.event_metrics(p['S'])['bins'];checks.append(dict(trial=p['trial'],arm=p['id'],bins=a['bins']))
 if len(checks)==8:break
assert len(checks)==8
raw={};ev=events(sites=SITES)
for f in(24,20,9,5,2):
 es=[e for e in ev if e['fork']==f and e['lag']<=32];op=[e for e in TREE if e['fork']==f and e['lag']<=32];n=sum(len(e['aliases'])for e in es);d=sum(len(e['aliases'])for e in op);raw[str(f)]=dict(raw_events=n,raw_positions=d,raw_rate83=83*n/d)
save('ADDITIONAL_PRECOHORT_REPLAY.json',dict(status='PASS',eight_actual756_saved_packets=checks,raw_depth_profile=raw,node_depth_profile=profile(sites=SITES),named_pairs_events=29,total_events32=56,named_pairs_share=29/56,qualification='Supplied depth slope uses raw body-pair units; frozen event-node rates differ at shallow depths. Both are descriptive.'))
# Inventory all supplemental consumers before fresh cohort; production requirements stay separate.
x=load(P/'CONTROL_CHECKLIST.json');x['items'].update({n:dict(classification='DESCRIPTIVE',status='DONE',receipt=r)for n,r in [('pair_placement_arithmetic','FINALIZER_REHEARSAL.json'),('canonical_TB3_map_arithmetic','ADDITIONAL_PRECOHORT_REPLAY.json'),('FRAME_delimiter_split','EXTENDED_CONSUMERS.json'),('per_lag_transfer_arithmetic','FAULTY_CONSUMERS.json'),('raw_depth_profile','ADDITIONAL_PRECOHORT_REPLAY.json')]});save('CONTROL_CHECKLIST.json',x);s=load(P/'CONTROL_LEDGER.json');s['items']=x['items'];save('CONTROL_LEDGER.json',s);seal_ledger();r=load(P/'CONTROL_READY_SEAL.json');r.update(checklist_sha256=sha(P/'CONTROL_CHECKLIST.json'),additional_controls_sha256=sha(P/'ADDITIONAL_PRECOHORT_REPLAY.json'));save('CONTROL_READY_SEAL.json',r)
clock('descriptive_controls_checkpoint')
