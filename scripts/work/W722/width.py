"""Follow-up 1: width-only (no safety rule, no extension test), bank <= A, first-fail per cell (longest panels first)."""
import sys, os, json, subprocess, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from load import messages, decks
V = messages(); DK = decks(); FR = {"c1": 1, "c3": 3}
A = int(sys.argv[1]); cap = int(sys.argv[2])
DECKS = sys.argv[3].split(",") if len(sys.argv) > 3 else ["D9", "D"]
ORDER = sorted(range(9), key=lambda i: -len(V[i]))   # E3 W3 W4 E4 E2 E5 W1 W2 E1
summary = {}
for deck in DECKS:
    for frame in ("c1", "c3"):
        pf = "width_eye_%s_%s.txt" % (deck, frame)
        with open(pf, "w") as f:
            f.write("83 9\n" + "".join("%d %s\n" % (len(v) - FR[frame], " ".join(map(str, v[FR[frame]:]))) for v in V))
        ql = ["deck " + " ".join(map(str, DK[deck]))]
        for d in range(1, 83):
            for h in range(83):
                ql.append("q %d %d %d 3 9 %s" % (d, h, A, " ".join("%d 999" % i for i in ORDER)))
        q = "width_%s_%s_%d.q" % (deck, frame, A); open(q, "w").write("\n".join(ql) + "\n")
        t0 = time.time()
        out = [json.loads(l) for l in subprocess.run(["./lazy_width.exe", pf, q, str(cap)], capture_output=True, text=True).stdout.splitlines()]
        assert len(out) == 6806
        certs = []; nofail = []; nodes = 0; runs = 0
        for r in out:
            nodes += sum(x["nodes"] for x in r["res"]); runs += len(r["res"])
            f = [x for x in r["res"] if x["v"] == "FAIL"]
            if f and len(r["res"]) <= 9:
                # panel id of the failing single run = dp (order maps through), prefix = dt+1
                certs.append("%d:%d" % (f[-1]["dp"], f[-1]["dt"] + 1))
            else:
                certs.append("none"); nofail.append((r["d"], r["h"], [x["v"] for x in r["res"]]))
        key = "%s_%s" % (deck, frame)
        summary[key] = dict(cells=len(out), certified=len(out) - len(nofail), not_certified=nofail[:100],
                            n_not_certified=len(nofail), single_runs=runs, nodes=nodes, seconds=round(time.time() - t0, 1),
                            certs=" ".join(certs))
        print(key, {k: v for k, v in summary[key].items() if k not in ("certs", "not_certified")}, flush=True)
json.dump(summary, open("width_certs_A%d_%s.json" % (A, "_".join(DECKS)), "w"))
