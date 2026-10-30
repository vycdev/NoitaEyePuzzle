"""Delivery-only deterministic replay; reproduces the failure, never a new cohort."""
from common599 import *
import study599 as T
from second599 import verify

def main():
 clock('delivery_replay_before',True)
 inputs=json.loads((D/'INPUTS.json').read_text());checked=0
 for row in inputs['copies']:
  p=ROOT/row['copied'];assert hashlib.sha256(p.read_bytes()).hexdigest()==row['sha256'];assert pin(ROOT/row['original']['path'])==row['original'];checked+=1
 # The single allowed patch changed only the report lookup/generator, preserving every model/seed/rule.
 changed=[]
 for row in json.loads((D/'STAGE1_FREEZE.json').read_text())['files']:
  if pin(ROOT/row['path'])!=row:changed.append(row['path'])
 assert sorted(pathlib.Path(x).name for x in changed)==['rewrite_instrument599.py','study599.py']
 g=G/'delivery_replay';g.mkdir(exist_ok=False)
 node('worker599.cjs',G/'physical/jobs.json',g/'packets.jsonl',START.timestamp()+CAP-60,timeout=clock('delivery_replay_generate',True))
 original=G/'physical/packets.jsonl';assert original.read_bytes()==(g/'packets.jsonl').read_bytes()
 qs=T.rows(g/'packets.jsonl');by={(q['trial'],q['id']):q for q in qs};chars=0;sc=[]
 for q in qs:
  if q['control']:T.S.null_verify(q,by[q['trial'],q['parent_id']])
  else:chars+=verify(q)
  sc.append(T.score(q))
 # Do not change row ordering or repair the failed renderer. Verify the exact expected failure persists.
 fixture=json.loads((G/'finalizer/SND_0_DOUBLES_KILL.summary.json').read_text());assert fixture['table']!=T.table(fixture['aggregate'])
 before=fixture['table'].splitlines();after=T.table(fixture['aggregate']).splitlines();assert sorted(before)==sorted(after)
 save('REPLAY.json',dict(status='MATCH_WITH_EXPECTED_FAILED_CONTROL',copied_original_input_pins_pass=checked,byte_identical_packets=len(qs),independent_roundtrip_characters=chars,science_rows_recomputed=len(sc),expected_finalizer_failure_reproduced=True,table_line_multiset_identical=True,changed_since_stage1=changed,changes_authorized_by='CONTROL_FIX.json, before pilot',new_experimental_groups=0,files=[pin(g/'packets.jsonl')]))
 clock('delivery_replay_checkpoint',True)
if __name__=='__main__':main()
