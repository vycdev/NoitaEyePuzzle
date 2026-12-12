"""One-shot W554 application. Default mode only checks the freeze."""
import csv
import hashlib
import json
from pathlib import Path
import sys
import time

ROOT = Path(__file__).resolve().parents[3]
OLD = ROOT / 'results/work/W554'
OUT = ROOT / 'results/work/W571'
SRC = ROOT / 'scripts/work/W554'
DATA = ROOT / 'data/derived'
NAMES = 'east1 west1 east2 west2 east3 west3 east4 west4 east5'.split()
LENS = [98,102,117,101,136,123,118,119,113]


def pin(path):
    raw = path.read_bytes()
    return dict(sha256=hashlib.sha256(raw).hexdigest(), size=len(raw))


def preflight():
    assert __debug__
    freeze = OLD/'freeze.json'
    start = json.loads((OLD/'start.json').read_bytes())
    assert pin(freeze) == start['freeze']
    pins = json.loads(freeze.read_bytes())['pins']
    assert pins['python'] == sys.version and pins['lengths'] == LENS
    assert (pins['limit'],pins['key_count'],pins['minimum_correct']) == (180,928,1007)
    for name,expected in pins['files'].items():
        assert pin(ROOT/name) == expected, name
    sys.path.insert(0,str(SRC))
    import gate
    books,counts,replay = gate.sources()
    assert gate.freeze_data(counts) == pins
    assert list(gate.running.PALETTES.items()) == [('EN',26),('FI',29)]
    assert list(gate.running.ORDERS) == list(range(1,33))
    info = dict(freeze=pin(freeze),files=len(pins['files']),counts=pins['counts'],
                training={l:dict(types=len(c),terms=sum(r[-1] for r in c))
                          for l,c in counts.items()})
    return gate,counts,replay,info


def physical(m):
    # Reconstruct each pair directly from row digits. Keep a coordinate map
    # for the complete reverse check, including the external frame.
    rows = m['rows']
    assert len(rows)%2 == 0
    cells = []
    for r in range(0,len(rows),2):
        a,b = rows[r:r+2]
        n,rem = divmod(len(a),3)
        assert rem in (0,2) and len(b) == 3*n+rem//2
        for c in range(0,3*n+rem,3):
            cells.append([(r,c),(r,c+1),(r+1,c)])
            if c < 3*n:
                cells.append([(r+1,c+2),(r+1,c+1),(r,c+2)])
    assert sorted(x for tri in cells for x in tri) == [
        (r,c) for r,row in enumerate(rows) for c in range(len(row))]
    return cells,[''.join(str(rows[r][c]) for r,c in tri) for tri in cells]


def framing():
    messages = json.loads((DATA/'messages.json').read_bytes())['messages']
    assert set(messages) == set(NAMES)
    bodies = [messages[name]['values'][1:] for name in NAMES]
    chart = sorted(set(sum(bodies,[])))
    wire = [[chart.index(x) for x in b] for b in bodies]
    assert len(chart)==83 and list(map(len,wire))==LENS
    assert all(b[0]==66 and all(a!=z for a,z in zip(b,b[1:])) for b in wire)
    csvrows = {name:[] for name in NAMES}
    with (DATA/'trigrams.csv').open() as f:
        for record in csv.DictReader(f):
            acc = csvrows[record['message']]
            assert int(record['index'])==len(acc)
            digits = record['digits_base5']
            assert int(digits,5)==int(record['value'])
            acc.append(digits)
    layout,values = [],[]
    for i,name in enumerate(NAMES):
        m = messages[name]
        cells,digits = physical(m)
        assert digits == csvrows[name] and m['engine_id']==i
        raw = [int(x,5) for x in digits]
        assert raw==m['values']
        layout.append((m['rows'],cells,raw[0]))
        values.append(raw[1:])
    seen = set(x for v in values for x in v)
    ranked = {x:sum(y<x for y in seen) for x in seen}
    assert [[ranked[x] for x in v] for v in values]==wire
    return wire,chart,layout


def check_rows(wire,chart,layout):
    for body,(rows,cells,external) in zip(wire,layout):
        rebuilt = [[None]*len(row) for row in rows]
        for x,tri in zip([external]+[chart[i] for i in body],cells):
            for r,c in reversed(tri):
                x,rebuilt[r][c] = divmod(x,5)
            assert x==0
        assert rebuilt==rows


def replay_all(gate,wire,chart,layout,out,replay):
    audit = gate.audit
    count = audit.verify(wire,out,replay)
    keys = [out['offer']['key']] if out['offer'] else out['winners']
    for key in keys:
        step,h = key
        text = audit.invert(wire,key)
        if out['offer']:
            assert text == out['offer']['text']
        packet = []
        for b,row in zip(wire,text):
            ring = audit.linked(len(b)-1,step)
            next(ring)
            tags = [ring.send(a) for a in b[:-1]]
            assert sorted(tags)==list(range(len(b)-1))
            assert tags==list(gate.running.route(b,step))
            # Third route representation, rotating the live sequence so
            # that index zero always denotes the successor of the last tag.
            live = list(range(1,len(row)))
            emitted = [66]
            assert row[0]==h
            for t,tag in enumerate(tags,1):
                prev = emitted[-1]
                k = (prev+step-1)%len(live)
                assert live[k]==tag+1
                live = live[k+1:]+live[:k]
                choices = [x for x in range(83) if x!=prev]
                emitted.append(choices[(row[tag+1]+17*t)%82])
            packet.append(emitted)
        assert packet==wire==audit.forward(text,key)==gate.emit(text,key)
        check_rows(packet,chart,layout)
    return dict(census=count,keys_replayed=len(keys),tags_per_key=sum(LENS)-9,
                ranks_per_key=sum(LENS),orientations_per_key=3*(sum(LENS)+9))


def main():
    if not __debug__:
        raise RuntimeError('Assertions required')
    mode = sys.argv[1:] or ['preflight']
    assert mode in (['preflight'],['spend'],['audit'])
    if mode==['spend'] and (OUT/'start.json').exists():
        raise SystemExit('Ticket already consumed')
    gate,counts,replay,info = preflight()
    if mode==['preflight']:
        print(info)
        return
    wire,chart,layout = framing()
    gate.packet_shape(wire)
    info.update(inputs={p:pin(DATA/p) for p in ['messages.json','trigrams.csv']},
                wire=gate.digest(gate.dumps(wire)),lengths=LENS,
                plan=pin(OUT/'plan.md'),driver=pin(Path(__file__)))
    seal = OUT/'sealed.json'
    if mode==['spend']:
        gate.BULK = ROOT/'generated/work_W571'
        assert gate.BULK.is_dir() and not seal.exists()
        gate.write(OUT/'start.json',dict(utc=gate.utc(),checks=info))
        before = time.monotonic()
        result = gate.ticket(wire,counts)
        elapsed = time.monotonic()-before
        gate.write(seal,result)
        gate.write(OUT/'seal.json',dict(utc=gate.utc(),output=pin(seal),wall=elapsed))
        print('Sealed',pin(seal))
        return
    assert gate.read(OUT/'start.json')['checks']==info
    assert gate.read(OUT/'seal.json')['output']==pin(seal)
    out = gate.read(seal)
    assert not out.get('cap') and out['cpu']<=180
    t = time.process_time()
    receipt = replay_all(gate,wire,chart,layout,out,replay)
    receipt.update(cpu=time.process_time()-t,utc=gate.utc(),output=pin(seal))
    gate.write(OUT/'audit.json',receipt)
    print(receipt)


if __name__=='__main__':
    main()
