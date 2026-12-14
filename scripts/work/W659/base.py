"""Load W635 without touching its output directories."""
from pathlib import Path
import sys, types, json, hashlib, time
OLD=Path('results/work/W635')
OUT=Path('results/work/W659')
TMP=Path('generated/work_W659')
SRC=Path('scripts/work/W635')
sys.path.insert(0,str(SRC))
mod=types.ModuleType('common')
sys.modules['common']=mod
exec(compile((SRC/'common.py').read_text().replace('work_W635','work_W659'),
             str(SRC/'common.py'),'exec'),mod.__dict__)
from common import t,lit,CELLS
import main, stats635, placebo, fresh, check

def load(path):
    return json.loads(path.read_text())

def save(name,data):
    (OUT/(name+'.json')).write_text(json.dumps(data,indent=1)+'\n')

def graphs(tag):
    with (TMP/(tag+'.jsonl')).open() as f:
        for line in f:
            yield json.loads(line)

def build(lang):
    start=time.monotonic()
    book=t.verse.book(lang)
    dct=lit.dictionary(lang)
    pins={Path(v['path']).name:v for v in load(OLD/'manifest.json')['bulk']}
    main.OUT=TMP
    for tag in CELLS:
        if not tag.startswith(lang): continue
        main.run(tag,book,dct)
        path=TMP/(tag+'.jsonl')
        v=load(TMP/(tag+'.json'))
        assert v['rows']==load(OLD/(tag+'.json'))['rows']
        sha=hashlib.sha256(path.read_bytes()).hexdigest()
        assert sha==pins[path.name]['sha256']
        save('build-'+tag,dict(seconds=v['seconds'],elapsed=time.monotonic()-start,
             vectors=sha,bytes=path.stat().st_size,rows=len(v['rows'])))
        print(tag,sha,flush=True)

if __name__=='__main__': build(sys.argv[1])
