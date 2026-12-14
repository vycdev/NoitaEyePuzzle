"""Nonlinear truth table and two-tag clock tests, including tiny oracles."""
from collections import Counter
import ctypes as C
from itertools import product
from random import Random
from time import perf_counter,process_time

import controls
import frames
import run

LIB = C.CDLL(str(frames.ROOT/'generated/work_W713/logic.dylib'))
INT = C.POINTER(C.c_int)
LIB.search.argtypes = [C.c_int]*6+[INT,INT,INT]
LIB.search.restype = C.c_int


def solve(y,q,b,s,m=82,witness=None,cap=5_000_000):
    data = [(t-s,r[t],r[t-1],r[t-2]) for r in y for t in range(s,len(r))]
    v = (C.c_int*(len(data)*4))(*(x for e in data for x in e))
    out = (C.c_int*4)()
    fixed = (C.c_int*m)(*witness) if witness is not None else None
    status = LIB.search(m,q,max(map(len,y))-s,b,cap,len(data),v,fixed,out)
    return dict(status=['no','yes','UNKNOWN'][status],
                nodes=out[0],leaves=out[1],replayed=out[2],depth=out[3])


def brute(y,q,b,s,m):
    groups = [[(r[t],r[t-1],r[t-2]) for r in y if len(r)>t] for t in range(s,max(map(len,y)))]
    for tag in product(range(q),repeat=m):
        if max(map(tag.count,range(q)))-min(map(tag.count,range(q)))>1:
            continue
        if q==3:
            if all(len({tag[c] for c,x,z in g})<=2 for g in groups):
                return True
        else:
            for h in product(range(q),repeat=m):
                if all(len({tag[c] ^ int(h[x]==1 and h[z]==b) for c,x,z in g})==1 for g in groups):
                    return True
    return False


def tiny():
    rng = Random(713)
    stats = Counter()
    for q,b in ((2,0),(2,1),(3,0)):
        for i in range(60):
            m = (4+2*(i%2)) if q==2 else (4+3*(i%2))
            y = [[rng.randrange(m) for _ in range(rng.randint(6,13))] for j in range(2+i%8)]
            s = 2+(i%3)
            flag = brute(y,q,b,s,m)
            z = solve(y,q,b,s,m)
            assert z['status']==('yes' if flag else 'no')
            stats[str(q)+'_'+str(b)+'_'+z['status']] += 1
            stats['leaves'] += z['replayed']
    return stats


def plants():
    rng = Random(713)
    bases = frames.decks()
    books = controls.load()
    stats = Counter()
    for name,f,u in frames.MACHINES:
        for q,b,lang in [(2,r,l) for r in (0,1) for l in ('EN','FI')]+[(3,0,'EN')]:
            x,_,h = controls.draw(books,rng,f,q,lang)
            n = max(map(len,x))
            k = [rng.randrange(q) for _ in range(n)]
            def choice(r,t):
                if q==2:
                    return int(h[r[t-1]]==1 and h[r[t-2]]==b)
                return int(h[r[t-1]]==h[r[t-2]])
            tags = [[(k[t]+(choice(r,t) if t>=2 else 0))%q for t in range(len(r))] for r in x]
            table,y = controls.table_and_ranks(rng,x,tags,q)
            controls.roundtrip(bases[name],f,u,y,table,x)
            if q==2:
                witness = [h[c] for c,t in table]
            else:
                extra = Counter(t for c,t in table).most_common(1)[0][0]
                witness = [(t-extra)%3 for c,t in table]
            assert solve(y,q,b,2,witness=witness)['status']=='yes'
            stats[f'{q}_{b}_{lang}'] += 1
            stats['characters'] += sum(map(len,x))
    return stats


def main():
    before,wall = process_time(),perf_counter()
    stats = dict(tiny=tiny(),plants=plants())
    print(stats,flush=True)
    msgs = frames.inputs()
    bases = frames.decks()
    rows = {}
    for name,f,u in frames.MACHINES:
        y,bad = frames.packet(bases[name],f,u,msgs)
        assert not bad
        for q,b,s in ((3,0,2),(3,0,22 if f=='F2' else 24),(2,1,2),(2,0,2)):
            if process_time()-before>890:
                return
            label = run.key((name,f,u))+f'_{q}_{b}_{s}'
            result = solve(y,q,b,s)
            rows[label] = result
            print(label,result,round(process_time()-before,3),flush=True)
            frames.save('logic.json',dict(controls=stats,cells=rows,seconds=round(perf_counter()-wall,3),
                         cpu=round(process_time()-before,3)))


if __name__=='__main__':
    main()
