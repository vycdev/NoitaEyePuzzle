"""Pin exact public inputs, sources, build products and compact results for W790."""
import hashlib
import json
from pathlib import Path

HERE=Path('scripts/work/W790')
GEN=Path('generated/work_W790')
OUT=Path('results/work/W790')


def record(path):
    data=path.read_bytes()
    return dict(bytes=len(data),sha256=hashlib.sha256(data).hexdigest())


def main():
    public=['results/work/W671/deck.json','results/work/W756/split.json',
            'data/derived/messages.json','data/derived/trigrams.csv',
            'data/reference_texts/kalevala_finnish_pg7000.txt']
    support=['W720/w720lib.py','W721/w721lib.py']+[
        'W756/'+name for name in ('w756lib.py','tiny.py','eyes.py','plants.py','dfs.cpp','layer.cpp')]
    scripts=[p for p in HERE.iterdir() if p.is_file()]
    files=[Path(n) for n in public]+[HERE.parent/n for n in support]+scripts
    build=[GEN/x for x in ('dfs','layer.cpp','layer','rows','segments')]
    build+=[GEN/'in'/Path(n).name for n in public if 'split.json' not in n]
    for n in public:
        if 'split.json' not in n:
            assert record(Path(n))==record(GEN/'in'/Path(n).name)
    outputs=['tiny','run_sources','audit','terminal','projection_controls']
    stems=['controls','eyes','last','terminal','prefix','omit','fork32','fork26','fork25','fork_budget']
    stems.extend(k+str(i) for k in ('R','H') for i in range(8))
    outputs.extend(key+'_'+route for key in stems for route in ('rows','segments'))
    results=[OUT/(name+'.json') for name in outputs]
    manifest={label:{str(path):record(path) for path in sorted(group)}
              for label,group in [('inputs_and_code',files),('local_build',build),('results',results)]}
    dest=OUT/'manifest.json'
    dest.write_text(json.dumps(manifest,indent=2)+'\n')
    sizes=[p.stat().st_size for p in results+[dest]]
    assert max(sizes)<1024**2 and sum(sizes)<5*1024**2
    print('result files',len(sizes),'total bytes',sum(sizes),'largest',max(sizes))


if __name__=='__main__':
    main()
