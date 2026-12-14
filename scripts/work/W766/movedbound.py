"""W766 post hoc: distribution of cards moved by the true sigma after a k-letter edit (single edit, k=1..4),
per law, to check the support bound (fixed-slot transposition laws move <= 2k+1 cards) against the eyes'
forced lower bounds (E1/W1 >= 7, E4/E5 >= 13 moved cards). Usage: python -I movedbound.py <srcdir> <out.json>"""
import json, os, random, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); sys.path.insert(0, sys.argv[1])
import w766lib as L
import w679, w721lib
D = L.replay_deck()
TEXT = {lg: L.normalise(os.path.join(sys.argv[1], "kal_%s.txt" % lg), lg == "fi")[0] for lg in ("en", "fi")}
A = {"en": 27, "fi": 30}
LAWS = ["W679:" + u for u in w679.UPDATES] + ["M:U0", "M:U1", "RT"]

def final_deck(law, key, text):
    if law.startswith("W679:"):
        u = law.split(":")[1]; S = list(D); ctx = {"stream": w679.STREAM, "cur": 0}
        for x in text:
            S = w679.upd(u, S, key["slots"][x], ctx)
        return S
    if law == "RT":
        S = list(D)
        for x in text:
            a, b = key["tr"][x]; S[a], S[b] = S[b], S[a]
        return S
    rot = law.endswith("U1"); slot = list(D)
    for x in text:
        r = key["ys"][x] + 1
        slot[0], slot[r] = slot[r], slot[0]
        if rot:
            k = r % 82; slot = [slot[0]] + slot[1 + k:] + slot[1:1 + k]
    return slot

out = {}
rng = random.Random(76602)
for law in LAWS:
    for lg in ("en", "fi"):
        for k in (1, 2, 3, 4):
            ms = []
            for _ in range(2000):
                st = rng.randrange(len(TEXT[lg]) - 30); T = TEXT[lg][st:st + 20 + k]
                T2 = list(T)
                for i in range(20, 20 + k):
                    T2[i] = rng.choice([a for a in range(A[lg]) if a != T[i]])
                key = {"slots": rng.sample(range(83), A[lg]), "tr": [tuple(rng.sample(range(83), 2)) for _ in range(A[lg])],
                       "ys": rng.sample(range(82), A[lg])}
                SA, SB = final_deck(law, key, T), final_deck(law, key, T2)
                ms.append(sum(1 for s in range(83) if SA[s] != SB[s]))
            out["%s|%s|%d" % (law, lg, k)] = dict(max=max(ms), mean=sum(ms) / len(ms), ge7=sum(m >= 7 for m in ms) / len(ms),
                                                 ge13=sum(m >= 13 for m in ms) / len(ms))
json.dump(out, open(sys.argv[2], "w"), indent=0)
for key, v in out.items():
    if key.endswith("|4") and "|en|" in key:
        print(key, v)
