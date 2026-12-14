"""Affine tail cuts. Two independent path calculations on each trace."""
from collections import Counter, defaultdict
from hashlib import sha256
from random import Random
from time import perf_counter,process_time
import itertools

import controls
import field
import frames
import lags
import replay
import run


def physical(d,body,a,b):
    deck = d[:]
    z = []
    m = len(deck)-1
    for i,c in enumerate(body):
        r = deck.index(c)
        if r==0:
            return z,i
        z.append(r-1)
        deck[0],deck[r] = deck[r],deck[0]
        shift = (a*r+b)%m
        deck = [c]+deck[1+shift:]+deck[1:1+shift]
    return z,None


def forward(d,z,a,b):
    top,tail,off = d[0],d[1:],0
    ct = []
    m = len(tail)
    for x in z:
        j = (x+off)%m
        top,tail[j] = tail[j],top
        ct.append(top)
        off = (off+a*(x+1)+b)%m
    return ct


def subtract(z,a,b,m=82):
    shifted = []
    total = 0
    for x in z:
        v = (x-total)%m
        shifted.append(v)
        total += a*(v+1)+b
    return shifted


def plant_checks():
    rng = Random(713)
    count = Counter()
    for m in range(3,10):
        for a,b in itertools.product(range(m),repeat=2):
            d = list(range(m+1))
            rng.shuffle(d)
            z = list(range(m))*2+[rng.randrange(m) for _ in range(15)]
            ct = forward(d,z,a,b)
            r,error = frames.inverse(d,ct,0)
            assert error is None and subtract(r,a,b,m)==z
            assert physical(d,ct+[ct[-1]],a,b)==(z,len(ct))
            count['tiny'] += 1
    bases = frames.decks()
    books = controls.load()
    for (name,f,_),(q,lang) in itertools.product(frames.MACHINES,[(2,'EN'),(2,'FI'),(3,'EN')]):
        a,b = rng.randrange(2,82),rng.randrange(1,82)
        x,_,h1 = controls.draw(books,rng,f,q,lang)
        h2 = [rng.randrange(q) for _ in h1]
        k = [rng.randrange(q) for _ in range(max(map(len,x)))]
        off = [rng.randrange(q) for _ in x]
        s = 22 if f=='F2' else 24
        tags = [[rng.randrange(q) if t<s else
                 (h1[r[t-1]]+h2[r[t-2]]+k[t]+off[j])%q
                 for t in range(len(r))] for j,r in enumerate(x)]
        table,y = controls.table_and_ranks(rng,x,tags,q)
        d = frames.initial(bases[name],f)
        for z,r in zip(y,x):
            ct = forward(d,z,a,b)
            plain,error = frames.inverse(d,ct,0)
            assert error is None and physical(d,ct,a,b)==(z,None) and subtract(plain,a,b)==z
            assert [table[i][0] for i in z]==r
        res,rows = lags.one(y,2,s,q)
        assert field.accepts(rows,tuple(t for _,t in table),q)
        assert res['status']=='yes'
        count['plants'] += 1
        count['characters'] += sum(map(len,y))
    return count


def main():
    before,wall = process_time(),perf_counter()
    checks = plant_checks()
    print(checks,flush=True)
    msgs = frames.inputs()
    bases = frames.decks()
    patterns = {}
    literal = {}
    summary = {}
    total = Counter()
    details = []
    digest = sha256()
    for name,f in itertools.product(('D9','D'),('F2','F3')):
        start = 3 if f=='F2' else 1
        base = bases[name]
        deck = frames.initial(base,f)
        raw,errors = frames.packet(base,f,0,msgs)
        assert not errors
        status = Counter()
        for a,b in itertools.product(range(82),repeat=2):
            y = []
            for r,msg in zip(raw,msgs):
                z,err = physical(deck,msg[start:],a,b)
                assert err is None and z==subtract(r,a,b)
                assert msg[:start]+forward(deck,z,a,b)==msg
                y.append(z)
            frames.check_openings(y,start-1)
            label = (name,f,a,b)
            if (a,b) in ((0,0),(1,0)):
                assert (y,[])==frames.packet(base,f,a,msgs)
            # Exact strings rather than hashes as equivalence keys.
            packet = bytes(v for r in y for v in r)
            remap = {}
            pattern = bytes(remap.setdefault(v,len(remap)) for v in packet)
            patterns.setdefault(pattern,[]).append(label)
            literal.setdefault(packet,[]).append(label)
            digest.update(packet)
            for q in (2,3):
                r,_ = lags.one(y,2,25-start,q)
                status[f"{q}_{r['status']}"] += 1
                status[f"{q}_d{r['dim']}"] += 1
                status[f"{q}_largest{r['largest']}"] += 1
                status['tried'] += r['tried']
                if r['dim']>1:
                    details.append([name,f,a,b,q,len(remap),r['dim'],r['largest'],r['pairs'],r['status']])
            if b==81 and (a%10==0 or a==81):
                print(name,f,a+1,len(details),round(perf_counter()-wall,3),flush=True)
        summary[name+f] = status
        total.update(status)
        frames.save('cuts.json',dict(tests=checks,by_machine=summary,total=total,
                    exceptional=details,distinct=len(literal),patterns=len(patterns),
                    packet_hash=digest.hexdigest(),literal_aliases=[t for t in literal.values() if len(t)>1],
                    pattern_aliases=[t for t in patterns.values() if len(t)>1],
                    cpu=round(process_time()-before,3),seconds=round(perf_counter()-wall,3)))


if __name__=='__main__':
    main()
