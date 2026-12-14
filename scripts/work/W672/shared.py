"""I: 74 free positions plus one held card per lane, on a single deck."""
from collections import Counter
from functools import lru_cache
from itertools import permutations, product
from time import perf_counter

from literal import S, PM, C0, I, EN, FI, data, inv, PANELS, display, ranks, save
from replay import draws, shuffle
from reserved import initial, ALPHAS

MOVES = ("none","left","used","clock","fixed","fresh","table")
LANES = tuple(range(9))


def scheduler(rows,serial):
    tasks = [(m,t) for m in LANES for t in range(len(rows[m]))]
    if not serial:
        tasks.sort(key=lambda mt: mt[1])
    return tasks


def veto(rows,serial):
    held = C0[:]
    for j,(m,t) in enumerate(scheduler(rows,serial)):
        c = rows[m][t]
        if c in held:
            return dict(matched=j,panel=PANELS[m],index=t,label=c,held_by=PANELS[held.index(c)])
        held[m] = c
    return dict(matched=sum(map(len,rows)))


def constraints(rows,release):
    # i preceding j must avoid j's c0, and j must avoid i's ending
    # unless release is immediate. The complement forces j before i.
    need = [0]*9
    for i in LANES:
        for j in LANES:
            if i==j:
                continue
            if C0[j] in rows[i] or (not release and rows[i][-1] in rows[j]):
                need[i] |= 1<<j
    @lru_cache(None)
    def count(done):
        if done == 511:
            return 1
        return sum(count(done|1<<i) for i in LANES if not (done>>i&1) and not (need[i]&~done))
    ways = count(0)
    # Independent exhaustive enumeration with live occupied labels.
    used = [sum(1<<x for x in set(row)) for row in rows]
    begin = sum(1<<c for c in C0)
    success = 0
    longest = 0
    for order in permutations(LANES):
        occ = begin
        for j,i in enumerate(order):
            if (used[i]&occ) or rows[i][0] == C0[i]:
                longest = max(longest,j)
                break
            occ ^= 1<<C0[i]
            if not release:
                occ |= 1<<rows[i][-1]
        else:
            success += 1
            longest = 9
    assert ways == success
    return dict(orders=ways,max_whole_panels=longest,
                other_nonces=[[x for j,x in enumerate(C0) if i!=j and x in row]
                               for i,row in enumerate(rows)])


def relation(rows):
    assert all(w[0]!=c and all(a!=b for a,b in zip(w,w[1:])) for c,w in zip(C0,rows))
    tick = next((t for t,values in enumerate(zip(*rows)) if len(set(values)) < 9),None)
    if tick is not None:
        i,j = next((i,j) for i in LANES for j in LANES if i<j and rows[i][tick]==rows[j][tick])
        collision = [tick,PANELS[i],PANELS[j],rows[i][tick]]
    else:
        collision = None
    return dict(serial=veto(rows,True),lockstep=veto(rows,False),
                retained=constraints(rows,False),released=constraints(rows,True),tick=collision)


def sequence(n,mode,reverse):
    rng = draws(S,n) if reverse else PM(initial(n)[1])
    def sample():
        return rng(74) if reverse else rng.draw(73)
    def generate():
        return shuffle(rng,I[:74]) if reverse else rng.shuffle(I[:74])
    items = [generate() for _ in range(74 if mode=="table" else 1 if mode=="fixed" else 0)]
    def step(j,x):
        if mode=="fixed":
            return items[0]
        if mode=="table":
            return items[x]
        if mode=="fresh":
            return generate()
        if mode=="left":
            return I[1:74]+[0]
        q = I[:74]
        if mode in ("used","clock"):
            a,b = (x if mode=="used" else j%74),sample()
            q[a],q[b] = q[b],q[a]
        return q
    return step


def encode(rows,n,mode,serial):
    d = list(initial(n)[0])
    update = sequence(n,mode,False)
    result = [[] for _ in LANES]
    for j,(m,t) in enumerate(scheduler(rows,serial)):
        x = rows[m][t]
        assert 0<=x<74
        result[m].append(d[x])
        d[x],d[74+m] = d[74+m],d[x]
        q = update(j,x)
        d[:74] = [d[a] for a in q]
    return result


def decode(rows,n,mode,serial):
    pos = inv(initial(n)[0])
    update = sequence(n,mode,True)
    result = [[] for _ in LANES]
    for j,(m,t) in enumerate(scheduler(rows,serial)):
        x = pos[rows[m][t]]
        if x>=74:
            break
        result[m].append(x)
        dest = inv(update(j,x))
        h = m+74
        pos = [h if v==x else dest[x] if v==h else dest[v] if v<74 else v for v in pos]
    check = encode(result,n,mode,serial)
    assert check == [line[:len(z)] for z,line in zip(result,rows)]
    return result


def main():
    before = perf_counter()
    # Deliberately unequal lengths. Force all ranks in two lanes.
    plant = [I[:74],I[73::-1]]+[ranks(s,ALPHAS[0]) for s in (EN,FI,EN,FI,EN,FI,EN)]
    tests = list(product((9,82),MOVES,(False,True)))
    for n,mode,serial in tests:
        generated = encode(plant,n,mode,serial)
        assert decode(generated,n,mode,serial) == plant
        assert veto(generated,serial)["matched"]==sum(map(len,plant))
        generated[0][0] = C0[8]
        assert not any(decode(generated,n,mode,serial))
    # Nontrivial positive order check, disjoint alphabets and one dependency.
    small = [[i, i+10] for i in LANES]
    small[1][0] = C0[0]
    assert constraints(small,False)["orders"] == 181440
    assert constraints(small,True)["orders"] == 181440
    wires = data()
    counts = {}
    reached = []
    for start in (1,2,16):
        rows = [r[start:] for r in wires]
        result = relation(rows)
        counts[start] = result
        for n,mode,serial in tests:
            z = decode(rows,n,mode,serial)
            assert result["serial" if serial else "lockstep"]["matched"] == sum(map(len,z))
            for m,(values,line) in enumerate(zip(z,rows)):
                if len(values)==len(line):
                    for chart,a in enumerate(ALPHAS):
                        text = display(values,a)
                        assert ranks(text,a)==values
                        reached.append((start,n,mode,serial,PANELS[m],chart,text))
                        print(reached[-1])
    info = dict(settings=len(tests)*3,controls=len(tests),orders_checked=6*362880,
                frames=counts,reached=reached,seconds=round(perf_counter()-before,5))
    save("shared.json",info)
    for k,v in counts.items():
        print(k,v["serial"],v["lockstep"],v["tick"],v["released"]["orders"],
              v["retained"]["orders"],[len(z) for z in v["released"]["other_nonces"]])
    print(info["seconds"])


if __name__=="__main__":
    main()
