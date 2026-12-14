"""Timing/feasibility smoke run: plants only, NO statistic on eye glyphs."""
import random, time
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import w773flib as F
L = F.L
for version in ("N", "P"):
    for lang in ("EN", "FI"):
        rng = random.Random(f"smoke/{version}/{lang}")
        t0 = time.time(); tp = te = ts = 0
        for j in range(15):
            a = time.time(); texts, ks, fails = L.plaintext(rng, lang, version); tp += time.time() - a
            for var in F.VARIANTS:
                a = time.time(); rows = F.encode_variant(var, rng, texts, lang, F.L.D); te += time.time() - a
                for r in rows:
                    assert all(r[c] != r[c - 1] for c in range(2, len(r)))
                a = time.time(); st = F.stats(rows); ts += time.time() - a
        print(version, lang, "per plaintext: gen %.3f enc %.3f stats %.3f s" % (tp / 15, te / 15, ts / 15), flush=True)
# Rpos reader feasibility: share of near-class keys giving a double-free packet (position reader, W679 Rpos)
rng = random.Random("smoke/rpos")
texts, ks, _ = L.plaintext(rng, "EN", "P")
ok = 0
for t in range(2000):
    key = F.nc_key(27, rng, 0.5, "pre")
    cards = rng.sample(range(83), 27)
    good = True
    for tx in texts:
        S = list(F.L.D); pos = {c: i for i, c in enumerate(S)}; prev = None
        for x in tx:
            g = S.index(cards[x])
            if g == prev: good = False; break
            prev = g; S = list(key["U"][x](S))
        if not good: break
    ok += good
print("Rpos double-free packets:", ok, "of 2000 keys")
