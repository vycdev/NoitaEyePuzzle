"""Independent replay of the certificate files with the exact physical-deck search (phys.Exact): every listed panel
prefix must have no path for any partner choices at its spaces, for the stated bank size A."""
import sys, os, json, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from load import messages, decks
import phys
from phys import Exact
TAG = os.environ.get("W722_TAG", "")
phys.SAFETY = TAG != "width_"
V = messages(); DK = decks(); FR = {"c1": 1, "c3": 3}
res = {}
for A in [int(a) for a in sys.argv[1].split(",")]:
    C = json.load(open("%scerts_A%d.json" % (TAG, A)))
    for key, v in C.items():
        deck, frame = key.split("_")
        ps = [m[FR[frame]:] for m in V]
        ent = v["certs"].split()
        cells = [(d, h) for d in range(1, 83) for h in range(83)]
        st = dict(cells=len(ent), confirmed=0, not_confirmed=[], caps=0, nodes=0)
        t0 = time.time()
        for (d, h), e in zip(cells, ent):
            if e == "none":
                st["not_confirmed"].append((d, h, "no certificate")); continue
            p, L = map(int, e.split(":"))
            x = Exact(83, DK[deck], d, h, A, [ps[p][:L]], cap=300000)
            r = x.run(); st["nodes"] += x.nodes
            if r == "FAIL": st["confirmed"] += 1
            else:
                st["not_confirmed"].append((d, h, r)); st["caps"] += r == "CAP"
        st["seconds"] = round(time.time() - t0, 1)
        res["%s_A%d" % (key, A)] = st
        print(key, A, {k: (len(x) if isinstance(x, list) else x) for k, x in st.items()}, flush=True)
json.dump(res, open("%sreplay_%s.json" % (TAG, sys.argv[1].replace(",", "_")), "w"), indent=1)
