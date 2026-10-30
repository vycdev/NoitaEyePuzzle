"""Post-stop source-audit setup estimate; no gate override."""
import json,os,pathlib,subprocess,time
D=pathlib.Path(__file__).resolve().parent;G=D/'generated';e=os.environ.copy();e.update(EDIT_NAMESPACE='673000000',NOITA_DATA_ROOT=str(G/'public'),TMPDIR=str(G/'tmp'),XDG_CACHE_HOME=str(G/'cache'),UV_THREADPOOL_SIZE='1');r=[]
for n in (1,8):
 d=G/f'runtime_diagnostic_{n}';t=time.monotonic();subprocess.run(['node','--single-threaded','--v8-pool-size=1',str(D/'share673.cjs'),str(d/'packets.jsonl'),str(d/'sharing.json')],env=e,check=True);r.append({'blocks':n,'seconds':time.monotonic()-t})
rate=(r[1]['seconds']-r[0]['seconds'])/7;fixed=r[0]['seconds']-rate
out={'samples':r,'estimated_fixed_setup_seconds':fixed,'estimated_per_block_seconds':rate,'note':'Post-stop diagnostic, not a new gate; timing samples are noisy.'};(D/'SHARING_DIAGNOSTIC.json').write_text(json.dumps(out,sort_keys=True,indent=2)+'\n');print(json.dumps(out))
