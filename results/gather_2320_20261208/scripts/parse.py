#!/usr/bin/env python3
"""Step 2320 stage 1: rebuild the 40 docket id -> docket cell / ledger cell pairs.

Record repair only. No Eye input is opened, nothing is computed on the eyes.
"""
import csv, re, sys, json

ROOT = "/Users/vycdev/code/NoitaEyePuzzle"

def ledger_rows():
    """id -> list of (lineno, cells) for data rows matching ^\\| *I[0-9]."""
    out = {}
    with open(f"{ROOT}/notes/IDEAS.md", encoding="utf-8") as fh:
        for n, line in enumerate(fh, 1):
            if not re.match(r"^\| *I[0-9]", line):
                continue
            s = line.replace("\\|", "\x00").rstrip("\n")
            cells = s.split("|")
            cells = [c.replace("\x00", "\\|") for c in cells]
            # cells[0] is "" (leading pipe); id is cells[1]
            ident = cells[1].strip().strip("*").strip()
            out.setdefault(ident, []).append((n, cells, line))
    return out

DUR = re.compile(r"(?<![\w.])(\d+(?:[.,]\d+)?)(?:\s*[-\u2013]\s*(\d+(?:[.,]\d+)?))?\s*(min|mins|minute|minutes|h|hr|hrs|hour|hours|sec|secs|second|seconds|day|days|week|weeks)\b", re.I)

def durations(cell):
    """Return list of (lo, hi, unit) duration tokens in a cell, in order."""
    res = []
    for m in DUR.finditer(cell):
        lo = float(m.group(1).replace(",", "."))
        hi = float(m.group(2).replace(",", ".")) if m.group(2) else lo
        u = m.group(3).lower()
        if u.startswith("min"): unit = "min"
        elif u.startswith("h"): unit = "h"
        elif u.startswith("sec"): unit = "sec"
        elif u.startswith("day"): unit = "day"
        else: unit = "week"
        res.append((lo, hi, unit, m.group(0)))
    return res

def to_minutes(d):
    lo, hi, unit, _ = d
    k = {"min": 1.0, "h": 60.0, "sec": 1/60.0, "day": 1440.0, "week": 10080.0}[unit]
    return lo * k, hi * k

def main():
    rows = list(csv.DictReader(open(f"{ROOT}/results/gather_2307_20261208/docket.tsv", encoding="utf-8"), delimiter="\t"))
    assert len(rows) == 40, len(rows)
    led = ledger_rows()
    recon = []
    for r in rows:
        cid = r["canonical_id"].strip()
        dc = r["cost"].strip()
        hits = led.get(cid, [])
        lc = None; lstat = None; lnum = None; lcount = len(hits)
        if hits:
            lnum, cells, _ = hits[0]
            lc = cells[4].strip() if len(cells) > 4 else ""
            lstat = cells[5].strip() if len(cells) > 5 else ""
        recon.append(dict(no=r["no"], id=cid, docket_cost=dc,
                          docket_owner=r["cost_owner"].strip(),
                          ledger_n=lnum, ledger_count=lcount,
                          ledger_cost=lc, ledger_status=lstat,
                          docket_src=r["source"].strip()))
    json.dump(recon, open(f"{ROOT}/generated/gather_2320/recon.json", "w"), indent=1)
    for x in recon:
        dd = durations(x["docket_cost"])
        ld = durations(x["ledger_cost"] or "")
        print(f'{x["no"]:>2} {x["id"]:<10} n={x["ledger_count"]} docket={x["docket_cost"]!r:<28} '
              f'ledger={(x["ledger_cost"] or "<ABSENT>")[:60]!r}')
        print(f'      ddur={[m for *_, m in dd]} ldur={[m for *_, m in ld]}')

main()
