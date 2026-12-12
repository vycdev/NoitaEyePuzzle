"""Reconcile both full subset calculations, including syntactic aliases."""
from screen import OUT
import json

a,b = [json.loads((OUT/(name+".json")).read_text()) for name in ("subsets","replay")]
rows = {tuple(r["mode"]):r for r in b["records"]}
assert len(rows) == len(a["records"]) == 210
for rec in a["records"]:
    check = rows.pop(tuple(rec["mode"]))
    trace = check["trace"]
    assert rec["count6"] == trace[5][:2]
    assert [s[0] for s in rec.get("count9",[[0],[0]])] == trace[8][:2]
    joined = rec["sum"] + rec["alt"]
    assert [r[0] for r in joined] == trace[3][2:]
    for i,n in enumerate((6,9),1):
        assert [r[i] for r in joined] == check["snap"][str(n)]
assert not rows
print("masks", a["masks"], "tests", 6*a["masks"])
for j in range(9):
    print(j+1, [sum(r["trace"][j][s] for r in b["records"]) for s in range(6)])
print("seconds",a["validation_seconds"],a["eye_seconds"],b["seconds"])
