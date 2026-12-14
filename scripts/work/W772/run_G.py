"""W772: G(c, kappa) arms through each reader: F (equal letter and equal predecessor class) and K (equal trace
rank / glyph under a random table). Two worker processes. Usage: python -I run_G.py [N] [Nslot]"""
import json
import os
import random
import sys
import time
from multiprocessing import Pool

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import w772lib as X  # noqa: E402

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "out")


def band(task):
    reader, dn, frame, c, ktype, lang, n = task
    A = len(X.L.ALPHA[lang])
    key = "%s/%s/%s/c%d/%s/%s" % (reader, dn, frame, c, ktype, lang)
    rng = random.Random("W772/G/" + key)
    B = X.DK[dn] if dn else X.DK["D"]
    start = {"c1": 1, "c3": 3, "F2U0": 3, "F2U1": 3, "F3U0": 1, "F3U1": 1, "rf": 3}[frame]
    F, K = [], []
    for i in range(n):
        Xl = X.letters(rng, lang, start)
        if ktype == "rand":
            kap = X.kappa_random(rng, c)
        elif ktype == "mod":
            kap = X.kappa_mod(B, c)
        else:
            kap = X.kappa_block(B, c)
        if reader == "RF":
            tabs = X.Tables(rng, A, 83)
            Y, Hk = X.enc_G_rf(Xl, kap, tabs)
        else:
            tabs = X.Tables(rng, A, 82)
            if reader == "SD":
                Y, Hk, msgs = X.enc_G_sd(B, Xl, start, kap, tabs)
                if i < 50:
                    X.check_reads(B, Y, msgs, start, "SD")
            else:
                Y, Hk, msgs = X.enc_G_m(B, Xl, start, frame, kap, tabs)
                if i < 50:
                    X.check_reads(B, Y, msgs, start, frame)
        F.append(X.count_eq2(Xl, Hk))
        K.append(X.count_eq(Y))
    return key, {"F": X.pct(F), "K": X.pct(K)}


if __name__ == "__main__":
    N = int(sys.argv[1]) if len(sys.argv) > 1 else 1000
    NS = int(sys.argv[2]) if len(sys.argv) > 2 else 200
    tasks = []
    for lang in X.LANGS:
        for c in X.CS:
            for dn in ("D9", "D"):
                for fr in ("c1", "c3"):
                    tasks.append(("SD", dn, fr, c, "rand", lang, N))
                    if c != 83:
                        tasks.append(("SD", dn, fr, c, "mod", lang, NS))
                        tasks.append(("SD", dn, fr, c, "block", lang, NS))
                for fr in ("F2U0", "F2U1", "F3U0", "F3U1"):
                    tasks.append(("M", dn, fr, c, "rand", lang, N))
            tasks.append(("RF", None, "rf", c, "rand", lang, N))
            if c != 83:
                tasks.append(("RF", "D", "rf", c, "mod", lang, NS))
                tasks.append(("RF", "D", "rf", c, "block", lang, NS))
    t0 = time.time()
    res = {"N": N, "Nslot": NS, "bands": {}}
    with Pool(2) as pool:
        for key, v in pool.imap_unordered(band, tasks):
            res["bands"][key] = v
            print(key, v["F"]["0.1"], v["F"]["5"], v["F"]["50"], "K5", v["K"]["5"], round(time.time() - t0, 1), flush=True)
    res["rejected_trees"] = X.letters.rejected
    res["seconds"] = round(time.time() - t0, 1)
    json.dump(res, open(os.path.join(OUT, "G.json"), "w"), indent=1)
