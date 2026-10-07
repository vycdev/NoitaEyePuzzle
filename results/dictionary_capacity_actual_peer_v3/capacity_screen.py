import hashlib
import json
import pathlib
import sys

ROOT = pathlib.Path.cwd()
OUT = ROOT / "results" / "dictionary_capacity_actual_peer_v3"
INPUT = ROOT / "scratch" / "luna_first_eight_input_v1.json"
EXPECTED = "f53291ab7cb87338f99a9e7c7e53cb1f5b05b6c41fa726fe187287cc8c90d8aa"
NAMES = ["east1", "west1", "east2", "west2", "east3", "west3", "east4", "west4"]
LENGTHS = [98, 102, 117, 101, 136, 123, 118, 119]


def curve(bodies, ordered_names, h):
    ordered = [bodies[n] for n in ordered_names]
    max_depth = max(map(len, ordered))
    rows = []
    for t in range(1, max_depth + 1):
        seen = set()
        for body in ordered:
            seen.update(body[:t])
        u = len(seen)
        rows.append({"t": t, "U": u, "required_m": max(1, u - h - t + 1)})
    return rows


def earliest_depths(bodies):
    depths = {}
    for values in bodies.values():
        for depth, label in enumerate(values, 1):
            depths[label] = min(depths.get(label, depth), depth)
    return depths


def deadline_match(depths, m, h):
    ordered = sorted(depths, key=lambda label: (m + h + depths[label] - 2, depths[label], label))
    witness = []
    for index, label in enumerate(ordered):
        deadline = m + h + depths[label] - 2
        witness.append({"label": label, "first_depth": depths[label], "index": index, "deadline": deadline})
        if index > deadline:
            return False, witness
    return True, witness


def matching_minimum(depths, h):
    for m in range(1, len(depths) + 2):
        valid, witness = deadline_match(depths, m, h)
        if valid:
            return m, witness
    raise AssertionError("No matching found within finite search")


def run_direction_control():
    synthetic = {"left": [0, 0, 1], "right": [0, 0, 2]}
    order = ["left", "right"]
    forward_curve = curve(synthetic, order, 0)
    forward_m = max(row["required_m"] for row in forward_curve)
    reversed_bodies = {name: list(reversed(values)) for name, values in synthetic.items()}
    reverse_curve = curve(reversed_bodies, order, 0)
    reverse_m = max(row["required_m"] for row in reverse_curve)
    order_only_curve = curve(synthetic, list(reversed(order)), 0)
    order_only_m = max(row["required_m"] for row in order_only_curve)
    assert forward_m == 1, forward_curve
    assert reverse_m == 2, reverse_curve
    assert order_only_m == forward_m, order_only_curve
    assert [row["U"] for row in forward_curve] == [1, 1, 3]
    assert [row["U"] for row in reverse_curve] == [2, 3, 3]
    assert [row["U"] for row in order_only_curve] == [1, 1, 3]
    return {
        "status": "PASS",
        "synthetic_bodies": [["left", [0, 0, 1]], ["right", [0, 0, 2]]],
        "h": 0,
        "forward": {"U": [row["U"] for row in forward_curve], "required_m_curve": [row["required_m"] for row in forward_curve], "minimum_m": forward_m},
        "per_body_reversal_fixed_order": {"U": [row["U"] for row in reverse_curve], "required_m_curve": [row["required_m"] for row in reverse_curve], "minimum_m": reverse_m},
        "body_order_reversal_only_control": {"U": [row["U"] for row in order_only_curve], "minimum_m": order_only_m},
    }


def main():
    control = run_direction_control()
    raw = INPUT.read_bytes()
    observed = hashlib.sha256(raw).hexdigest()
    attempts = [{"attempt": 3, "expected_sha256": EXPECTED, "observed_sha256": observed, "digest_match": observed == EXPECTED}]
    if observed != EXPECTED:
        raise ValueError("Input SHA256 does not match expected digest parsed and frozen in STARTED")
    doc = json.loads(raw.decode("utf-8-sig"))
    rows = doc["body_rows"]
    if not isinstance(rows, list) or len(rows) != 8 or any(not isinstance(row, list) or len(row) != 2 for row in rows):
        raise ValueError("body_rows must contain exactly eight [name, values] pairs")
    records = [(name, values) for name, values in rows]
    names = [name for name, _ in records]
    lengths = [len(values) for _, values in records]
    if names != NAMES:
        raise ValueError(f"Names/order mismatch: {names!r}")
    if lengths != LENGTHS:
        raise ValueError(f"Body lengths mismatch: {lengths!r}")
    invalid = [(name, i + 1, value) for name, values in records for i, value in enumerate(values) if type(value) is not int or not 0 <= value <= 82]
    if invalid:
        raise ValueError(f"Invalid labels; first invalid item {invalid[0]!r}")
    stored = dict(records)
    results = []
    for direction in ("forward", "reverse_each_body"):
        direction_bodies = stored if direction == "forward" else {name: list(reversed(values)) for name, values in stored.items()}
        for h in (0, 1):
            rows_curve = curve(direction_bodies, NAMES, h)
            formula_min = max(row["required_m"] for row in rows_curve)
            minimizers = [row["t"] for row in rows_curve if row["required_m"] == formula_min]
            depths = earliest_depths(direction_bodies)
            matching_min, witness = matching_minimum(depths, h)
            if formula_min != matching_min:
                raise AssertionError(f"Formula/deadline matching mismatch {direction}, h={h}: {formula_min} != {matching_min}")
            results.append({"direction": direction, "body_order": NAMES, "reversal": "none" if direction == "forward" else "reverse each body's values; keep body order fixed", "h": h, "curve": rows_curve, "minimum_m": matching_min, "minimizers_t": minimizers, "matching_witness": witness})
    all_values = [value for _, values in records for value in values]
    result = {
        "status": "PASS",
        "attempt": 3,
        "prior_attempt_causal_error": "v1 reader schema failure; v2 reversed the body-name traversal rather than reversing values inside each body. Root source confirms per-body reversal.",
        "scope": "first-eight capacity/index-legality screen only; no language/plaintext claim",
        "direction_control": control,
        "input_validation": {"names_order": names, "lengths": lengths, "label_min": min(all_values), "label_max": max(all_values), "all_labels_are_int_0_to_82": True, "expected_sha256": EXPECTED, "observed_sha256": observed, "attempts": attempts},
        "hypothesis": "one fixed injective label-to-index map shared across independently reset bodies; initial dictionary m>=1; h prior omitted code(s) with h in {0,1}; cap(label)=m+h+first_depth(label)-2",
        "menu": {"body_order": NAMES, "directions": ["forward", "reverse_each_body"], "h_values": [0, 1], "all_prefix_depths_through": 136},
        "results": results,
    }
    (OUT / "ACTUAL_RESULT.json").write_text(json.dumps(result, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(json.dumps({"status": "PASS", "synthetic_control": control, "observed_sha256": observed, "minimum_by_direction_h": [(x["direction"], x["h"], x["minimum_m"], x["minimizers_t"]) for x in results]}, indent=2))


if __name__ == "__main__":
    try:
        main()
    except Exception as exc:
        failure = {"status": "FAIL", "attempt": 3, "error": f"{type(exc).__name__}: {exc}"}
        (OUT / "ACTUAL_RESULT.json").write_text(json.dumps(failure, indent=2) + "\n", encoding="utf-8")
        print(json.dumps(failure, indent=2), file=sys.stderr)
        raise
