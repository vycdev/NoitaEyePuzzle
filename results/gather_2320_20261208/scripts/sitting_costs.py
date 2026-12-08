#!/usr/bin/env python3
"""Sitting costs under the docket's printed cells and under each row's owning note.

Record arithmetic only: reads two committed receipts and the sitting table printed in
`notes/gather/TEST_DOCKET_20261208.md` (hard-coded below, quoted verbatim). No Eye file is
opened, no cipher statistic is computed, no formula evaluated. Cost minutes only.
"""
import csv, os, re

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
DOCKET = os.path.join(ROOT, "results/gather_2307_20261208/docket.tsv")
ALIGN = os.path.join(ROOT, "results/gather_2320_20261208/docket_align.tsv")
OUT = os.path.join(ROOT, "results/gather_2320_20261208/continuation3/sitting_costs.tsv")

# Sitting table from notes/gather/TEST_DOCKET_20261208.md:129-135 (top twenty only).
SITTINGS = {
    1: ([1, 4, 10, 13, 16, 31], "about 4.5 h"),
    2: ([2, 5, 14, 17, 20], "about 2.8 h"),
    3: ([3, 6, 8, 9, 11, 12], "about 2.6 h"),
    4: ([7], "15 min"),
    5: ([15, 18], "about 1.4 h"),
    6: ([19], "2-3 h"),
}

NUM = re.compile(r"(\d+(?:\.\d+)?)")
RANGE = re.compile(r"(\d+(?:\.\d+)?)\s*[-\u2013]\s*(\d+(?:\.\d+)?)")


def parse(cell):
    """Return (lo_min, hi_min, how); lo None means unpriced."""
    c = cell.strip()
    low = c.lower()
    if not c or "no figure printed" in low:
        return None, None, "unpriced"
    if low.startswith("struck"):
        return 0.0, 0.0, "struck"
    head = c[:60]
    m = RANGE.search(head)
    unit_h = bool(re.search(r"\d\s*h\b", head)) or bool(re.search(r"\bh\b", head))
    # word boundary, not a substring: "naming-free" contains "min"
    unit_min = bool(re.search(r"\bmins?\b|\bminutes?\b", low))
    if m:
        a, b = float(m.group(1)), float(m.group(2))
        if unit_h and not unit_min:
            return a * 60, b * 60, "range, hours"
        return a, b, "range, minutes"
    m = NUM.search(head)
    if not m:
        return None, None, "unparsed"
    v = float(m.group(1))
    if unit_h and not unit_min:
        return v * 60, v * 60, "single, hours"
    if unit_min:
        return v, v, "single, minutes"
    if v == 1:
        return 60.0, 60.0, "bare 1 read as 1 h (2315/2318 convention)"
    return None, None, "unparsed unit"


def main():
    docket = {r["no"]: r for r in csv.DictReader(open(DOCKET), delimiter="\t")}
    align = {r["id"]: r for r in csv.DictReader(open(ALIGN), delimiter="\t")}
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    out = []
    for s in sorted(SITTINGS):
        tests, printed = SITTINGS[s]
        plo = phi = alo = ahi = 0.0
        au = ast = 0
        detail = []
        for t in tests:
            i = docket[str(t)]["canonical_id"]
            a = align[i]
            dlo, dhi, _ = parse(docket[str(t)]["cost"])
            nlo, nhi, nhow = parse(a["authoritative_figure"])
            if dlo is not None:
                plo += dlo
                phi += dhi
            if nlo is None:
                au += 1
            elif nhow == "struck":
                ast += 1
            else:
                alo += nlo
                ahi += nhi
            detail.append(f"{t}:{i} docket[{docket[str(t)]['cost']}] note[{a['authoritative_figure']}]")
        note = "complete" if not (au or ast) else "; ".join(
            x for x in [f"{au} of {len(tests)} rows print no figure" if au else "",
                        f"{ast} row struck, removed from the sum" if ast else ""] if x)
        out.append([s, " ".join(str(t) for t in tests), printed, f"{plo:g}", f"{phi:g}",
                    "" if au else f"{alo:g}", "" if au else f"{ahi:g}",
                    au, ast, note])
        print(f"S{s}: printed {printed} = {plo:g}-{phi:g} min over priced cells; "
              f"authoritative {'unavailable' if (au or ast) else f'{alo:g}-{ahi:g} min'} "
              f"(unpriced {au}, struck {ast})")
        for d in detail:
            print("   ", d)
    with open(OUT, "w", newline="") as f:
        w = csv.writer(f, delimiter="\t", lineterminator="\n")
        w.writerow(["sitting", "tests", "printed_total", "printed_min_lo", "printed_min_hi",
                    "authoritative_min_lo", "authoritative_min_hi", "unpriced_rows", "struck_rows", "note"])
        w.writerows(out)
    print("wrote", OUT)


if __name__ == "__main__":
    main()
