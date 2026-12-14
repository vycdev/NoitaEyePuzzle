"""W767 post-hoc sensitivity (descriptive, not part of the decision): the second fork of each eye pair modelled as a
second edit after the first, instead of a fresh edit from a common state.
E1/W1 shape: edit k1 at offset 20, edit k2 at offset 28; event X_4(from 20) <= 4 and X_13(from 28) <= 4.
E4/E5 shape: edit k1 at offset 20, edit of 1 letter at offset 27; event X_3(from 20) <= 4 and X_3(from 27) <= 1.
Base D, frame c1, 1,000 accepted trials per (law, language, k1, k2).
Usage: python -I twoedit.py <srcdir> <law,law,...> <N> <out.json>"""
import json
import os
import random
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import w767lib as L  # noqa: E402

SRC, LAWS, N, OUT = sys.argv[1], sys.argv[2].split(","), int(sys.argv[3]), sys.argv[4]
G = L.init(SRC)
PL = 100


def edit_at(rng, text, a, e, k):
    while True:
        r = rng.randrange(len(text) - k)
        rep = text[r:r + k]
        if rep[0] != a[e] and rep[-1] != a[e + k - 1]:
            return a[:e] + rep + a[e + k:]


def xq_from(ga, gb, start, Q):
    diff = [ga[c] != gb[c] for c in range(start, len(ga))]
    if not diff or not diff[0]:
        return None
    return L.xq(diff, Q)


def main():
    t0 = time.time()
    rows = []
    for law in LAWS:
        for lang in ("en", "fi"):
            text, al = G["text"][lang]
            A = len(al)
            base = Dk = G["D"]
            ctx = L.make_ctx(Dk)
            for shape, e2, combos in (("E1W1", 28, [(k1, k2) for k1 in (1, 2, 3, 4) for k2 in (1, 2, 3, 4)]),
                                      ("E4E5", 27, [(k1, 1) for k1 in (1, 2, 3, 4)])):
                for k1, k2 in combos:
                    rng = random.Random(770000 + 1000 * L.LAWS.index(law) + 100 * (lang == "fi") + 10 * k1 + k2
                                        + (5 if shape == "E4E5" else 0))
                    acc = att = ev = f1 = 0
                    while acc < N and att < 400000:
                        att += 1
                        st = rng.randrange(len(text) - PL - 1)
                        a = text[st:st + PL]
                        b = edit_at(rng, text, a, 20, k1)
                        b = edit_at(rng, text, b, e2, k2)
                        if b[e2:e2 + k2] == a[e2:e2 + k2]:
                            continue
                        key = L.make_key(law, A, rng)
                        ga, _ = L.encode(law, key, a, L.start_deck(law, base, "c1"), Dk, ctx)
                        gb, _ = L.encode(law, key, b, L.start_deck(law, base, "c1"), Dk, ctx)
                        if L.has_double(ga) or L.has_double(gb):
                            continue
                        acc += 1
                        x1 = xq_from(ga[:e2], gb[:e2], 20, 4 if shape == "E1W1" else 3)
                        ok1 = x1 is not None and x1 <= 4
                        f1 += ok1
                        if ok1:
                            x2 = xq_from(ga, gb, e2, 13 if shape == "E1W1" else 3)
                            ev += x2 is not None and x2 <= (4 if shape == "E1W1" else 1)
                    rows.append(dict(law=law, lang=lang, shape=shape, k1=k1, k2=k2, n=acc, first_ok=f1, joint=ev))
            print(law, lang, round(time.time() - t0, 1), flush=True)
    json.dump(dict(N=N, rows=rows), open(OUT, "w"), indent=1)


if __name__ == "__main__":
    main()
