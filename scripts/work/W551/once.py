"""One authorized call only. Refuse even a partial prior attempt."""
import csv
import sys
from pathlib import Path
from time import perf_counter

if not __debug__:
    raise RuntimeError("Assertions required")
ROOT = Path(__file__).resolve().parents[3]
sys.path[:0] = [str(ROOT/'scripts/work/W533'), str(ROOT/'scripts')]
import corpus
import gate
import draws
import replay533
from model import read, write, digest, dumps, pin, utc

OUT = ROOT/'results/work/W551'
D = ROOT/'data/derived'
P = ROOT/'results/work/W533'
CWD = ROOT/'generated/work_W551'
NAMES = 'east1 west1 east2 west2 east3 west3 east4 west4 east5'.split()
LENS = [98,102,117,101,136,123,118,119,113]


def eligibility():
    freeze = read(P/'freeze.json')['pins']
    _,counts,tables = draws.sources()
    assert freeze == gate.freeze_data(counts)
    assert freeze['limit']==180 and freeze['lengths']==LENS
    assert len(freeze['files'])==16 and freeze['key_count']==7424
    grade = read(P/'grade.json')
    assert grade['passed'] is True and grade['credit']==grade['exact']==4
    assert grade['readable_twins']==0 and len(grade['plants'])==4
    assert sorted((r['case'],r['twin']) for r in grade['tickets']) == [
        (i,j) for i in range(4) for j in range(3)]
    for r in grade['tickets']:
        assert 0<r['cpu']<=180 and r['scored']==7424
        i,j = r['case'],r['twin']
        plant = grade['plants'][i]
        assert r['language']==plant['language']==('EN' if i<2 else 'FI')
        assert [b-a for _,a,b in plant['windows']]==LENS
        assert all(k in (range(26,38) if i%2==0 else range(38,51))
                   for k,_,_ in plant['windows'])
        if r['key'] is not None:
            assert r['replayed_bodies']==9
        if not j:
            assert r['correct']==1027 and r['errors']==[] and r['readable']
            assert r['key']==plant['key'] and r['key'] is not None
        else:
            assert r['readable'] is False
            assert 199<=grade['distances'][i][j-1]<=793
    return counts,tables,dict(files=len(freeze['files']),counts=freeze['counts'],
        training={k:dict(types=len(v),tokens=sum(x[-1] for x in v)) for k,v in counts.items()},
        exact=grade['exact'],twins=8,abstentions=sum(r['key'] is None for r in grade['tickets']))


def framing():
    messages = read(D/'messages.json')['messages']
    assert list(messages)==NAMES==corpus.NAMES
    with (D/'trigrams.csv').open(newline='') as f:
        rows = list(csv.DictReader(f))
    assert len(rows)==1036
    pos = 0
    values = []
    for i,name in enumerate(NAMES):
        m = messages[name]
        assert m['engine_id']==i
        tri = corpus.triangles(m['rows'])
        assert tri==m['trigrams'] and len(tri)==LENS[i]+1
        seq = []
        for j,t in enumerate(tri):
            line = rows[pos]
            pos += 1
            assert line['message']==name and int(line['index'])==j
            assert line['type']==t['type'] and int(line['row_pair'])==t['row_pair']
            digits = line['digits_base5']
            assert list(map(int,digits))==t['digits']
            assert int(digits,5)==int(line['value'])==t['value']
            seq.append(t['value'])
        assert seq==m['values']
        values.append(seq)
    chart = sorted({x for b in values for x in b[1:]})
    wire = [[chart.index(x) for x in b[1:]] for b in values]
    assert len(chart)==83 and list(map(len,wire))==LENS
    assert all(b[0]==66 for b in wire)
    assert all(x!=y for b in wire for x,y in zip(b,b[1:]))
    draws.packet_shape(wire)
    return wire,dict(omitted=[b[0] for b in values],lengths=LENS,chart=chart,
        heads=[b[0] for b in wire],adjacent_pairs=1018,doubles=0,wire_sha256=digest(dumps(wire)))


def preflight():
    counts,tables,passed = eligibility()
    wire,frame = framing()
    assert CWD.is_dir()
    pins = {str(f.relative_to(ROOT)):pin(f) for f in [
        P/'freeze.json',P/'grade.json',D/'trigrams.csv',D/'messages.json',
        ROOT/'scripts/corpus.py',Path(__file__).resolve()]}
    return counts,tables,wire,dict(pins=pins,gate=passed,frame=frame)


def main():
    mode, = sys.argv[1:]
    counts,tables,wire,record = preflight()
    if mode=='check':
        print(record)
        return
    if mode=='run':
        assert not any((OUT/f).exists() for f in ['sealed.json','seal.json','verify.json'])
        gate.BULK = CWD
        write(OUT/'spent.json',dict(utc=utc(),record=record))
        t = perf_counter()
        out = gate.ticket(wire,counts)
        elapsed = perf_counter()-t
        write(OUT/'sealed.json',out)
        write(OUT/'seal.json',dict(utc=utc(),spent=pin(OUT/'spent.json'),
              output=pin(OUT/'sealed.json'),ticket_wall=elapsed))
        return
    assert mode in ('read','verify')
    seal = read(OUT/'seal.json')
    assert pin(OUT/'spent.json')==seal['spent'] and read(OUT/'spent.json')['record']==record
    assert pin(OUT/'sealed.json')==seal['output']
    out = read(OUT/'sealed.json')
    assert not out.get('cap') and out['cpu']<=180
    if mode=='read':
        print({k:v for k,v in out.items() if k!='offer'})
        offer = out['offer']
        if offer is None:
            print('ABSTAIN')
        else:
            print(offer['key'],offer['scores'],offer['language'])
            for name,b in zip(NAMES,offer['text']):
                print(name,''.join(gate.running.ABC[x] for x in b))
        return
    t = perf_counter()
    keys = replay533.verify(wire,out,tables)
    if out['offer']:
        assert gate.running.emit(out['offer']['text'],out['offer']['key'])==wire
    write(OUT/'verify.json',dict(keys=keys,elapsed=perf_counter()-t,seal=pin(OUT/'seal.json')))


if __name__=='__main__':
    main()
