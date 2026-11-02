"""Final owned-artifact audit, no new draws, Eye reads or tests."""
from common887 import *
def run():
 checkpoint('verification_before');f=read(D/'FREEZE.json');m=read(D/'MAIN_SEAL.json');c=read(D/'CONTROLS.json');p=read(D/'PLACEMENT.json');r=read(D/'RECOUNT.json')
 assert c['passed']and r['passed']and read(D/'PREPILOT_REPLAY.json')['passed']
 assert all(v for v in m['code_pins_match'].values())and all(m['dependency_pins_match'].values())
 for name,h in m['files'].items():assert sha(D/name)==h,name
 assert all(sha(D/name)==h for name,h in f['code_pins'].items())
 counts={};ids={};groups={};hashes={};decodes=0
 for stage in ['pilot','main_train','main_test','main_null']:
  rows=[x for t in ['SB3L','FSL']for x in lines(G/stage/(t+'.jsonl'))];counts[stage]=len(rows);ids[stage]={x['trial']for x in rows};hashes[stage]={x['packet_hash']for x in rows};groups[stage]=dict(collections.Counter((x['setting']+'/'+str(x['arm'])+'/'+x['text'])for x in rows))
  if stage!='main_null':
   assert all(x['key_validated']and x['decoder_characters']==1027 for x in rows);decodes+=1027*len(rows)
   assert all(x['bank_action_internal_edges']==0 for x in rows if x['route']=='W')
   assert all(sum(x['bank_action_internal_edges']for x in rows if x['route']=='K'and x['setting']==s)>0 for s in ['NAT','DOOR'])
 assert counts==dict(pilot=2048,main_train=8192,main_test=8192,main_null=4096)
 assert not(ids['pilot']&ids['main_train']or ids['pilot']&ids['main_test']or ids['main_train']&ids['main_test'])
 assert not(hashes['main_train']&hashes['main_test']);assert m['mains_wall_seconds']<3600 and elapsed()<12600
 write(D/'VERIFICATION.json',dict(passed=True,label=p['label'],cohort_counts=counts,cell_counts=groups,distinct_trial_namespaces=True,distinct_train_test_packets=True,decoded_synthetic_characters=decodes,all_code_and_dependency_pins_match=True,recount_passed=True,main_minutes=m['mains_wall_seconds']/60,raw_Eye_ciphertext_reads=0,known_early_unused_receipt_deviation=True));checkpoint('verification_complete',label=p['label'])
if __name__=='__main__':run()
