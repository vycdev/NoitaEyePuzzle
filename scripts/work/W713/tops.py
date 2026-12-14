"""Common-top conjugacy and all-top U0 certificates."""
from collections import Counter
import itertools
from random import Random
from time import perf_counter,process_time

import abelian
import controls
import frames
import lags
import field


def control_rows():
    # Replay the full plant RNG stream and substitute the known letter
    # effects directly into the otherwise unmodified integer equations.
    rng = Random(713)
    books = controls.load()
    checks = Counter()
    for (name,f,u),L,q in itertools.product(frames.MACHINES,(2,6,9),(2,3)):
        for lang in (['EN'] if q==3 else ['EN','FI']):
            x,_,_ = controls.draw(books,rng,f,q,lang)
            h = [[rng.randrange(q) for _ in range(82//q)] for _ in range(L)]
            k = [rng.randrange(q) for _ in range(max(map(len,x)))]
            offsets = [rng.randrange(q) for _ in x]
            tags = [[rng.randrange(q) if t<L else
                     (k[t]+offsets[i]+sum(h[d][r[t-1-d]] for d in range(L)))%q
                     for t in range(len(r))] for i,r in enumerate(x)]
            table,y = controls.table_and_ranks(rng,x,tags,q)
            v = [tag-table[0][1] for c,tag in table[1:]]
            assert any(v)
            for hj in h:
                v.extend(hj[table[0][0]]-hj[c] for c,tag in table[1:])
            support = [i for i,z in enumerate(v) if z]
            for s in (L,22 if f=='F2' else 24):
                rows = abelian.build(y,L,s)
                for r in rows.values():
                    assert sum(r[j]*v[j] for j in support)%q==0
                checks['rows'] += len(rows)
                checks['tag_vectors'] += 1
    return checks


def main():
    start,cpu = perf_counter(),process_time()
    checks = control_rows()
    msgs = frames.inputs()
    rng = Random(713)
    result = {}
    print(checks,flush=True)
    for top in range(83):
        d = [top]+[c for c in range(83) if c!=top]
        y,bad = frames.packet(d,'F3',0,msgs)
        tail = d[1:]
        rng.shuffle(tail)
        y2,bad2 = frames.packet([top]+tail,'F3',0,msgs)
        assert bad==bad2 and y==[[d.index(tail[j])-1 for j in z] for z in y2]
        if bad:
            result[top] = dict(forbidden=bad)
        else:
            trials = []
            for L in range(8,1,-1):
                if process_time()-cpu>710:
                    break
                data = abelian.build(y,L,L)
                proof = abelian.certificate(data,y,L,L,rng,cpu+710)
                trials.append(proof)
                if proof['gcd']==1:
                    break
            result[top] = dict(trials=trials)
        if top%5==2 or top==82:
            stats = Counter('bad' if 'forbidden' in r else
                            next((str(t['L']) for t in r['trials'] if t['gcd']==1),'UNKNOWN')
                            for r in result.values())
            print(top,stats,round(process_time()-cpu,2),flush=True)
            frames.save('tops.json',dict(tests=checks,tops=result,summary=stats,
                       seconds=round(perf_counter()-start,3),cpu=round(process_time()-cpu,3)))


if __name__=='__main__':
    main()
