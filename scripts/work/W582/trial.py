"""From root: python3 -B scripts/work/W582/trial.py"""
import hashlib
import itertools
import json
from pathlib import Path
import random
import re
import sys
import time

sys.path.insert(0, "scripts/work")
from W567.screen import load, sources, legal, ALPHABET as A

OUT = Path("results/work/W582")
TMP = Path("generated/work_W582")
COORD = dict(zip("ABCD", [(18,1),(16,0),(8,11),(11,0)]))
ORDERS = list(map("".join, itertools.permutations(COORD)))
ARMS = list(itertools.product(range(2), repeat=2))
RUN = re.compile("[A-Za-zÅÄÖ ]+")


def rng(tag, i):
    return random.Random(int.from_bytes(hashlib.sha256(
        f"W582|{tag}|{i}".encode()).digest(), "big"))


def shuffle(wires, tag, i):
    r = rng(tag, i)
    out = []
    for wire in wires:
        while True:
            x = wire.copy()
            r.shuffle(x)
            if legal(x):
                out.append(x)
                break
    return out


def decrypt(w, order, swap, start):
    p = w[:start]
    for i in range(start,len(w)-1,2):
        x,y = w[i:i+2]
        for k in order[::-1]:
            r,c = COORD[k][::-1] if swap else COORD[k]
            x,y = (y-(x+r)**2-c)%83,x
        p.extend((x,y))
    if len(p)<len(w):
        p.append((w[-1]-65)%83)
    return p


def tables(order, swap):
    # Independent forward recurrence over successive right halves.
    key = [(a,b) if not swap else (b,a) for k in order
           for a,b in [dict(A=(18,1),B=(16,0),C=(8,11),D=(11,0))[k]]]
    f,inv = [],{}
    for n in range(6889):
        z = list(divmod(n,83))
        for a,b in key:
            z.append((z[-2]+z[-1]*z[-1]+2*a*z[-1]+a*a+b)%83)
        pair = tuple(z[-2:])
        f.append(pair)
        inv[pair] = divmod(n,83)
        assert decrypt(list(pair),order,swap,0)==list(inv[pair])
    assert len(inv)==6889
    return f,inv,sum(a+b for a,b in key)


def encode(p, tab, s):
    f,_,offset = tab
    q = p.copy()
    last = len(p)-1
    if len(p)>s and (len(p)-s)%2:
        q[last] = (p[last]+offset)%83
        last -= 1
    while last>s:
        q[last-1:last+1] = f[83*p[last-1]+p[last]]
        last -= 2
    return q


def render(p):
    return "".join(map(A.__getitem__,p))


def score(rows):
    return max((len(x) for row in rows for x in RUN.findall(row)),default=0)


def controls(order,b,s,tab,books):
    for v in range(83):
        p = [v]*(s+1)
        assert decrypt(encode(p,tab,s),order,b,s)==p
    count = 0
    for book in books:
        pos = 0
        for n in (97,101,116,100,135,122,117,118,112):
            p = book[pos:pos+n]
            pos += n
            assert len(p)==n
            w = encode(p,tab,s)
            assert decrypt(w,order,b,s)==p
            for i in range(n):
                damaged = w.copy()
                damaged[i] = (w[i]+1)%83
                d = decrypt(damaged,order,b,s)
                changes = {j for j in range(n) if p[j]!=d[j]}
                anchor = i-(i-s)%2 if i>=s else i
                assert changes and changes <= ({i} if i<s else {anchor,anchor+1})
                assert encode(d,tab,s)==damaged
                count += 1
    return count


def main():
    t = time.perf_counter()
    books = sources()
    maps = {(o,b):tables(o,b) for o in ORDERS for b in range(2)}
    checks = sum(controls(o,b,s,maps[o,b],books) for o in ORDERS for b,s in ARMS)
    raw,chart,wires = load()
    assert chart==list(range(83))
    records = {}
    seen = set()
    with (TMP/"read.txt").open("w") as stream:
        for o in ORDERS:
            records[o] = []
            for b,s in ARMS:
                plain = [decrypt(w,o,b,s) for w in wires]
                for x,p in zip(raw,plain):
                    assert x==[x[0],66]+[chart[v] for v in encode(p,maps[o,b],s)]
                rows = list(map(render,plain))
                packet = "\n".join(rows)
                if packet not in seen:
                    print(o,b,s,file=stream)
                    print(packet,file=stream)
                    seen.add(packet)
                records[o].append(dict(score=score(rows),panels=[score([x]) for x in rows],
                    sha256=hashlib.sha256(packet.encode()).hexdigest()))
    null = []
    best = -1
    for i in range(1,200):
        w = shuffle(wires,"N1",i)
        scores = []
        for b,s in ARMS:
            rows = [render(decrypt(x,"ABCD",b,s)) for x in w]
            scores.append(score(rows))
            if scores[-1]>best:
                best = scores[-1]
                winner = (i,b,s)
                (TMP/"null.txt").write_text("\n".join(rows)+"\n")
        null.append(scores)
    levels = {o:max(x["score"] for x in a) for o,a in records.items()}
    y = levels["ABCD"]
    summary = dict(orders=levels,distinct=len(seen),corruptions=checks,
        strongest=winner,maximum=best,tail=1+sum(max(a)>=y for a in null),
        better=sum(v>y for v in levels.values()),equal=sum(v==y for v in levels.values()),
        seconds=time.perf_counter()-t)
    print(summary)
    (OUT/"trial.json").write_text(json.dumps(dict(summary=summary,actual=records,N1=null),indent=1)+"\n")


if __name__=="__main__":
    main()
