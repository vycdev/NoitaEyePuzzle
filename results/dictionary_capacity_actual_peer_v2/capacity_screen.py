import hashlib
import json
import pathlib
import sys

ROOT = pathlib.Path.cwd()
OUT = ROOT / "results" / "dictionary_capacity_actual_peer_v2"
INPUT = ROOT / "scratch" / "luna_first_eight_input_v1.json"
EXPECTED = "f53291ab7cb87338f99a9e7c7e53cb1f5b05b6c41fa726fe187287cc8c90d8aa"
EXPECTED_NAMES = ["east1", "west1", "east2", "west2", "east3", "west3", "east4", "west4"]
EXPECTED_LENGTHS = [98, 102, 117, 101, 136, 123, 118, 119]


def normalize(doc):
    rows = doc["body_rows"]
    if not isinstance(rows, list) or len(rows) != 8:
        raise ValueError("body_rows must be a list of exactly eight [name, values] pairs")
    result = []
    for row in rows:
        if not isinstance(row, list) or len(row) != 2:
            raise ValueError("each body_rows entry must be a two-item list [name, values]")
        name, vals = row
        if not isinstance(name, str) or not isinstance(vals, list):
            raise ValueError("body row name must be text and values must be a list")
        result.append((name, vals))
    return result


def curve(bodies, ordered_names, h):
    ordered = [bodies[n] for n in ordered_names]
    max_depth = max(map(len, ordered))
    result = []
    for t in range(1, max_depth + 1):
        seen = set()
        for body in ordered:
            seen.update(body[:t])
        u = len(seen)
        result.append({"t": t, "U": u, "required_m": max(1, u - h - t + 1)})
    return result


def earliest_depths(bodies):
    depths = {}
    for vals in bodies.values():
        for d, label in enumerate(vals, 1):
            depths[label] = min(depths.get(label, d), d)
    return depths


def deadline_match(depths, m, h):
    ordered = sorted(depths, key=lambda x: (m + h + depths[x] - 2, depths[x], x))
    witness = []
    for index, label in enumerate(ordered):
        deadline = m + h + depths[label] - 2
        witness.append({"label": label, "first_depth": depths[label], "index": index, "deadline": deadline})
        if index > deadline:
            return False, witness
    return True, witness


def matching_minimum(depths, h):
    for m in range(1, len(depths) + 2):
        ok, witness = deadline_match(depths, m, h)
        if ok:
            return m, witness
    raise AssertionError("No matching found within finite search")


def main():
    raw = INPUT.read_bytes()
    observed = hashlib.sha256(raw).hexdigest()
    attempts = [{"attempt": 2, "expected_sha256": EXPECTED, "observed_sha256": observed, "digest_match": observed == EXPECTED}]
    if observed != EXPECTED:
        raise ValueError("Input SHA256 does not match expected digest parsed and frozen in STARTED")
    doc = json.loads(raw.decode("utf-8-sig"))
    records = normalize(doc)
    names = [x[0] for x in records]
    lengths = [len(x[1]) for x in records]
    if names != EXPECTED_NAMES:
        raise ValueError(f"Body names/order mismatch: {names!r}")
    if lengths != EXPECTED_LENGTHS:
        raise ValueError(f"Body lengths mismatch: {lengths!r}")
    bad = [(name, i + 1, value) for name, vals in records for i, value in enumerate(vals) if type(value) is not int or not 0 <= value <= 82]
    if bad:
        raise ValueError(f"Invalid labels; first invalid item: {bad[0]!r}")
    bodymap = dict(records)
    forward = EXPECTED_NAMES
    reverse = list(reversed(EXPECTED_NAMES))
    all_results = []
    for order_name, order in (("forward", forward), ("reversed", reverse)):
        for h in (0, 1):
            rows = curve(bodymap, order, h)
            formula_min = max(row["required_m"] for row in rows)
            minimizers = [row["t"] for row in rows if row["required_m"] == formula_min]
            depths = earliest_depths(bodymap)
            matching_m, witness = matching_minimum(depths, h)
            if formula_min != matching_m:
                raise AssertionError(f"Formula/deadline matching disagreement for {order_name}, h={h}: {formula_min} != {matching_m}")
            all_results.append({"body_order": order_name, "order": order, "h": h, "curve": rows, "minimum_m": matching_m, "minimizers_t": minimizers, "matching_witness": witness})
    all_labels = [value for _, vals in records for value in vals]
    result = {
        "status": "PASS",
        "attempt": 2,
        "prior_attempt_causal_error": "Attempt 1 reader expected body records under generic keys; input schema is body_rows with eight [name, values] pairs.",
        "scope": "first-eight capacity/index-legality screen only; no language/plaintext claim",
        "input_validation": {"names_order": names, "lengths": lengths, "label_min": min(all_labels), "label_max": max(all_labels), "all_labels_are_int_0_to_82": True, "expected_sha256": EXPECTED, "observed_sha256": observed, "attempts": attempts},
        "hypothesis": "one fixed injective label-to-index map shared across independently reset bodies; initial dictionary m>=1; h prior omitted code(s) with h in {0,1}; cap(label)=m+h+first_depth(label)-2",
        "results": all_results,
    }
    (OUT / "ACTUAL_RESULT.json").write_text(json.dumps(result, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(json.dumps({"status": "PASS", "observed_sha256": observed, "minimum_by_order_h": [(x["body_order"], x["h"], x["minimum_m"], x["minimizers_t"]) for x in all_results]}, indent=2))


if __name__ == "__main__":
    try:
        main()
    except Exception as exc:
        failure = {"status": "FAIL", "attempt": 2, "error": f"{type(exc).__name__}: {exc}"}
        (OUT / "ACTUAL_RESULT.json").write_text(json.dumps(failure, indent=2) + "\n", encoding="utf-8")
        print(json.dumps(failure, indent=2), file=sys.stderr)
        raise
