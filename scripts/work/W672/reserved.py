"""C: partial Fisher-Yates expansion with a 74-character read set."""
from collections import Counter, defaultdict
from functools import lru_cache
from time import perf_counter

from literal import (S, M, A, I, PM, HEAD, C0, PANELS, W, GEN, data,
                     inv, digest, save, ranks, display)
from replay import draws, shuffle

ALPHAS = (W[:74], HEAD[:-1]+HEAD[:-1].lower()+"0123456789 .,!?'")
COMMON = ("direct", "clock", "subtract", "add")
HELD = ("id", "partial", "reverse", "next", "inverse", "tail", "fresh", "bank", "other")
IDENT = bytes(I)
PAD = bytes(range(83, 256))


def initial(n):
    engine = PM()
    d = list(I)
    for i in range(82, 82-n, -1):
        j = engine.draw(i)
        d[i], d[j] = d[j], d[i]
    # Reverse on slots using independent jump and rounding.
    alt = draws(S)
    indices = [(83-k, alt(84-k)) for k in range(1, n+1)]
    p = I[:]
    for i, j in reversed(indices):
        p[i], p[j] = p[j], p[i]
    assert inv(p) == d and d[74:] == C0
    assert engine.state == S*pow(A,n,M) % M
    return bytes(d), engine.state


def checked(q, forward):
    assert q == forward
    return bytes(forward), bytes(inv(q))+PAD


def row_with_hold(r, h, q, alt):
    # Gather q, then move the card from old r to new h.
    j = q.index(r)
    q[h], q[j] = q[j], q[h]
    # Independently specify the old slots to be gathered by each output.
    expected = [r if k == h else alt[h] if v == r else v for k,v in enumerate(alt)]
    assert q[h] == r
    return checked(q, expected)


@lru_cache(maxsize=24)
def schedule(n):
    d, state = initial(n)
    out = {}
    r = PM(state)
    nxt = draws(S, n)
    steps = []
    for _ in range(140):
        steps.append(checked(r.shuffle(), shuffle(nxt, I)))
    out["clock"] = steps
    r = PM(state)
    nxt = draws(S, n)
    us = [r.draw() for _ in range(140)]
    assert us == [nxt(83) for _ in us]
    out["add"] = out["subtract"] = us
    out["direct"] = []
    return out


@lru_cache(maxsize=12)
def build(n, h):
    d, s = initial(n)
    f = PM(s).shuffle()
    alt = shuffle(draws(S, n), I)
    tail = [a for a in I if a != h]
    t = PM(s).shuffle(tail)
    t.insert(h, h)
    t2 = shuffle(draws(S, n), tail)
    t2.insert(h, h)
    out = {}
    for name, a, b in [
            ("id", I,I), ("partial", list(d),list(d)),
            ("reverse",inv(d), [d.index(i) for i in I]),
            ("next",f,alt), ("inverse",inv(f),[alt.index(i) for i in I]),
            ("tail",t,t2)]:
        out[name] = [row_with_hold(r,h,a[:],b) for r in range(74)]
    out["fresh"] = schedule(n)["clock"]
    rng, nxt = PM(s), draws(S, n)
    out["bank"] = [row_with_hold(r,h,rng.shuffle(),shuffle(nxt,I)) for r in range(74)]
    rng, nxt = PM(s), draws(S, n)
    out["other"] = []
    for r in range(74):
        base = I[:r]+I[r+1:]
        q = rng.shuffle(base)
        q.insert(h, r)
        order = iter(shuffle(nxt, base))
        alt = [r if i == h else next(order) for i in I]
        out["other"].append(checked(q, alt))
    return out


def actions(n, m):
    for recipe in COMMON:
        yield recipe, None, schedule(n)[recipe]
    for label, h in (("end",82), ("nonce",74+m)):
        for name in HELD:
            yield label+"."+name, h, build(n,h)[name]


def decode(wire, start, name, h, steps):
    pos = bytes(inv(start))
    path = []
    for t, c in enumerate(wire):
        if name == "clock":
            pos = pos.translate(steps[t][1])
        x = pos[c]
        if name == "add":
            x = (x+steps[t]) % 83
        if name == "subtract":
            x = (x-steps[t]) % 83
        if x >= 74:
            return path
        path.append(x)
        if h is None:
            continue
        if name.endswith(".fresh"):
            pos = pos.translate(steps[t][1])
            y = pos[c]
            if y != h:
                pos = pos.translate(bytes.maketrans(bytes([y,h]),bytes([h,y])))
        else:
            pos = pos.translate(steps[x][1])
        assert pos[c] == h
    return path


def replay(start, name, h, steps, wire=None, plain=None):
    """Maintain the physical deck. Check the first illegal rank too."""
    d = list(start)
    out = []
    decoding = wire is not None
    for t in range(len(wire) if decoding else len(plain)):
        if name == "clock":
            d = [d[k] for k in steps[t][0]]
        shift = -steps[t] if name == "subtract" else steps[t] if name == "add" else 0
        if decoding:
            x = (d.index(wire[t])+shift)%83
            if x >= 74:
                break
            out.append(x)
        else:
            x = plain[t]
            assert x < 74
            out.append(d[(x-shift)%83])
        if h is not None:
            old = d[x]
            if name.endswith(".fresh"):
                d = [d[k] for k in steps[t][0]]
                source = d.index(old)
                d[source], d[h] = d[h], d[source]
            else:
                d = [d[k] for k in steps[x][0]]
            assert d[h] == old
    return out


def controls():
    tested = 0
    for alphabet in ALPHAS:
        assert len(set(alphabet)) == len(alphabet) == 74
    for n in (9,46,82):
        d, _ = initial(n)
        for tag,h,ops in actions(n,3):
            values = list(range(74))
            wire = replay(d,tag,h,ops,plain=values)
            assert decode(wire,d,tag,h,ops) == values
            # At the first tick construct a deliberately reserved rank.
            bad = next(c for c in I if replay(d,tag,h,ops,wire=[c]) == [])
            assert decode([bad],d,tag,h,ops) == []
            tested += 1
    return tested


def main():
    before = perf_counter()
    positive = controls()
    print("controls", positive, flush=True)
    wires = data()
    hist, endpoints = defaultdict(Counter), defaultdict(Counter)
    count = exact = 0
    top = [-1]
    packet = []
    seen = set()
    file = GEN/"reserved.tsv"
    GEN.mkdir(exist_ok=True, parents=True)
    with file.open("w") as f:
        print("stop","init","start","update",*PANELS,sep="\t",file=f)
        for n in range(9,83):
            d, _ = initial(n)
            for exchange in (False, True):
                for start in (1,2,16):
                    rows = defaultdict(list)
                    for m, raw in enumerate(wires):
                        book = list(d)
                        if exchange:
                            book[82], book[74+m] = book[74+m], book[82]
                        line = raw[start:]
                        for name,h,steps in actions(n,m):
                            z = decode(line,book,name,h,steps)
                            assert z == replay(book,name,h,steps,wire=line)
                            assert replay(book,name,h,steps,plain=z) == line[:len(z)]
                            exact += 1
                            rows[name].append(len(z))
                            hist[name][len(z)] += 1
                            endpoints[n][len(z)] += 1
                            info = (n,exchange,start,name,PANELS[m])
                            if len(z) > top[0]:
                                top = [len(z),info]
                            if len(z) == len(line):
                                for a, alphabet in enumerate(ALPHAS):
                                    text = display(z,alphabet)
                                    restored = replay(book,name,h,steps,plain=ranks(text,alphabet))
                                    assert [d[74+m]]+raw[1:start]+restored == raw
                                    packet.append(dict(row=info,alpha=a,text=text))
                                    seen.add(text)
                                    print(info,a,text,flush=True)
                    for name, lengths in rows.items():
                        assert len(lengths) == 9
                        count += 1
                        print(n,int(exchange),start,name,*lengths,sep="\t",file=f)
    assert count == 74*2*3*22 and exact == 9*count
    stats = dict(settings=count,panels=exact,legal=len(packet)//2,
                 longest=top,histograms=hist,endpoint_histograms={j:endpoints[j] for j in (9,82)},
                 texts=packet,distinct_texts=len(seen),controls=positive,
                 file=digest(file),seconds=round(perf_counter()-before,5))
    save("reserved.json",stats)
    print(count,exact,top,len(packet),len(seen),stats["seconds"])


if __name__ == "__main__":
    main()
