"""One repair: eight seed blocks cannot cover all six Finnish books in four slots."""
import os
for x in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS','UV_THREADPOOL_SIZE'):os.environ[x]='1'
import collections,json,subprocess,sys,time
import runner663 as R
from study663 import P,G,clock,frozen,check_packets,choose,independent_detect,seed_replay,save
clock('validation_repair_before');f=frozen();ids=f['main_ids'];folder=G/'main';packets=R.rows(folder/'packets.jsonl');by=check_packets(packets,ids);audit=G/'validation_repair';audit.mkdir(exist_ok=False)
selected=choose(ids,by,8,True);replay_ids=choose(ids,by,4,False)
save(audit/'selection_seal.json',{'discovery_ids':selected,'seed_replay_ids':replay_ids,'rule':'eight per language covering all nine books for discovery; first four per language for seed replay','created_before_discovery':True})
t=time.monotonic();batch=[by[t,a] for t in selected for a in R.ARMS];d=independent_detect(batch,audit);clock('validation_repair_discovery');replay=seed_replay(replay_ids,by,audit);clock('validation_repair_seed')
p=subprocess.run([sys.executable,str(P/'consume663.py'),str(folder/'scores.jsonl'),str(folder/'summary.json'),str(folder/'table.md'),str(audit)],check=True,capture_output=True,text=True,timeout=max(1,R.DEADLINE-R.RESERVE-time.time()));consumer=json.loads(p.stdout)
main=json.loads((P/'MAIN_663.json').read_text());v={'status':'PASS' if not main['discrepancies'] and all(x['match'] for x in d) and not replay['discrepancies'] and consumer['pass'] else 'DISCREPANCY','repair':'Original validation attempted full book coverage in four FI seed slots; use first four per language as frozen balanced seed rule. Original attempt and discovery retained. No cohort or scientific values changed.','distinct_trial_count':len(set(selected)),'trial_ids':selected,'arm_count':len(batch),'languages':dict(collections.Counter(by[t,'R_6_3']['language'] for t in selected)),'books':sorted({str(by[t,'R_6_3']['book']['id']) for t in selected}),'discovery':d,'seed_replay':replay,'consumer':consumer,'seconds':time.monotonic()-t};save(P/'VALIDATION_663.json',v);clock('validation_repair_checkpoint');print(json.dumps(v),flush=True)
