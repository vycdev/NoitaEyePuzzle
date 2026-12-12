"""Check only already sealed witnesses. No search and no ranking of candidates."""
import time
from check import (HERE, OUT, preflight, read, write, pin, dumps, digest, utc,
                   NAMES, audit, running)


def grid_check(body, plain, order):
    # Reconstruct a ragged physical grid, draining column stacks.
    columns = [[] for _ in range(6)]
    for i,x in enumerate(plain[1:]):
        columns[i%6].append(x)
    trace = []
    emitted = [66]
    clock = 0
    for c in order:
        for r,x in enumerate(columns[c]):
            clock += 17
            if clock >= 82:
                clock -= 82
            deck = list(range(83))
            deck.pop(emitted[-1])
            rank = (x+clock)%82
            emitted.append(deck[rank])
            trace.append([1+c+6*r,clock,rank,emitted[-1]])
    assert body == emitted
    assert [i for i,*_ in trace] == audit.path(len(body),tuple(order))
    return dict(column_lengths=list(map(len,columns)), emissions=len(emitted),
                trace_sha256=digest(dumps(trace)),nonletters=sum(x>=29 for x in plain))


def main():
    start = time.monotonic()
    seal = read(OUT/'seal.json')
    assert seal['outputs'] == pin(OUT/'sealed.json')
    assert seal['started'] == pin(OUT/'started.json')
    launch = read(OUT/'started.json')
    assert launch['preflight'] == pin(OUT/'preflight.json')
    for f,p in launch['scripts'].items():
        assert pin(HERE/f) == p
    _,tables,wire,proof = preflight()
    assert proof == read(OUT/'preflight.json')['checks']
    out = read(OUT/'sealed.json')
    assert not out.get('cap') and out['cpu'] < 180
    assert out['searched'] == out['shortlisted'] == 20880
    seen = set()
    traces = {}
    scores = []
    offer = out['offer']
    assert bool(offer) == (out['distinct']==1)
    for key in out['winners']:
        order,h = key
        restored = audit.invert(wire,key)
        assert audit.forward(restored,key) == wire == running.emit(restored,key)
        grid = [grid_check(b,p,order) for b,p in zip(wire,restored)]
        assert sum(x['nonletters'] for x in grid) == out['minimum']
        label = ''.join(map(str,order))
        assert traces.setdefault(label,grid) == grid
        terms = {l:audit.score(restored,t) for l,t in tables.items()}
        assert out['best'] == max(terms.values())
        scores.append(dict(order=label,h=h,scores=terms))
        seen.add(digest(dumps(restored)))
        if offer:
            assert restored == offer['text'] and offer['scores'] == terms
            assert offer['key'] == out['winners'][0]
            assert offer['language'] == ('EN' if terms['EN']==out['best'] else 'FI')
    assert len(seen) == out['distinct'] > 0
    receipt = dict(utc=utc(),seal=pin(OUT/'seal.json'),traces=traces,scores=scores,
                   distinct=len(seen),offered=bool(offer),wall_seconds=time.monotonic()-start)
    write(OUT/'replay.json',receipt)
    print(out)
    print(traces)
    if offer:
        for name,b in zip(NAMES,offer['text']):
            print(name, '|'+''.join(running.ABC[x] for x in b)+'|')
    else:
        print('Abstention, no selected text.')


if __name__ == '__main__':
    main()
