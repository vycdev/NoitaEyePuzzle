"""Write hashes for the exact external inputs and regenerable bulk files."""
import hashlib,json
from pathlib import Path
from common import OUT,TMP,CELLS

def pin(p):
    return {'path':str(p),'bytes':p.stat().st_size,'sha256':hashlib.sha256(p.read_bytes()).hexdigest()}

inputs=[Path('data/reference_texts/kalevala_'+name+'.txt') for name in ['english_pg5186','finnish_pg7000']]
inputs+=[Path('scripts/work/W589')/name for name in ['verse.py','unique.py','test_flanks.py']]
inputs+=[Path('scripts/work/W619')/name for name in ['transfer.py','replay.py','literal.py','pairs.cpp','replay.cpp']]
bulk=[TMP/(prefix+tag+'.jsonl') for tag in CELLS for prefix in ('','fresh-','dose-','leaders-')]
for p in bulk:
    with p.open() as f:
        assert sum(1 for _ in f)==(64 if p.stem in CELLS else 256)
(OUT/'manifest.json').write_text(json.dumps(dict(inputs=list(map(pin,inputs)),bulk=list(map(pin,bulk)),
    regeneration='See notes/work/WORK_W635.md, What was run. Local shared libraries are disposable.'),indent=1)+'\n')
files=list(OUT.glob('*.json'))
for p in files:
    assert p.stat().st_size<2**20
    json.loads(p.read_text())
size=sum(p.stat().st_size for p in files)
assert size<5*2**20
print(len(files),size,max(p.stat().st_size for p in files))
