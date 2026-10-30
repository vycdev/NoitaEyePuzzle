import datetime,json,os,pathlib,subprocess
D=pathlib.Path(__file__).resolve().parent;G=D/'generated';stage=G/'prep';stage.mkdir(exist_ok=True)
books=json.loads((D/'reused611/vendor/results/fingerprint_catalogue_20261029/PROTOCOL.json').read_text())['source']['books']
jobs=[]
for t in range(673000000,673000144):
 for arm in ('R_8_0','K0'):jobs.append({'id':arm,'trial':t,'stage':'prep','null':False})
(stage/'jobs.json').write_text(json.dumps(jobs,sort_keys=True)+'\n')
e=os.environ.copy();e.update(EDIT_NAMESPACE='673000000',NOITA_DATA_ROOT=str(G/'public'),TMPDIR=str(G/'tmp'),XDG_CACHE_HOME=str(G/'cache'),UV_THREADPOOL_SIZE='1')
deadline=datetime.datetime.fromisoformat('2026-10-30T14:07:33+00:00').timestamp()-1200
subprocess.run(['nice','-n','10','node','--single-threaded','--v8-pool-size=1',str(D/'worker673.cjs'),str(stage/'jobs.json'),str(stage/'packets.jsonl'),str(deadline)],env=e,check=True)
