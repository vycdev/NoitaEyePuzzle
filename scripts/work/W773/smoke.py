"""Smoke/timing run: builds plants and encodes them; computes NO statistic on the eye glyphs."""
import time, random, sys
import w773lib as L
rng = random.Random(1)
for version in ("P", "N"):
    for lang in ("EN", "FI"):
        t0 = time.time(); f = 0
        for _ in range(20):
            texts, ks, fails = L.plaintext(rng, lang, version); f += fails
        print(version, lang, "plaintext 20:", round(time.time() - t0, 2), "s, panel redraws", f)
texts, ks, _ = L.plaintext(rng, "EN", "P")
for fam in L.FAMILIES:
    t0 = time.time(); red = imp = 0; n = 0
    while n < 10:
        try:
            rows, r = L.encode_packet(fam, rng, texts, "EN"); red += r
        except L.Impossible:
            imp += 1; texts, ks, _ = L.plaintext(rng, "EN", "P"); continue
        st = L.stats(rows); n += 1
        assert L.s3(rows) == L.s3_direct(rows)
    print(fam, round((time.time() - t0) / 10, 3), "s/packet, key redraws", red, "impossible", imp)
