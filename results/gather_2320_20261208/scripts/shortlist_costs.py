#!/usr/bin/env python3
"""Do the shortlist's twenty stated costs match the ledger cells and the owning notes?

Record check only. Reads `notes/GATHER_SHORTLIST.md` (current block), `notes/IDEAS.md` cost cells,
and — for ids that are docketed — `docket_align.tsv`'s authoritative figure. No Eye file, no statistic.
"""
import csv, os, re

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
SHORT = os.path.join(ROOT, "notes/GATHER_SHORTLIST.md")
IDEAS = os.path.join(ROOT, "notes/IDEAS.md")
ALIGN = os.path.join(ROOT, "results/gather_2320_20261208/docket_align.tsv")
OUT = os.path.join(ROOT, "results/gather_2320_20261208/continuation3/shortlist_costs.tsv")

ID = re.compile(r"^(\d+)\.\s+\*\*(I\d{4}-\d+)\*\*\s+—\s+(.+?)\.")


def figures(text):
    """Leading figure tokens: '~20 min', '1 h', '25–30 min', 'under 1 h', '2–4 h'."""
    t = text.strip()
    out = []
    for m in re.finditer(r"(under\s+)?(~|about\s+)?(\d+(?:\.\d+)?)(?:\s*[-\u2013]\s*(\d+(?:\.\d+)?))?\s*(h|min)\b", t):
        lo = float(m.group(3))
        hi = float(m.group(4)) if m.group(4) else lo
        mult = 60 if m.group(5) == "h" else 1
        out.append((lo * mult, hi * mult))
    return out


def main():
    lines = open(SHORT).read().splitlines()
    rows = []
    for ln in lines:
        m = ID.match(ln)
        if m:
            rows.append((int(m.group(1)), m.group(2), m.group(3)))
            if len(rows) == 20:
                break
    align = {r["id"]: r for r in csv.DictReader(open(ALIGN), delimiter="\t")}
    ledger = {}
    for ln in open(IDEAS):
        c = [x.strip() for x in ln.strip().strip("|").split("|")]
        if len(c) >= 5 and re.fullmatch(r"I\d{4}-\d+", c[0]):
            ledger[c[0]] = c  # canonical row: id, hypothesis, prediction, cost, status
        elif len(c) >= 5 and len(c[0]) == 10 and c[0][4] == "-" and re.fullmatch(r"I\d{4}-\d+", c[2]):
            ledger.setdefault(c[2], c)  # pasted block: date / field / id / ...
    out = []
    for rank, iid, text in rows:
        mine = figures(text.split(".")[0] + ".")
        cell = ledger.get(iid)
        lcost = None
        if cell:
            if re.fullmatch(r"I\d{4}-\d+", cell[0]):
                lcost = cell[3]
            else:
                lcost = cell[3]
        lfig = figures(lcost) if lcost else []
        auth = align.get(iid, {}).get("authoritative_figure", "")
        afig = figures(auth) if auth else []
        verdict = "n/a"
        if mine and lfig:
            verdict = "same figure" if (abs(mine[0][0] - lfig[0][0]) < 0.01 and abs(mine[0][1] - lfig[0][1]) < 0.01) else "DIFFERENT figure"
        elif mine and not lfig:
            verdict = "ledger cell has no figure"
        out.append([rank, iid, text.split(" ")[0] + " " + " ".join(text.split(" ")[1:4]), lcost or "",
                    ("yes" if iid in align else "no"), auth, verdict])
        print(f"{rank:2d} {iid} short[{mine}] ledger[{lcost}] docketed={iid in align} -> {verdict}"
              + (f" note[{auth}] -> {afig}" if auth else ""))
    with open(OUT, "w", newline="") as f:
        w = csv.writer(f, delimiter="\t", lineterminator="\n")
        w.writerow(["rank", "id", "shortlist_head", "ledger_cost_cell", "docketed", "authoritative_figure", "verdict"])
        w.writerows(out)
    n_diff = sum(1 for r in out if r[6] == "DIFFERENT figure")
    n_same = sum(1 for r in out if r[6] == "same figure")
    n_dock = sum(1 for r in out if r[4] == "yes")
    print(f"\n20 rows: {n_same} same figure, {n_diff} different figure, {20-n_same-n_diff} no figure comparison; "
          f"{n_dock} docketed")
    print("wrote", OUT)


if __name__ == "__main__":
    main()
