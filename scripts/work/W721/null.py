"""W721 matched nulls: (a) 99 random head decks, (b) 99 per-body shuffled passage alignments on D9 and D.
Usage: python null.py decks|shuffle"""
import json
import os
import random
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import w721lib as w
from controls import chance_log10, shuffled_pairs

OUT = w.OUTDIR + "/"


def summarize(r, pairs=None):
    if r["status"] != "ok":
        return [r["status"], None]
    L = r["minL"]
    lc = None
    if L is not None:
        lc, _ = chance_log10(r["_A"], r["_b"], L)
        lc = round(lc, 2)
    return [L, lc]


def run_decks():
    msgs = w.load_messages()
    lengths = [len(m) for m in msgs]
    H = w.hypotheses(w.atlas_pairs())
    B0 = w.decks()["D"]
    rand = w.random_head_decks(B0, 99, 721)
    res = {}
    for di, B in enumerate(rand):
        for rule in w.YRULES:
            kind, frame = rule
            start = w.start_of(kind, frame)
            Lcap = max(lengths) - start - 1
            ys, fails = w.y_streams(B, msgs, rule)
            for kmode in ("const", "clock"):
                for hy, pairs in H.items():
                    r = w.solve_cell(pairs, start, ys, fails, kmode, Lcap)
                    res.setdefault("%s/%s|%s|%s" % (rule[0], rule[1], kmode, hy), []).append(summarize(r))
        print("deck", di, flush=True)
    return res


def run_shuffle():
    msgs = w.load_messages()
    lengths = [len(m) for m in msgs]
    H = w.hypotheses(w.atlas_pairs())
    dk = w.decks()
    res = {}
    for dname in ("D9", "D"):
        B = dk[dname]
        for rule in w.YRULES:
            kind, frame = rule
            start = w.start_of(kind, frame)
            Lcap = max(lengths) - start - 1
            ys, fails = w.y_streams(B, msgs, rule)
            for hy, pairs in H.items():
                rng = random.Random("7210|%s|%s/%s|%s" % (dname, rule[0], rule[1], hy))
                shuf = [shuffled_pairs(pairs, lengths, start, rng) for _ in range(99)]
                for kmode in ("const", "clock"):
                    out = []
                    for sp in shuf:
                        r = w.solve_cell(sp, start, ys, fails, kmode, Lcap)
                        out.append(summarize(r))
                    res["%s|%s/%s|%s|%s" % (dname, rule[0], rule[1], kmode, hy)] = out
            print(dname, rule, flush=True)
    return res


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    t0 = time.time()
    which = sys.argv[1]
    res = run_decks() if which == "decks" else run_shuffle()
    json.dump({"which": which, "res": res, "elapsed": time.time() - t0}, open(OUT + "null_%s.json" % which, "w"))
    print("done", which, round(time.time() - t0, 1))
