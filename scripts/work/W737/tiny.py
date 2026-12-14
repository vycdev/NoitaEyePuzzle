"""W737 tiny exhaustive controls: all set partitions of a small deck vs the primary method (Random(737))."""
import json
import random
import sys
import time
from w737lib import Setting, R, count_covers, event_states, P, G


def set_partitions(n):
    def rec(i, blocks):
        if i == n:
            yield [list(b) for b in blocks]
            return
        for b in blocks:
            b.append(i)
            yield from rec(i + 1, blocks)
            b.pop()
        blocks.append([i])
        yield from rec(i + 1, blocks)
        blocks.pop()
    yield from rec(0, [])


def direct_ok(part, evp, st):
    owner = {}
    for b in part:
        for z in b:
            owner[z] = sorted(b)
    for ev in evp:
        for t, (x, y) in enumerate(ev):
            lst = [z for z in owner[x] if z != y]
            if lst[R(len(lst), st[t])] != x:
                return False
    return True


def planted_events(rng, N, npan, L, h, s0, init_excl):
    k = rng.randint(2, max(2, N - 2))
    # random scattered partition into k pools
    slots = list(range(N))
    rng.shuffle(slots)
    cuts = sorted(rng.sample(range(1, N), k - 1))
    pools = [sorted(slots[a:b]) for a, b in zip([0] + cuts, cuts + [N])]
    st = event_states(s0, h, L + 2)
    evp = []
    for _ in range(npan):
        prev = init_excl
        ev = []
        prevletter = None
        for t in range(L):
            # choose letter; favour repeats sometimes (doubled letters)
            if prevletter is not None and rng.random() < 0.3:
                li = prevletter
            else:
                li = rng.randrange(k)
            lst = [z for z in pools[li] if z != prev]
            if not lst:
                li = rng.choice([i for i in range(k) if [z for z in pools[i] if z != prev]])
                lst = [z for z in pools[li] if z != prev]
            x = lst[R(len(lst), st[t])]
            ev.append((x, -1 if prev is None else prev))
            prev = x
            prevletter = li
        evp.append(ev)
    return evp, st, pools


def random_events(rng, N, npan, L, h, s0, init_excl):
    st = event_states(s0, h, L + 2)
    evp = []
    for _ in range(npan):
        prev = init_excl
        ev = []
        for t in range(L):
            x = rng.choice([z for z in range(N) if z != prev])
            ev.append((x, -1 if prev is None else prev))
            prev = x
        evp.append(ev)
    return evp, st


def main(ncases):
    rng = random.Random(737)
    mism = 0
    rows = []
    t0 = time.time()
    for case in range(ncases):
        N = rng.choice([6, 7, 8, 9])
        npan = rng.choice([2, 3])
        L = rng.randint(5, 14)
        h = rng.choice([1, 2, 3, 4])
        s0 = rng.randrange(1, P - 1)
        init_excl = rng.choice([None, rng.randrange(N)])
        kind = "planted" if case % 2 == 0 else "random"
        if kind == "planted":
            evp, st, pools = planted_events(rng, N, npan, L, h, s0, init_excl)
        else:
            evp, st = random_events(rng, N, npan, L, h, s0, init_excl)
            pools = None
        S = Setting(evp, st, nslots=N, mmax=N)
        domR = S.card_level("rel")
        domB = S.card_level("B")
        pls, nodes, capped = S.enumerate_pools(domB)
        brute = {}
        valid_parts = []
        for part in set_partitions(N):
            if direct_ok(part, evp, st):
                brute[len(part)] = brute.get(len(part), 0) + 1
                valid_parts.append(part)
        meth = {}
        for A in range(1, N + 1):
            c, cp = count_covers(pls, A, N=N)
            if c:
                meth[A] = c
        ok = brute == meth
        # every valid partition's members must be live in both card-level doms
        for part in valid_parts:
            for b in part:
                if len(b) < 2:
                    continue
                b = sorted(b)
                m = len(b)
                for r, x in enumerate(b):
                    if r not in domB.get(m, {}).get(x, {}):
                        ok = False
                    if r not in domR.get(m, {}).get(x, {}):
                        ok = False
        planted_found = None
        if pools is not None:
            planted_found = len(pools) in brute
        if not ok:
            mism += 1
        rows.append({"case": case, "kind": kind, "N": N, "npan": npan, "L": L, "h": h,
                     "excl": init_excl, "brute": brute, "method": meth, "agree": ok,
                     "planted_valid": planted_found})
    summ = {"cases": ncases, "mismatches": mism,
            "nonzero_nontrivial": sum(1 for r in rows if any(k < r["N"] for k in r["brute"])),
            "planted_valid": sum(1 for r in rows if r["planted_valid"]),
            "planted_cases": sum(1 for r in rows if r["kind"] == "planted"),
            "seconds": round(time.time() - t0, 1)}
    print(json.dumps(summ))
    json.dump({"summary": summ, "rows": rows}, open("tiny_results.json", "w"), indent=0)


if __name__ == "__main__":
    main(int(sys.argv[1]) if len(sys.argv) > 1 else 200)
