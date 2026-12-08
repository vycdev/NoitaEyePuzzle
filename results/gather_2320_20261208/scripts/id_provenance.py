"""Provenance screen for the forty docketed ids (read-only, continuation).

For each docket row: the id's own step, whether notes/gather/GATHER_<step>.md
exists, whether the id occurs in that note, and whether the docket's source
column names a step whose gather note exists. Also flags duplicate canonical ids.
No Eye file, no statistic.
"""
import os
import re

rows = [l.split("\t") for l in open("results/gather_2307_20261208/docket.tsv", encoding="utf-8").read().splitlines()[1:]]
out = ["no\tid\town_step\tnote_exists\tid_in_note\tstep_of_source_cell\tsource_note_exists"]
ids = [r[1] for r in rows]
dupes = {i for i in ids if ids.count(i) > 1}
for r in rows:
    no, ident, other, question, stat, inputs, cost, owner, settles, status, source = r
    step = re.match(r"[IF](\d{4})-", ident).group(1)
    path = f"notes/gather/GATHER_{step}.md"
    exists = os.path.isfile(path)
    in_note = "n/a"
    if exists:
        body = open(path, encoding="utf-8").read()
        in_note = str(len(re.findall(re.escape(ident) + r"(?![0-9])", body)))
    src_steps = re.findall(r"\b(2[0-9]{3})\b", source)
    src_state = ",".join(f"{s}:{'y' if os.path.isfile(f'notes/gather/GATHER_{s}.md') else 'N'}" for s in src_steps)
    out.append("\t".join([no, ident, step, str(exists), in_note, src_state or "-", ""]))
open("results/gather_2320_20261208/continuation/id_provenance.tsv", "w", encoding="utf-8").write("\n".join(out) + "\n")
print(f"rows {len(rows)} distinct {len(set(ids))} dupes {sorted(dupes)}")
for line in out[1:]:
    c = line.split("\t")
    if c[3] != "True" or c[4] in ("0", "n/a") or "N" in c[5]:
        print("FLAG", line)
