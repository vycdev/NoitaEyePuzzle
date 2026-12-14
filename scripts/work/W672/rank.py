"""B: necessary condition for a <=37-character single-rank reading."""
from collections import Counter, defaultdict
from functools import lru_cache
from itertools import product
from time import perf_counter

from literal import (I, PM, M, S, A, C0, EN, FI, W, HEAD, inv, data, settings,
                     decrypt, MACHINES, save, digest, GEN, PANELS)
from replay import draws, shuffle

UNIT = bytes(I)
PAD = bytes(range(83, 256))
GATHER = "id d di next ni dz dzi tail ti forced fi".split()
OPER = "none swap mtf cut rev".split()
KEYS = "reset plus minus xor idx0 idx1 slot advance deal continue".split()
OFFSETS = "round floor native low permutation deck K Kr".split()
ONLINE = "diff top clock prev pair fy full fresh clockgak".split()
MUTATE = "top clock prev pair fy".split()
TYPES = [(k, mode, sign) for k, mode, sign in
         product(OFFSETS, ("label", "index", "lookup"), ("+", "-"))]
TYPES += [(name, "", "") for name in ONLINE]
TYPES += list(product(GATHER, OPER, ("post", "pre")))


def perm(v):
    assert len(set(v)) == 83
    return bytes(v) + PAD


def derived(m, kind):
    nonce = C0[m]
    return dict(reset=S, plus=S+nonce, minus=S-nonce, xor=S^nonce,
                idx0=S+m, idx1=S+m+1, slot=S+74+m,
                advance=S*pow(A, m+1, M) % M, deal=S*pow(A, 9-m, M) % M,
                **{"continue": S})[kind]


def shuffled_seed(m, role):
    s = derived(m, role)
    r = PM(s)
    original = r.shuffle()
    assert original == shuffle(draws(s), I)
    assert r.state == s*pow(A, 82, M) % M
    return bytes(original), r.state


def prepare(d, m, framing):
    pos = d.index(C0[m])
    if framing == "cut":
        return d[pos:]+d[:pos]
    if framing == "swap":
        e = bytearray(d)
        e[pos], e[0] = e[0], e[pos]
        return bytes(e)
    return d


@lru_cache(maxsize=256)
def gather_keys(d, s):
    # Direct construction.
    f = PM(s).shuffle()
    q = f[:]
    z = q.index(0)
    q[0], q[z] = q[z], q[0]
    ops = [list(d), f, [0]+[v for v in d if v], [0]+PM(s).shuffle(I[1:]), q]
    back = [UNIT+PAD]
    for row in ops:
        back.extend((perm(inv(row)), perm(row)))
    # Forward construction, using the separate shuffle implementation.
    new = shuffle(draws(s), I)
    fix = [0]+[new[0] if j == 0 else j for j in new[1:]]
    other = [d, new, [0]+list(d.replace(b'\x00', b'')), [0]+shuffle(draws(s), I[1:]), fix]
    forward = [UNIT]
    for row in other:
        forward.extend((bytes(row), bytes(row.index(j) for j in I)))
    for a, b in zip(back, forward):
        assert b.translate(a) == UNIT
    return dict(zip(GATHER, zip(back, forward)))


def after(deck, x, action):
    if action == "none":
        return deck
    if action == "swap":
        d = bytearray(deck)
        d[0], d[x] = d[x], d[0]
        return bytes(d)
    if action == "cut":
        return deck[x:] + deck[:x]
    if action == "mtf":
        return deck[x:x+1]+deck[:x]+deck[x+1:]
    assert action == "rev"
    return deck[:x+1][::-1]+deck[x+1:]


def destinations(action, x):
    if action == "none":
        return UNIT+PAD
    if action == "swap":
        return perm([x if i == 0 else 0 if i == x else i for i in I])
    if action == "cut":
        return perm([(i-x) % 83 for i in I])
    if action == "mtf":
        return perm([i+1 if i < x else 0 if i == x else i for i in I])
    assert action == "rev"
    return perm([x-i if i <= x else i for i in I])


DST = {op: [destinations(op, x) for x in I] for op in OPER}


def fixed(wire, start, spec, maps, plant=False):
    """Inverse image path and direct physical deck evolve independently."""
    name, action, when = spec
    back, row = maps[name]
    tab = DST[action]
    pos = bytes(inv(start))
    deck = start
    if when == "pre":
        pos = pos.translate(back)
        deck = bytes(map(deck.__getitem__, row))
    forced = []
    for c in wire:
        value = deck[c] if plant else c
        x = pos[value]
        if plant:
            assert x == c
        assert deck[x] == value
        forced.append(x)
        pos = pos.translate(tab[x]).translate(back)
        deck = after(deck, x, action)
        deck = bytes(map(deck.__getitem__, row))
    assert deck.translate(pos+PAD) == UNIT
    return forced


def offset_keys(key, s, n, skip):
    r = PM(s*pow(A, skip, M) % M)
    values = {k: [] for k in OFFSETS}
    alt = draws(s, skip)
    # Independent state for scaled conversions, using Schrage's decomposition.
    st = r.state
    for j in range(n):
        u = r.draw()
        st = 16807*(st % 127773) - (st//127773)*2836
        if st < 0:
            st += M
        assert st == r.state and u == alt(83)
        fs = (83*r.state)//M
        native = -int(83*(float(r.state)*-4.656612875e-10))
        assert fs == int(83.0*(st/M)) and native == int(83.0*(st*4.656612875e-10))
        values["round"].append(u)
        values["floor"].append(fs)
        values["native"].append(native)
        values["low"].append(st % 83)
        values["deck"].append(key[j % 83])
        values["K"].append(key[j % 74])
        values["Kr"].append(key[73-j % 74])
    pools = []
    for block in range(skip//83, (skip+n-1)//83+1):
        pool = PM(s*pow(A, 82*block, M) % M).shuffle()
        assert pool == shuffle(draws(s, 82*block), I)
        pools.extend(pool)
    values["permutation"] = pools[skip%83:skip%83+n]
    return values


def additive(wire, start, spec, offsets, plant=False):
    name, mode, sign = spec
    p = bytes(inv(start))
    f = UNIT if mode == "label" else p if mode == "index" else start
    g = UNIT if mode == "label" else start if mode == "index" else p
    shift = offsets[name]
    assert len(shift) == len(wire)
    def forward(y, v):
        return g[(y-v if sign == "+" else y+v) % 83]
    src = [forward(y, v) for y, v in zip(wire, shift)] if plant else wire
    ys = [(f[c] + (v if sign == "+" else -v)) % 83 for c, v in zip(src, shift)]
    assert all(forward(y, v) == c for y, v, c in zip(ys, shift, src))
    return ys


def live(wire, start, spec, state, skip, plant=False):
    name = spec[0]
    mult = {"full": 82, "fresh": 82, "clockgak": 81, "pair": 2}.get(name, 1)
    rng = PM(state*pow(A, mult*skip, M) % M)
    rand = draws(state, mult*skip)
    pos = list(inv(start))
    deck = list(start)
    last = prev = 0
    forced = []
    for t, c in enumerate(wire, skip):
        if name in MUTATE:
            if name == "pair":
                a, a1 = rng.draw(), rand(83)
            elif name == "fy":
                a = a1 = 82-t % 82
            else:
                a = a1 = 0 if name == "top" else t % 83 if name == "clock" else prev
            lim = a if name == "fy" else 82
            b, b1 = rng.draw(lim), rand(lim+1)
            assert (a, b) == (a1, b1)
            pos = [a if i == b else b if i == a else i for i in pos]
            deck[b1], deck[a1] = deck[a1], deck[b1]
        elif name in ("full", "fresh"):
            prior = inv(start) if name == "fresh" else pos
            moves = inv(rng.shuffle())
            pos = [moves[i] for i in prior]
            deck = shuffle(rand, start if name == "fresh" else deck)
        value = deck[(c+last) % 83] if plant else c
        x = pos[value]
        y = (x-last) % 83
        if plant:
            assert y == c
        assert deck[(y+last) % 83] == value
        prev = x
        if name == "diff":
            last = (last+y) % 83
        if name == "clockgak":
            move = inv([0]+rng.shuffle(I[1:]))
            pos = [move[x if i == 0 else 0 if i == x else i] for i in pos]
            deck[0], deck[y] = deck[y], deck[0]
            deck = deck[:1]+shuffle(rand, deck[1:])
        forced.append(y)
    assert all(deck[pos[i]] == i for i in I)
    return forced


def run(wire, m, framing, role, skip=0, plant=False):
    key, s = shuffled_seed(m, role)
    start = prepare(key, m, framing)
    offsets = offset_keys(key, s, len(wire), skip)
    maps = gather_keys(key, s)
    for spec in TYPES:
        if spec[0] in OFFSETS:
            result = additive(wire, start, spec, offsets, plant)
        elif spec[0] in ONLINE:
            result = live(wire, start, spec, s, skip, plant)
        else:
            result = fixed(wire, start, spec, maps, plant)
        yield "-".join(x for x in spec if x), result


def primary_check(wires):
    table = {}
    for op, start, a in settings():
        if a != "w":
            continue
        decoded = decrypt(op, [w[start:] for w in wires])
        table[op+str(start)] = [sum((x+int(op in MACHINES)) % 83 >= 74 for x in row[16-start:])
                                for row in decoded]
    return table


def main():
    before = perf_counter()
    plants = 0
    for j, text in enumerate((EN, FI)):
        x = [HEAD.index(c) for c in text]
        for op, y in run(x, 8-j, ("swap", "cut")[j], ("continue", "xor")[j], (97, 0)[j], True):
            assert y == x
            plants += 1
    print(plants, "successful plants", flush=True)
    wires = data()
    hist = defaultdict(Counter)
    count = 0
    shortest = 84
    aliases = Counter()
    best = None
    samples = {}
    total = 0
    seen = set()
    exact = 0
    output = GEN/"rank.tsv"
    GEN.mkdir(exist_ok=True, parents=True)
    with output.open("w") as f:
        print("frame","seed","initial","procedure",*PANELS,sep="\t",file=f)
        for start, role, framing in product((0,1,2,16), KEYS, ("base","swap","cut")):
            # Only stream-dependent recipes vary across continued vs reset.
            cases = defaultdict(list)
            skip = 0
            for m, raw in enumerate(wires):
                for name, z in run(raw[start:], m, framing, role, skip):
                    body = bytes(z[16-start:])
                    cases[name].append(body)
                    exact += 1
                    total += len(z)
                if role == "continue":
                    skip += len(raw)-start
            for name, packet in cases.items():
                counts = [len(set(r)) for r in packet]
                info = (start, role, framing, name)
                print(*info,*counts,sep="\t",file=f)
                count += 1
                family = name.split("-")[0]
                hist[family].update(counts)
                if min(counts) < shortest:
                    shortest = min(counts)
                    best = [info, PANELS[counts.index(shortest)], shortest]
                if min(counts) <= 37:
                    for m, r in enumerate(packet):
                        if len(set(r)) <= 37:
                            for shift in (0,1):
                                if all((v-shift)%83 < 37 for v in r):
                                    text = "".join(W[(v-shift)%83] for v in r)
                                    assert bytes((W.index(c)+shift)%83 for c in text) == r
                                    samples[str((info,m,shift))] = text
                seen.add(b"".join(packet))
                aliases["continued" if role == "continue" else "per_message"] += 1
    assert exact == count*9 and count == len(TYPES)*3*4*10
    info = dict(planted=plants, declarations=count, panels=exact, processed=total,
                distinct_packets=len(seen), best=best, counts=aliases, histograms=hist,
                at_most_37=sum(n for h in hist.values() for k,n in h.items() if k<=37),
                outputs=samples, primary_outside74=primary_check(wires), file=digest(output),
                seconds=round(perf_counter()-before,5))
    save("rank.json",info)
    print(info["seconds"],count, exact, total, len(seen), best, info["at_most_37"], samples)
    print("minimum violations of 74",min(min(v) for v in info["primary_outside74"].values()))


if __name__ == "__main__":
    main()
