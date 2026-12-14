"""Random-deck nulls (eye glyphs, random deck): stage-1 histogram and stage-2 bounds on kept phases (descriptive):
all kept phases with Fq < 30 plus a random 4,000 of the rest."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import json, random
import w764lib as L, stage2np as SN
from scan_cell import event_set
OUT = os.environ.get("W764_OUT", ".")
rng = random.Random(76406)
rows = []
for i in range(4):
    ev, meta = event_set("null", str(i))
    cons = L.by_entry(ev)
    r = json.load(open(os.path.join(OUT, f"scan_null_{i}_0.json")))
    h, kept = r["hist"], r["kept"]
    low = [x for x in kept if x[2] < 30]
    rest = [x for x in kept if x[2] >= 30]
    sample = low + rng.sample(rest, min(4000, len(rest)))
    res, _ = SN.run_cell(cons, sample)
    row = {"null": i, "deck": meta["deck"], "frame": meta["frame"], "min_Fq": next(j for j, c in enumerate(h) if c),
           "below": {A: sum(h[:A]) for A in (27, 30, 37)}, "mode_Fq": h.index(max(h)), "stage2_phases": len(sample)}
    for (samp, A), rr in res.items():
        fr = [f for f, q in zip(rr["frac"], rr["Fq"]) if q < A]
        row[f"{samp}/{A}"] = {"min_frac": min(fr) if fr else None, "survive_stage2": sum(1 for f in fr if f <= A),
                              "min_forced": min(fo for fo, q in zip(rr["forced"], rr["Fq"]) if q < A) if fr else None}
    rows.append(row)
    print(row, flush=True)
json.dump(rows, open(os.path.join(OUT, "controls_null.json"), "w"), indent=1)
