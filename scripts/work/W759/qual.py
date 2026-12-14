"""W759 checks: generator, SD ranks, tiny exhaustive search vs brute force. Usage: python -I qual.py OUTDIR"""
import itertools
import json
import random
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import w759lib as K  # noqa: E402
import verify759 as V  # noqa: E402


def gen_checks():
    out = {}
    for sn, stop in K.STOPS.items():
        for dr in K.DRAWS:
            seq = K.shuffles_seq(stop, 150, dr)
            if dr == "R":
                w = K.W.shuffles(stop, 150).tolist()
                assert w == seq, (sn, dr)
            for r in range(150):
                assert K.shuffle_row(stop, r, dr) == seq[r]
            for r in (0, 1, 7, 149, 4 ** 12 - 1, 123456, 9999999):
                assert K.shuffle_row(stop, r, dr) == V.indep_shuffle(stop, r, dr), (sn, dr, r)
            out[f"{sn}/{dr}"] = "ok"
    return out


def sd_checks():
    wl = K.wires()
    decks = K.L.decks()
    n = 0
    for B in decks.values():
        for fr in K.FRAMES:
            a = K.sd_ranks(B, wl, fr)
            b = [V.indep_ranks(B, w, fr) for w in wl]
            assert a == b
            n += sum(len(x) for x in a)
    return n


def brute(Z, getrow, Cinv, A, totals, num, depth):
    surv = set()
    for cls in itertools.product((1, 2, 3), repeat=A):
        if totals is not None and tuple(cls.count(c) for c in (1, 2, 3)) != tuple(totals):
            continue
        dec = K.decode_full(Z, getrow, Cinv, list(cls), num, depth)
        if all(len(d) == len(z) for d, z in zip(dec, Z)):
            surv.add(cls)
    return surv


def completions(partial, totals, A):
    free = [j for j in range(A) if partial[j] < 0]
    out = set()
    for fill in itertools.product((1, 2, 3), repeat=len(free)):
        c = list(partial)
        for j, v in zip(free, fill):
            c[j] = v
        if totals is not None and tuple(c.count(x) for x in (1, 2, 3)) != tuple(totals):
            continue
        out.add(tuple(c))
    return out


def tiny(ninst=600, seed=7591):
    rng = random.Random(seed)
    stats = {"inst": 0, "nonempty": 0, "brute_survivors": 0, "planted": 0}
    for k in range(ninst):
        n = rng.randint(6, 12)
        A = rng.randint(3, min(6, n))
        depth = rng.choice((2, 3))
        num = rng.choice(("code", "first"))
        cols = rng.sample(range(n), A)
        Cinv = [-1] * n
        for j, c in enumerate(cols):
            Cinv[c] = j
        rows = {}

        def getrow(r, rows=rows, n=n):
            if r not in rows:
                a = list(range(n))
                random.Random(r * 1000003 + k).shuffle(a)
                rows[r] = a
            return rows[r]
        if rng.random() < 0.5:
            totals = None
        else:
            s = rng.randint(0, min(1, A))
            v = rng.randint(0, A - s)
            totals = (s, v, A - s - v)
        npan = rng.randint(2, 3)
        Z = []
        planted = rng.random() < 0.5
        if planted:
            # true naming consistent with totals
            if totals is None:
                tcls = [rng.choice((1, 2, 3)) for _ in range(A)]
            else:
                tcls = [1] * totals[0] + [2] * totals[1] + [3] * totals[2]
                rng.shuffle(tcls)
            hmask = (1 << (2 * depth)) - 1
            for _ in range(npan):
                h, d, zz = 0, {}, []
                for t in range(rng.randint(5, 14)):
                    j = rng.randrange(A)
                    if num == "first":
                        r = d.setdefault(h, len(d))
                    else:
                        r = h
                    zz.append(getrow(r).index(cols[j]))  # Qd[r][z] = col  -> z = position of col in row
                    h = ((h << 2) | tcls[j]) & hmask
                Z.append(zz)
            stats["planted"] += 1
        else:
            for _ in range(npan):
                Z.append([rng.randrange(n) for _ in range(rng.randint(5, 14))])
        res = K.search(Z, getrow, Cinv, A, totals, num, depth=depth, record=True, keep=10 ** 6)
        assert res.status in ("EMPTY", "SURVIVORS")
        got = set()
        for sv in res.survivors:
            got |= completions(sv, totals, A)
        exp = brute(Z, getrow, Cinv, A, totals, num, depth)
        assert got == exp, (k, len(got), len(exp))
        if planted:
            assert tuple(tcls) in exp
        stats["inst"] += 1
        stats["nonempty"] += bool(exp)
        stats["brute_survivors"] += len(exp)
    return stats


def main():
    out = Path(sys.argv[1])
    out.mkdir(parents=True, exist_ok=True)
    t0 = time.time()
    q = {"generator": gen_checks(), "sd_ranks_checked": sd_checks(), "tiny": tiny()}
    q["seconds"] = round(time.time() - t0, 1)
    (out / "qual.json").write_text(json.dumps(q, indent=1))
    print(json.dumps(q))


if __name__ == "__main__":
    main()
