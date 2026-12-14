"""W701 extension (declared after the main run, does not change its rule): allow the letter ranks to be ANY block of
A consecutive residues mod 82, [o, o+A-1], instead of 0..A-1. Computes W_any = min over offsets of the needed width.

Algebra (x = o + x'): primer cells absorb o into p. KX-/KXY- (all coefficients +1): offset cancels, W_any = W.
KX+/KXY+: x'[t] = (z[t] - 2o) - x'[t-L], i.e. a shift of 2o on every post-primer cell (41 distinct shifts).
KY: post-primer cells are fixed values y[t] -+ y[t-L]; offset shifts them by o (82 shifts).
Checked against direct per-offset decoding on random cases and on eye settings."""
import json
import random
import sys
import time

import numpy as np

from w701lib import SETTINGS, FRAMES, decode, load_messages, min_width, payload, shuffle, start_deck, y_stream

M = 82


def chain_max_shift(ystreams, L, sign, key, shift):
    pv = np.arange(M, dtype=np.int64)
    maxx = np.full((L, M), -1, dtype=np.int64)
    for Y in ystreams:
        Y = np.asarray(Y, dtype=np.int64)
        n = len(Y)
        B = -(-n // L)
        pad = np.zeros(B * L, dtype=np.int64)
        pad[:n] = Y
        Yb = pad.reshape(B, L)
        valid = (np.arange(B * L) < n).reshape(B, L)
        q = np.arange(B)[:, None]
        if key == "KY":
            a = Yb.copy()
            a[1:] = Yb[1:] - sign * Yb[:-1] - shift
            s = np.zeros((B, 1), dtype=np.int64)
            s[0] = -sign
        else:
            z = Yb.copy()
            if key == "KXY":
                z[1:] = Yb[1:] - sign * Yb[:-1]
            z[1:] -= shift
            if sign == -1:
                a = np.cumsum(z, axis=0)
            else:
                alt = np.where(q % 2 == 0, 1, -1)
                a = alt * np.cumsum(alt * z, axis=0)
            s = (-sign) ** (q + 1)
        vals = (a[:, :, None] + s[:, :, None] * pv[None, None, :]) % M
        vals = np.where(valid[:, :, None], vals, -1)
        np.maximum(maxx, vals.max(axis=0), out=maxx)
    return maxx


def w_direct(ystreams, L, sign, key, o):
    """Independent: decode every chain for every primer value, measure (x - o) mod 82."""
    worst = 0
    for j in range(L):
        best = 999
        for p in range(M):
            mx = -1
            for ys in ystreams:
                xs = {}
                for t in range(j, len(ys), L):
                    k = p if t < L else (xs[t - L] if key == "KX" else ys[t - L] if key == "KY"
                                         else xs[t - L] + ys[t - L])
                    xs[t] = (ys[t] - sign * k) % M
                    mx = max(mx, (xs[t] - o) % M)
            best = min(best, mx)
        worst = max(worst, best)
    return worst + 1


def shifts_for(sign, key):
    if key == "KY":
        return [(o, o) for o in range(M)]
    if sign == 1:
        return [(o, 2 * o) for o in range(41)]
    return [(0, 0)]


def w_any(ystreams, L, sign, key):
    best = (999, None)
    for o, sh in shifts_for(sign, key):
        w = min_width(chain_max_shift(ystreams, L, sign, key, sh))
        if w < best[0]:
            best = (w, o)
    return best


if __name__ == "__main__":
    t0 = time.time()
    rng = random.Random(7011)
    # validation 1: random streams, every offset equals the direct computation
    nval = 0
    for _ in range(150):
        L = rng.randint(1, 6)
        sign = rng.choice([1, -1])
        key = rng.choice(["KX", "KY", "KXY"])
        ys = [[rng.randrange(M) for _ in range(rng.randint(L, 14))] for _ in range(rng.randint(1, 3))]
        o = rng.randrange(M)
        sh = {"KY": o}.get(key, 2 * o if sign == 1 else 0)
        assert min_width(chain_max_shift(ys, L, sign, key, sh)) == w_direct(ys, L, sign, key, o), (L, sign, key, o)
        nval += 1
    print("random validation", nval, round(time.time() - t0, 1), flush=True)
    msgs = load_messages("messages.json")
    DECKS = {"D9": shuffle(9)[0], "D": shuffle(82)[0]}
    ycache = {}
    for b, B in DECKS.items():
        for fr in FRAMES:
            for rot in (0, 1):
                ycache[b, fr, rot] = [y_stream(start_deck(B, m, fr), payload(m, fr), rot)[0] for m in msgs]
    # validation 2: eye settings, a few (L, offset) pairs, direct decoding
    for _ in range(12):
        b, fr, rot, sign, key = rng.choice(SETTINGS)
        L = rng.choice([1, 2, 5, 17, 60, 120])
        o = rng.randrange(M)
        sh = {"KY": o}.get(key, 2 * o if sign == 1 else 0)
        assert min_width(chain_max_shift(ycache[b, fr, rot], L, sign, key, sh)) == \
            w_direct(ycache[b, fr, rot], L, sign, key, o)
        nval += 1
    print("eye validation done", nval, round(time.time() - t0, 1), flush=True)
    out = {"validations": nval, "settings": {}}
    for (b, fr, rot, sign, key) in SETTINGS:
        ys = ycache[b, fr, rot]
        Lmax = max(map(len, ys))
        prof = [w_any(ys, L, sign, key) for L in range(1, Lmax + 1)]
        ws = [w for w, _ in prof]
        name = f"{b}/{fr}/U{rot}/{'+' if sign == 1 else '-'}/{key}"
        i = ws.index(min(ws))
        out["settings"][name] = {"W_any_min": min(ws), "L": i + 1, "offset": prof[i][1],
                                 "W_any_by_L": ws}
        print(name, min(ws), "at L", i + 1, "offset", prof[i][1], round(time.time() - t0, 1), flush=True)
    out["W_any_min_overall"] = min(v["W_any_min"] for v in out["settings"].values())
    out["seconds"] = round(time.time() - t0, 1)
    json.dump(out, open("offsets.json", "w"))
    print("overall", out["W_any_min_overall"])
