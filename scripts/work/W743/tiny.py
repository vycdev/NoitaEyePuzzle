"""W743 tiny exhaustive controls: brute force over every set partition (physical pause-law decoding) vs the primary
DFS (and the independent search if importable), for every pool count. Usage: python tiny.py NCASES [seed]"""
import json
import random
import sys
from collections import Counter
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))

from w743lib import Search, Profile, P, G, R

try:
    import w743indep as IND
except ImportError:  # pragma: no cover
    IND = None


def set_partitions(n):
    """All set partitions of range(n) as lists of blocks (restricted growth strings)."""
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


def decode_ok(blocks, panels, s0):
    """panels: list of (initial barred slot or -1, list of slots). Physical pause law."""
    owner = {}
    for b in blocks:
        for z in b:
            owner[z] = b
    for bar, seq in panels:
        s = s0
        prev = bar
        for x in seq:
            lst = [z for z in owner[x] if z != prev]
            if x not in lst:
                return False
            if len(lst) > 1:
                s = G * s % P
                if lst[R(len(lst), s)] != x:
                    return False
            prev = x
    return True


def encode(blocks, letters, panels_text, s0, bars):
    out = []
    for bar, text in zip(bars, panels_text):
        s = s0
        prev = bar
        seq = []
        for ch in text:
            lst = [z for z in blocks[ch] if z != prev]
            if not lst:
                return None
            if len(lst) == 1:
                x = lst[0]
            else:
                s = G * s % P
                x = lst[R(len(lst), s)]
            seq.append(x)
            prev = x
        out.append((bar, seq))
    return out


def make_case(rng):
    n = rng.randint(6, 9)
    s0 = rng.randrange(1, P)
    npan = rng.randint(2, 3)
    bar = rng.randrange(n) if rng.random() < 0.5 else -1
    if rng.random() < 0.5:
        # planted: random scattered partition with singletons and pairs
        slots = list(range(n))
        rng.shuffle(slots)
        blocks = []
        i = 0
        while i < n:
            sz = rng.choice([1, 1, 2, 2, 3, 4])
            blocks.append(sorted(slots[i:i + sz]))
            i += sz
        for _ in range(50):
            texts = []
            for _p in range(npan):
                L = rng.randint(5, 14)
                t = []
                for _ in range(L):
                    ch = rng.randrange(len(blocks))
                    if t and t[-1] == ch and len(blocks[ch]) == 1:
                        continue
                    if rng.random() < 0.3 and t and len(blocks[t[-1]]) >= 2:
                        ch = t[-1]
                    t.append(ch)
                texts.append(t)
            bars = [bar] * npan
            pan = encode(blocks, None, texts, s0, bars)
            if pan and all(len(sq) > 0 for _, sq in pan):
                ok = all(a != b for _, sq in pan for a, b in zip(sq, sq[1:]))
                if ok and all(sq[0] != b for b, sq in pan):
                    return n, s0, pan, "plant", blocks
    pan = []
    for _p in range(npan):
        L = rng.randint(5, 14)
        seq = []
        prev = bar
        for _ in range(L):
            x = rng.randrange(n)
            while x == prev:
                x = rng.randrange(n)
            seq.append(x)
            prev = x
        pan.append((bar, seq))
    return n, s0, pan, "random", None


def dfs_counts(n, s0, pan, mod=None):
    evp = [[(x, (bar if t == 0 else seq[t - 1])) for t, x in enumerate(seq)] for bar, seq in pan]
    out = {}
    for A in range(1, n + 1):
        pf = Profile(A, None, N=n)
        if mod is None:
            s = Search(evp, s0, pf, nslots=n, cap=10**7, cpu_cap=1e9, leafcap=10**8).run()
            assert not s.capped and not s.leafcapped
            out[A] = s.total
        else:
            out[A] = mod.count_all(evp, s0, A, n)
    return out


def main():
    ncases = int(sys.argv[1]) if len(sys.argv) > 1 else 100
    seed = int(sys.argv[2]) if len(sys.argv) > 2 else 743
    rng = random.Random(seed)
    stats = Counter()
    bad = []
    for case in range(ncases):
        n, s0, pan, kind, blocks = make_case(rng)
        brute = Counter()
        for bl in set_partitions(n):
            if decode_ok(bl, pan, s0):
                brute[len(bl)] += 1
        d = dfs_counts(n, s0, pan)
        ind = dfs_counts(n, s0, pan, IND) if IND is not None else None
        for A in range(1, n + 1):
            if d[A] != brute[A] or (ind is not None and ind[A] != brute[A]):
                bad.append((case, A, brute[A], d[A], None if ind is None else ind[A]))
        stats[kind] += 1
        stats["nonzero"] += sum(1 for A in brute if brute[A])
        if kind == "plant":
            stats["plant_found"] += int(brute[len(blocks)] > 0 and d[len(blocks)] > 0)
            pauses = 0
            stats["plant_singletons"] += sum(1 for b in blocks if len(b) == 1)
            stats["plant_pairs"] += sum(1 for b in blocks if len(b) == 2)
        if pan[0][0] >= 0:
            stats["barred_initial"] += 1
        stats["partitions"] += sum(brute.values())
    res = {"cases": ncases, "seed": seed, "stats": dict(stats), "mismatches": bad[:50], "n_mismatch": len(bad),
           "independent": IND is not None}
    print(json.dumps(res))
    json.dump(res, open(f"tiny_{seed}.json", "w"), indent=1)


if __name__ == "__main__":
    main()
