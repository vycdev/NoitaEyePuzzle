"""Independent full replay for the authorized lag-2 output; run only after STARTED."""
import hashlib
import json
import sys
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = Path(__file__).resolve().parents[3]
EXPECTED_INPUT = "f53291ab7cb87338f99a9e7c7e53cb1f5b05b6c41fa726fe187287cc8c90d8aa"
INPUT = ROOT / "scratch/luna_first_eight_input_v1.json"
WORKER = ROOT / "scratch/plaintext_memory_lag2_actual_v1/attempt_02"

sys.path.insert(0, str(HERE.parent))
import kernel


def sha(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def check(ok, msg):
    if not ok:
        raise RuntimeError(msg)


def finish_case(tokens):
    result = kernel.analyze_body(tokens)
    check(result["representatives"] == 571787, "per-body representative count mismatch")
    for row in result["beta_rows"]:
        h = row["histogram"]
        check(sum(h.values()) == 6889, "per-beta histogram count mismatch")
        w = row["witness"]
        q = [w["q0"], w["q1"]]
        for i in range(2, len(tokens)):
            q.append((tokens[i] + row["beta"] * q[i - 2] + w["delta"]) % 83)
        check(len(set(q)) == row["minimum"], "reported minimizer support mismatch")
        check(row["minimum"] in h, "minimum absent from its histogram")
        row["witness"]["states"] = q
        row["witness"]["support"] = len(set(q))
    return result


def main():
    started_path = HERE / "STARTED.json"
    check(started_path.exists(), "exclusive STARTED must exist before reading input")
    started = json.loads(started_path.read_text(encoding="utf-8"))
    check(started["frozen_sources"]["kernel.py"] == sha(HERE.parent / "kernel.py"),
          "kernel source changed after STARTED")
    check(started["frozen_sources"]["audit.py"] == sha(__file__),
          "audit source changed after STARTED")

    observed_input = sha(INPUT)
    check(observed_input == EXPECTED_INPUT, "pinned first-eight input digest mismatch")
    data = json.loads(INPUT.read_text(encoding="utf-8"))
    rows = data["body_rows"]
    check(len(rows) == 8, "expected exactly eight body rows")
    labels = []
    cases = []
    pooled = Counter()
    for body_index, (name, raw) in enumerate(rows):
        check(all(type(x) is int and 0 <= x < 83 for x in raw), "invalid label")
        labels.extend(raw)
        for direction, tokens in (("forward", raw), ("reverse", list(reversed(raw)))):
            outcome = finish_case(tokens)
            for row in outcome["beta_rows"]:
                pooled.update({int(k): int(v) for k, v in row["histogram"].items()})
            minima = [r["minimum"] for r in outcome["beta_rows"]]
            cases.append({"body_index": body_index, "name": name, "direction": direction,
                          "body_length": len(raw), "representatives": outcome["representatives"],
                          "minimum_over_beta": min(minima),
                          "betas_with_minimum_le_30": [r["beta"] for r in outcome["beta_rows"] if r["minimum"] <= 30],
                          "beta_rows": outcome["beta_rows"]})
    check(len(labels) == 914 and set(labels) == set(range(83)), "input shape/coverage mismatch")
    check(len(cases) == 16, "expected eight bodies in two directions")
    all_min = [min(c["beta_rows"][b]["minimum"] for c in cases) for b in range(83)]
    result = {"classification": "independent exact replay; scoped necessary-support screen only",
              "input_sha256": observed_input, "body_count": 8,
              "token_directions": ["forward", "full physical token reversal"],
              "discarded_cipher_prefix_tokens": 2,
              "free_plaintext_states_included_in_support": ["q0", "q1"],
              "modulus": 83, "recurrence": "q[i]=c[i]+beta*q[i-2]+delta mod83 for i>=2",
              "representatives_per_body_direction": 571787,
              "case_count": len(cases), "total_representatives": sum(c["representatives"] for c in cases),
              "overall_histogram": dict(sorted(pooled.items())),
              "overall_minimum_support": min(min(x["beta_rows"][b]["minimum"] for b in range(83)) for x in cases),
              "betas_with_any_case_minimum_le_30": sorted({r["beta"] for c in cases for r in c["beta_rows"] if r["minimum"] <= 30}),
              "per_beta_global_minimum": {str(b): min(c["beta_rows"][b]["minimum"] for c in cases) for b in range(83)},
              "cases": cases,
              "limitations": "A support bound is not plaintext recovery or general exclusion of other ciphers; no ninth-message inference."}
    check(result["total_representatives"] == 9148592, "global representative count mismatch")
    out = HERE / "result.json"
    out.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8", newline="\n")
    print(json.dumps({"case_count": len(cases), "representatives": result["total_representatives"],
                      "overall_minimum_support": result["overall_minimum_support"],
                      "betas_le_30": result["betas_with_any_case_minimum_le_30"],
                      "result": str(out)}, indent=2))


if __name__ == "__main__":
    main()
