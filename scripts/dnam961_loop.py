"""Execute the already-frozen rolling menu; never rerun a completed Eye cell."""
from dnam961_common import *

def run(script,*args):
 subprocess.run([sys.executable,str(ROOT/'scripts'/script),*args],check=True)
def pending():
 done={c['cell']for c in read(R/'EYE_RESULTS.json')['results']}
 return[c['cell']for c in read(R/'GATE_RESULTS.json')['cells']if c['label']=='GATE_PASSES'and c['cell']not in done]
def main():
 clock('rolling_orchestration_before');batches=0
 while True:
  todo=pending()
  if not todo:
   before=sum(c['label']=='GATE_PASSES'for c in read(R/'GATE_RESULTS.json')['cells']);run('dnam961_continue_gates.py');run('dnam961_repair_progress.py');after=sum(c['label']=='GATE_PASSES'for c in read(R/'GATE_RESULTS.json')['cells']);todo=pending()
   if not todo and after==before:break
   if not todo:continue
  assert not read(R/'EYE_RESULTS.json').get('stopped_on_candidate'), 'STOP_ON_CANDIDATE'
  for ident in todo:assert not(G/f'eye/outputs/{ident}_EYE0.json').exists(),('ONE_EYE_RUN_GUARD',ident)
  run('dnam961_eye_r2.py','freeze');run('dnam961_release.py',f'step961: release rolling batch of {len(todo)} fresh-source certified cells');run('dnam961_eye_r2.py','run');batches+=1
  if read(R/'EYE_RESULTS.json').get('stopped_on_candidate'):break
  run('dnam961_continue_gates.py');run('dnam961_repair_progress.py')
  if not pending():break
 write(R/'ROLLING_COMPLETE.json',dict(utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),additional_batches=batches,machine_seconds=used(),all84_cells_labeled=len(read(R/'GATE_RESULTS.json')['cells'])==84,remaining_deferred=[c['cell']for c in read(R/'GATE_RESULTS.json')['cells']if c['label']=='DEFERRED_TO_SLOT'],no_duplicate_eye_runs=True,stopped_on_candidate=read(R/'EYE_RESULTS.json').get('stopped_on_candidate',False)))
 clock('rolling_orchestration_checkpoint')
if __name__=='__main__':main()
