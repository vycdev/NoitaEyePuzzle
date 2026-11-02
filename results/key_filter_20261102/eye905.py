"""One frozen count, no decoder, plaintext, key output, score or language model."""
import os
for key in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','VECLIB_MAXIMUM_THREADS','MKL_NUM_THREADS'):os.environ[key]='1'
import sys,json,hashlib,datetime,subprocess
from pathlib import Path
sys.dont_write_bytecode=True
from counter905 import count,L,MACHINES
D=Path(__file__).resolve().parent;ROOT=D.parents[1]
START=datetime.datetime.fromisoformat('2026-11-02T13:10:08+00:00')
NAMES=['east1','west1','east2','west2','east3','west3','east4','west4','east5']
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def clock(stage):
 now=datetime.datetime.now(datetime.timezone.utc);r=dict(stage=stage,utc=now.isoformat(),awake_seconds=(now-START).total_seconds())
 assert r['awake_seconds']<14400
 with(D/'CLOCK.jsonl').open('a')as f:f.write(json.dumps(r,sort_keys=True)+'\n')
 (D/'generated/checkpoint.json').write_text(json.dumps(r)+'\n')
 return r
def run():
 assert not (D/'EYE_COUNT.json').exists(),'one actual-input invocation only'
 freeze=json.loads((D/'FREEZE.json').read_text());assert freeze['synthetic_stages_passed']
 for p,h in freeze['pins'].items():assert sha(ROOT/p)==h,('freeze mismatch',p)
 # Verify the freeze was committed, without reading the actual input first.
 frozen_blob=subprocess.check_output(['git','show','HEAD:results/key_filter_20261102/FREEZE.json'],cwd=ROOT)
 assert frozen_blob==(D/'FREEZE.json').read_bytes(),'freeze must be committed before actual read'
 clock('stage5_before')
 actual=ROOT/'data/derived/messages.json'
 raw=actual.read_bytes() # sole actual-input read, including hash from these bytes
 tracked=subprocess.check_output(['git','hash-object','--stdin'],input=raw,cwd=ROOT).decode().strip()
 committed=subprocess.check_output(['git','rev-parse','HEAD:data/derived/messages.json'],cwd=ROOT).decode().strip()
 assert tracked==committed,'actual input must be the committed data'
 obj=json.loads(raw)['messages'];S=[obj[n]['values'][1:]for n in NAMES]
 assert list(map(len,S))==L,'frozen c0-excluded common-reset framing'
 pilot=json.loads((D/'PILOT.json').read_text());rows=[]
 for machine in MACHINES:
  for A in [27,30]:
   r=count(S,machine,A);reachable=pilot['exclusion_reachable'][f'{machine}__{A}']
   r['exclusion_reachable']=reachable
   r['label']=('EYE_EXCLUDES_'+machine if r['zero'] else 'EYE_SURVIVES')if reachable else'EYE_REPORT_ONLY'
   rows.append(r)
 out=dict(input=dict(path='data/derived/messages.json',bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest(),git_blob=tracked),framing='c0 excluded; common reset at c1; exact named order and lengths',read_count=1,counter_invocations=len(rows),scope='necessary prefix-filter tuples, no full action witness or full-cipher consistency count',rows=rows,decoded_characters=0,scored_keys=0,readable_text=False,freeze_commit=subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT).decode().strip(),clock=clock('stage5_complete'))
 (D/'EYE_COUNT.json').write_text(json.dumps(out,sort_keys=True,indent=2)+'\n')
 print(json.dumps(dict(rows=[{k:r[k]for k in ['machine','A','label','survivor_log2','bits_removed']}for r in rows],readable_text=False)),flush=True)
if __name__=='__main__':run()
