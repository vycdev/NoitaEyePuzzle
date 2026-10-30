"""Post-stop setup-cost diagnostic, preparation namespace only; no gate override."""
import json,os,pathlib,subprocess,time,datetime
D=pathlib.Path(__file__).resolve().parent;G=D/'generated';e=os.environ.copy();e.update(EDIT_NAMESPACE='673000000',NOITA_DATA_ROOT=str(G/'public'),TMPDIR=str(G/'tmp'),XDG_CACHE_HOME=str(G/'cache'),UV_THREADPOOL_SIZE='1')
res=[]
for n in (1,8):
 d=G/f'runtime_diagnostic_{n}';d.mkdir(exist_ok=False);jobs=[{'id':a,'trial':673000200+i,'stage':'prep','null':False} for i in range(n) for a in ('R_8_0','K0')];(d/'jobs.json').write_text(json.dumps(jobs)+'\n');t=time.monotonic();subprocess.run(['node','--single-threaded','--v8-pool-size=1',str(D/'worker673.cjs'),str(d/'jobs.json'),str(d/'packets.jsonl'),str(datetime.datetime.fromisoformat('2026-10-30T13:47:33+00:00').timestamp())],check=True,env=e);res.append({'blocks':n,'seconds':time.monotonic()-t})
rate=(res[1]['seconds']-res[0]['seconds'])/7;setup=res[0]['seconds']-rate
out={'samples':res,'estimated_fixed_setup_seconds':setup,'estimated_generation_per_block_seconds':rate,'note':'Post-stop diagnostic; not a new forecast gate and does not authorize main. Small timing samples are noisy.'};(D/'RUNTIME_DIAGNOSTIC.json').write_text(json.dumps(out,sort_keys=True,indent=2)+'\n');print(json.dumps(out))
