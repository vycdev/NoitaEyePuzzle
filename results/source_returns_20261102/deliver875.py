"""Compact provenance and bulk manifest; only task-owned generated files scanned."""
from common875 import *
import platform,sysconfig
def run():
 clock('delivery_before');base=ROOT/'results/grammar_map_20261102'
 reused={}
 for name in ['common','law','census','metrics','recount','codec','decoder','pipeline','sb']:
  p=base/(name+'871.py');reused[str(p.relative_to(ROOT))]=sha(p)
 for name in ['detector','independent','source_native','census_native']:
  p=base/(name+'871.cpp');reused[str(p.relative_to(ROOT))]=sha(p)
 for name in ['bridge','keys_law','anchors','sourcebase']:
  p=base/(name+'871.cjs');reused[str(p.relative_to(ROOT))]=sha(p)
 write(D/'REUSE.json',dict(originals=reused,adaptations=['Task875 paths/seed/time namespace','RW and RD causal terminal constructors; settings frozen before census','Corrected MAPW card and separately written BFS counter','Task-owned SB3L site interventions with requested/selected/closure/realized dose accounting','I_ARC/K0P receive identical SB3L source, unlike historical K0P_FSL anchor','Actual row/final-label consumer, paired half-margin thinning, joint pilot forecast and fresh controls','Caches only REAL/NONE invariant plans; no draw/value change','Same key trial namespace for anatomy REAL and law main','Unchanged real codec, inverse-location decoder, detector and independently written observer copied from871']))
 inputs=['results/repeat_map_20261029/EYE_REPEAT_MAP.json','results/coded_input_deck_20261030/PASSAGE_POSITIONS.json','results/eye_return_ties_20261030/SITES.json','results/coded_reader_cover_20261030/EYE_GAPS.json']
 write(D/'INPUTS.json',dict(allowed_committed_receipts={p:sha(ROOT/p) for p in inputs},public_book=dict(path=str(BOOKPATH),sha256=sha(BOOKPATH)),old_census_rows={p.name:dict(sha256=sha(p),bytes=p.stat().st_size) for p in sorted((base/'generated/census').glob('*.jsonl')) if not p.name.endswith('.sources.jsonl')},old_bulk_used_read_only=True,raw_Eye_read=False,private_fixture_access=False))
 import numpy,scipy
 write(D/'ENVIRONMENT.json',dict(python=sys.version,executable=sys.executable,numpy=numpy.__version__,scipy=scipy.__version__,platform=platform.platform(),worker_thread_env={k:os.environ[k] for k in ['OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','VECLIB_MAXIMUM_THREADS','MKL_NUM_THREADS','UV_THREADPOOL_SIZE']},entry='absolute Python -I -S -B through local entry875.py; no startup stall; boot754 not needed'))
 pins={p.name:sha(p) for p in sorted(D.iterdir()) if p.is_file() and p.suffix in ['.py','.cpp','.cjs']};write(D/'FINAL_CODE_PINS.json',pins)
 manifest=[]
 for p in sorted(G.rglob('*')):
  if p.is_file():manifest.append(dict(path=str(p.relative_to(D)),bytes=p.stat().st_size,sha256=sha(p)))
 write(D/'GENERATED_MANIFEST.json',dict(files=manifest,total_bytes=sum(x['bytes'] for x in manifest),scope='Only own results/source_returns_20261102/generated; no other scratch/results traversal'))
 checkpoint('delivery_complete',files=len(manifest),bulk_bytes=sum(x['bytes'] for x in manifest),label=read(D/'FINAL.json')['label'])
if __name__=='__main__':run()
