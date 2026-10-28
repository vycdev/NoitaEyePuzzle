"""Mac-local synthetic crib-study controller; no Eye inputs and no hidden fixtures."""
import sys
sys.dont_write_bytecode = True
from pathlib import Path
from datetime import datetime, timezone
import hashlib,json,os,subprocess,sys,time
ROOT=Path(__file__).resolve().parents[1]
OUT=(ROOT/os.environ.get('NOITA_ANCHOR_CRIB_OUTPUT','results/anchor_site_crib_feasibility_20261028')).resolve()
assert OUT.is_relative_to(ROOT), 'Output must remain repository-local'
GEN=OUT/'generated'
SCOPE=json.loads((OUT/'SCOPE.json').read_text())
def clock(stage):
    used=time.monotonic()-SCOPE['monotonic_origin']
    row=dict(stage=stage,utc=datetime.now(timezone.utc).isoformat(),elapsed_s=used,remaining_s=14400-used)
    with (OUT/'CLOCK.jsonl').open('a') as f:f.write(json.dumps(row)+'\n')
    assert used<14400,'hard four-hour cap'
    return row
ENV=dict(os.environ,TMPDIR=str(GEN/'tmp'),TMP=str(GEN/'tmp'),TEMP=str(GEN/'tmp'),PYTHONDONTWRITEBYTECODE='1',OPENBLAS_NUM_THREADS='1',OMP_NUM_THREADS='1',VECLIB_MAXIMUM_THREADS='1',MKL_NUM_THREADS='1',NODE_OPTIONS='--v8-pool-size=1',PIP_CACHE_DIR=str(GEN/'cache'))
def pin(p):
    b=p.read_bytes();return dict(path=str(p.relative_to(ROOT)),bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def run_batch(names,seconds,tag):
    clock('Before '+tag);rows=[]
    for start in range(0,len(names),4):
        assert clock(f'{tag} batch {start//4}')['remaining_s']>seconds+120
        jobs=[]
        try:
            for i,name in enumerate(names[start:start+4]):
                lang='fi' if int(name.split('_')[1])%2 else 'en';op=GEN/'outputs'/f'{tag}_{name}.json'
                assert not op.exists(),op
                log=(GEN/'logs'/f'{tag}_{name}.log').open('w')
                args=['nice','-n','10',str(GEN/'solver'),str(GEN/'inputs'/f'{name}.txt'),str(op),str(seconds),str(281703+start+i),str(GEN/f'{lang}.f32'),'partial']
                child=subprocess.Popen(args,cwd=ROOT,env=ENV,stdout=log,stderr=log)
                jobs.append((name,child,log,op,time.monotonic()))
            for name,child,log,op,begin in jobs:
                code=child.wait(timeout=seconds+40);log.close();assert code==0,(name,code)
                r=json.loads(op.read_text());rows.append(dict(name=name,output=pin(op),**{k:v for k,v in r.items() if k not in ['read','dest','phi','plaintext']}))
                print(json.dumps(rows[-1]),flush=True)
        finally:
            for _,child,log,_,_ in jobs:
                if child.poll() is None:child.terminate();child.wait(timeout=10)
                log.close()
        clock(f'{tag} batch {start//4} checkpoint')
    receipt=dict(tag=tag,seconds_per_case=seconds,workers_max=4,rows=rows,clock=clock(tag+' checkpoint'))
    with (OUT/(tag.upper()+'.json')).open('x') as f:json.dump(receipt,f,indent=2);f.write('\n')
if __name__=='__main__':
    if sys.argv[1]=='clock':print(json.dumps(clock(' '.join(sys.argv[2:]))))
    else:run_batch(sys.argv[3:],float(sys.argv[2]),sys.argv[1])
