"""Audit a sealed ticket, without importing or calling the selector to fit E."""
from collections import defaultdict
import json
import time
from ticket import DATA, OUT, SHA, NAMES, digest


def reconstruct(msg):
    # Assign each individual sign to its triangle and base-five place.
    bins = defaultdict(dict)
    seen = set()
    for g in msg['glyphs']:
        r,c,v = g['row'],g['col'],g['orientation']
        assert g['x2']==2*c+r%2 and v in range(5)
        assert (r,c) not in seen and v==msg['rows'][r][c]
        seen.add((r,c))
        down = int(c%3+r%2>=2)
        place = ((2,1,0),(0,1,2))[down][c%3] if r%2==down else 0
        group = bins[r//2, 2*(c//3)+down]
        assert place not in group
        group[place] = v
    assert len(seen)==sum(map(len,msg['rows']))
    assert all(len(g)==3 for g in bins.values())
    return [sum(v*5**p for p,v in bins[k].items()) for k in sorted(bins)]


def transpose(value, swaps):
    for i,j in swaps:
        if value==i:
            value=j
        elif value==j:
            value=i
    return value


def check_path(wire,key,reference):
    a,b,h = key
    assert 0<=h<29
    recovered = []
    for row in wire:
        assert row[0]==66
        swaps = []
        text = [h]
        for t in range(1,len(row)):
            prev,current = row[t-1:t+1]
            assert prev!=current
            slot = sum(i!=prev for i in range(current))
            label = (slot+65*t)%82
            x = transpose(label,swaps)
            text.append(x)
            swaps.append((x,(a*x+b)%82))
        recovered.append(text)
    assert recovered==reference
    emitted = []
    for text in recovered:
        swaps = []
        row = [66]
        for t,x in enumerate(text[1:],1):
            label = transpose(x,reversed(swaps))
            # Rotate the shortened alphabet, then index directly by label.
            alphabet = list(range(83))
            alphabet.remove(row[-1])
            for _ in range(17*t%82):
                alphabet.append(alphabet.pop(0))
            row.append(alphabet[label])
            swaps.append((x,(a*x+b)%82))
        emitted.append(row)
    assert emitted==wire
    return emitted


def audit(gate,counts,replay):
    t = time.process_time()
    start,seal = [json.loads((OUT/n).read_bytes()) for n in ('start.json','seal.json')]
    assert start['freeze']==SHA
    for name,pin in start['inputs'].items():
        assert digest((DATA/name).read_bytes())==pin
    raw = (OUT/'ticket.json').read_bytes()
    assert len(raw)==seal['size'] and digest(raw)==seal['sha256']
    out = json.loads(raw)
    assert not out.get('cap') and out['cpu']<=180
    data = json.loads((DATA/'messages.json').read_bytes())['messages']
    cells = [reconstruct(data[n]) for n in NAMES]
    assert cells==[data[n]['values'] for n in NAMES]
    chart = sorted({v for row in cells for v in row[1:]})
    wire = [[sum(s<v for s in chart) for v in row[1:]] for row in cells]
    assert digest(gate.dumps(wire))==start['wire']
    assert digest(gate.dumps(dict(wire=wire,counts=counts)))==start['request']
    n = gate.audit.verify(wire,out,replay)
    for k in out['winners']:
        ref = gate.audit.invert(wire,k)
        emitted = check_path(wire,k,ref)
        assert gate.audit.forward(ref,k)==wire
        assert [[c[0]]+[chart[i] for i in r] for c,r in zip(cells,emitted)]==cells
        if out['offer']:
            assert ref==out['offer']['text']
    print(dict(seal=seal['sha256'],keys=n,paths=len(out['winners']),
               raw=sum(map(len,cells)),external=[c[0] for c in cells],
               body=sum(map(len,wire)),internal66=sum(r[1:].count(66) for r in wire),
               head_glyph=chart[66],cpu=time.process_time()-t))
    if out['offer']:
        for name,row in zip(NAMES,out['offer']['text']):
            print(name,''.join(gate.running.ABC[i] for i in row))
    else:
        print('ABSTAIN')
