"""E: continuing stream offsets without consecutive equal ciphertext."""
from collections import Counter
from itertools import product
from time import perf_counter

from literal import (I, PM, M, S, A, W, HEAD, C0, PANELS, EN, FI, data, inv,
                     digest, save, GEN, display, ranks)
from replay import draws
from reserved import initial

MODES = ("skip", "ahead", "behind", "retry")
ALPHAS = (HEAD[:26]+" ", HEAD)
LIMIT = 1024
NODES = 100000


class Cap(Exception):
    pass


def tape(n, b, mode):
    # 140 is greater than the longest message. Extra draws on demand.
    s = S*pow(A,n,M) % M
    rng = PM(s)
    alt = draws(S,n)
    values = []
    def get(i):
        nonlocal s
        while len(values) <= i:
            j = rng.draw(b-1)
            s = (s % 127773)*16807 - (s//127773)*2836
            if s < 0:
                s += M
            assert j == alt(b) and s == rng.state
            if mode == "round":
                v = j
            elif mode == "floor":
                v = (s*b)//M
                assert v == int(rng.state/M*b)
            else:
                v = s % b
                assert mode == "mod" and v == rng.state - b*(rng.state//b)
            values.append(v)
        return values[i]
    return get


def emit(k, prev, x, rule, sign, u):
    """Literal forward retry or explicit exclusion of the previous number."""
    if rule == "retry":
        for end in range(k+1,k+LIMIT+1):
            z = (x+sign*u(end-1)) % 83
            if z != prev:
                return end,z
        raise Cap
    y = (x+sign*u(k)) % 82
    if rule == "skip":
        return k+1, y+int(y >= prev)
    if rule == "ahead":
        return k+1,(prev+y+1)%83
    assert rule == "behind"
    return k+1,(prev-y-1)%83


def invert(k, prev, c, rule, sign, u, size):
    assert prev != c
    first = u(k)
    if rule == "retry":
        x = (c-sign*first) % 83
        if x < size:
            yield k+1,x
        miss = (prev-sign*first) % 83
        if miss < size:
            j = k+1
            while j < k+LIMIT and u(j) == first:
                j += 1
            if j == k+LIMIT:
                raise Cap
            if (c-prev) % 83 == sign*(u(j)-first) % 83:
                yield j+1,miss
    else:
        if rule == "skip":
            z = c if c < prev else c-1
        elif rule == "ahead":
            z = (c-prev)%83 - 1
        else:
            z = (prev-c)%83 - 1
        x = (z-sign*first)%82
        if x < size:
            yield k+1,x


def forward(xs, last, op):
    result = []
    k = 0
    for x in xs:
        k,last = emit(k,last,x,*op)
        result.append(last)
    return result,k


def decode(sequence, op, size, stats):
    # Each node contains the full path, even if several paths share a cursor.
    paths = [(0,b"")]
    physical = {0}
    count = 0
    for j,(prev,c) in enumerate(zip(sequence,sequence[1:])):
        count += len(paths)
        if count > NODES:
            raise Cap
        later = []
        direct = set()
        for k in physical:
            for x in range(size):
                stop,y = emit(k,prev,x,*op)
                if y == c:
                    direct.add((k,x,stop))
        inverse = set()
        for k,history in paths:
            for stop,x in invert(k,prev,c,*op,size):
                later.append((stop,history+bytes([x])))
                inverse.add((k,x,stop))
        assert direct == inverse
        paths = later
        physical = {d for k,x,d in direct}
        stats["retries"] += sum(d>k+1 for k,x,d in direct)
        stats["branch_points"] += len(direct)-len({k for k,x,d in direct})
        stats["peak"] = max(stats["peak"],len(paths))
        if not paths:
            return j,[]
    for k,path in paths:
        result,stop = forward(path,sequence[0],op)
        assert list(sequence[1:]) == result and stop == k
    return len(sequence)-1,paths


def controls():
    checked = 0
    for (a,text), mode, sign, rule in product(zip(ALPHAS,(EN,FI)), ("round","floor","mod"),
                                            (1,-1), MODES):
        op = rule, sign, tape(82,83 if rule=="retry" else 82,mode)
        xs = ranks(text,a)
        line, k = forward(xs,5,op)
        depth, paths = decode([5]+line,op,len(a),Counter())
        assert (k,bytes(xs)) in paths and depth == len(xs)
        checked += 1
    # Deliberate ambiguous first step: two 5s then 6, x=2, previous 7.
    stats = Counter()
    depth,paths = decode([7,8],("retry",1,[5,5,6].__getitem__),27,stats)
    assert set(paths) == {(1,b"\x03"),(3,b"\x02")} and depth == 1
    return checked


def main():
    before = perf_counter()
    plants = controls()
    print("plants",plants,flush=True)
    wires = data()
    hist = {rule:Counter() for rule in MODES}
    stats = Counter()
    count = 0
    top = {}
    outputs = []
    file = GEN/"suppress.tsv"
    GEN.mkdir(exist_ok=True,parents=True)
    with file.open("w") as f:
        print("stop","start","chart","draw","sign","size","rule",*PANELS,sep="\t",file=f)
        for n in range(9,83):
            d,_ = initial(n)
            tapes = {(b,r):tape(n,b,r) for b in (82,83) for r in ("round","floor","mod")}
            for chart,labels in [("raw",I), ("P",inv(d)), ("D",d)]:
                reverse = inv(labels)
                lines = [[labels[c] for c in wire] for wire in wires]
                for start, rand, sign, alpha, rule in product((1,2,16), ("round","floor","mod"),
                                                               (1,-1),ALPHAS,MODES):
                    op = rule,sign,tapes[(83 if rule=="retry" else 82,rand)]
                    spec = n,start,chart,rand,sign,len(alpha),rule
                    depths = []
                    for m, line in enumerate(lines):
                        seq = line[start-1:]
                        try:
                            depth,paths = decode(seq,op,len(alpha),stats)
                        except Cap:
                            depth,paths = -1,[]
                        depths.append(depth)
                        hist[rule][depth] += 1
                        if depth > top.get(rule,[-1])[0]:
                            top[rule] = [depth,spec,PANELS[m]]
                        for end,xs in paths:
                            text = display(xs,alpha)
                            check,k = forward(ranks(text,alpha),seq[0],op)
                            assert k == end and [reverse[x] for x in check] == wires[m][start:]
                            outputs.append((spec,PANELS[m],text))
                            print(outputs[-1])
                    count += 1
                    print(*spec,*depths,sep="\t",file=f)
    assert count == 74*3*3*3*2*2*4
    info = dict(settings=count,panels=count*9,plants=plants,forced_retry=1,
                capped=sum(h[-1] for h in hist.values()), longest=top,
                path_diagnostics=stats, histograms=hist,complete=outputs,file=digest(file),
                seconds=round(perf_counter()-before,5))
    save("suppress.json",info)
    print(count,info["capped"],top,stats,len(outputs),info["seconds"])


if __name__ == "__main__":
    main()
