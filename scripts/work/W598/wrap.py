"""Circular overlap with a free seam, or a genuine nonwrapping linear tape."""
import hashlib
import json
import math
import random
import time
from circle import code, eyes, names, out, partitions, positions
from shared import closure
from homophones import optimize


def legal(packet):
    # Each retained link joins two sign endpoints. Discarded links leave
    # the corresponding endpoints independent without discarding either sign.
    ids = {x:i for i,x in enumerate(sorted(set(a for t,_ in packet for a in t)))}
    edges = [(2*ids[t[i]]+1,2*ids[t[j]]) for t,route in packet
             for i,j in enumerate(route) if j<len(t)]
    labels = closure(range(2*len(ids)),edges)
    return len(set(zip(labels[::2],labels[1::2])))==len(ids)


def route(n,d,kept):
    return [(i+d)%n if i in kept else n+i for i in range(n)]


def tiny():
    tests = 0
    for n in range(2,5):
        for d in range(1,n):
            for mask in range(1<<n):
                keep = {i for i in range(n) if mask>>i&1}
                r = route(n,d,keep)
                compact = {v:k for k,v in enumerate(sorted(set(range(n))|set(r)))}
                possible = {code((x[i],x[compact[j]]) for i,j in enumerate(r))
                            for x in partitions(len(compact))}
                for t in partitions(n):
                    packet = [(t,r)]
                    assert legal(packet)==positions(packet)[1]==(t in possible)
                    tests += 1
    for rep in range(1,25):
        rng = random.Random(int.from_bytes(hashlib.sha256(f'W598|wrap|{rep}'.encode()).digest(),'big'))
        n = 100+rep
        d = rng.randrange(1,n)
        x = [rng.randrange(8) for _ in range(2*n)]
        for r in (list(range(d,n+d)),route(n,d,{i for i in range(n) if rng.getrandbits(1)})):
            t = code((x[i],x[j]) for i,j in enumerate(r))
            assert legal([(t,r)]) and positions([(t,r)])[1]
    return tests


def longest(t,d,stride):
    n = len(t)
    best = (-1,-1)
    sequence = [i*stride%n for i in range(n)]*2
    # Moving the start by one cannot move the absolute farthest end back.
    end = 0
    for start in range(n):
        while end<start+n:
            r = route(n,d,set(sequence[start:end+1]))
            if not legal([(t,r)]):
                break
            end += 1
        length = end-start
        assert 0<length<n
        for offset in (0,1):
            r = route(n,d,set(sequence[start:end+offset]))
            assert positions([(t,r)])[1]==(offset==0)
        if length>best[0]:
            best = (length,sequence[start])
    return n-best[0],best[1]


def main():
    start = time.perf_counter()
    report = dict(tiny=tiny(),linear={},circular={})
    tapes = eyes()
    linear = {name:[] for name in names+['separate','shared']}
    for d in range(1,136):
        packet = [(t,list(range(d,d+len(t)))) for t in tapes]
        for name,part in zip(names+['shared'],[[p] for p in packet]+[packet]):
            sat = legal(part)
            assert sat==positions(part)[1]
            if sat:
                linear[name].append(d)
        if all(d in linear[name] for name in names):
            linear['separate'].append(d)
    report['linear'] = linear
    print(report['tiny'],linear['separate'],linear['shared'],flush=True)
    for mode in ('physical','traversal'):
        tables = []
        phases = 0
        for name,t in zip(names,tapes):
            n = len(t)
            row = {}
            for d in range(1,n):
                assert time.perf_counter()-start<600
                if math.gcd(n,d)==1:
                    row[d] = longest(t,d,1 if mode=='physical' else d)
                    phases += n
            assert all(row[d][0]==row[n-d][0] for d in row)
            tables.append(row)
            print(name,min(c[0] for c in row.values()),time.perf_counter()-start,flush=True)
        joint = optimize(tables,0)
        print(mode,phases,joint,time.perf_counter()-start,flush=True)
        report['circular'][mode] = dict(tables=dict(zip(names,tables)),joint=joint,phases=phases)
    (out/'wrap.json').write_text(json.dumps(report)+'\n')


if __name__=='__main__':
    main()
