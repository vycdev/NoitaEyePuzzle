"""W767 eye input: forks (L, Q) of E1/W1 and E4/E5, M18 of E4/E5 c25-42, 8 relabelled packets.
Usage: python -I eyes.py <srcdir> <out.json>"""
import json
import os
import random
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import w767lib as L  # noqa: E402

SRC, OUT = sys.argv[1], sys.argv[2]
G = L.init(SRC)
W = G["w766"]


def forks(M):
    """W758F's reading: first fork at c25 (E1/W1) and c21 (E4/E5); two forks per pair."""
    out = []
    for a, b, start in (("E1", "W1", 25), ("E4", "E5", 21)):
        x, y = M[W.IDX[a]], M[W.IDX[b]]
        eq = [x[i] == y[i] for i in range(min(len(x), len(y)))]
        assert not eq[0] and all(eq[1:start])
        i = start
        while True:
            assert not eq[i]
            j = i
            while not eq[j]:
                j += 1
            Lf = j - i
            q = j
            while eq[q]:
                q += 1
            out.append(dict(pair=a + "/" + b, fork_start=i, L=Lf, Q=q - j))
            if len(out) in (2, 4):
                break
            i = q
    return out


def m18_eye(M):
    x, y = M[W.IDX["E4"]], M[W.IDX["E5"]]
    cards = set()
    for c in range(25, 43):
        if x[c] != y[c]:
            cards.add(x[c])
            cards.add(y[c])
    sig = W.sigma_extent(x, y, 25)
    return len(cards), sig["L"]


def main():
    M = W.load_messages(os.path.join(SRC, "messages.json"))
    M2 = W.load_trigrams(os.path.join(SRC, "trigrams.csv"))
    assert M == M2, "trigram rebuild differs"
    assert [m[0] for m in M] == G["D"][74:]
    F = forks(M)
    LQ = [(f["L"], f["Q"]) for f in F]
    assert LQ == L.EYE_FORKS, LQ
    m18, sigL = m18_eye(M)
    rng = random.Random(767)
    packets = []
    for i in range(8):
        perm = list(range(83))
        rng.shuffle(perm)
        Mr = [[m[0]] + [perm[g] for g in m[1:]] for m in M]
        Fr = forks(Mr)
        mr, sr = m18_eye(Mr)
        packets.append(dict(forks=[(f["L"], f["Q"]) for f in Fr], m18=mr, sigma_L=sr,
                            identical=([(f["L"], f["Q"]) for f in Fr] == LQ and mr == m18 and sr == sigL)))
    res = dict(forks=F, LQ=LQ, m18_E4E5_c25_42=m18, sigma_extent_from_c25=sigL, relabelled=packets,
               trigram_rebuild_match=True)
    json.dump(res, open(OUT, "w"), indent=1)
    print(json.dumps(res, indent=1))


if __name__ == "__main__":
    main()
