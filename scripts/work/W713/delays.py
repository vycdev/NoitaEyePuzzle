"""Eliminate arbitrarily delayed two-term additive tags by prefix coverage."""
from collections import Counter
from itertools import product
from random import Random
from time import perf_counter,process_time

import controls
import field
import frames
import replay
import run


def blocks(y,d,s,q,m,n):
    r = max(y,key=len)
    # Differences of complete panel residuals at t and s, relative
    # to the same reference panel on both columns.
    def terms(z,t,sg):
        out = [(z[t],sg)]
        for i,k in enumerate(d,1):
            if k<=t:
                out.append((i*m+z[t-k],-sg))
        return out
    initial = [terms(r,s,1)+terms(z,s,-1) for z in y]
    for t in range(s+1,n):
        base = terms(r,t,-1)
        yield [field.packed(terms(z,t,1)+base+start,q) for z,start in zip(y,initial)
               if t<len(z) and z is not r]


def explicit(y,d,s,q,m,n):
    cols = [0]*(len(d)*m)
    keys = [0]*n
    phases = [0]*len(y)
    tags = [0]*m
    j = 0
    for p,r in enumerate(y):
        for t in range(s,min(n,len(r))):
            bit = 1 << (j if q==2 else 3*j)
            keys[t] += bit
            phases[p] += bit
            tags[r[t]] += bit
            for i,k in enumerate(d):
                if t-k>=0:
                    cols[m*i+r[t-k]] += bit
            j += 1
    return replay.kernel(q,m,j,cols+phases+keys,tags)


def largest(rows,q):
    return max(Counter(field.coordinates(rows,q)[1]).values())


def decision(y,d,s,q,n,m=82,first=False):
    snaps = field.projections(blocks(y,d,s,q,m,n),q,m,m*(len(d)+1))
    bound = (m+q-1)//q
    if first:
        idx = next((i for i,(_,r) in enumerate(snaps) if largest(r,q)>bound),None)
    else:
        idx = len(snaps)-1 if largest(snaps[-1][1],q)>bound else None
    size = snaps[idx if idx is not None else -1][0]+s+1 if first and idx is not None else n
    rows = snaps[idx if idx is not None else -1][1]
    direct = explicit(y,d,s,q,m,size)
    replay.compare(direct,rows,None,q)
    max_class = max(Counter(zip(*direct)).values())
    assert max_class==largest(rows,q)
    if first and idx is not None:
        previous = explicit(y,d,s,q,m,size-1)
        assert max(Counter(zip(*previous)).values())<=bound
    return [size if idx is not None else None,len(direct),max_class]


def checks():
    rng = Random(713)
    count = Counter()
    for q in (2,3):
        m = 3
        for d in ((),(1,),(4,),(1,3),(3,7),(4,8)):
            y = [[rng.randrange(m) for _ in range(k)] for k in (8,10,9)]
            n = 10
            s = 2
            accepted = set()
            for v in product(range(q),repeat=m*(len(d)+1)):
                count['trial'] += 1
                residuals = [[(v[r[t]]-sum(v[(i+1)*m+r[t-k]] for i,k in enumerate(d) if k<=t))%q
                              for t in range(s,len(r))] for r in y]
                if all(len({(v-u)%q for v,u in zip(z,residuals[1])})==1 for z in residuals):
                    accepted.add(v[:m])
            z = decision(y,d,s,q,n,m)
            assert q**z[1]==len(accepted) and z[2]==max(Counter(zip(*accepted)).values())
            count['tiny'] += 1
    bases = frames.decks()
    books = controls.load()
    for (name,f,u),d in product(frames.MACHINES,[(2,37),(31,68)]):
        for lang,q in (('EN',2),('FI',2),('EN',3)):
            x,_,_ = controls.draw(books,rng,f,q,lang)
            n = max(map(len,x))
            h = [[rng.randrange(q) for _ in range(82//q)] for _ in d]
            k = [rng.randrange(q) for _ in range(n)]
            o = [rng.randrange(q) for _ in x]
            s = 22 if f=='F2' else 24
            tags = [[(k[t]+o[i]+sum(h[j][r[t-lag]] for j,lag in enumerate(d) if t>=lag))%q
                     for t in range(len(r))] for i,r in enumerate(x)]
            table,y = controls.table_and_ranks(rng,x,tags,q)
            controls.roundtrip(bases[name],f,u,y,table,x)
            v = tuple(t for c,t in table)
            rows = field.projections(blocks(y,d,s,q,82,n),q,82,246)[-1][1]
            assert field.accepts(rows,v,q)
            replay.compare(explicit(y,d,s,q,82,n),rows,v,q)
            count[lang+str(q)] += 1
            count['characters'] += sum(map(len,x))
    return count


def main():
    before,wall = process_time(),perf_counter()
    tests = checks()
    print(tests,flush=True)
    data = {}
    bases = frames.decks()
    msgs = frames.inputs()
    for machine in frames.MACHINES:
        name,f,u = machine
        y,bad = frames.packet(bases[name],f,u,msgs)
        assert not bad
        s = 22 if f=='F2' else 24
        n = max(map(len,y))
        for q in (2,3):
            root = decision(y,(),s,q,n,first=True)
            one = []
            two = []
            for a in range(1,root[0] or n):
                v = decision(y,(a,),s,q,n,first=True)
                one.append(v)
                for b in range(a+1,v[0] or n):
                    if process_time()-before>599:
                        print('cap',flush=True)
                        return
                    z = decision(y,(a,b),s,q,72)
                    if not z[0]:
                        z = decision(y,(a,b),s,q,n)
                    two.append([a,b,*z])
            label = run.key(machine)+'_'+str(q)
            data[label] = dict(root=root,one=one,two=two)
            print(label,root,len(one),len(two),Counter(t[2] for t in two),round(process_time()-before,3),flush=True)
            frames.save('delays.json',dict(controls=tests,cells=data,cpu=round(process_time()-before,3),
                        seconds=round(perf_counter()-wall,3)))


if __name__=='__main__':
    main()
