"""Full-orbit planted packets: the true phase must be kept and survive stages 2-3; sample other kept phases."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import json, random, time
import w764lib as L, stage2np as SN
from scan_cell import event_set
OUT = os.environ.get("W764_OUT", ".")
rng = random.Random(76404)
rows = []
for i in (0, 1):
    ev, meta = event_set("plant", str(i))
    cons = L.by_entry(ev); T = L.tmax(ev)
    r = json.load(open(os.path.join(OUT, f"scan_plant_{i}_0.json")))
    kept = r["kept"]; ktrue = meta["k_true"]; samp = meta["sampler"]
    A_true = len(set(meta["book"]))
    kt = [x for x in kept if x[0] == ktrue]
    assert len(kt) == 1
    sample = kt + rng.sample([x for x in kept if x[0] != ktrue], 3000)
    t0 = time.time()
    res, _ = SN.run_cell(cons, sample)
    row = {"plant": i, "lang": meta["lang"], "deck": meta["deck"], "frame": meta["frame"], "sampler": samp,
           "true_letters": A_true, "k_true": ktrue, "true_Fq": kt[0][2], "kept": len(kept),
           "min_Fq": next(j for j, c in enumerate(r["hist"]) if c), "phases_with_Fq_le_true": sum(r["hist"][:kt[0][2] + 1]),
           "sampled_wrong_kept": 3000, "secs": None}
    for A in (27, 30, 37):
        rr = res[(samp, A)]
        row[f"true_frac_{A}"] = rr["frac"][0]
        row[f"true_forced_{A}"] = rr["forced"][0]
        surv = [j for j in range(1, len(sample)) if rr["Fq"][j] < A and rr["frac"][j] <= A]
        row[f"wrong_stage2_survivors_{A}"] = len(surv)
        row[f"wrong_frac_min_{A}"] = min(rr["frac"][1:])
    # stage 3 at the true phase and the true letter count
    dr = L.draws(meta["sigma_true"], T)
    s2 = L.stage2_multi(cons, dr, samp, (A_true,), verify=True)[A_true]
    s3, compat, adj = L.stage3(cons, dr, samp, A_true, s2, verify=True)
    book = meta["book"]
    row["true_stage3"] = s3["status"]
    row["true_pairs_cut"] = sum(1 for a in cons for b in cons if a < b and book[a] == book[b] and b in adj[a])
    assert row["true_pairs_cut"] == 0 and s3["status"] == "survives_pairwise" and not s2["excluded"]
    row["secs"] = time.time() - t0
    rows.append(row)
    print(row, flush=True)
json.dump(rows, open(os.path.join(OUT, "controls_plant_orbit.json"), "w"), indent=1)
