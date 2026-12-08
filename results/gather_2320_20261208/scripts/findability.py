#!/usr/bin/env python3
"""Step 2320, third session: per-id findability of the 40 docketed ids in notes/IDEAS.md.

Record repair, not a test: one grep per id, classify each hit line as an
id-anchored canonical row (`| <id> | ...`), a pasted pending-row block
(`| <date> / <field> / <id> | ...`) or other prose, and write one receipt row.
No Eye-derived file is opened.
"""
import re
import subprocess
import pathlib

root = pathlib.Path(__file__).resolve().parents[3]
ideas = (root / "notes/IDEAS.md").read_text()
lines = ideas.splitlines()
ids = [l.strip() for l in (root / "results/gather_2320_20261208/continuation/docket_ids.txt").read_text().splitlines() if l.strip()]
assert len(ids) == 40, len(ids)

row_re = re.compile(r"^\| *([IF]\d{4}-\d+[a-z]?) *\|")
paste_re = re.compile(r"^\| *\d{4}-\d{2}-\d{2} / [^|]* / ([IF]\d{4}-\d+[a-z]?) *\|")

out = ["id\thits\tcanonical_rows\tpasted_rows\tother\tverdict"]
for i in ids:
    hits = [(n, l) for n, l in enumerate(lines, 1) if i in l]
    canon = [(n, l) for n, l in hits if row_re.match(l) and row_re.match(l).group(1) == i]
    paste = [(n, l) for n, l in hits if paste_re.match(l) and paste_re.match(l).group(1) == i]
    other = [h for h in hits if h not in canon and h not in paste]
    if len(canon) == 1:
        verdict = "canonical row"
    elif len(paste) >= 1:
        verdict = "pasted pointer"
    elif canon:
        verdict = "DUPLICATE canonical rows"
    else:
        verdict = "absent"
    out.append("\t".join([i, str(len(hits)), str(len(canon)), str(len(paste)), str(len(other)), verdict]))

(root / "results/gather_2320_20261208/continuation2").mkdir(exist_ok=True)
(root / "results/gather_2320_20261208/continuation2/findability.tsv").write_text("\n".join(out) + "\n")

# docket_align integrity: 40 rows, action prefixes
align = (root / "results/gather_2320_20261208/docket_align.tsv").read_text().splitlines()
body = align[1:]
counts = {}
for l in body:
    a = l.split("\t")[-1]
    k = a.split(";")[0].split(":")[0]
    k = " ".join(k.split()[:2])
    counts[k] = counts.get(k, 0) + 1
integ = ["check\tvalue"]
integ.append(f"docket_align data rows\t{len(body)}")
for k in sorted(counts):
    integ.append(f"action prefix '{k}'\t{counts[k]}")
integ.append(f"canonical rows among docketed ids\t{sum(1 for l in out[1:] if l.endswith('canonical row'))}")
integ.append(f"pasted pointers among docketed ids\t{sum(1 for l in out[1:] if l.endswith('pasted pointer'))}")
integ.append(f"absent among docketed ids\t{sum(1 for l in out[1:] if l.endswith('absent'))}")
integ.append(f"duplicate canonical\t{sum(1 for l in out[1:] if 'DUPLICATE' in l)}")
integ.append(f"ledger row count (grep -cE)\t{subprocess.run(['grep','-cE',r'^\| *I[0-9]',str(root/'notes/IDEAS.md')],capture_output=True,text=True).stdout.strip()}")
(root / "results/gather_2320_20261208/continuation2/integrity.tsv").write_text("\n".join(integ) + "\n")
print("\n".join(integ))
