"""Replay width-only certificates with phys.Exact, safety rule off (bank <= A only), cap 100,000 states per cell."""
import sys, os, json, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import phys
phys.SAFETY = False
from phys import Exact
from load import messages, decks
V = messages(); DK = decks(); FR = {"c1": 1, "c3": 3}
A = int(sys.argv[1]); files = sys.argv[2:]
res = {}
for fn in files:
    C = json.load(open(fn))
    for key, v in C.items():
        deck, frame = key.split("_")
        cells = [(d, h) for d in range(1, 83) for h in range(83)]
        st = dict(cells=len(cells), confirmed=0, caps=0, contradicted=[], no_certificate=0, nodes=0)
        t0 = time.time()
        for (d, h), e in zip(cells, v["certs"].split()):
            if e == "none":
                st["no_certificate"] += 1; continue
            p, L = map(int, e.split(":"))
            x = Exact(83, DK[deck], d, h, A, [V[p][FR[frame]:][:L]], cap=100000)
            r = x.run(); st["nodes"] += x.nodes
            if r == "FAIL": st["confirmed"] += 1
            elif r == "CAP": st["caps"] += 1
            else: st["contradicted"].append((d, h, p, L))
        st["seconds"] = round(time.time() - t0, 1)
        res[key] = st
        print(key, st, flush=True)
json.dump(res, open("width_replay_A%d_%s.json" % (A, os.path.basename(files[0]).split("_")[-1].split(".")[0]), "w"), indent=1)
