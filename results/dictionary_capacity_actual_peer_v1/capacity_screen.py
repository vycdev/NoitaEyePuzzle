import hashlib
import json
import pathlib
import re
import sys

ROOT = pathlib.Path.cwd()
OUT = ROOT / "results" / "dictionary_capacity_actual_peer_v1"
INPUT = ROOT / "scratch" / "luna_first_eight_input_v1.json"
EXPECTED = "f53291ab7cb87338f99a9e7c7e53cb1f5b05b6c41fa726fe187287cc8c90d8aa"
EXPECTED_NAMES = ["east1", "west1", "east2", "west2", "east3", "west3", "east4", "west4"]
EXPECTED_LENGTHS = [98, 102, 117, 101, 136, 123, 118, 119]


def locate_bodies(obj):
    if isinstance(obj, dict):
        for key in ("bodies", "streams", "sequences"):
            if key in obj:
                val = obj[key]
                if isinstance(val, list):
                    return val
        # Named object keyed by expected body names.
        if all(name in obj for name in EXPECTED_NAMES):
            return [{"name": name, "values": obj[name]} for name in EXPECTED_NAMES]
        for val in obj.values():
            found = locate_bodies(val)
            if found is not None:
                return found
    elif isinstance(obj, list):
        if len(obj) == 8 and all(isinstance(x, dict) for x in obj):
            return obj
        for val in obj:
            found = locate_bodies(val)
            if found is not None:
                return found
    return None


def normalize(obj):
    bodies = locate_bodies(obj)
    if bodies is None:
        raise ValueError("Could not locate eight body records in input JSON")
    result = []
    for item in bodies:
        if isinstance(item, dict):
            name = item.get("name") or item.get("id") or item.get("body")
            vals = None
            for k in ("values", "labels", "codes", "data", "sequence", "stream", "symbols"):
                if k in item and isinstance(item[k], list):
                    vals = item[k]
                    break
            if vals is None:
                raise ValueError(f"No value list for body record {name!r}")
        elif isinstance(item, list):
            raise ValueError("Unlabeled body arrays are not accepted")
        else:
            raise ValueError(f"Unexpected body record type: {type(item).__name__}")
        result.append((name, vals))
    return result


def curve(bodies, ordered_names, h):
    ordered = [dict(bodies)[n] for n in ordered_names]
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
    attempts = []
    raw = INPUT.read_bytes()
    observed = hashlib.sha256(raw).hexdigest()
    attempts.append({"input": str(INPUT.relative_to(ROOT)), "expected_sha256": EXPECTED, "observed_sha256": observed, "digest_match": observed == EXPECTED})
    if observed != EXPECTED:
        raise ValueError("Input SHA256 does not match the expected digest frozen in STARTED")
    doc = json.loads(raw.decode("utf-8-sig"))
    records = normalize(doc)
    names = [x[0] for x in records]
    lengths = [len(x[1]) for x in records]
    if names != EXPECTED_NAMES:
        raise ValueError(f"Body names/order mismatch: {names!r}")
    if lengths != EXPECTED_LENGTHS:
        raise ValueError(f"Body lengths mismatch: {lengths!r}")
    bad = [(name, i + 1, v) for name, vals in records for i, v in enumerate(vals) if type(v) is not int or not 0 <= v <= 82]
    if bad:
        raise ValueError(f"Invalid labels; first invalid item: {bad[0]!r}")
    bodymap = dict(records)
    forward = EXPECTED_NAMES
    reverse = list(reversed(EXPECTED_NAMES))
    all_results = []
    for order_name, order in (("forward", forward), ("reversed", reverse)):
        for h in (0, 1):
            rows = curve(bodymap, order, h)
            max_required = max(x["required_m"] for x in rows)
            minimizers = [x["t"] for x in rows if x["required_m"] == max_required]
            depths = earliest_depths(bodymap)
            matching_m, witness = matching_minimum(depths, h)
            if max_required != matching_m:
                raise AssertionError(f"Independent formula/matching disagreement for {order_name}, h={h}: {max_required} != {matching_m}")
            all_results.append({
                "body_order": order_name,
                "order": order,
                "h": h,
                "curve": rows,
                "minimum_m": matching_m,
                "minimizers_t": minimizers,
                "matching_witness": witness,
            })
    labels_all = sorted(set(v for _, vals in records for v in vals))
    result = {
        "status": "PASS",
        "scope": "first-eight capacity/index-legality screen only; no language/plaintext claim",
        "input_validation": {
            "names_order": names,
            "lengths": lengths,
            "label_domain": [min(labels_all), max(labels_all)],
            "distinct_label_count": len(labels_all),
            "expected_sha256": EXPECTED,
            "observed_sha256": observed,
            "attempts": attempts,
        },
        "hypothesis": "one fixed injective label-to-index map shared across independently reset bodies; initial dictionary m>=1; h prior omitted code(s) with h in {0,1}; cap(label)=m+h+first_depth(label)-2",
        "results": all_results,
    }
    (OUT / "ACTUAL_RESULT.json").write_text(json.dumps(result, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(json.dumps({"status": "PASS", "observed_sha256": observed, "minimum_by_order_h": [(r["body_order"], r["h"], r["minimum_m"], r["minimizers_t"]) for r in all_results]}, indent=2))


if __name__ == "__main__":
    try:
        main()
    except Exception as exc:
        failure = {"status": "FAIL", "error": f"{type(exc).__name__}: {exc}"}
        (OUT / "ACTUAL_RESULT.json").write_text(json.dumps(failure, indent=2) + "\n", encoding="utf-8")
        print(json.dumps(failure, indent=2), file=sys.stderr)
        raise
