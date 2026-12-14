"""W716 tables from eye_cells.json (+ margin files if present) -> tables.json and printed markdown."""
import glob
import json
from collections import Counter, defaultdict

cells = json.load(open("eye_cells.json"))
summ = json.load(open("eye_summary.json"))["summary"]
T = {"summary": summ}


def grp(L):
    return "1-10" if L <= 10 else "11-20" if L <= 20 else "21-30" if L <= 30 else "31-41"


def kind(mname):
    p = mname.split("/")
    return f"{p[3]}{p[4]}"


# reasons at 37 by key/sign and L range
by = defaultdict(Counter)
for c in cells:
    r = c["37"]
    by[kind(c["machine"]), grp(c["L"])][r["reason"]] += 1
T["reasons_37_by_kind_L"] = {f"{k[0]} L{k[1]}": dict(v) for k, v in sorted(by.items())}

# single-chain vs joint at 37
sj = defaultdict(Counter)
for c in cells:
    r = c["37"]
    if r["verdict"] != "REJECT":
        sj[grp(c["L"])][r["verdict"]] += 1
    elif r["single_excluded_chains"] > 0:
        sj[grp(c["L"])]["single-chain"] += 1
    else:
        pe = r.get("pair_exclusion")
        sj[grp(c["L"])]["joint, a pair of chains suffices" if pe else "joint, needs 3+ chains"] += 1
T["single_vs_joint_37"] = {k: dict(v) for k, v in sorted(sj.items())}

# per machine: largest L with a single-chain exclusion, first L needing joint reasoning
pm = {}
for c in cells:
    d = pm.setdefault(c["machine"], {"max_L_single": 0, "first_L_joint": None, "unknown_L": [], "feasible_L": []})
    r = c["37"]
    if r["verdict"] == "REJECT" and r["single_excluded_chains"] > 0:
        d["max_L_single"] = max(d["max_L_single"], c["L"])
    if r["verdict"] == "REJECT" and r["single_excluded_chains"] == 0 and d["first_L_joint"] is None:
        d["first_L_joint"] = c["L"]
    if r["verdict"] == "UNKNOWN":
        d["unknown_L"].append(c["L"])
    if r["verdict"] == "FEASIBLE":
        d["feasible_L"].append(c["L"])
T["per_machine_37"] = pm

# B agreement
agree = Counter()
for c in cells:
    for A in ("37", "30", "27"):
        r = c[A]
        if "verdict_B" in r:
            agree[f"A {r['verdict']} / B {r['verdict_B']}"] += 1
T["A_vs_B"] = dict(agree)

# single-chain bound (largest per-chain minimum) by L: min over machines
sb = defaultdict(list)
for c in cells:
    sb[c["L"]].append(c["best_single_bound"])
T["best_single_bound_min_over_machines_by_L"] = {L: min(v) for L, v in sorted(sb.items())}

# margins
for f in sorted(glob.glob("margin_*.json")):
    rows = [r for r in json.load(open(f)) if "L" in r and "lower_bound" in r]
    T[f] = {"rows": len(rows), "exact": sum(r["min_union"] is not None for r in rows),
            "min_lower_bound": min(r["lower_bound"] for r in rows) if rows else None,
            "smallest_exact": min((r["min_union"] for r in rows if r["min_union"] is not None), default=None)}
json.dump(T, open("tables.json", "w"), indent=1)
print(json.dumps(T, indent=1)[:6000])
