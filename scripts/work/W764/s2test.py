import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import random, json, time
import w764lib as L, stage2np as SN
from scan_cell import event_set
from fractions import Fraction
rng = random.Random(76405)
out = []
for i in (0, 1):
    ev, meta = event_set("plant", str(i))
    cons = L.by_entry(ev)
    r = json.load(open(os.path.join(os.environ.get("W764_OUT", "."), "scan_plant_%d_0.json" % i)))
    kept = [x for x in r["kept"] if x[0] == meta["k_true"]] + rng.sample(r["kept"], 60)
    t0 = time.time()
    res, c = SN.run_cell(cons, kept)
    t1 = time.time()
    bad = 0
    for j, (k, sig, fq) in enumerate(kept):
        dr = L.draws(sig, c.T)
        for samp in ("R", "F"):
            s2 = L.stage2_multi(cons, dr, samp, (27, 30, 37), verify=True)
            for A in (27, 30, 37):
                rr = res[(samp, A)]
                bad += rr["forced"][j] != len(s2[A]["forced"])
                bad += abs(rr["frac"][j] - float(s2[A]["frac"])) > 1e-9
    print(i, "np secs", round(t1 - t0, 2), "per phase ms", round(1000 * (t1 - t0) / len(kept), 2), "bad", bad,
          "true:", {k: (v["forced"][0], round(v["frac"][0], 2)) for k, v in res.items()})
    out.append({"plant": i, "phases": len(kept), "mismatch": bad})
    assert bad == 0
json.dump(out, open(os.path.join(os.environ.get("W764_OUT", "."), "stage2np_test.json"), "w"))
