"""Known schedule constraints, with physical cross-checks (W676)."""
from itertools import product, permutations
from time import perf_counter
import json
from random import Random
from collections import Counter
from programs import SEED, MOD, draw_source, ROOT, OUT
from replay import advance, csv_rows, slots
from reserve import online, bounds, simulate
from noita_native_rng import seed_state, NativeRng

ORIGINS = ['common','serial','deal','skip','world0','worldS']
ADD = ['none','label','slot','time']


def tight(n, length, messages):
    # Synthetic enumeration only. Do not retain schedules or decks.
    wires = [w for w in product(range(n),repeat=length)
             if all(x!=y for x,y in zip(w,w[1:]))]
    predicted = {rows:max(bounds(online(rows,set()))) for rows in product(wires,repeat=messages)}
    reachable = []
    for k in range(1,n):
        outputs = set()
        for perm in permutations(range(n)):
            for draws in product(range(n-k),repeat=length-1):
                options = {simulate(perm[:k],perm[k:],draws+(0,),a)
                           for a in product(range(k),repeat=length)}
                outputs.update(product(options,repeat=messages))
        assert outputs == {w for w,v in predicted.items() if v<=k}
        reachable.append(len(outputs))
    return dict(n=n,length=length,messages=messages,packets=len(predicted),by_k=reachable)


def timing(row, draw, k):
    # Backward scan of next return times (exact first failing observation).
    need = {}
    again = {}
    failures = []
    for i in reversed(range(len(row))):
        y = row[i]
        j = draw[i]
        if y in need and again.get(j,len(row)) >= need[y]:
            failures.append((need[y],'locked'))
        need[y] = i
        again[j] = i
    seen = set()
    used = set()
    for i,(y,j) in enumerate(zip(row,draw)):
        seen.add(y)
        if len(seen)>k+len(used):
            failures.append((i,'capacity'))
            break
        used.add(j)
    return min(failures,default=(len(row),'ok'))


def physical(row, draw, r):
    # None denotes an unnamed initial reserve card. Empty active positions
    # become available as those initial reserve slots are accessed.
    cells = [None]*r
    assigned = set()
    free = 83-r
    for i,(y,j) in enumerate(zip(row,draw)):
        if y in cells:
            return (i,'locked')
        if y not in assigned:
            if not free:
                return (i,'capacity')
            free -= 1
            assigned.add(y)
        if cells[j] is None:
            free += 1
        cells[j] = y
    return (len(row),'ok')


def controls():
    small = [tight(4,4,2),tight(4,3,3),tight(5,3,2)]
    for ws,x,y,want in [(1,0,0,275022572),(12345,42,-7,1174086813),
                        (123456789,7680,14336,526979861)]:
        assert seed_state(ws,x,y)==want
    rand = Random(67604)
    count = 0
    for r in range(1,83):
        for _ in range(10):
            d = rand.sample(range(83),83)
            draw = [rand.randrange(r) for _ in range(128)]
            k = 83-r
            w = simulate(d[:k],d[k:],draw,[rand.randrange(k) for _ in draw])
            assert timing(w,draw,k) == physical(w,draw,r) == (128,'ok')
            # Mutants force an impossible immediate reuse at a known step.
            bad = list(w)
            i = rand.randint(1,127)
            bad[i] = bad[i-1]
            assert timing(bad,draw,k) == physical(bad,draw,r) == (i,'locked')
            count += 1
    return dict(tiny=small,plants=count,mutants=count)


def rng_rows(wires,start,origin):
    offset = 0
    streams = []
    for m,w in enumerate(wires):
        if origin.startswith('world'):
            world = 0 if origin == 'world0' else SEED
            state = seed_state(world,w[0],m)
            other = NativeRng(world,w[0],m).state
        else:
            steps = dict(common=82,serial=82+offset,deal=9-m,skip=82+w[0])[origin]
            state = SEED*pow(16807,steps,MOD)%MOD
            other = SEED
            for _ in range(steps):
                other = advance(other)
        seq = []
        for _ in w[start:]:
            state = 16807*state%MOD
            other = advance(other)
            assert state == other
            seq.append(state)
        streams.append(seq)
        offset += len(seq)
    return streams


def declarations(wires,start):
    yield 'fifo',None,'time'
    for origin in ORIGINS:
        states = rng_rows(wires,start,origin)
        for style,add in product(['floor','round'], ADD):
            yield '/'.join([origin,style,add]),states,add


def run():
    t0 = perf_counter()
    meta = controls()
    print(meta,flush=True)
    data = json.loads((ROOT/'data/derived/messages.json').read_text())['messages']
    names = ['east1','west1','east2','west2','east3','west3','east4','west4','east5']
    wires = [data[n]['values'] for n in names]
    ref = csv_rows()
    d = draw_source()[0]
    inv = slots()[0]
    assert [d.index(i) for i in range(83)] == inv
    receipts = []
    full = 0
    for start in [1,3]:
        rows = [w[start:] for w in wires]
        for tag,states,add in declarations(wires,start):
            hits = []
            outcomes = Counter()
            for r in range(1,83):
                failures = []
                for m,w in enumerate(rows):
                    idx = []
                    for i,y in enumerate(w):
                        if states is None:
                            b = 0
                        else:
                            z = states[m][i]
                            if '/round/' in tag:
                                b = ((r-1)*z+MOD//2)//MOD
                                assert b == round((z/MOD)*(r-1))
                            else:
                                b = int(r*(z*4.656612875e-10))
                                assert b == -int(r*(float(z)*-4.656612875e-10))
                        bump = 0 if add=='none' else y if add=='label' else inv[y] if add=='slot' else i
                        idx.append((b+bump)%r)
                    outcome = timing(w,idx,83-r)
                    assert outcome == physical(ref[m][start:],idx,r)
                    if outcome[1] != 'ok':
                        failures.append(outcome)
                    full += 1
                if failures:
                    outcomes[min(failures)[1]] += 1
                else:
                    hits.append(r)
            receipts.append(dict(start=start,mode=tag,allowed_reserve=hits,
                                 first_fail=outcomes))
    assert full == 8036*9
    for start in [1,3]:
        for origin in ['fifo']+ORIGINS:
            sub = [v for v in receipts if v['start']==start and v['mode'].split('/')[0]==origin]
            c = Counter(r for v in sub for r in v['allowed_reserve'])
            print(start,origin,len(sub),dict(sorted(c.items())))
    out = dict(controls=meta,rows=full,menu=receipts,seconds=perf_counter()-t0)
    print(out['seconds'])
    (OUT/'schedules.json').write_text(json.dumps(out,indent=2)+'\n')


if __name__ == '__main__':
    run()
