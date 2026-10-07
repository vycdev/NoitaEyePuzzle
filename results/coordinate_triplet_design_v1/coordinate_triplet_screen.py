"""Fixed width-two coordinate-digit transposition support gate."""
import hashlib
import itertools
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
HERE = Path(__file__).resolve().parent
INPUT = ROOT / "scratch/luna_first_eight_input_v1.json"
EXPECTED_INPUT_SHA = "f53291ab7cb87338f99a9e7c7e53cb1f5b05b6c41fa726fe187287cc8c90d8aa"
STARTED = HERE / "STARTED.json"
RESULT = HERE / "RESULT.json"

def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

def label(d):
    return 25*d[0] + 5*d[1] + d[2]

def invert_width_two(stream, first_column):
    n = len(stream)
    first_len = (n + 1) // 2
    if first_column == 0:
        a, b = stream[:first_len], stream[first_len:]
    else:
        b, a = stream[:n-first_len], stream[n-first_len:]
    out = []
    for i in range(first_len):
        out.append(a[i])
        if i < len(b):
            out.append(b[i])
    return out

def main():
    if sys.flags.optimize != 0:
        raise RuntimeError("Python assertions/controls must run without optimization")
    started = json.loads(STARTED.read_text(encoding="utf-8"))
    if started["source_sha256"] != sha(Path(__file__)):
        raise RuntimeError("STARTED source hash mismatch")
    if started["expected_input_sha256"] != EXPECTED_INPUT_SHA:
        raise RuntimeError("STARTED input digest differs from brief literal")
    if sha(INPUT) != EXPECTED_INPUT_SHA:
        raise RuntimeError("isolated snapshot digest mismatch")
    data = json.loads(INPUT.read_text(encoding="utf-8"))
    rows = data["body_rows"]
    perms = list(itertools.permutations(range(3)))
    records = []
    for name, vals in rows:
        digits = [x for n in vals for x in (n//25, (n//5)%5, n%5)]
        for p in perms:
            mapped = [digits[i] for j in range(0, len(digits), 3) for i in (j+p[0], j+p[1], j+p[2])]
            for first_column in (0, 1):
                dec = invert_width_two(mapped, first_column)
                triples = [label(dec[i:i+3]) for i in range(0, len(dec), 3)]
                illegal = [i for i, x in enumerate(triples) if x > 82]
                records.append({"body":name,"axis_permutation":p,"first_column":first_column,
                                "events":len(vals),"illegal_triple_count":len(illegal),
                                "first_illegal_event_indices":illegal[:8],
                                "support_size":len(set(triples)),
                                "passes_83_label_gate":not illegal})
    if len(records) != len(rows)*12:
        raise RuntimeError("incomplete fixed menu")
    result = {"input_sha256":sha(INPUT),"source_sha256":sha(Path(__file__)),
              "rows":len(rows),"fixed_settings":len(records),"records":records,
              "summary":{"passing":sum(x["passes_83_label_gate"] for x in records),
                         "failing":sum(not x["passes_83_label_gate"] for x in records)}}
    RESULT.write_text(json.dumps(result, indent=2)+"\n", encoding="utf-8")
    print(json.dumps(result["summary"], sort_keys=True))

if __name__ == "__main__":
    main()
