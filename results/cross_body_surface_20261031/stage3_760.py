print('760_SCRIPT_ENTERED',flush=True)
import faulthandler;faulthandler.enable();faulthandler.dump_traceback_later(80,repeat=True)
import sys,pathlib,os
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent))
if(pathlib.Path(__file__).resolve().parent/'HOLD_FOR_S2_REPAIR').exists()and os.environ.get('RUN760_REPAIRED_CONTROLLER')!='1':
 print('DEFERRED_FOR_REPORT_ONLY_S2_REPAIR; no Eye read or scientific change',flush=True);sys.exit(0)
from common760 import *
def main():
 t=time.monotonic();clock('stage3_before');sg=load(P/'SOURCE_GATE.json');sl=sg['source_light']
 if not sl:
  save('POWER.json',dict(status='NOT_RUN_SOURCE_HEAVY',power=None));seal_state(complete=True);save('STAGE3_4_NOT_RUN.json',dict(reason='No SOURCE_LIGHT primary; frozen stop',Eye_open_attempts=0));checkpoint('stage3',t,status='SKIPPED_BY_FROZEN_GATE',raw_eye_opens=0);return
 rows=list(stream(G/'surface_rows.jsonl'));validate_rows(rows);model=fit_power(rows,sl);save('MODEL.json',model);save('POWER.json',dict(status='EVALUATED',power_pass=model['power_pass'],densities=model['densities'],partial_auc=model['partial_auc']))
 seal_state(power_pass=model['power_pass'],complete=True)
 if not model['power_pass']:
  save('STAGE3_4_NOT_RUN.json',dict(reason='Power below1 expected absolute bit in at least one required arm; frozen stop',Eye_open_attempts=0));checkpoint('stage3',t,status='STATISTIC_WEAK',raw_eye_opens=0);return
 seal_state(sealed_before_eye=True)
 paths=sorted(p.name for p in P.iterdir()if p.is_file()and p.suffix in('.py','.cjs'))
 save('STAGE3_SEAL.json',dict(utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),model_sha256=sha(P/'MODEL.json'),source_gate_sha256=sha(P/'SOURCE_GATE.json'),code={n:sha(P/n)for n in paths},ledger_sha256=sha(P/'CONTROL_LEDGER.json'),execution_guard=dict(current_controller_flag=os.environ.get('RUN760_REPAIRED_CONTROLLER'),hold_sha256=sha(P/'HOLD_FOR_S2_REPAIR')),thresholds=dict(prose_log2=3,map_log2=1,both_out='same SOURCE_LIGHT primary outside central99 in all4 required arms'),mask=load(P/'PROTOCOL.json')['mask'],immutable='No changes after this seal, including repairs. A later fault makes Eye reading unusable.'))
 checkpoint('stage3',t,status='SEALED',raw_eye_opens=0)
if __name__=='__main__':main()
