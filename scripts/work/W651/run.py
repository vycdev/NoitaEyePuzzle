"""One-use ticket. Run from repository root with python3 -IB."""
import csv
import json
from pathlib import Path
import subprocess
import sys

ROOT = Path.cwd()
W = ROOT/'scripts/work/W638'
R = ROOT/'results/work/W638'
OUT = ROOT/'results/work/W651'
TMP = ROOT/'generated/work_W651'
NOTE = ROOT/'notes/work/WORK_W651.md'
sys.path.insert(0,str(W))
import gate
from model import pin, read, write, dumps, digest, utc, packet_shape
import corpus


def preflight():
    assert __debug__
    ref = pin(R/'freeze.json')
    assert ref == read(R/'start.json')['freeze']
    assert ref['sha256']=='e30d9d578cacb69e62ddb01852da02c459121dc4db194b6fb56d843626482d8a'
    pins = read(R/'freeze.json')['pins']
    assert len(pins['files'])==17
    for p,spec in pins['files'].items():
        assert pin(ROOT/p)==spec, p
    books,counts,tables = gate.sources()
    assert gate.freeze_data(counts)==pins
    return counts,tables,dict(freeze=ref,files_checked=len(pins['files']),
        counts=pins['counts'],training={k:sum(r[-1] for r in v) for k,v in counts.items()},
        protocol=pin(R/'protocol.md'),utc=utc())


def frame():
    csv_path = ROOT/'data/derived/trigrams.csv'
    with csv_path.open() as f:
        rows = list(csv.DictReader(f))
    doc = corpus.load()
    names = [s+str(i//2+1) for i,s in enumerate(['east','west']*4+['east'])]
    assert names == corpus.NAMES and set(doc)==set(names)
    bodies = []
    offset = 0
    for i,name in enumerate(names):
        m = doc[name]
        assert m['engine_id']==i
        tri = corpus.triangles(m['rows'])
        assert tri == m['trigrams']
        assert [x['value'] for x in tri]==m['values']
        for t in tri:
            r = rows[offset]
            offset += 1
            assert (r['message'],int(r['index']),int(r['row_pair']),r['type'],
                    r['digits_base5'],int(r['value'])) == (name,t['index'],t['row_pair'],
                    t['type'],''.join(map(str,t['digits'])),t['value'])
        bodies.append(m['values'][1:])
    assert offset==len(rows)==1036
    chart = sorted(set(sum(bodies,[])))
    wire = [[chart.index(v) for v in b] for b in bodies]
    packet_shape(wire)
    return wire,dict(chart=chart,wire=digest(dumps(wire)),csv=pin(csv_path),
                     json=pin(ROOT/'data/derived/messages.json'),corpus=pin(ROOT/'scripts/corpus.py'))


if __name__=='__main__':
    assert sys.argv[1:]==['once'] and not (OUT/'before.json').exists()
    counts,_,checks = preflight()
    write(OUT/'before.json',dict(checks=checks,plan=NOTE.read_text(),driver=pin(Path(__file__))))
    wire,meta = frame()
    sys.path.insert(0,str(Path(__file__).resolve().parent))
    from physical import reconstruct
    assert reconstruct()==wire
    data = dumps(dict(wire=wire,counts=counts))
    write(OUT/'ticket.json',dict(frame=meta,input_sha=digest(data),utc=utc()))
    raw = subprocess.check_output([sys.executable,'-I','-B',str(W/'running.py')],input=data,cwd=TMP)
    with (OUT/'sealed.json').open('xb') as f:
        f.write(raw)
    write(OUT/'seal.json',dict(utc=utc(),sealed=pin(OUT/'sealed.json')))
