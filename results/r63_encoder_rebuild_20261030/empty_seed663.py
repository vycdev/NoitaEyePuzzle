import os
for x in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS','UV_THREADPOOL_SIZE'):os.environ[x]='1'
import json,time
import runner663 as R
from study663 import P,G,clock,frozen,check_packets,seed_replay,save
clock('empty_seed_before');f=frozen();by=check_packets(R.rows(G/'main/packets.jsonl'),f['main_ids']);ids=json.loads((G/'validation_repair/selection_seal.json').read_text())['seed_replay_ids'];folder=G/'empty_seed_regeneration';folder.mkdir(exist_ok=False);assert not list(folder.iterdir());t=time.monotonic();r=seed_replay(ids,by,folder);r.update(started_empty=True,seconds=time.monotonic()-t,status='PASS' if not r['discrepancies'] else 'DISCREPANCY');save(P/'EMPTY_SEED_663.json',r);clock('empty_seed_checkpoint');print(json.dumps(r))
