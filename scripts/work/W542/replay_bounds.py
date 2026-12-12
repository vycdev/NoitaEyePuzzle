"""One assignment at a time via physically turning a board of wire indices."""
import itertools
import json
import time

from grille import OUT, NAMES, packet
from envelope import envelope


def boards():
    grid = [tuple(range(i,i+6)) for i in range(0,36,6)]
    turns = []
    for _ in range(4):
        turns.append(sum(grid,()))
        grid = list(zip(*grid[::-1]))
    orbits = sorted(set(tuple(sorted(o)) for o in zip(*turns)))
    assert len(orbits)==9
    for holes in itertools.product(*orbits):
        a,b,c,d = [bytes(sorted(turn[x] for x in holes)) for turn in turns]
        yield a+b+c+d
        yield a+d+c+b


def replay():
    start = time.perf_counter()
    saved = json.loads((OUT/'bounds.json').read_text())['panels']
    checks = []
    for name,row in zip(NAMES,packet()[2]):
        # Translate wire ranks using the eight intervals directly, without subtraction.
        key = [10,0,11,4,21,0,11,0]
        flags = bytes(49 if key[i%8]<=x<=key[i%8]+29 else 48 for i,x in enumerate(row))
        data = saved[name]
        for j in range(0,len(row),36):
            checks.append((flags[j:j+36],data['local'][j//36]))
        assert data['grille']==max([v[2] for v in data['local']] +
                    [v[1]+w[0] for v,w in zip(data['local'],data['local'][1:])])
        assert all(g<n for g,n in zip(data['good'],data['sizes']))
        assert data['arbitrary']==max(a+b for a,b in zip(data['good'],data['good'][1:]))
    for mask in [b'101100101',b'0'*36,b'1'*36,b'100101'*6,b'1110111101110101111010101']:
        checks.append((mask,list(envelope([v==49 for v in mask]))))
    routes = list(boards())
    assert len(routes)==524288
    for mask,expected in checks:
        tr = mask.ljust(256,b'X')
        pre = suf = peak = 0
        for perm in routes:
            word = perm.translate(tr,b'').replace(b'X',b'')
            pre = max(pre,len(word)-len(word.lstrip(b'1')))
            suf = max(suf,len(word)-len(word.rstrip(b'1')))
            peak = max(peak,len(max(word.split(b'0'),key=len)))
        assert [pre,suf,peak]==expected,(mask,expected,pre,suf,peak)
    summary = dict(masks=len(checks),routes=len(routes),seconds=time.perf_counter()-start)
    print(summary)
    (OUT/'replay_bounds.json').write_text(json.dumps(summary)+'\n')


if __name__=='__main__':
    replay()
