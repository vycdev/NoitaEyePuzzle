"""Minimum number of individual pupil orientations differing from a legal carrier."""
from functools import lru_cache
from itertools import product
from time import perf_counter
import json
from trial import OUT, DIGITS, KEYS, MENU, blocks, panels, route, independent, permutation, TEXTS, CHART


BOXES = ((2,4,4),(3,0,4),(3,1,2))
FREE = (4,4,4)
COST = [[sum(a!=b for a,b in zip(x,y)) for y in DIGITS] for x in DIGITS]


@lru_cache(None)
def closest(old,shift,limits):
    return min((COST[old][y],y) for y in range(83)
               if all(x<=v for x,v in zip(DIGITS[(y-shift)%125],limits)))


def scan(row,s):
    n = len(row)
    shifts = [ord(c)-65 if 'T' in s[3] else 0 for c in KEYS[s[0]][:n]]
    # Each lane contributes one new digit per step. A packed position crossing
    # a lane boundary may remain active until the last column.
    last = [max((3*j+r)%n for r in range(3)) for j in range(n)]
    states = {(FREE,)*n:(0,tuple(row))}
    peak = 1
    for i in range(n):
        positions = [divmod(n*s[2].index(str(d))+i,3) for d in range(3)]
        closing = [j for j in set(j for j,r in positions) if last[j]==i]
        nxt = {}
        for state,(cost,witness) in states.items():
            for box in BOXES:
                limits = list(state)
                for (j,r),bound in zip(positions,box):
                    v = limits[j]
                    limits[j] = v[:r]+(bound,)+v[r+1:]
                charge = cost
                y = list(witness)
                for j in closing:
                    extra,y[j] = closest(row[j],shifts[j],limits[j])
                    charge += extra
                    limits[j] = FREE
                key = tuple(limits)
                if key not in nxt or charge<nxt[key][0]:
                    nxt[key] = (charge,tuple(y))
        states = nxt
        peak = max(peak,len(states))
    (score,y), = states.values()
    assert sum(COST[x][v] for x,v in zip(row,y))==score and max(y)<83
    assert max(independent(y,s,True))<83 and route(independent(y,s,True),s,False)==list(y)
    return score,peak


@lru_cache(None)
def candidates(x,delta):
    return sorted(range(83),key=lambda y:sum(x//p%5!=y//p%5 for p in (25,5,1)))


def verify(row,s,score):
    # Test the strict sublevel set. At a node every clock independently takes
    # its least costly available value. A failed triple must have high <=2,
    # or high 3 and middle 0, or high 3, middle 1 and low <=2.
    idx,shift = permutation(len(row),s)
    domains = [candidates(x,d) for x,d in zip(row,shift)]
    calls = 0
    def visit():
        nonlocal calls
        calls += 1
        y = [opts[0] for opts in domains]
        cost = sum(COST[a][b] for a,b in zip(row,y))
        if cost>=score:
            return
        plain = independent(y,s,True)
        assert max(plain)>=83, 'found a cheaper witness'
        k = plain.index(max(plain))
        for pattern in [(range(3),),((3,),(0,)),((3,),(1,),range(3))]:
            saved = []
            for loc,accept in zip(idx[3*k:3*k+3],pattern):
                j,r = divmod(loc,3)
                original = domains[j]
                saved.append((j,original))
                domains[j] = [v for v in original if (v-shift[j])%125//(25,5,1)[r]%5 in accept]
                if not domains[j]:
                    break
            else:
                visit()
            for j,opts in reversed(saved):
                domains[j] = opts
    visit()
    return calls


def controls():
    checked = 0
    for s in MENU:
        for x in [[82],[0],[75,82],[0,1],[9,75]]:
            score,peak = scan(x,s)
            assert score==min(sum(COST[a][b] for a,b in zip(x,y)) for y in product(range(83),repeat=len(x))
                              if max(independent(y,s,True))<=82)
            verify(x,s,score)
            checked += 1
        for text in TEXTS[:2]:
            # Local supplied-key test uses readable letters from the given prose.
            # Select an admitted one-column example to respect the carrier limit.
            for c in text:
                y = route([CHART.index(c)],s,False)
                if y[0]<83:
                    assert scan(y,s)[0]==0
                    checked += 1
                    break
            else:
                raise AssertionError
    return checked


def main():
    start = perf_counter()
    count = controls()
    rows,sizes = panels()
    lower = json.loads((OUT/'distance.json').read_text())['cases']
    result = {}
    for s in MENU:
        if 'S' not in s[3]:
            continue
        records = []
        for p,(row,spans) in enumerate(zip(rows,sizes)):
            total = calls = peak = 0
            for b in blocks(spans,s):
                score,size = scan(row[b],s)
                total += score
                peak = max(peak,size)
                calls += verify(row[b],s,score)
            assert total>=lower[' '.join(s)][p][0]
            records.append([total,peak,calls])
        result[' '.join(s)] = records
        print(s,sum(t[0] for t in records),max(t[1] for t in records),sum(t[2] for t in records),flush=True)
    seconds = perf_counter()-start
    print(seconds,count)
    (OUT/'pupils.json').write_text(json.dumps(dict(seconds=seconds,controls=count,cases=result))+'\n')


if __name__=='__main__':
    main()
