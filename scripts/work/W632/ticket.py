"""From root with python3 -IB. Check, run once, then inspect or audit the seal."""
import csv
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parents[3]
OLD = ROOT/'results/work/W614'
OUT = ROOT/'results/work/W632'
BULK = ROOT/'generated/work_W632'
SOLVER = ROOT/'scripts/work/W614'
MSG = ROOT/'data/derived/messages.json'
CSV = ROOT/'data/derived/trigrams.csv'
NAMES = ['east1','west1','east2','west2','east3','west3','east4','west4','east5']
FROZEN = '1272971d0197389db1542e53afd31d539406a5daffa3f32c1fece1069a760c06'


def pin(path):
    raw = path.read_bytes()
    return dict(sha256=hashlib.sha256(raw).hexdigest(),size=len(raw))


def check():
    assert __debug__ and sys.flags.isolated and sys.dont_write_bytecode
    freeze = OLD/'freeze.json'
    assert pin(freeze)['sha256']==FROZEN
    assert pin(freeze)==json.loads((OLD/'start.json').read_bytes())['freeze']
    pins = json.loads(freeze.read_bytes())['pins']
    for path,expected in pins['files'].items():
        assert pin(ROOT/path)==expected, path
    sys.path.insert(0,str(SOLVER))
    import gate
    _,counts,tables = gate.sources()
    assert gate.freeze_data(counts)==pins
    print('Pins OK',len(pins['files']),pins['counts'],flush=True)
    return gate,counts,tables


def framing():
    import corpus
    assert corpus.NAMES==NAMES
    data = corpus.load()
    raw = []
    with CSV.open() as f:
        reader = csv.DictReader(f)
        for name in NAMES:
            m = data[name]
            triangles = corpus.triangles(m['rows'])
            assert triangles==m['trigrams']
            for t in triangles:
                row = [name,t['index'],t['row_pair'],t['type'],''.join(map(str,t['digits'])),t['value']]
                assert list(next(reader).values())==list(map(str,row))
            assert [t['value'] for t in triangles]==m['values']
            raw.append(m['values'])
        assert next(reader,None) is None
    alphabet = sorted({v for row in raw for v in row[1:]})
    return [[alphabet.index(v) for v in row[1:]] for row in raw]


def main(mode):
    gate,counts,tables = check()
    if mode=='check':
        return
    sealed = OUT/'sealed.json'
    if mode=='run':
        assert not (OUT/'start.json').exists()
        BULK.mkdir(exist_ok=True,parents=True)
        wire = framing()
        gate.packet_shape(wire)
        from physical import rebuild
        assert wire==rebuild()[0]
        gate.write(OUT/'start.json',dict(utc=gate.utc(),freeze=FROZEN,
                   inputs={p.name:pin(p) for p in (MSG,CSV,ROOT/'scripts/corpus.py',Path(__file__),Path(__file__).with_name('physical.py'))},
                   wire=gate.digest(gate.dumps(wire)),counts=gate.digest(gate.dumps(counts))))
        start = time.monotonic()
        raw = subprocess.check_output([sys.executable,'-I','-B',str(SOLVER/'running.py')],
                input=gate.dumps(dict(wire=wire,counts=counts)),cwd=BULK)
        elapsed = time.monotonic()-start
        with sealed.open('xb') as f:
            f.write(raw)
        gate.write(OUT/'seal.json',dict(utc=gate.utc(),start=pin(OUT/'start.json'),
                                        output=pin(sealed),wall=elapsed))
        return
    seal = gate.read(OUT/'seal.json')
    assert seal['start']==pin(OUT/'start.json') and seal['output']==pin(sealed)
    out = gate.read(sealed)
    if mode=='inspect':
        print({k:v for k,v in out.items() if k!='offer'})
        if out['offer']:
            o = out['offer']
            print(o['key'],o['language'],o['scores'])
            for name,b in zip(NAMES,o['text']):
                print(name,''.join(gate.running.ABC[x] for x in b))
        return
    assert mode=='audit' and not out.get('cap')
    from physical import rebuild, replay
    start = time.process_time()
    receipt = gate.read(OUT/'start.json')
    for p in (MSG,CSV,ROOT/'scripts/corpus.py',Path(__file__),Path(__file__).with_name('physical.py')):
        assert receipt['inputs'][p.name]==pin(p)
    wire,chart,packets = rebuild()
    assert gate.digest(gate.dumps(wire))==receipt['wire']
    checked = gate.audit.verify(wire,out,tables)
    checks = []
    for key in out['winners']:
        text = gate.audit.invert(wire,key)
        assert not out['offer'] or text==out['offer']['text']
        assert gate.audit.forward(text,key)==wire
        checks.append(replay(wire,chart,packets,text,key))
    gate.write(OUT/'audit.json',dict(utc=gate.utc(),seal=pin(OUT/'seal.json'),
               verified_keys=checked,checks=checks,cpu=time.process_time()-start))


if __name__=='__main__':
    sys.path.insert(0,str(Path(__file__).parent.resolve()))
    main(sys.argv[1])
