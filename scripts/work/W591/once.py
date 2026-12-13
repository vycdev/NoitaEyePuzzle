"""One authorized invocation. After sealing, only read and replay are available."""
import csv
import hashlib
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[3]
OLD = ROOT / 'results/work/W574'
OUT = ROOT / 'results/work/W591'
BULK = ROOT / 'generated/work_W591'
SRC = ROOT / 'scripts/work/W574'
MESSAGES = ROOT / 'data/derived/messages.json'
TRIGRAMS = ROOT / 'data/derived/trigrams.csv'
NAMES = 'east1 west1 east2 west2 east3 west3 east4 west4 east5'.split()
FREEZE = 'ed770f125ac2a35e98ae72821aeac1868c0775bdc26e9c4c476c698e9b738783'


def pin(p):
    raw = p.read_bytes()
    return dict(size=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def load(p):
    return json.loads(p.read_bytes())


def check():
    f = OLD / 'freeze.json'
    assert pin(f)['sha256'] == FREEZE
    assert pin(f) == load(OLD / 'start.json')['freeze']
    pins = load(f)['pins']
    assert sys.version == pins['python'] and __debug__
    for path, expected in pins['files'].items():
        assert pin(ROOT / path) == expected, path
    sys.path.insert(0, str(SRC))
    import gate
    books, counts, replay = gate.sources()
    assert gate.freeze_data(counts) == pins
    assert list(gate.running.PALETTES.items()) == [('EN',26), ('FI',29)]
    assert gate.running.PAIRS == [(a,b) for a in range(1,9) for b in range(1,9)]
    assert gate.running.LIMIT == 180
    receipt = dict(freeze=pin(f), files=len(pins['files']), python=sys.version,
                   counts=pins['counts'], training={lang:dict(types=len(rows),
                   tokens=sum(r[-1] for r in rows)) for lang,rows in counts.items()})
    return gate,counts,replay,receipt


def physical():
    panels = load(MESSAGES)['messages']
    assert set(panels) == set(NAMES)
    raw = [panels[name]['values'] for name in NAMES]
    alphabet = sorted({v for row in raw for v in row[1:]})
    wire = [[alphabet.index(v) for v in row[1:]] for row in raw]
    # Build an independent list of physical positions and verify the CSV in order.
    locs, digits = [], []
    with TRIGRAMS.open(encoding='utf-8-sig', newline='') as stream:
        reader = csv.DictReader(stream)
        for name, expected in zip(NAMES,raw):
            panel = panels[name]
            rows = panel['rows']
            cells = {(g['row'],g['col']):g['orientation'] for g in panel['glyphs']}
            assert cells == {(i,j):v for i,row in enumerate(rows) for j,v in enumerate(row)}
            assert len(rows)%2 == 0 and len(cells)==len(panel['glyphs'])
            used, positions, values = set(), [], []
            for i in range(0,len(rows),2):
                for j in range(0,max(map(len,rows[i:i+2])),3):
                    for tag, triple in [
                        ('up', ((i,j),(i,j+1),(i+1,j))),
                        ('down', ((i+1,j+2),(i+1,j+1),(i,j+2)))]:
                        if not any(k in cells for k in triple):
                            continue
                        assert used.isdisjoint(triple)
                        used.update(triple)
                        s = ''.join(str(cells[k]) for k in triple)
                        v = int(s,5)
                        assert next(reader) == dict(message=name,index=str(len(values)),
                            row_pair=str(i//2),type=tag,digits_base5=s,value=str(v))
                        positions.append(triple)
                        values.append(v)
            assert used == cells.keys() and values == expected
            locs.append(positions)
            digits.append(cells)
        assert next(reader,None) is None
    return wire,alphabet,[row[0] for row in raw],locs,digits


def sealed(gate):
    seal = load(OUT/'seal.json')
    assert seal['start'] == pin(OUT/'start.json')
    assert seal['output'] == pin(OUT/'sealed.json')
    return load(OUT/'sealed.json')


def main(mode):
    gate,counts,replay,pre = check()
    if mode == 'check':
        print(pre)
        return
    if mode == 'read':
        out = sealed(gate)
        print({k:v for k,v in out.items() if k != 'offer'})
        if out['offer']:
            offer = out['offer']
            print(offer['key'],offer['language'],offer['scores'])
            for name,row in zip(NAMES,offer['text']):
                print(name,''.join(gate.running.ABC[v] for v in row))
        else:
            print('No selection')
        return
    assert mode in ('once','replay')
    wire,alphabet,heads,locs,digits = physical()
    gate.packet_shape(wire)
    record = dict(preflight=pre, messages=pin(MESSAGES), trigrams=pin(TRIGRAMS),
                  wire=gate.digest(gate.dumps(wire)),alphabet=alphabet,heads=heads,
                  lengths=list(map(len,wire)))
    if mode == 'once':
        assert not any((OUT/p).exists() for p in ['start.json','sealed.json','seal.json'])
        gate.BULK = BULK
        gate.write(OUT/'start.json',dict(utc=gate.utc(),inputs=record,
                                        driver=pin(Path(__file__))))
        result = gate.ticket(wire,counts)
        gate.write(OUT/'sealed.json',result)
        gate.write(OUT/'seal.json',dict(utc=gate.utc(),start=pin(OUT/'start.json'),
                                        output=pin(OUT/'sealed.json')))
        print('Sealed')
        return
    assert load(OUT/'start.json')['inputs'] == record
    out = sealed(gate)
    from physical_replay import verify
    receipt = verify(gate,wire,alphabet,heads,locs,digits,out,replay)
    gate.write(OUT/'replay.json',dict(utc=gate.utc(),seal=pin(OUT/'seal.json'),**receipt))
    print(receipt)


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Assertions required')
    main(sys.argv[1])
