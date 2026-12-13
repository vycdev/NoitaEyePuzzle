"""One authorized ticket. Only 'check' and 'audit' are repeatable."""
import csv
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parents[3]
OLD = ROOT/'scripts/work/W594'
OUT = ROOT/'results/work/W611'
FREEZE = ROOT/'results/work/W594/freeze.json'
SHA = '568661a2b405057c1914151afcbdba80fa35c2b1782f71d43603862b5203360d'
DATA = ROOT/'data/derived'
NAMES = 'east1 west1 east2 west2 east3 west3 east4 west4 east5'.split()


def digest(raw):
    return hashlib.sha256(raw).hexdigest()


def save(name, value):
    with (OUT/name).open('x') as f:
        json.dump(value, f, indent=2)
        f.write('\n')


def preflight():
    raw = FREEZE.read_bytes()
    assert digest(raw) == SHA
    pins = json.loads(raw)['pins']
    for path, want in pins['files'].items():
        payload = (ROOT/path).read_bytes()
        assert dict(sha256=digest(payload),size=len(payload)) == want, path
    sys.path.insert(0,str(OLD))
    import gate
    books, counts, replay = gate.sources()
    assert gate.freeze_data(counts) == pins
    assert gate.running.PAIRS == [(a,b) for a in (2,3,5,7,9,11,13,17) for b in range(1,9)]
    assert list(gate.running.PALETTES.items()) == [('EN',26),('FI',29)]
    print('Verified', len(pins['files']), 'pins', {k:len(v) for k,v in counts.items()})
    return gate,counts,replay


def frame():
    import corpus
    assert corpus.NAMES == NAMES
    data = corpus.load()
    with (DATA/'trigrams.csv').open(newline='') as f:
        records = list(csv.DictReader(f))
    expected = []
    bodies = []
    for name in NAMES:
        msg = data[name]
        cells = corpus.triangles(msg['rows'])
        assert cells == msg['trigrams']
        assert [c['value'] for c in cells] == msg['values']
        for c in cells:
            expected.append(dict(message=name,index=str(c['index']),row_pair=str(c['row_pair']),
                                 type=c['type'],digits_base5=''.join(map(str,c['digits'])),
                                 value=str(c['value'])))
        bodies.append(msg['values'][1:])
    assert expected == records
    chart = sorted(set(sum(bodies,[])))
    assert len(chart)==83
    return [[chart.index(v) for v in row] for row in bodies]


def once(gate,counts):
    wire = frame()
    gate.packet_shape(wire)
    request = gate.dumps(dict(wire=wire,counts=counts))
    save('start.json',dict(utc=gate.utc(),freeze=SHA,request=digest(request),
        wire=digest(gate.dumps(wire)),inputs={p:digest((DATA/p).read_bytes())
        for p in ['messages.json','trigrams.csv']}))
    t = time.monotonic()
    raw = subprocess.check_output([sys.executable,'-I','-B',str(OLD/'running.py')],
        input=request,cwd=ROOT/'generated/work_W611')
    elapsed = time.monotonic()-t
    with (OUT/'ticket.json').open('xb') as f:
        f.write(raw)
    save('seal.json',dict(utc=gate.utc(),sha256=digest(raw),size=len(raw),wall=elapsed))


if __name__ == '__main__':
    assert __debug__
    gate,counts,replay = preflight()
    mode, = sys.argv[1:]
    if mode=='once':
        once(gate,counts)
    elif mode=='audit':
        sys.path.insert(0,str(Path(__file__).resolve().parent))
        from physical import audit
        audit(gate,counts,replay)
    else:
        assert mode=='check'
