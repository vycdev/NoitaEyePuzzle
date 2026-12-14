"""W766 post hoc (after the eye result): dealt both-count excluding the motivating cell E4/E5 c21; where 44 is fixed."""
import os, sys, random
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import w766lib as L
import eyes
G = L.load_messages(os.path.join(sys.argv[1], "messages.json"))
S9 = set(L.DEALT)
E1, W1, E4, E5 = (G[L.IDX[x]] for x in ("E1", "W1", "E4", "E5"))
print("44 fixed at", [c for c in range(29, 50) if E1[c] == W1[c] == 44])
rng = random.Random(7661)
eye = sum(1 for (p, q), (lo, hi) in eyes.DEALT_WIN.items() for c in range(lo, hi + 1)
          if G[L.IDX[p]][c] != G[L.IDX[q]][c] and G[L.IDX[p]][c] in S9 and G[L.IDX[q]][c] in S9 and not (p == "E4" and c == 21))
ge = 0
N = 9999
for _ in range(N):
    H = [list(g) for g in G]
    cnt = 0
    for (p, q), (lo, hi) in eyes.DEALT_WIN.items():
        gP, gQ = H[L.IDX[p]], H[L.IDX[q]]
        U = [c for c in range(lo, hi + 1) if gP[c] != gQ[c]]
        Us = set(U)
        for c in U:
            exP, exQ = {gP[c - 1]}, {gQ[c - 1]}
            if c + 1 not in Us:
                exP.add(gP[c + 1]); exQ.add(gQ[c + 1])
            while True:
                a = rng.randrange(83)
                if a not in exP: break
            while True:
                b = rng.randrange(83)
                if b not in exQ and b != a: break
            gP[c], gQ[c] = a, b
            if a in S9 and b in S9 and not (p == "E4" and c == 21):
                cnt += 1
    ge += cnt >= eye
print("both-dealt excluding E4/E5 c21: eye", eye, "p", (1 + ge) / (N + 1))
