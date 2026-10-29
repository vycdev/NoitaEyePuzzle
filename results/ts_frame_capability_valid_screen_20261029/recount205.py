import os,sys,json,hashlib,datetime
for k in ['OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS','UV_THREADPOOL_SIZE']:os.environ[k]='1'
sys.dont_write_bytecode=True
from pathlib import Path
import analysis as A
O=Path(__file__).resolve().parent;G=O/'generated/attempt209'
def read(p):return json.loads(Path(p).read_text())
def pin(p):
 p=Path(p);d=p.read_bytes();return dict(path=str(p),bytes=len(d),sha256=hashlib.sha256(d).hexdigest())
freeze=read(O/'FREEZE.json');seal=read(O/'PILOT_SEAL.json')
for x in freeze['pins']+[freeze['protocol'],freeze['capability'],freeze['rehearsal'],freeze['detectable_fixture'],seal['packets'],seal['scores']]:assert pin(x['path'])==x
io=read(G/'pilot_packets.jsonl.IO.json');allowed={x['path'] for x in freeze['pins']};unknown=[x for x in io['reads']+io['modules'] if x not in allowed and not x.startswith(str(G)+'/')];assert not unknown,unknown
qs=[json.loads(x) for x in (G/'pilot_packets.jsonl').read_text().splitlines()];ss=read(G/'pilot_scores.json');assert len(qs)==len(ss)==256
checks=[]
for q,s in zip(qs,ss):checks.append(A.validate(q,s))
p=read(O/'PREPARED_PROTOCOL.json');pp=A.pilot(ss,p['pilot_trials'],A.fixed_signs());saved=read(O/'PILOT.json');assert pp=={k:saved[k] for k in pp};assert not pp['advancing']
out=dict(status='PASS',utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),sealed_packets=256,independent_scatter_decodes=256,independent_full_numeric_checks=256,reported_structure_windows_checked=sum(x['structure_window_witnesses_checked'] for x in checks),all_frozen_pins_rechecked=True,pilot_runtime_reads_match_closure=True,pilot_decision_recomputed=True,limits='Independently validates reported structure witnesses, not detector completeness; the historical detector and card are shared. No main groups generated.',checks=checks)
(O/'INDEPENDENT_RECOUNT.json').write_text(json.dumps(out,indent=2)+'\n');print(json.dumps({k:v for k,v in out.items() if k!='checks'},indent=2))
