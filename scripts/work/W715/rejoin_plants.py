"""W715 Part C mechanism check on plants: same-length word swap, common suffix; does the glyph stream fall back
into step after the common space, and does it stay in step?"""
import sys, json, random
import w715lib as L
from controls import make_vocab, excerpt, word_swap
rng = random.Random(7151)
dk = L.decks()
texts = {27: L.norm_text(L.ROOT / "data/reference_texts/kalevala_english_pg5186.txt", 27),
         30: L.norm_text(L.ROOT / "data/reference_texts/kalevala_finnish_pg7000.txt", 30)}
vocab = {A: make_vocab(t, A) for A, t in texts.items()}
out = {}
for cell in L.cells(dk):
    for A in (27, 30):
        n = 0; first_ok = 0; full_rejoin = 0; runs = []
        while n < 50:
            xs, _ = excerpt(texts[A], rng.randrange(len(texts[A]) - 3000), 80, A)
            # same-length swap of the last complete word ending before position 40
            import controls
            controls.rng = rng
            sw = word_swap(xs, 20, 40, vocab[A], A)
            if sw is None:
                continue
            ys, (i0, j0) = sw
            key = [rng.randrange(82) for _ in range(33)]
            prev = cell.B[0] if cell.frame == "c1" else 5
            ca = L.encode(cell, xs, prev, lambda j: key[j], A)
            cb = L.encode(cell, ys, prev, lambda j: key[j], A)
            n += 1
            t = j0 + 1
            first_ok += ca[t] == cb[t]
            agree_rest = sum(ca[u] == cb[u] for u in range(t, len(ca)))
            full_rejoin += agree_rest == len(ca) - t
            # longest run of agreement after the space
            best = run = 0
            for u in range(t, len(ca)):
                run = run + 1 if ca[u] == cb[u] else 0; best = max(best, run)
            runs.append(best)
        out[f"{cell.name}/{A}"] = {"pairs": n, "first_letter_same_glyph": first_ok, "full_rejoin": full_rejoin,
                                   "longest_run_if_not_full": sorted(r for r in runs if r < 80 - 1)[-5:]}
tot = sum(v["pairs"] for v in out.values()); f = sum(v["first_letter_same_glyph"] for v in out.values())
fr = sum(v["full_rejoin"] for v in out.values())
print("pairs", tot, "first letter same glyph", f, "full rejoin to end", fr)
for k, v in out.items():
    print(k, v)
json.dump({"pairs": tot, "first_same": f, "full_rejoin": fr, "cells": out},
          open(L.OUT / "rejoin_plants.json", "w"), indent=1)
