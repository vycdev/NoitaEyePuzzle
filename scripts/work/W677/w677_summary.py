"""W677: summarise menu_counts.json and rescue.json into a compact table (summary.json + summary.md)."""
import json
import math
import sys

P = 2**31 - 1


def main():
    out = sys.argv[1]
    d = json.load(open(out + "/menu_counts.json"))
    resc = json.load(open(out + "/rescue.json"))
    rows = []
    summ = dict(variants={}, rescue=resc)
    for name, r in d["variants"].items():
        eye = r["eye_counts"]
        m = len(eye)
        nc = [list(c) + [0] * (m - len(c)) for c in r["null_counts"]]  # V12 omits the slot-0 entry when nothing reaches depth 8
        depth_eye = max([k + 1 for k in range(m) if eye[k] > 0], default=0)
        null_max_depth = [max([k + 1 for k in range(len(c)) if c[k] > 0], default=0) for c in nc]
        mean = [sum(c[k] for c in nc) / len(nc) for k in range(m)]
        if r["kind"] == "exact":
            n_dealt = m
            expect = [(P - 1) / math.prod(range(83 - k, 84)) for k in range(n_dealt)]
        else:
            # any order: k cards of the set in the first k slots, any arrangement: 9!/(9-k)! orderings
            expect = [(P - 1) * math.perm(9, k + 1) / math.prod(range(83 - k, 84)) for k in range(9)]
        rec = dict(eye_counts=eye, eye_depth=depth_eye, seed_depth=r.get("seed_234899046_depth"),
                   seed_dealt=r.get("seed_234899046_dealt"),
                   null_mean_counts=[round(x, 3) for x in mean],
                   uniform_expectation=[float("%.4g" % x) for x in expect],
                   null_max_depth=max(null_max_depth),
                   null_n_reaching_depth={k: sum(1 for x in null_max_depth if x >= k) for k in (5, 6, 7, 8, 9)})
        if r["kind"] == "any":
            rec["eye_full"] = r["eye_full"]
            rec["eye_eight"] = r["eye_eight"]
            rec["null_frac_any_order_8"] = sum(1 for c in nc if c[7] > 0) / len(nc)
            rec["null_frac_any_order_9"] = sum(1 for c in nc if c[8] > 0) / len(nc)
            nat = 0
            for t, fl in zip(d["nulls"], r["null_full"]):
                for st, tail in fl:
                    if list(tail) == list(t):
                        nat += 1
            rec["null_full_in_natural_order"] = nat
        summ["variants"][name] = rec
        rows.append((name, eye, depth_eye, rec["seed_depth"], rec["null_max_depth"],
                     rec["null_n_reaching_depth"][8], rec["null_n_reaching_depth"][9]))
    p8 = (P - 1) / math.prod(range(76, 84))
    p9 = (P - 1) / math.prod(range(75, 84))
    menus = dict(M_min=1, M_mid=32, M_max=9600)
    pr = resc["P_rescue_rounding_only"]
    pa = resc["P_rescue_any_of_all"]
    corr = {}
    for k, M in menus.items():
        corr[k] = dict(a_trunc_first8=M * p8, a_trunc_any_single_miss=M * 9 * p8,
                       b_path_rounding_only=M * p8 * pr, b_path_all_K9=M * p8 * pa,
                       b_bonferroni_K1=M * p9, b_bonferroni_K9=M * 9 * p9)
    summ["p8_per_config"] = p8
    summ["p9_per_config"] = p9
    summ["menu_corrected"] = corr
    with open(out + "/summary.json", "w") as f:
        json.dump(summ, f, indent=1)
    with open(out + "/summary.md", "w") as f:
        f.write("| variant | eye states by depth 1..9 | eye max depth | 234899046 depth | null max depth (100) | nulls >=8 | nulls 9 |\n")
        f.write("|---|---|---|---|---|---|---|\n")
        for row in rows:
            f.write("| %s | %s | %d | %s | %d | %d | %d |\n" % (row[0], " ".join(str(x) for x in row[1]), row[2],
                                                               row[3], row[4], row[5], row[6]))
    print(open(out + "/summary.md").read())
    print(json.dumps(corr, indent=1))
    for name in ("V21_T_any_order", "V22_R_any_order"):
        if name in summ["variants"]:
            v = summ["variants"][name]
            print(name, "eye8", v["eye_eight"], "eye9", v["eye_full"], "null frac8", v["null_frac_any_order_8"],
                  "null frac9", v["null_frac_any_order_9"], "null nat", v["null_full_in_natural_order"])
    for name in ("V01_T_exact", "V05_R_exact"):
        v = summ["variants"][name]
        print(name, "null mean", v["null_mean_counts"], "expect", v["uniform_expectation"])


if __name__ == "__main__":
    main()
