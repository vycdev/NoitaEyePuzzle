"""W772 named checks. (1) W725's row machine (12 cells per m = 1..4; fixed random injective rank per letter, random
permanent bits): F, K_rank (SD rank of output), K_glyph. (2) W756's row construction (all 48 cells, random pi,
supplied digit tape, r0 = A): F (= H1 inputs) and K. 200 plants per cell. Usage: python -I named.py [n]"""
import json
import os
import random
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import w772lib as X  # noqa: E402

sys.path.insert(0, os.path.join(HERE, "..", "w756"))
import w756lib as V  # noqa: E402

OUT = os.path.join(HERE, "..", "out")
P = 2147483647


def draw_round(s, n):  # W709/W725: s <- G s mod p, then floor(((n-1)s + p//2)/p)
    s = 16807 * s % P
    return s, ((n - 1) * s + P // 2) // P


def deal(nswaps):
    d, s = list(range(83)), 234899046
    for i in range(82, 82 - nswaps, -1):
        s, j = draw_round(s, i + 1)
        d[i], d[j] = d[j], d[i]
    return d, s


def w725_cells():
    out = []
    for stop, n in (("D9", 9), ("D", 82), ("D1", 83)):
        b, s = deal(min(n, 82))
        if n == 83:
            s, j = draw_round(s, 1)
            assert j == 0
        assert s == {9: 1465118639, 82: 278659395, 83: 1914101305}[n]
        assert b == X.DK["D9" if stop == "D9" else "D"]
        p = []
        for _ in range(2):
            row = list(range(82))
            for k in range(81, 0, -1):
                s, j = draw_round(s, k + 1)
                row[k], row[j] = row[j], row[k]
            p.append(row)
        for d in ("g", "s"):
            rows = p if d == "g" else [[r.index(k) for k in range(82)] for r in p]
            for f in (1, 3):
                out.append((stop, d, f, b, rows))
    return out


def physical(B, rows, previous, history):  # W725 model.physical, ported verbatim (lists for bytes)
    row = [k for k in B if k != previous]
    for bit in history:
        row = [row[i] for i in rows[bit]]
    return row


def compose(rows, hist):
    """index map rho with physical(...)[r] = (B minus prev)[rho[r]]."""
    rho = list(range(82))
    for bit in hist:  # physical applies oldest first: new[i] = old[rows[bit][i]]
        rho = [rho[rows[bit][i]] for i in range(82)]
    return rho


def run_w725(n):
    res = {}
    for stop, d, f, B, rows in w725_cells():
        pos = X.L.inv(B)
        for m in (1, 2, 3, 4):
            rhos = {}
            for lang in X.LANGS:
                A = len(X.L.ALPHA[lang])
                key = "%s-%s-c%d-m%d/%s" % (stop, d, f, m, lang)
                rng = random.Random("W772/w725/" + key)
                F, KR, KG = [], [], []
                for i in range(n):
                    Xl = X.letters(rng, lang, f)
                    r = rng.sample(range(82), A)
                    bits = [rng.randrange(2) for _ in range(A)]
                    Y = X.np.full((9, X.CMAX), -1, dtype=X.np.int64)
                    G = X.np.full((9, X.CMAX), -1, dtype=X.np.int64)
                    H = X.np.full((9, X.CMAX), -1, dtype=X.np.int64)
                    for p in range(9):
                        prev = B[0] if f == 1 else 5
                        hist = ()
                        for c in range(f, X.LENS[p]):
                            x = int(Xl[p, c])
                            rho = rhos.get(hist)
                            if rho is None:
                                rho = rhos[hist] = compose(rows, hist)
                            y = rho[r[x]]
                            g = B[y] if y < pos[prev] else B[y + 1]
                            if i == 0:
                                assert physical(B, rows, prev, hist)[r[x]] == g
                                assert [k for k in B if k != prev].index(g) == y
                            Y[p, c], G[p, c], H[p, c] = y, g, int("1" + "".join(map(str, hist)), 2)
                            hist = (hist + (bits[x],))[-m:]
                            prev = g
                    F.append(X.count_eq2(Xl, H))
                    KR.append(X.count_eq(Y))
                    KG.append(X.count_eq(G))
                res[key] = {"F": X.pct(F), "K_rank": X.pct(KR), "K_glyph": X.pct(KG)}
                print(key, res[key]["F"]["0.1"], res[key]["K_rank"]["5"], res[key]["K_glyph"]["5"], flush=True)
    return res


def run_w756(n):
    res = {}
    for cid in range(len(V.CELLS)):
        cell = V.Cell(cid)
        assert list(cell.B) == list(X.DK["D9" if cell.start == 0 else "D"])
        lang = cell.lang
        A = cell.A
        f = cell.frame
        key = cell.label()
        rng = random.Random("W772/w756/%d" % cid)
        F, K = [], []
        for i in range(n):
            Xl = X.letters(rng, lang, f)
            pi = list(range(A))
            rng.shuffle(pi)
            H, _ = X.hist_letters(Xl, f, "H1", rng, A)
            Y = X.np.full((9, X.CMAX), -1, dtype=X.np.int64)
            for p in range(9):
                js = [int(v) for v in Xl[p, f:X.LENS[p]]]
                ys = V.emit_y(cell, A, pi, cell.tape, js)
                Y[p, f:X.LENS[p]] = ys
                if i == 0:
                    wire = V.encode_wire(cell, X.EYES[p][:f], A, pi, cell.tape, js)
                    assert V.trace(cell, wire) == ys
                    assert V.decode_literal(cell, ys, A, pi, cell.tape) == (js, None)
            F.append(X.count_eq2(Xl, H))
            K.append(X.count_eq(Y))
        res["%d %s" % (cid, key)] = {"F": X.pct(F), "K": X.pct(K)}
        print(cid, key, res["%d %s" % (cid, key)]["F"]["0.1"], res["%d %s" % (cid, key)]["K"]["5"], flush=True)
    return res


if __name__ == "__main__":
    n = int(sys.argv[1]) if len(sys.argv) > 1 else 200
    t0 = time.time()
    out = {"n": n, "w756": run_w756(n)}
    out["w725"] = run_w725(n)
    out["seconds"] = round(time.time() - t0, 1)
    json.dump(out, open(os.path.join(OUT, "named.json"), "w"), indent=1)
