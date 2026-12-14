"""W773 plants: n packets per (version, family, language); statistics only, no eye glyphs.
Usage: python -I run.py <n> <outdir>   (two worker processes)"""
import json
import os
import random
import sys
import time
from multiprocessing import Pool

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))


def cell(arg):
    version, fam, lang, n, outdir = arg
    import w773lib as L
    rng = random.Random(f"773/{version}/{fam}/{lang}")
    t0 = time.time()
    recs = []
    impossible = key_redraws = panel_redraws = 0
    while len(recs) < n:
        texts, ks, fails = L.plaintext(rng, lang, version)
        panel_redraws += fails
        try:
            rows, red = L.encode_packet(fam, rng, texts, lang)
        except L.Impossible:
            impossible += 1
            continue
        key_redraws += red
        for r in rows:
            assert all(r[c] != r[c - 1] for c in range(2, len(r))), "adjacent double"
            assert len(r) == L.LENS[rows.index(r)]
        st = L.stats(rows)
        st["X"] = [-1 if x is None else x for x in st["X"]]
        st["ks"] = list(ks)
        recs.append(st)
    out = dict(version=version, family=fam, lang=lang, n=n, impossible=impossible, key_redraws=key_redraws,
               panel_redraws=panel_redraws, seconds=round(time.time() - t0, 1),
               cols={k: [r[k] for r in recs] for k in ("X", "S2", "S3", "S4", "S5", "S6", "lit", "ks")})
    json.dump(out, open(os.path.join(outdir, f"cell_{version}_{fam}_{lang}.json"), "w"))
    return version, fam, lang, out["seconds"], impossible, key_redraws


if __name__ == "__main__":
    n = int(sys.argv[1])
    outdir = sys.argv[2]
    os.makedirs(outdir, exist_ok=True)
    import w773lib as L
    tasks = [(v, f, l, n, outdir) for v in ("P", "N") for f in L.FAMILIES for l in ("EN", "FI")]
    t0 = time.time()
    with Pool(2) as pool:
        for r in pool.imap_unordered(cell, tasks):
            print(*r, flush=True)
    print("total", round(time.time() - t0, 1))
