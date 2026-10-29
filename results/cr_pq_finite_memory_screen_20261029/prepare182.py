import os,sys,json,subprocess,math,random,hashlib,datetime
from pathlib import Path
for k in ('OPENBLAS_NUM_THREADS','OMP_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS','UV_THREADPOOL_SIZE'):os.environ[k]='1'
sys.dont_write_bytecode=True
P=Path(__file__).resolve().parent; G=P/'generated';R=G/'runtime';sys.path.insert(0,str(P));import run169 as r
r.clock('preparation begin')
subprocess.run([sys.executable,str(P/'precheck.py')],check=True)
f=subprocess.check_output(['node','--single-threaded','--v8-pool-size=1',str(P/'fixtures182.cjs'),str(r.W)],text=True);fixtures=json.loads(f)
rows=[json.loads(x) for x in (G/'historical_replay.jsonl').read_text().splitlines()]; trial=rows[0];jobs=G/'null_rehearsal_jobs.json';jobs.write_text(json.dumps([{'packet':trial,'trial':182200000}]))
env=dict(os.environ,NOITA_DATA_ROOT=str(R),TMPDIR=str(G),XDG_CACHE_HOME=str(G));out=G/'null_rehearsal.jsonl'
subprocess.run(['node','--single-threaded','--v8-pool-size=1',str(r.W),'null',str(jobs),str(out),str(r.DEADLINE-1200)],env=env,check=True)
n=json.loads(out.read_text());sc=r.score(trial);ns=r.score(n);assert n['all_blocks_exact'] and n['all_histograms_exact'] and not ns['doubles']
# Complete exact test fixture: ties discarded; E8 missing handled by caller; Holm tie and all-null boundaries.
assert r.signp([1]*32)==2/2**32 and r.signp([0]*32)==1 and r.signp([1]*16+[-1]*16)==1 and r.signp([1]*8+[0]*24)==2/256
assert r.holm([.001,.003,.02,1])==[.004,.009000000000000001,.04,1]
power=sum(math.comb(32,k)*.9**k*.1**(32-k) for k in range(33) if r.signp([1]*k+[-1]*(32-k))<=.01/4);assert power>=.8
# Whole-group stratified bootstrap rehearsal, deterministic finite fixture.
groups=[{'language':('en' if i%2==0 else 'fi'),'delta':i} for i in range(32)];rng=random.Random(182300000);boot=[]
for _ in range(100):
 sample=[rng.choice([x for x in groups if x['language']==lang]) for lang in ['en','fi'] for j in range(16)];boot.append(sum(x['delta'] for x in sample)/32)
assert len(boot)==100 and all(math.isfinite(x) for x in boot)
receipt={'status':'PASS','historical_packets':16,'saved_all_fields_equal':True,'independent_historical_lag_and_scalar':16,'physical_rehearsal_packets':12,'finite_fixtures':fixtures,'null_and_card_rehearsal':'PASS','sign_and_holm_fixture':'PASS','power_probability_p09':power,'bootstrap_stratified_rehearsal':'PASS','null_constraints':'histograms, exact openings, detected blocks, no doubles','fresh_draws':0}
r.save('PRECHECK.json',receipt);r.seal('PRECHECK_REHEARSAL_SEAL.json',[G/'historical_replay.jsonl',G/'rehearsal.jsonl',G/'null_rehearsal.jsonl']);r.clock('preparation checkpoint');print(json.dumps(receipt))
