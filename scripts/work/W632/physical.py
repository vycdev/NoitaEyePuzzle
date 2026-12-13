"""Reconstruct triangles by assigning each eye to a slot, then check sealed text."""
import json
from pathlib import Path

PATH = Path(__file__).resolve().parents[3]/'data/derived/messages.json'


def rebuild():
    data = json.loads(PATH.read_bytes())['messages']
    packets = []
    raw = []
    for i in range(9):
        name = ('west' if i%2 else 'east')+str(1+i//2)
        m = data[name]
        groups = {}
        coords = {}
        for eye in m['glyphs']:
            r,c,v = eye['row'],eye['col'],eye['orientation']
            assert eye['x2']==2*c+r%2 and v in range(5) and (r,c) not in coords
            coords[r,c] = v
            block,d = divmod(c,3)
            slot = ((0,1,5),(2,4,3))[r%2][d]
            k = (r//2,2*block+slot//3)
            group = groups.setdefault(k,[None]*3)
            assert group[slot%3] is None
            group[slot%3] = v
        assert coords=={(r,c):v for r,row in enumerate(m['rows']) for c,v in enumerate(row)}
        triples = [groups[k] for k in sorted(groups)]
        packets.append(triples)
        raw.append([int(''.join(map(str,g)),5) for g in triples])
    chart = [x for x in range(125) if any(x in r[1:] for r in raw)]
    assert len(chart)==83
    ranks = [[sum(y<x for y in chart) for x in r[1:]] for r in raw]
    return ranks,chart,packets


def check_row(wire,plain,key):
    a,b,h = key
    assert plain[0]==h and wire[0]==66 and len(plain)==len(wire)
    prev = 0
    encrypted = [66]
    for t,x in enumerate(plain[1:],1):
        pool = list(range(83))
        pool.pop(encrypted[-1])
        k = (a*prev+b)%40
        unit = 2*k+1+2*(k>=20)  # odd numbers with 41 skipped
        rank = pool.index(wire[t])
        assert [j for j in range(82) if (unit*j+17*t-rank)%82==0]==[x]
        encrypted.append(pool[(unit*x+17*t)%82])
        prev = x
    assert encrypted==wire
    return encrypted


def replay(wire,chart,packets,text,key):
    rows = []
    for w,g,p in zip(wire,packets,text):
        r = check_row(w,p,key)
        restored = [g[0]]  # external, not predicted
        for sign in r:
            v = chart[sign]
            restored.append([v//25,v//5%5,v%5])
        assert restored==g
        rows.append(dict(external=int(''.join(map(str,g[0])),5),body=len(w),
                    outside29=sum(x>=29 for x in p),outside26=sum(x>=26 for x in p),
                    penalty29=sum(max(p[j:j+4])>=29 for j in range(len(p)-3))))
    assert len(rows)==9 and sum(r['body'] for r in rows)==1027
    return dict(key=key,rows=rows)


if __name__=='__main__':
    import sys
    sys.path.insert(0,str(PATH.parents[2]/'scripts/work/W614'))
    import replay614
    for a in range(1,9):
        for b in range(8):
            key = a,b,28
            p = [28]+list(range(82))+[41]*42+[0]*9+[81]*3
            w = replay614.forward([p],key)[0]
            check_row(w,p,key)
            for t in (1,42,82,135):
                corrupt = w.copy()
                corrupt[t] = next(v for v in range(83) if v not in w[t-1:t+2])
                try:
                    check_row(corrupt,p,key)
                except AssertionError:
                    continue
                raise RuntimeError('missed corruption')
    print('64 round trips, 256 corruptions rejected')
