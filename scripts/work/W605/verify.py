"""Read-only cross-checks on compact receipts, independent of trial imports."""
import json, time, itertools
from pathlib import Path
from collections import Counter

root = Path('results/work/W605')


def get(name):
    return json.loads((root/(name+'.json')).read_text())


def main():
    start = time.perf_counter()
    a = 'ABCDEFGHIJKLMNOPQRSTUVWXYZÅÄÖ '
    a += ''.join(chr(i) for i in range(33,112) if not 65<=i<=90)
    assert len(set(a))==len(a)==83
    meta = get('receipt')
    actual = get('actual')
    msg = json.loads(Path('data/derived/messages.json').read_text())['messages']
    panels = []
    for name in 'east1 west1 east2 west2 east3 west3 east4 west4 east5'.split():
        rows = msg[name]['rows']
        wire = []
        for u,l in zip(rows[::2],rows[1::2]):
            while u or l:
                wire.append(25*u[0]+5*u[1]+l[0])
                if len(l)>1:
                    wire.append(25*l[2]+5*l[1]+u[2])
                u,l = u[3:],l[3:]
        panels.append(wire)
    assert [r[0] for r in panels]==meta['frame']
    assert meta['chart']==sorted({x for p in panels for x in p[1:]})==list(range(83))
    assert len(set(tuple(row[-1]) for row in actual))==16
    for j,(word,d,s,h) in enumerate(meta['menu']):
        for p,row in zip(panels,actual[j][-1]):
            w = word[::d]
            cursor = 0
            assert len(p)==len(row)+2 and p[1]==66
            for t,c in enumerate(row):
                x = a.index(c)
                y = p[t+2]
                assert (y-t-x)%83==(s*(1+a.index(w[cursor%len(w)])))%83
                cursor += 1+(x if h=='x' else y)
    for lang,j,low,high,total,peak,rejoins in meta['controls']:
        records = get(lang+('%02d'%j))
        visits = Counter()
        changes,joined = [],0
        for (path,effects),p in zip(records,panels):
            assert len(path)==len(effects)+1==len(p)-1 and path[0]==0
            visits.update(path[:-1])
            for t,(mask,join) in enumerate(effects):
                val = int(mask,16)
                assert val%2 and t+val.bit_length()<=(join or len(effects))<=len(effects)
                joined += join is not None
                changes.append(bin(val).count('1'))
        assert set(visits)==set(range(len(meta['menu'][j][0])))
        assert [min(visits.values()),max(visits.values()),sum(changes),max(changes),joined]==[low,high,total,peak,rejoins]
    for c,o in zip(get('chart'),get('origins')):
        assert all(0<=v<=u for u,v in zip(c,o))
    assert len(get('origins'))==len(get('chart'))==83
    for k in ('N','P23'):
        rows,best = get('returns')[k]
        assert len(rows)==199 and all(len(row)==16 for row in rows)
        for i in (0,2):
            assert max((v[i],-r,-j) for r,row in enumerate(rows,1)
                       for j,v in enumerate(row))==tuple(x*y for x,y in zip(best[str(i)],[1,-1,-1]))
    sizes = [p.stat().st_size for p in root.iterdir()]
    assert max(sizes)<2**20 and sum(sizes)<5*2**20
    print(len(sizes),max(sizes),sum(sizes),time.perf_counter()-start)


if __name__=='__main__':
    main()
