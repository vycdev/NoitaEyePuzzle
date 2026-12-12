"""Read-only validation of W517 public receipts and W531 geometry."""
from pathlib import Path
import csv
import sys
import time

if not __debug__:
    raise RuntimeError("Assertions required")
ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT/'scripts/work/W517'))
import gate
import corpus
from draws import sources, audit, samples, running, packet_shape, pin, digest, dumps, read, write, utc

OUT = ROOT/'results/work/W531'
HERE = Path(__file__).resolve().parent
TEMP = ROOT/'generated/work_W531'
LENS = (98,102,117,101,136,123,118,119,113)
NAMES = 'east1 west1 east2 west2 east3 west3 east4 west4 east5'.split()
PRE = gate.OUT


def prerequisite():
    books, counts, tables = sources()
    frozen = read(PRE/'freeze.json')
    assert pin(PRE/'freeze.json') == read(PRE/'start.json')['freeze']
    assert frozen['pins'] == gate.freeze_data(counts)
    assert len(gate.PINS) == 16 and running.LIMIT == 180
    assert len(set(running.ORDERS)) == 720 and running.LENGTHS == LENS
    assert list(running.PALETTES.items()) == [('EN',26), ('FI',29)]
    assert digest(dumps(counts)) == '5607b80f04ea8f10bad6bd12779eb1cd879be5877ea70387c65d0a3aa85b3ade'
    reading = read(PRE/'reading.json')
    seal = read(PRE/'seal.json')
    assert reading['seal'] == pin(PRE/'seal.json')
    assert seal['outputs'] == pin(PRE/'sealed.json')
    assert seal['commitment'] == pin(PRE/'commitment.json')
    assert frozen['utc'] < read(PRE/'start.json')['utc'] < read(PRE/'commitment.json')['utc'] < seal['utc'] < reading['utc']
    g = read(PRE/'grade.json')
    outputs = read(PRE/'sealed.json')  # anonymous solver outputs only
    assert g['credit'] == g['exact'] == len(g['plants']) == 4 and g['passed'] is True
    assert g['readable_twins'] == 0
    assert len(g['tickets']) == len(reading['flags']) == len(outputs) == 12
    assert sorted((t['case'],t['twin']) for t in g['tickets']) == [(i,j) for i in range(4) for j in range(3)]
    assert g['twin_attempts'] == [[1,1]]*4
    parents = []
    for i,p in enumerate(g['plants']):
        lang = ['EN','FI'][i//2]
        assert p['language'] == lang and p['proposal'] == 1
        windows = p['windows']
        assert len(windows) == 9
        for j,(r,a,b) in enumerate(windows):
            assert r in gate.FRESH[i%2] and b-a == LENS[j]
            assert all(s!=r or d<=a or c>=b for s,c,d in windows[:j])
        text = [list(books[lang][r][a:b]) for r,a,b in windows]
        parent = audit.forward(text,p['key'])
        packet_shape(parent)
        parents.append(parent)
    offered_controls = []
    for k,(t,o,flag) in enumerate(zip(g['tickets'],outputs,reading['flags']),1):
        i,j = t['case'],t['twin']
        assert t['language'] == g['plants'][i]['language']
        assert t['readable'] is flag is (j == 0)
        assert not o.get('cap') and 0 < t['cpu'] == o['cpu'] < 180
        assert t['scored'] == o['searched'] == o['shortlisted'] == 20880
        assert t['minimum'] == o['minimum']
        offer = o['offer']
        assert t['key'] == (offer and offer['key'])
        assert t['model'] == (offer and offer['language'])
        if j:
            assert 199 <= g['distances'][i][j-1] <= 793
        else:
            assert t['correct'] == 1027 and t['errors'] == []
            assert t['key'] == g['plants'][i]['key'] and t['minimum'] == 0
            assert offer['text'] == audit.invert(parents[i],t['key'])
        if offer is None:
            assert j and o['distinct'] == 29
            continue
        assert o['distinct'] == 1 and t['replayed_bodies'] == 9
        assert offer['scores'] == {l:audit.score(offer['text'],v) for l,v in tables.items()}
        assert offer['scores'][t['model']] == o['best']
        w = audit.forward(offer['text'],t['key'])
        if j:
            assert samples.check_null(parents[i],w) == g['distances'][i][j-1]
            offered_controls.append(k)
        else:
            assert w == parents[i]
    assert offered_controls == [5,8]
    info = dict(files=len(gate.PINS), counts=digest(dumps(counts)),
                training={l:[len(rows),sum(r[-1] for r in rows)] for l,rows in counts.items()},
                evidence={n:pin(PRE/n) for n in ('grade.json','freeze.json','reading.json','start.json')},
                exact=g['exact'], control_offers=offered_controls, distances=g['distances'],
                control_readable=0, abstentions=6)
    return counts,tables,info


def frame():
    messages = corpus.load()
    assert list(messages) == corpus.NAMES == NAMES
    with (ROOT/'data/derived/trigrams.csv').open(newline='') as f:
        csvrows = list(csv.reader(f))[1:]
    wire, headers = [],[]
    it = iter(csvrows)
    for k,name in enumerate(NAMES):
        m = messages[name]
        assert m['engine_id'] == k
        rows = m['rows']
        assert corpus.triangles(rows) == m['trigrams']
        # Map single cells to triangle number and digit slot independently.
        cells = {}
        for g in m['glyphs']:
            r,c,v = g['row'],g['col'],g['orientation']
            assert g['x2'] == 2*c+r%2 and v == rows[r][c] and 0<=v<=4
            triangle,slot = (((0,0),(0,1),(1,2)),((0,2),(1,1),(1,0)))[r%2][c%3]
            key = r//2,2*(c//3)+triangle
            assert slot not in cells.setdefault(key,{})
            cells[key][slot] = str(v)
        raw = []
        for idx,((pair,num),slots) in enumerate(sorted(cells.items())):
            digits = ''.join(slots[s] for s in range(3))
            val = int(digits,5)
            assert next(it) == [name,str(idx),str(pair),('up','down')[num%2],digits,str(val)]
            assert val == m['trigrams'][idx]['value']
            raw.append(val)
        assert raw == m['values'] and len(raw)==LENS[k]+1
        headers.append(raw[0])
        wire.append(raw[1:])
    assert next(it,None) is None
    support = sorted(set(sum(wire,[])))
    assert support == list(range(83))
    assert all(b[0]==66 for b in wire)
    assert sum(x!=y for b in wire for x,y in zip(b,b[1:])) == 1018
    packet_shape(wire)
    info = dict(raw_headers=headers,lengths=list(map(len,wire)),heads=[b[0] for b in wire],
                support=len(support),internal66=[b[1:].count(66) for b in wire],
                inequalities=1018, triangles=len(csvrows), wire=digest(dumps(wire)),
                pins={n:pin(ROOT/n) for n in ['scripts/corpus.py','data/derived/messages.json','data/derived/trigrams.csv']})
    return wire,info


def preflight():
    counts,tables,proof = prerequisite()
    wire,geometry = frame()
    return counts,tables,wire,dict(gate=proof,geometry=geometry)


if __name__ == '__main__':
    start = time.monotonic()
    evidence = preflight()[3]
    print(evidence)
    write(OUT/'preflight.json',dict(utc=utc(),checks=evidence,seconds=time.monotonic()-start))
