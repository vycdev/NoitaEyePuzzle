"""One binary feature selecting the treatment of an independent feature."""
from collections import Counter
import ctypes as C
from itertools import product
from random import Random
from time import process_time,perf_counter
import sys
import controls
import frames
import run

LIB = C.CDLL(str(frames.ROOT/'generated/work_W713/selector.dylib'))
INT = C.POINTER(C.c_int)
LIB.check.argtypes = [C.c_int]*5+[C.c_double,C.c_int,INT,INT,C.c_int,C.POINTER(C.c_uint64)]
LIB.check.restype = C.c_int
SMALL = [(2,0,1),(3,0,1),(3,0,2),(3,1,1),(3,1,2)]
TABLE = [(q,2,lag) for q in (2,3) for lag in (1,2)]


def solve(y,q,law,lag,deadline,m=82,fixed=None):
    raw = [(t-2,r[t],r[t-lag],r[t-3+lag]) for r in y for t in range(2,len(r))]
    data = (C.c_int*(len(raw)*4))(*(x for e in raw for x in e))
    p = (C.c_int*m)(*fixed) if fixed is not None else None
    wall = process_time()
    both = []
    for audit in range(2):
        out = (C.c_uint64*4)()
        status = LIB.check(m,q,max(map(len,y))-2,law,5_000_000,deadline-process_time(),
                           len(raw),data,p,audit,out)
        both.append([status,*out])
        if status<0:
            return dict(status='cap',attempts=both,cpu=round(process_time()-wall,3))
    assert both[0]==both[1],both
    z,nodes,closed,depth,digest = both[0]
    return dict(status='no' if z else 'open',nodes=nodes,closed=closed,depth=depth,
                digest=str(digest),cpu=round(process_time()-wall,4))


def effect(h,p,i,j,law,m):
    if law==2:
        return h[m*p[i]+j]
    return (p[i] if law==0 else (-1)**p[i])*h[j]


def brute(y,q,law,lag,m):
    # Directly enumerate every selector and every table, infer the
    # clock from each T. Prune criterion checked even for unbalanced T.
    events = [(t,r[t],r[t-lag],r[t-3+lag]) for t in range(2,max(map(len,y)))
              for r in y if t<len(r)]
    assignments = list(product(range(q),repeat=m))
    for p in product(range(2),repeat=m):
        needed = sorted(set((m*p[i] if law==2 else 0)+j for t,c,i,j in events))
        allowed = set()
        for vals in product(range(q),repeat=len(needed)):
            h = [0]*(2*m)
            for i,v in zip(needed,vals):
                h[i] = v
            offsets = [(t,c,effect(h,p,i,j,law,m)) for t,c,i,j in events]
            for tag in assignments:
                key = {}
                good = True
                for t,c,x in offsets:
                    v = (tag[c]-x)%q
                    if v!=key.setdefault(t,v):
                        good = False
                        break
                if good:
                    allowed.add(tag)
        if max(Counter(zip(*allowed)).values())<=(m+q-1)//q:
            return 'open'
    return 'no'


def tiny(menu,deadline):
    rng = Random(713)
    count = Counter()
    for spec in menu:
        for i in range(14):
            m = 3 if spec[0]==3 else 4
            y = [[rng.randrange(m) for _ in range(4+i%6)] for _ in range(2+i%4)]
            if i%7==0:
                y[1:] = [y[0][:] for _ in y[1:]]
            expected = brute(y,*spec,m)
            actual = solve(y,*spec,deadline,m)
            assert actual['status']==expected,(spec,y,expected,actual)
            count[expected] += 1
    return count


def plants(menu,deadline):
    rng = Random(713)
    bases = frames.decks()
    books = controls.load()
    stats = Counter()
    for (name,f,u),(q,law,lag) in product(frames.MACHINES,menu):
        for lang in (['EN'] if q==3 else ['EN','FI']):
            x,_,_ = controls.draw(books,rng,f,q,lang)
            n = max(map(len,x))
            m = 82//q
            p = [rng.randrange(2) for _ in range(m)]
            h = [rng.randrange(q) for _ in range(2*m)]
            k = [rng.randrange(q) for _ in range(n)]
            tags = [[(k[t]+(effect(h,p,r[t-lag],r[t-3+lag],law,m) if t>=2 else 0))%q
                     for t in range(len(r))] for r in x]
            table,y = controls.table_and_ranks(rng,x,tags,q)
            controls.roundtrip(bases[name],f,u,y,table,x)
            selector = [p[c] for c,t in table]
            assert solve(y,q,law,lag,deadline,fixed=selector)['status']=='open'
            stats[lang+str(q)] += 1
            stats['characters'] += sum(map(len,x))
    return stats


def main(name):
    start,wall = process_time(),perf_counter()
    menu = SMALL if name=='small' else TABLE
    deadline = start+(900 if name=='small' else 1200)
    controls_out = dict(tiny=tiny(menu,deadline),plants=plants(menu,deadline))
    print(controls_out,flush=True)
    records = {}
    bases = frames.decks()
    msgs = frames.inputs()
    for machine in frames.MACHINES:
        b,f,u = machine
        y,bad = frames.packet(bases[b],f,u,msgs)
        assert not bad
        for spec in menu:
            if process_time()>deadline:
                return
            z = solve(y,*spec,deadline)
            key = run.key(machine)+'_'+'_'.join(map(str,spec))
            records[key] = z
            print(key,z,round(process_time()-start,3),flush=True)
            frames.save('selector_'+name+'.json',dict(controls=controls_out,cells=records,
                       cpu=round(process_time()-start,3),seconds=round(perf_counter()-wall,3)))


if __name__=='__main__':
    assert sys.argv[1] in ('small','tables')
    main(sys.argv[1])
