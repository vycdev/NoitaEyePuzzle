"""Reproduce the expected fixed-fixture NULL_CAP in a fresh local directory."""
import os
os.environ['PYTHONDONTWRITEBYTECODE']='1'
for k in ['OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS','UV_THREADPOOL_SIZE']:os.environ[k]='1'
import pathlib,subprocess,json,sys
P=pathlib.Path(__file__).resolve().parent;G=P/'generated'
name=sys.argv[1]
assert name and all(x.isalnum() or x in '-_' for x in name)
d=G/name;d.mkdir(exist_ok=False)
cmd="const fs=require('fs'),D=require(process.argv[1]);const r=D.rng('fixture-zero');const S=D.LEN.map(n=>{let a=[];for(let t=0;t<n;t++){let x=r(83);while(t&&x===a[t-1])x=r(83);a.push(x);}return a;});const A=S.map(s=>s.slice());let used=new Set([A[0][24],A[1][24]]);let q=Array.from({length:83},(_,x)=>x).filter(x=>!used.has(x)).slice(0,4);for(let i=0;i<2;i++)for(let t=25;t<A[i].length;t++)A[i][t]=q[2*i+(t-25)%2];fs.writeFileSync(process.argv[2],JSON.stringify([{id:'fixture-zero',S},{id:'fixture-positive',S:A}]));"
subprocess.run(['node','--single-threaded','--v8-pool-size=1','-e',cmd,str(P/'statistic.cjs'),str(d/'fixtures.json')],check=True)
original=json.loads((G/'fixture_route/exporter_input.json').read_text())
assert json.loads((d/'fixtures.json').read_text())==original
env=os.environ.copy();env.update(TMPDIR=str(G),XDG_CACHE_HOME=str(G))
r=subprocess.run(['node','--single-threaded','--v8-pool-size=1',str(P/'statistic.cjs'),str(d/'fixtures.json'),str(d/'partial.jsonl'),'9999999999'],env=env,capture_output=True,text=True)
(d/'stderr.txt').write_text(r.stderr)
assert r.returncode!=0 and 'Error: NULL_CAP' in r.stderr
assert len((d/'partial.jsonl').read_text().splitlines())==1
(d/'receipt.json').write_text(json.dumps(dict(expected_failure_reproduced=True,exception='NULL_CAP',Eye_reads=0,completed_rows=1),indent=2)+'\n')
print('Expected FAILED_CONTROL reproduced; no downstream stage released')
