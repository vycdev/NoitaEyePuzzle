#!/usr/bin/env python3
"""Step 2320, third session: does every canonical docketed cost cell now carry the
figure its owning gather note prints?

Reads only our own receipts and notes/IDEAS.md. One row per canonical id.
Three tests per row: (1) byte substring after dash/tilde normalisation,
(2) the leading figure (number + unit) compared, (3) the two ids whose note prints
no figure must be byte-identical to the cell recorded before the step.
No arithmetic is done: numbers are compared as strings.
"""
import pathlib
import re
import subprocess
import unicodedata

root = pathlib.Path(__file__).resolve().parents[3]
DASH = {ord("\u2013"): "-", ord("\u2014"): "-", ord("\u2011"): "-", ord("\u2212"): "-"}


def norm(s):
    s = unicodedata.normalize("NFKC", s).translate(DASH).replace("\u00a0", " ")
    return " ".join(s.split())


fig_re = re.compile(r"^(~?)\s*([\d][\d.,\-]*)\s*(h|hour|hours|min|mins|minute|minutes)?\b", re.I)


def figure(s):
    s = norm(s)
    m = fig_re.match(s)
    if not m:
        return None
    unit = (m.group(3) or "").lower()
    unit = {"hour": "h", "hours": "h", "minute": "min", "mins": "min", "minutes": "min"}.get(unit, unit)
    return (m.group(2), unit)


rows = [l.split("\t") for l in (root / "results/gather_2320_20261208/cost_alignments.tsv").read_text().splitlines()]
head, body = rows[0], rows[1:]
ideas = (root / "notes/IDEAS.md").read_text().splitlines()
pre = subprocess.run(["git", "show", "fd6de37a6^:notes/IDEAS.md"], capture_output=True, text=True).stdout.splitlines()


def cell(lines, i):
    for l in lines:
        f = l.split("|")
        if len(f) >= 6 and f[1].strip() == i:
            return f[4].strip()
    return None


out = ["id\tnote_printed\tledger_cell_now\tbyte_substring\tfigure_note\tfigure_ledger\tverdict"]
tally = {}

for r in body:
    i, printed = r[1], r[4]
    now = cell(ideas, i) or ""
    before = cell(pre, i) or ""
    sub = "yes" if norm(printed).lower() in norm(now).lower() or printed == "<none printed>" else "no"
    fl = figure(printed) if printed != "<none printed>" else None
    fr = figure(now)
    if printed == "<none printed>":
        verdict = "no figure printed; cell byte-identical" if now == before else "MISMATCH (no figure, cell edited)"
    elif fl and fr and fl == fr:
        verdict = "same figure"
    elif fl and fr and fl[0] == fr[0] and (fl[1] == fr[1] or not fl[1] or not fr[1]):
        verdict = "same figure (unit spelled differently)"
    else:
        verdict = "MISMATCH"
    tally[verdict] = tally.get(verdict, 0) + 1
    out.append("\t".join([i, printed, now, sub, str(fl), str(fr), verdict]))

(root / "results/gather_2320_20261208/continuation2/cost_verify.tsv").write_text("\n".join(out) + "\n")
for k, v in sorted(tally.items(), key=lambda kv: -kv[1]):
    print(f"{v:3d}  {k}")
print("total", len(body))
