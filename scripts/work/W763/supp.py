"""W763 post-hoc supplement (declared after the first FI30 D9/c1 stage counts and the smoke examples were seen):
how many stage-1 substitutions also keep natural word pairs? A variant is 'bigram-natural' if every replaced token
forms, with its left and right neighbouring tokens (replaced neighbours taken as replaced), word bigrams that occur
in the same book. Descriptive only, not part of the rule. Usage: python -I supp.py OUT LANG"""
import json
import os
import sys
from itertools import product

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import w763lib as V  # noqa: E402
W, L = V.W, V.L

OUT, LANG = sys.argv[1], sys.argv[2]
wires = L.load_wires()
decks = L.decks()
bk = V.Book(LANG)
toks = bk.text.split(" ")
BIG = set(zip(toks, toks[1:]))
# token index by start position
starts = []
p = 0
for t in toks:
    starts.append(p)
    p += len(t) + 1
tok_at = {s: i for i, s in enumerate(starts)}


def natural(o, tokres, cap=200000):
    """tokres: [(s0, w, S, R)]; returns (n natural variants (capped), first natural variant)."""
    idx = [tok_at[s0] for s0, *_ in tokres]
    n = 0
    first = None
    for combo in product(*[r[3] for r in tokres]):
        rep = dict(zip(idx, combo))
        ok = True
        for i in idx:
            for a, b in ((i - 1, i), (i, i + 1)):
                if a < 0 or b >= len(toks):
                    continue
                if (rep.get(a, toks[a]), rep.get(b, toks[b])) not in BIG:
                    ok = False
                    break
            if not ok:
                break
        if ok:
            n += 1
            if first is None:
                first = rep
        if n >= cap:
            break
    return n, first


def show(o, Lc, rep):
    seg_toks = []
    i = tok_at[o]
    while starts[i] < o + Lc + 15 and i < len(toks):
        seg_toks.append(i)
        i += 1
    a = " ".join(toks[j] for j in seg_toks)
    b = " ".join(rep.get(j, toks[j]) for j in seg_toks)
    return a, b


res = {"lang": LANG, "bigrams": len(BIG)}
for b, st in V.FRAMES:
    ys = V.ranks(decks[b], wires, st)
    for side in ("E1", "E4"):
        K = V.fork_mask(ys, side, st)
        Lc = V.SIDES[side][2] - st + 1
        offs = [int(o) for o in bk.eligible(Lc)]
        n_ok = n_nat = 0
        ex = []
        for o in offs:
            r = V.stage1(bk, o, K)
            if r[0] != "ok":
                continue
            n_ok += 1
            n, first = natural(o, r[1])
            if n:
                n_nat += 1
                if len(ex) < 12:
                    a, c = show(o, Lc, first)
                    ex.append({"offset": o, "variants_natural": n, "base": a, "partner": c})
        res[f"{b}/c{st}/{side}"] = {"stage1_ok": n_ok, "bigram_natural": n_nat, "examples": ex}
        print(LANG, b, st, side, n_ok, n_nat, flush=True)
json.dump(res, open(f"{OUT}/supp_{LANG}.json", "w", encoding="utf-8"), indent=1, ensure_ascii=False)
