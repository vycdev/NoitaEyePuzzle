"""One authorized call only. The lock is permanent. Run with python3 -I -B."""
import csv
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parents[3]
OLD = ROOT/'results/work/W608'
OUT = ROOT/'results/work/W631'
BULK = ROOT/'generated/work_W631'
HERE = ROOT/'scripts/work/W608'
NAMES = ['east1','west1','east2','west2','east3','west3','east4','west4','east5']


def utc():
    return subprocess.check_output(['date','-u','+%Y-%m-%dT%H:%M:%SZ'],text=True).strip()


def pin(path):
    b = path.read_bytes()
    return dict(size=len(b),sha256=hashlib.sha256(b).hexdigest())


def read(path):
    return json.loads(path.read_bytes())


def save(name, value):
    with (OUT/name).open('x') as f:
        json.dump(value,f,sort_keys=True,indent=2)
        f.write('\n')


def preflight():
    if not __debug__ or not sys.flags.isolated or not sys.dont_write_bytecode:
        raise RuntimeError('use python3 -I -B without optimization')
    assert pin(OLD/'freeze.json') == read(OLD/'start.json')['freeze']
    pins = read(OLD/'freeze.json')['pins']
    assert sys.version == pins['python']
    for path,spec in pins['files'].items():
        assert pin(ROOT/path)==spec,path
    sys.path.insert(0,str(HERE))
    import gate
    books,counts,tables = gate.sources()
    assert gate.freeze_data(counts)==pins
    assert gate.running.PAIRS==[(w,a) for w in range(5,13) for a in range(1,9)]
    assert gate.running.LIMIT==180
    return gate,books,counts,tables


def physical(m):
    # Assign every eye to a block and digit by its own coordinate.
    slots = {}
    seen = set()
    for g in m['glyphs']:
        r,c,v = (g[k] for k in ('row','col','orientation'))
        assert (r,c) not in seen and g['x2']==2*c+r%2
        seen.add((r,c))
        assert v==m['rows'][r][c] and 0<=v<5
        i = ((0,1,5),(2,4,3))[r%2][c%3]
        key = (r//2,2*(c//3)+i//3)
        slots.setdefault(key,{})[i%3] = v
    assert len(seen)==sum(map(len,m['rows']))==3*len(slots)
    assert ''.join(''.join(map(str,row))+'5' for row in m['rows'])==m['rendered_stream']
    return [int(''.join(str(slots[k][j]) for j in range(3)),5) for k in sorted(slots)]


def framing(gate):
    import corpus
    assert corpus.NAMES==NAMES
    data = ROOT/'data/derived'
    msg = read(data/'messages.json')['messages']
    assert set(msg)==set(NAMES)
    expected,raw = [],[]
    for name in NAMES:
        m = msg[name]
        tri = corpus.triangles(m['rows'])
        assert tri==m['trigrams']
        values = physical(m)
        assert values==m['values']==[x['value'] for x in tri]
        raw.append(values)
        for t in tri:
            expected.append([name,str(t['index']),str(t['row_pair']),t['type'],
                             ''.join(map(str,t['digits'])),str(t['value'])])
    with (data/'trigrams.csv').open(newline='') as f:
        rows = csv.reader(f)
        assert next(rows)==['message','index','row_pair','type','digits_base5','value']
        assert list(rows)==expected
    palette = sorted({v for b in raw for v in b[1:]})
    wire = [[palette.index(v) for v in b[1:]] for b in raw]
    gate.packet_shape(wire)
    assert len(palette)==83
    meta = dict(inputs={str(p.relative_to(ROOT)):pin(p) for p in
                [data/'messages.json',data/'trigrams.csv',ROOT/'scripts/corpus.py']},
                names=NAMES,raw_heads=[b[0] for b in raw],palette=palette,
                lengths=list(map(len,wire)),triangles=len(expected),
                wire=gate.digest(gate.dumps(wire)))
    return wire,meta


def once():
    assert not (OUT/'start.json').exists()
    gate,_,counts,_ = preflight()
    wire,frame = framing(gate)
    payload = gate.dumps(dict(wire=wire,counts=counts))
    save('start.json',dict(utc=utc(),frame=frame,wrapper=pin(Path(__file__)),
        freeze=pin(OLD/'freeze.json'),files=len(gate.PINS),request=gate.digest(payload),
        training_rows={k:len(v) for k,v in counts.items()}))
    start = time.monotonic()
    raw = subprocess.check_output([sys.executable,'-I','-B',str(HERE/'running.py')],
                                   input=payload,cwd=BULK)
    elapsed = time.monotonic()-start
    with (OUT/'sealed.json').open('xb') as f:
        f.write(raw)
    save('seal.json',dict(utc=utc(),start=pin(OUT/'start.json'),wall=elapsed,
                          output=pin(OUT/'sealed.json')))
    print('Sealed.')


if __name__=='__main__':
    once()
