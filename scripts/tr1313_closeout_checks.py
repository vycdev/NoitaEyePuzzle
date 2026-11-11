"""Post-selection artifact/domain checks; never changes the frozen solver."""
from tr1313_common import *
import tr1313_audit as auditor
def verify():
 clock('closeout_verification_before');protocol=read(R/'PROTOCOL.json');rows=read(R/'SUMMARY.json')['rows'];checks=[]
 for p in protocol['pins']:assert pin(ROOT/p['path'])==p,('FROZEN_FILE_CHANGED',p['path'])
 for row in rows:
  tag=row['tag'];p=read(G/'inputs'/(tag+'.json'));out=read(G/'outputs'/(tag+'.json'))
  assert len(p['ciphertext'])==len(p['crib'])==9
  assert [len(t) for t in p['ciphertext']]==[len(t) for t in p['crib']]==L
  assert out['seconds']<=CAP
  if 'key' not in out:continue
  k=out['key'];assert len(k['readers'])==27 and len(set(k['readers']))==27
  assert all(type(v) is int and 0<=v<p['n'] for v in k['readers'])
  assert len(k['q'])==p['n'] and len(k['T'])==27 and all(len(t)==p['n'] for t in k['T'])
  assert len(out['plaintext'])==9 and [len(t) for t in out['plaintext']]==L
  checks.append(dict(tag=tag,nine_messages=True,reader_domain=True,selected_key_shape=True,within_cap=True))
 # Replay into new storage. Only the path component of each expected pin is
 # rebased; every actual byte count and SHA256 must remain exactly equal.
 shadow=G/'tmp'/('restore_shadow_'+str(time.time_ns()))
 for name in ('inputs','answers','outputs','books'): (shadow/name).mkdir(parents=True,exist_ok=True)
 original_pin=auditor.pin;original_G=auditor.G
 def shadow_pin(path):
  result=original_pin(path);p=Path(path)
  if p.is_relative_to(shadow):result['path']=str((original_G/p.relative_to(shadow)).relative_to(ROOT))
  return result
 try:
  auditor.G=shadow;auditor.pin=shadow_pin;auditor.restore()
 finally:auditor.G=original_G;auditor.pin=original_pin
 records=read(R/'ARCHIVE.json')['rows'];restored=[]
 for record in records:
  rec=read(ROOT/record['path'])
  for folder,role in (('inputs','input'),('answers','answer'),('outputs','output')):
   actual=pin(shadow/folder/(rec['tag']+'.json'));expected=rec[role]
   assert (actual['bytes'],actual['sha256'])==(expected['bytes'],expected['sha256'])
  restored.append(dict(tag=rec['tag'],exact_input_answer_selection_bytes=True))
 manifest=read(R/'BULK_MANIFEST.json')
 manifest['regenerate']=PY+' -B scripts/tr1313_audit.py --restore'
 manifest['verify']=PY+' -B scripts/tr1313_audit.py'
 manifest['verify_in_new_storage']=PY+' -B scripts/tr1313_closeout_checks.py'
 manifest['search_reproduction']='A new authorized task window is required for another search: copy the owned scripts/storage to a new task, set its recorded START to that window, then run tr1313_run.py start and follow. Timed search traces are not promised byte-identical; recorded selected keys restore without search.'
 manifest['restoration_scope']='Exact source-seeded input/answer/selected-output JSON, checked in new task-local shadow storage; native warm/progress traces regenerate by search, not by selected-key replay. Pinned1292 LM files supply unchanged LM bytes.'
 write(R/'BULK_MANIFEST.json',manifest)
 stage1=read(R/'STAGE1.json')
 if stage1['status']!='PASS':dump('NOT_RUN',dict(stage2='NOT_RUN_BY_STAGE1_STOP_RULE',stage3='NOT_RUN_NO_PASSING_READER_UNKNOWN_RUNG',reason=f"Unknown readers pass{stage1['unknown_passes']}/4; Stage1 requires>=3/4 and all supplied-reader controls."))
 dump('CLOSEOUT_CHECKS',dict(status='PASS',utc=utc(),scope='Independent key/packet domains and artifact restoration only; frozen search, outputs, success rule and grades unchanged.',code=pin(Path(__file__)),frozen_files_verified=len(protocol['pins']),domain_and_nine_message_checks=checks,restored_cases=restored,shadow=str(shadow.relative_to(ROOT)),restored_files=3*len(restored)))
 clock('closeout_verification_after');print('Closeout checks PASS:',len(checks),'domains,',3*len(restored),'exact restored files')
if __name__=='__main__':verify()
