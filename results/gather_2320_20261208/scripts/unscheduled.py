#!/usr/bin/env python3
"""Which docketed tests have no sitting, and what their owning notes price them at.

Record arithmetic on cost cells only. Same parse rules as sitting_costs.py.
"""
import csv, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from sitting_costs import parse, DOCKET, ALIGN, ROOT  # noqa: E402

OUT = os.path.join(ROOT, "results/gather_2320_20261208/continuation3/unscheduled.tsv")
SCHEDULED = {1, 4, 10, 13, 16, 31, 2, 5, 14, 17, 20, 3, 6, 8, 9, 11, 12, 7, 15, 18, 19}


def main():
    docket = list(csv.DictReader(open(DOCKET), delimiter="\t"))
    align = {r["id"]: r for r in csv.DictReader(open(ALIGN), delimiter="\t")}
    lo = hi = 0.0
    unpriced, struck, rows = 0, 0, []
    for r in docket:
        t = int(r["no"])
        if t in SCHEDULED:
            continue
        a = align[r["canonical_id"]]
        nlo, nhi, how = parse(a["authoritative_figure"])
        if nlo is None:
            unpriced += 1
            cell = ""
        elif how == "struck":
            struck += 1
            cell = "0"
        else:
            lo += nlo
            hi += nhi
            cell = f"{nlo:g}-{nhi:g}"
        rows.append([t, r["canonical_id"], r["cost"], a["authoritative_figure"], cell])
    with open(OUT, "w", newline="") as f:
        w = csv.writer(f, delimiter="\t", lineterminator="\n")
        w.writerow(["docket_no", "id", "docket_cost", "authoritative_figure", "authoritative_min"])
        w.writerows(rows)
    print(f"{len(rows)} docketed tests have no sitting; priced total {lo:g}-{hi:g} min, "
          f"{unpriced} unpriced, {struck} struck")
    for r in rows:
        print(r)


if __name__ == "__main__":
    main()
