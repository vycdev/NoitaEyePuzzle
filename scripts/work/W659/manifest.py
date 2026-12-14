"""Record regeneration inputs and check the W659-only output budget."""
from pathlib import Path
import hashlib,json
from base import TMP,OLD,SRC,OUT,CELLS,load,save

def pin(path):
    return dict(path=str(path),bytes=path.stat().st_size,sha256=hashlib.sha256(path.read_bytes()).hexdigest())

files=[Path(r['path']) for r in load(OLD/'manifest.json')['inputs']]
files += [SRC/(name+'.py') for name in ('common','main','fresh','check','balance','stats635','placebo','verify_fresh')]
files += [SRC/'recount.cpp',OLD/'summary.json',OLD/'manifest.json']
bulk=[]
for tag in CELLS:
    for prefix in ('','fresh-'):
        name=prefix+tag
        files.append(OLD/(name+'.json'))
        bulk.extend(TMP/(name+suffix) for suffix in ('.json','.jsonl'))
        bulk.append(TMP/('check-'+name+'.json'))
        rec=load(OUT/(('regen-' if prefix else 'build-')+name+'.json'))
        assert pin(TMP/(name+'.jsonl'))['sha256']==rec['vectors']
for key in ('primary','fresh','precision','transport','exact','audit'):
    assert load(OUT/(key+'.json'))
save('manifest',dict(inputs=list(map(pin,files)),bulk=list(map(pin,bulk)),
    regeneration='See notes/work/WORK_W659.md, What was run. Timings in JSON vary. Shared libraries are disposable.'))
artifacts=list(OUT.iterdir())
for path in artifacts:
    assert path.stat().st_size<2**20
    load(path)
total=sum(path.stat().st_size for path in artifacts)
assert total<5*2**20
print(len(artifacts),total,max(path.stat().st_size for path in artifacts))
