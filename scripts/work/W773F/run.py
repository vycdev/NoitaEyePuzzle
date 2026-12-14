"""W773F plants (no eye glyphs). Usage: python -I run.py <arm D|R> <n> <gen>   (two worker processes)"""
import json, os, random, sys, time
from multiprocessing import Pool
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
CH = 2500
KEYS = ("X", "S2", "S3", "S4", "S5s", "S6", "M18", "S5")


def chunk(arg):
    arm, version, lang, j0, j1, gen = arg
    import w773flib as F
    decks = F.random_decks()
    cols = {v: {k: [] for k in KEYS} for v in F.VARIANTS}
    t0 = time.time()
    for j in range(j0, j1):
        rng = random.Random(f"773F/{arm}/{version}/{lang}/{j}")
        texts, ks, _ = F.L.plaintext(rng, lang, version)
        deck = F.L.D if arm == "D" else decks[j % 8]
        for var in F.VARIANTS:
            rows = F.encode_variant(var, rng, texts, lang, deck)
            for r in rows:
                assert all(r[c] != r[c - 1] for c in range(2, len(r))), "double"
            st = F.stats(rows)
            for k in KEYS:
                cols[var][k].append(st[k])
    fn = os.path.join(gen, f"chunk_{arm}_{version}_{lang}_{j0}.json")
    json.dump(cols, open(fn, "w"))
    return arm, version, lang, j0, round(time.time() - t0, 1)


if __name__ == "__main__":
    arm, n, gen = sys.argv[1], int(sys.argv[2]), sys.argv[3]
    os.makedirs(gen, exist_ok=True)
    tasks = [(arm, v, l, j0, min(n, j0 + CH), gen) for v in ("P", "N") for l in ("EN", "FI") for j0 in range(0, n, CH)]
    t0 = time.time()
    with Pool(2) as pool:
        for r in pool.imap_unordered(chunk, tasks):
            print(*r, flush=True)
    import w773flib as F
    for v in ("P", "N"):
        for l in ("EN", "FI"):
            merged = {var: {k: [] for k in KEYS} for var in F.VARIANTS}
            for j0 in range(0, n, CH):
                c = json.load(open(os.path.join(gen, f"chunk_{arm}_{v}_{l}_{j0}.json")))
                for var in F.VARIANTS:
                    for k in KEYS:
                        merged[var][k] += c[var][k]
            json.dump(merged, open(os.path.join(gen, f"cells_{arm}_{v}_{l}.json"), "w"))
    print("total", round(time.time() - t0, 1))
