"""W767 checks 1-2: independent card-list reimplementation of RT, U2 (move-to-front) and U17; no doubles and
decoding by slot lookup for every law. Usage: python -I checks.py <srcdir> <out.json>"""
import json
import os
import random
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import w767lib as L  # noqa: E402

SRC, OUT = sys.argv[1], sys.argv[2]
G = L.init(SRC)
D = G["D"]


# ------------------------------------------------------------- implementation 2: card -> slot dictionaries
def card_at(pos, slot):
    hits = [c for c, s in pos.items() if s == slot]
    assert len(hits) == 1
    return hits[0]


def indep_encode(law, key, text, base):
    pos = {c: i for i, c in enumerate(base)}
    out = []
    for x in text:
        r = key["slots"][x]
        c = card_at(pos, r)
        out.append(c)
        if law == "RT":
            a, b = key["tr"][x]
            ca, cb = card_at(pos, a), card_at(pos, b)
            pos[ca], pos[cb] = b, a
        elif law == "W679:U2":          # move the printed card to the front, the ones above it shift down one
            for cc in pos:
                if pos[cc] < r:
                    pos[cc] += 1
            pos[c] = 0
        elif law == "W679:U17":         # ring advance (every card one slot later, last to first), then swap r, D[r]
            for cc in pos:
                pos[cc] = (pos[cc] + 1) % 83
            j = D[r] % 83
            ca, cb = card_at(pos, r), card_at(pos, j)
            pos[ca], pos[cb] = j, r
        else:
            raise ValueError(law)
    return out


def check1():
    res = {}
    for law in ("RT", "W679:U2", "W679:U17"):
        bad = 0
        tot = 0
        for lang in ("en", "fi"):
            text, al = G["text"][lang]
            A = len(al)
            for base_name in ("D", "D9"):
                base = G[base_name]
                ctx = L.make_ctx(D)
                rng = random.Random(76701 + len(res))
                for i in range(75):
                    k = 1 + i % 4
                    a, b = L.make_pair(rng, text, k)
                    key = L.make_key(law, A, rng)
                    for t in (a, b):
                        g1, _ = L.encode(law, key, t, list(base), D, ctx)
                        g2 = indep_encode(law, key, t, base)
                        tot += 1
                        bad += g1 != g2
        res[law] = dict(compared=tot, mismatches=bad)
    return res


# ------------------------------------------------------------- check 2: no doubles, decoding by tracked deck
def decode(law, key, glyphs, base, frame, ctx, A):
    letters = []
    if law == "SD0":
        prev = base[0]
        for t, g in enumerate(glyphs):
            lst = [c for c in base if c != prev]
            y = lst.index(g)
            inv = {v: x for x, v in enumerate(key[t])}
            letters.append(inv[y])
            prev = g
        return letters
    for g in glyphs:
        S, _ = None, None
        _, S = L.encode(law, key, letters, L.start_deck(law, base, frame), D, ctx)
        r = S.index(g)
        if law.startswith("M:"):
            inv = {y: x for x, y in enumerate(key["ys"])}
            letters.append(inv[r - 1])
        else:
            inv = {s: x for x, s in enumerate(key["slots"])}
            letters.append(inv[r])
    return letters


def check2():
    res = {}
    for law in L.LAWS + L.CONTROLS:
        frames = ("c1", "c3") if law.startswith("M:") else ("c1",)
        ok = bad = dbl = 0
        for lang in ("en", "fi"):
            text, al = G["text"][lang]
            A = len(al)
            for frame in frames:
                base = G["D"]
                ctx = L.make_ctx(D)
                ctx["pos"] = {c: i for i, c in enumerate(base)}
                rng = random.Random(76702)
                got = 0
                while got < 25:
                    rec, (a, b, key, ga, gb) = L.one_trial(law, A, rng, text, base, D, ctx, frame, 1 + got % 4)
                    if rec is None:
                        continue
                    got += 1
                    for t, g in ((a, ga), (b, gb)):
                        dbl += L.has_double(g)
                        if decode(law, key, g, base, frame, ctx, A) == list(t):
                            ok += 1
                        else:
                            bad += 1
        res[law] = dict(decoded_ok=ok, decoded_bad=bad, doubles=dbl)
        print(law, res[law], flush=True)
    return res


if __name__ == "__main__":
    r1 = check1()
    print("check1", r1, flush=True)
    r2 = check2()
    json.dump(dict(check1=r1, check2=r2), open(OUT, "w"), indent=1)
