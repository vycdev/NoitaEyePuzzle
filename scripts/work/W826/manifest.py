"""Record W826 source files, exact public inputs, results and temporary build files.
Use --check to verify the retained files without building or running a search.
"""
import argparse
import hashlib
import json
from pathlib import Path


ROOT = Path(__file__).resolve().parents[3]
RESULTS = ROOT/'results/work/W826'
MANIFEST = RESULTS/'manifest.json'
GEN = ROOT/'generated/work_W826'
COPIES = '''
results/work/W671/deck.json
data/derived/messages.json data/derived/trigrams.csv
data/reference_texts/kalevala_english_pg5186.txt
data/reference_texts/kalevala_finnish_pg7000.txt
'''.split()
DEPENDS = '''
results/work/W756/split.json
scripts/work/W709/w709lib.py scripts/work/W720/w720lib.py scripts/work/W721/w721lib.py
scripts/work/W756/w756lib.py scripts/work/W756/eyes.py scripts/work/W756/plants.py
scripts/work/W790/inputs.py scripts/work/W790/controls.py
'''.split()
BINS = 'binding clock force guarded joint lookup pairs recent strict weights wide'.split()
STEMS = '''
audit binding_dev domains ends eyes forks literal pair_controls practice stress
subset tiny verification weight_controls wide_dev width_R0 width_detail width_eyes
'''.split()
STEMS += [tag+str(i) for tag in ('R','H') for i in range(8)]
for kind in ('compare','eyes'):
    STEMS += [s+'_'+kind for s in 'forced free joint long lookup recent strict weight'.split()]
    STEMS += ['pair_'+kind+str(i) for i in range(2)]


def record(paths):
    out = {}
    for p in sorted(paths):
        assert p.is_file() and not p.is_symlink()
        data = p.read_bytes()
        out[str(p.relative_to(ROOT))] = dict(bytes=len(data),sha256=hashlib.sha256(data).hexdigest())
    return out


def main(check):
    paths = [RESULTS/(s+'.json') for s in STEMS]
    assert set(RESULTS.iterdir())-{MANIFEST}==set(paths)
    inputs = record(ROOT/p for p in COPIES+DEPENDS)
    scripts = record(p for p in Path(__file__).resolve().parent.iterdir()
                     if p.suffix in ('.py','.cpp','.h','.sh'))
    retained = dict(inputs=inputs,scripts=scripts,results=record(paths))
    if check:
        original = json.loads(MANIFEST.read_text())
        for group,rows in retained.items():
            prior = original[group]
            for p in set(rows)|set(prior):
                if rows.get(p)!=prior.get(p):
                    raise ValueError('Mismatch in '+p)
    else:
        temp = record([GEN/'in'/Path(p).name for p in COPIES]+[GEN/p for p in BINS])
        for p in COPIES:
            assert inputs[p]==temp['generated/work_W826/in/'+Path(p).name]
        MANIFEST.write_text(json.dumps(dict(**retained,temporary=temp),indent=1,sort_keys=True)+'\n')
    sizes = [p.stat().st_size for p in paths+[MANIFEST]]
    assert max(sizes)<2**20 and sum(sizes)<5*2**20
    print(len(inputs),'inputs and dependencies,',len(scripts),'scripts,',
          len(sizes),'result files including manifest,',sum(sizes),'bytes, largest',max(sizes))


if __name__=='__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check',action='store_true')
    main(parser.parse_args().check)
