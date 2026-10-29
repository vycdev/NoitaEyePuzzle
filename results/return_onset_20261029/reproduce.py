"""Regenerate the frozen synthetic packets without overwriting any receipt."""
from run import *

def main():
    dest=GEN/'reproduction';dest.mkdir(exist_ok=True)
    manifest=obj(OUT/'GENERATED_MANIFEST.json')['files']
    recipes=[('pilot',8,4,64,106000000)]+[(f'screen_m{m}_L{L}',m,L,128,106100000+i*10000) for i,(m,L) in enumerate((m,L) for m in [8,12,16] for L in [3,6])]
    for name,m,L,n,base in recipes:
        jobs=[dict(stage=name,m=m,L=L,trial=t,index=i) for i,t in enumerate(balanced(base,n))]
        src=dest/(name+'_jobs.json');src.write_text(json.dumps(jobs));dst=dest/(name+'_packets.jsonl')
        remaining=10800-clock('Reproduction '+name)-600
        env=dict(os.environ,TMPDIR=str(GEN/'tmp'),XDG_CACHE_HOME=str(GEN/'cache'),NOITA_DATA_ROOT=str(ROOT),PYTHONDONTWRITEBYTECODE='1')
        subprocess.run(['node','--single-threaded','--v8-pool-size=1',str(OUT/'worker.cjs'),'batch',str(src),str(dst),str(time.time()+remaining)],env=env,check=True,timeout=remaining)
        expected=next(x for x in manifest if x['path'].endswith('/'+name+'_packets.jsonl'))
        assert hashlib.sha256(read(dst)).hexdigest()==expected['sha256']
        print(name,'exact frozen packet hash',expected['sha256'])

if __name__=='__main__':main()
