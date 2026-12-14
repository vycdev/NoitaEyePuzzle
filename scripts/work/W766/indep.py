"""W766 independent replay: three card-emission laws reimplemented with a card->slot array (no list slicing),
compared with w679.upd outputs; plus the true-sigma identity g_Q = sigma(g_P) after the return.

Usage: python -I indep.py <srcdir>
"""
import os
import random
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, sys.argv[1])
import w766lib as L  # noqa: E402
import w679  # noqa: E402

D = L.replay_deck()


def enc_ref(u, slots, text):
    S = list(D)
    ctx = {"stream": w679.STREAM, "cur": 0}
    out = []
    for x in text:
        c, r = w679.enc_step("Rcard", S, slots[x])
        out.append(c)
        S = w679.upd(u, S, r, ctx)
    return out, S


def enc_alt(u, slots, text):
    """card->slot array pos[], slot->card array via dict rebuilt explicitly."""
    pos = {card: s for s, card in enumerate(D)}
    out = []
    for x in text:
        r = slots[x]
        card = next(cd for cd, s in pos.items() if s == r)
        out.append(card)
        if u == "U1":  # swap slots 0 and r
            c0 = next(cd for cd, s in pos.items() if s == 0)
            pos[c0], pos[card] = r, 0
        elif u == "U2":  # card at r to the front
            for cd in pos:
                if pos[cd] < r:
                    pos[cd] += 1
            pos[card] = 0
        elif u == "U16":  # swap r with D[r]
            k = D[r] % 83
            ck = next(cd for cd, s in pos.items() if s == k)
            pos[card], pos[ck] = k, r
        else:
            raise ValueError(u)
    S = [None] * 83
    for cd, s in pos.items():
        S[s] = cd
    return out, S


def main():
    rng = random.Random(76699)
    n = 0
    for u in ("U1", "U2", "U16"):
        for _ in range(200):
            slots = rng.sample(range(83), 30)
            T = [rng.randrange(30) for _ in range(90)]
            a, SA = enc_ref(u, slots, T)
            b, SB = enc_alt(u, slots, T)
            assert a == b and SA == SB, u
            # sigma identity: edit at 20..23, after the return g_Q = sigma(g_P) with sigma from the decks at 24
            T2 = list(T)
            for i in range(20, 24):
                T2[i] = (T2[i] + 1 + rng.randrange(29)) % 30
            g1, _ = enc_ref(u, slots, T)
            g2, _ = enc_ref(u, slots, T2)
            d1, _ = enc_ref(u, slots, T[:24])
            _, S1 = enc_ref(u, slots, T[:24])
            _, S2 = enc_ref(u, slots, T2[:24])
            sig = {S1[s]: S2[s] for s in range(83)}
            assert all(g2[c] == sig[g1[c]] for c in range(24, 90)), u
            n += 1
    print("independent replay ok", n)


if __name__ == "__main__":
    main()
