"""Timed gate/Eye handoff, checkpointing each completed puzzle stage."""
from sf1028_common import *
import sf1028_freshness as freshness
import sf1028_pilot_audit as audit
import sf1028_gate as gate
import sf1028_eye as eye

def checkpoint(message):subprocess.run([sys.executable,str(ROOT/'scripts/sf1028_checkpoint.py'),message],check=True)
def main():
 clock('stage3_start');assert any(r['stage']=='stage2_done'for r in records(R/'CLOCK1028.jsonl'))
 selected=read(R/'PRUNE1028.json')['selected']
 if not any(selected.values()):clock('stage3_skipped',reason='NO_PILOT_QUALIFIED_RUNG');return
 if elapsed()+1520>=10200:clock('stage3_skipped',reason='INSUFFICIENT_RESEARCH_BUDGET_FOR_FRESHNESS_AND_ONE_CALL');return
 audit.main();freshness.main();gate.freeze();checkpoint('Step 1028 freeze fresh blank-field owner gates before plants')
 write(R/'GATE_FREEZE_PUSHED1028.json',dict(pushed_before_plants=True,freeze_sha256=sha(R/'GATE_FREEZE1028.json'),commit=subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip(),utc=datetime.datetime.now(datetime.timezone.utc).isoformat()))
 f=read(R/'GATE_FREEZE1028.json');attempts=0
 for A in f['alphabets']:
  clock('stage3_before_alphabet',A=A,attempts=attempts)
  if attempts and elapsed()>=8100:clock('stage3_gate_not_started',A=A,reason='SECOND_GATE_135_MINUTE_START_DEADLINE');continue
  if elapsed()+620>=10200:clock('stage3_gate_not_started',A=A,reason='RESEARCH_MACHINE_BUDGET');continue
  arm=gate.run(A);attempts+=1;checkpoint(f'Step 1028 gate A{A}: {arm["status"]}, {arm["plant_passes"]}/4 recoveries')
  if arm['passed']:
   if elapsed()+620>=10200:clock('stage3_eye_not_started',A=A,reason='RESEARCH_MACHINE_BUDGET');continue
   # Prioritize the first qualified alphabet's actual decode attempt. The
   # second gate is optional and must still meet its135-minute start rule.
   e=eye.run(A);checkpoint(f'Step 1028 admitted A{A} Eye sweep: {e["status"]}')
 clock('stage3_done',gate_attempts=attempts)
if __name__=='__main__':main()
