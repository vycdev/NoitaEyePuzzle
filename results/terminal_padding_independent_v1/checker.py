"""Independent terminal-padding endpoint checker; controls are the default."""
from __future__ import annotations
import argparse
import json
from pathlib import Path

PERMS = tuple((a, b, c) for a in range(3) for b in range(3) if b != a
              for c in range(3) if c not in (a, b))
MODES = (("omit_marker", "forward"), ("omit_marker", "reverse"),
         ("include_one_initial_marker", "forward"))
EXPECTED_NAMES = ("east1", "west1", "east2", "west2", "east3", "west3", "east4", "west4")
EXPECTED_LENGTHS = (98, 102, 117, 101, 136, 123, 118, 119)
EXPECTED_SHA256 = "f53291ab7cb87338f99a9e7c7e53cb1f5b05b6c41fa726fe187287cc8c90d8aa"


def expand(value: int) -> tuple[int, int, int]:
    if not isinstance(value, int) or isinstance(value, bool) or not 0 <= value < 125:
        raise ValueError("trigram labels must be integers in 0..124")
    return (value // 25, (value // 5) % 5, value % 5)


def source_digits(values: list[int], perm: tuple[int, int, int]) -> list[int]:
    out = []
    for value in values:
        observed = expand(value)
        decoded = [0, 0, 0]
        # Convention: observed[j] = decoded[perm[j]].
        for j, source_pos in enumerate(perm):
            decoded[source_pos] = observed[j]
        out.extend(decoded)
    return out


def check(rows: list[tuple[str, list[int]]]) -> list[dict]:
    cases = []
    for filler in range(5):
        for perm in PERMS:
            for marker_policy, direction in MODES:
                endpoints = []
                for name, values in rows:
                    count = len(values) + (marker_policy == "include_one_initial_marker")
                    if count % 2 == 0:
                        continue
                    ds = source_digits(values, perm)
                    if direction == "reverse":
                        ds.reverse()
                    endpoints.append({"body": name, "endpoint_digit": ds[-1]})
                passed = bool(endpoints) and all(e["endpoint_digit"] == filler for e in endpoints)
                cases.append({"filler": filler, "perm": list(perm),
                              "marker_policy": marker_policy, "direction": direction,
                              "odd_count_bodies": [e["body"] for e in endpoints],
                              "endpoints": endpoints, "verdict": "PASS" if passed else "FAIL"})
    return cases


def validate_rows(rows) -> list[tuple[str, list[int]]]:
    if not isinstance(rows, list) or len(rows) != 8:
        raise ValueError("expected exactly eight body_rows")
    normalized = []
    for item in rows:
        if not isinstance(item, list) or len(item) != 2:
            raise ValueError("each body row must be [name, values]")
        name, values = item
        if not isinstance(name, str) or not isinstance(values, list):
            raise ValueError("invalid body row types")
        normalized.append((name, values))
    if tuple(n for n, _ in normalized) != EXPECTED_NAMES:
        raise ValueError("body names/order differ from the frozen eight-body schema")
    if tuple(len(v) for _, v in normalized) != EXPECTED_LENGTHS:
        raise ValueError("body lengths differ from the frozen eight-body schema")
    for _, values in normalized:
        for value in values:
            expand(value)
    return normalized


def make_positive():
    units = (1, 2, 4, 5, 7, 8, 10, 11)  # resulting T = 1,2,...,8
    seeds = (0, 1, 2, 3, 4, 0, 1, 2)
    names = EXPECTED_NAMES
    filler, planted_perm = 3, (2, 0, 1)
    rows = []
    for name, m, seed in zip(names, units, seeds):
        digits = [seed] * (2 * m)
        digits.extend([filler] * ((-len(digits)) % 3))
        labels = []
        for i in range(0, len(digits), 3):
            decoded = digits[i:i + 3]
            observed = [decoded[p] for p in planted_perm]
            labels.append(observed[0] * 25 + observed[1] * 5 + observed[2])
        rows.append((name, labels))
    return rows, filler, planted_perm


def make_negative():
    units = (1, 2, 4, 5, 7, 8, 10, 11)
    seeds = (0, 1, 2, 3, 4, 0, 1, 2)
    body_fillers = (0, 1, 2, 3, 4, 0, 1, 2)
    perm = (2, 0, 1)
    rows = []
    for name, m, seed, filler in zip(EXPECTED_NAMES, units, seeds, body_fillers):
        digits = [seed] * (2 * m)
        digits.extend([filler] * ((-len(digits)) % 3))
        labels = []
        for i in range(0, len(digits), 3):
            decoded = digits[i:i + 3]
            observed = [decoded[p] for p in perm]
            labels.append(observed[0] * 25 + observed[1] * 5 + observed[2])
        rows.append((name, labels))
    return rows


def controls():
    positive, filler, perm = make_positive()
    neg = make_negative()
    pcases, ncases = check(positive), check(neg)
    planted = [c for c in pcases if c["filler"] == filler and c["perm"] == list(perm)
               and c["marker_policy"] == "omit_marker" and c["direction"] == "forward"]
    if len(pcases) != 90 or len(ncases) != 90 or len(planted) != 1 or planted[0]["verdict"] != "PASS":
        raise RuntimeError("positive control/menu validation failed")
    if any(c["verdict"] == "PASS" for c in ncases):
        raise RuntimeError("per-body-filler negative has a common-filler survivor")
    return {"positive_case_count": len(pcases), "negative_case_count": len(ncases),
            "positive_passes": [c for c in pcases if c["verdict"] == "PASS"],
            "negative_pass_count": sum(c["verdict"] == "PASS" for c in ncases),
            "permutations": [list(p) for p in PERMS], "modes": [list(m) for m in MODES]}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--controls", action="store_true", help="run synthetic controls only")
    parser.add_argument("--actual", type=Path, help="authorized snapshot path; requires separate GO")
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    if args.controls:
        print(json.dumps(controls(), sort_keys=True))
        return
    if args.actual is None or args.output is None:
        parser.error("select --controls, or provide --actual and --output after authorization")
    # This branch intentionally remains dormant until root GO. Hash, STARTED receipt,
    # and expected digest must be checked by the authorized runner before this read.
    obj = json.loads(args.actual.read_text(encoding="utf-8"))
    rows = validate_rows(obj["body_rows"])
    result = {"status": "COMPLETE", "case_count": 90,
              "source_sha256": EXPECTED_SHA256, "cases": check(rows)}
    args.output.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
