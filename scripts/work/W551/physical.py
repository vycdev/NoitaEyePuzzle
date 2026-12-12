"""Standalone replay of sealed winners only. No imports from any solver."""
import csv
import hashlib
import json
import sys
import time
from collections import defaultdict, deque
from pathlib import Path

if not __debug__:
    raise RuntimeError("Assertions required")
ROOT = Path(__file__).resolve().parents[3]
OUT = ROOT/'results/work/W551'
DATA = ROOT/'data/derived'
LABELS = 'E1 W1 E2 W2 E3 W3 E4 W4 E5'.split()
LENS = (98,102,117,101,136,123,118,119,113)


def sha(data):
    return hashlib.sha256(data).hexdigest()


def load(path, expected=None):
    raw = path.read_bytes()
    if expected:
        assert expected==dict(size=len(raw),sha256=sha(raw))
    return json.loads(raw)


def physical():
    # Place individual glyphs into triangle digit slots by row and column residues.
    # Each entry gives triangle within the six eyes and base-five exponent.
    slots = (((0,2),(0,1),(1,0)), ((0,0),(1,1),(1,2)))
    msgs = load(DATA/'messages.json')['messages']
    check = {}
    with (DATA/'trigrams.csv').open() as f:
        for name,i,p,d,s,v in list(csv.reader(f))[1:]:
            assert (name,int(i)) not in check
            check[name,int(i)] = (int(p),d,s,int(v))
    raw = []
    for label,length in zip(LABELS,LENS):
        name = ('east' if label.startswith('E') else 'west')+label[1]
        m = msgs[name]
        cells = defaultdict(dict)
        for g in m['glyphs']:
            pair,r = divmod(g['row'],2)
            block,c = divmod(g['col'],3)
            assert g['x2']==2*g['col']+r
            side,power = slots[r][c]
            a = cells[pair,2*block+side]
            assert power not in a and g['orientation'] in range(5)
            a[power] = g['orientation']
        assert len(cells)==length+1
        seq = []
        for i,((p,j),a) in enumerate(sorted(cells.items())):
            assert sorted(a)==[0,1,2]
            s = ''.join(str(a[e]) for e in (2,1,0))
            value = sum(x*5**e for e,x in a.items())
            assert check.pop((name,i))==(p,('up','down')[j%2],s,value)
            seq.append(value)
        raw.append(seq)
    assert not check
    chart = sorted(set(x for row in raw for x in row[1:]))
    assert chart==list(range(83))
    bodies = [b[1:] for b in raw]
    assert all(b[0]==66 and all(a!=z for a,z in zip(b,b[1:])) for b in bodies)
    return raw,bodies,sha((json.dumps(bodies,separators=(',',':'))+'\n').encode())


def restore(b,u,v,h):
    # Explicitly rotate the deleted list into pre-clock order before looking up z.
    n = len(b)-1
    bits,halves = [None]*n,[None]*n
    for t in range(1,len(b)):
        ring = deque(range(83))
        ring.remove(b[t-1])
        ring.rotate(-17*t)
        q,r = divmod(ring.index(b[t]),2)
        i,j = (t-u-1)%n,(t-v-1)%n
        assert bits[i] is halves[j] is None
        bits[i],halves[j] = r,q
    return [h]+[q*2+r for q,r in zip(halves,bits)]


def send(text,u,v,h):
    assert text[0]==h and all(0<=x<82 for x in text)
    # Distribute source components to two clocks, then use a moving cursor.
    n = len(text)-1
    contributions = [[] for _ in range(n)]
    for k,x in enumerate(text[1:]):
        contributions[(k+u)%n].append(x%2)
        contributions[(k+v)%n].append(x-x%2)
    result = [66]
    clock = 0
    for pair in contributions:
        assert len(pair)==2
        clock += 17
        if clock>=82:
            clock -= 82
        pool = list(range(83))
        del pool[result[-1]]
        result.append(pool[(sum(pair)+clock)%len(pool)])
    return result


def main():
    start = time.perf_counter()
    raw,wire,fingerprint = physical()
    if sys.argv[1:] == ['check']:
        print('Physical wire',fingerprint)
        return
    assert sys.argv[1:]==['audit']
    seal = load(OUT/'seal.json')
    spent = load(OUT/'spent.json',seal['spent'])
    frame = spent['record']['frame']
    assert fingerprint==frame['wire_sha256'] and [b[0] for b in raw]==frame['omitted']
    out = load(OUT/'sealed.json',seal['output'])
    assert out['winners'] and not out.get('cap')
    fingerprints = set()
    for (u,v),h in out['winners']:
        assert 0<=u<=15 and 0<=v<=15 and 0<=h<=28
        text = [restore(b,u,v,h) for b in wire]
        if out['offer'] is not None:
            assert text==out['offer']['text']
        fingerprints.add(tuple(map(bytes,text)))
        for b,source in zip(text,raw):
            assert [source[0]]+send(b,u,v,h)==source
    assert len(fingerprints)==out['distinct']
    assert (out['offer'] is None)==(len(fingerprints)>1)
    report = dict(wire=fingerprint,triangles=sum(map(len,raw)),winners=len(out['winners']),
                  distinct=len(fingerprints),per_key=dict(heads=9,transitions=1018),
                  seconds=time.perf_counter()-start)
    with (OUT/'physical.json').open('x') as f:
        print(json.dumps(report),file=f)
    print(report)


if __name__=='__main__':
    main()
