import os,json,pathlib,subprocess,sys,time
from anatomy637 import ROOT,OUT,G,packets,allruns,trace_run,stamp
n=int(sys.argv[1]); stamp('regeneration_start',blocks=n); start=time.monotonic()
for study in ['597','598']:
 original=list(packets(study));ids=list(dict.fromkeys(p['trial'] for p in original))[:n]; subset=[p for p in original if p['trial'] in ids]; directory=G/('regenerate_complete_'+str(n)+'_'+study);directory.mkdir(exist_ok=False)
 jobs={'trials':ids,'stage':'main'} if study=='597' else [{'id':p['id'],'trial':p['trial'],'stage':'main'} for p in subset]
 jp=directory/'jobs.json';jp.write_text(json.dumps(jobs)); dst=directory/'packets.jsonl';env=os.environ.copy();env.update(EDIT_NAMESPACE=('597000000' if study=='597' else '582000000'),NOITA_DATA_ROOT=str(ROOT),OMP_NUM_THREADS='1',OPENBLAS_NUM_THREADS='1',TMPDIR=str(G),XDG_CACHE_HOME=str(G/'cache'))
 if study=='597': cmd=['node','--single-threaded','--v8-pool-size=1',str(ROOT/'results/qt_locked_cells_independent_replication_20261030/generate597.cjs'),str(jp),str(dst)]
 else: cmd=['node','--single-threaded','--v8-pool-size=1','-e','require(process.argv[1]).run(process.argv[2],process.argv[3],process.argv[4],false)',str(OUT/'worker637.cjs'),str(jp),str(dst),str(time.time()+3600)]
 with (directory/'worker.log').open('w') as log:subprocess.run(cmd,cwd=ROOT,env=env,stdout=log,stderr=log,check=True)
 regenerated=[json.loads(l) for l in dst.read_text().splitlines()]; assert len(regenerated)==len(subset)
 for a,b in zip(subset,regenerated):
  assert a==b,(study,a['trial'],a['id'])
  a['_study']=b['_study']=study; assert allruns(a,minimum=1)==allruns(b,minimum=1)
  for r in allruns(a):assert trace_run(a,r)==trace_run(b,r)
 (directory/'receipt.json').write_text(json.dumps({'status':'PASS','trials':ids,'carriers':len(subset),'canonical_packets_and_summaries_equal':True},indent=2)+'\n')
stamp('regeneration_end',blocks=n,seconds=time.monotonic()-start)
