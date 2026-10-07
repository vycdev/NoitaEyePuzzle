"""Independent synthetic-only audit of the corrected v2 joint-motif gate."""
from __future__ import annotations

from itertools import product
import hashlib
import importlib.util
import json
from pathlib import Path
import random
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
TARGET = ROOT / "results" / "variable_unit_joint_motif_v2" / "joint_motif_gate.py"
PINNED_TARGET_SHA256 = "eb6fddbcd7850742b4aa7c7802a2f420f911f8acb1bbabd96b8f4adacfd9e5d1"
SEED = 20261007
ALPHABET = "a.*"
MOTIFS = ((0, 1, 0), (0, 1, 0, 1), (0, 0, 1, 0))
UNIT_MENU = ("a", "*", ".", "aa", "a*", ".*", "aaa")
RANDOM_CASES = 240


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def independent_exhaustive(labels, text, assigned, max_width=3):
    """Exhaust literal token widths/offsets, separately from regex matching."""
    if any(not isinstance(v, str) or not 1 <= len(v) <= max_width for v in assigned.values()):
        return False
    for offset in range(len(text) + 1):
        captures = dict(assigned)

        def visit(token_index, char_index):
            if token_index == len(labels):
                return True
            label = labels[token_index]
            if label in captures:
                unit = captures[label]
                return text.startswith(unit, char_index) and visit(
                    token_index + 1, char_index + len(unit))
            for width in range(1, max_width + 1):
                unit = text[char_index:char_index + width]
                if len(unit) == width:
                    captures[label] = unit
                    found = visit(token_index + 1, char_index + width)
                    del captures[label]
                    if found:
                        return True
            return False

        if visit(0, offset):
            return True
    return False


def load_target():
    observed = sha256(TARGET)
    if observed != PINNED_TARGET_SHA256:
        raise RuntimeError(f"v2 source digest mismatch: expected {PINNED_TARGET_SHA256}, observed {observed}")
    spec = importlib.util.spec_from_file_location("joint_motif_gate_v2_pinned", TARGET)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module, observed


def main():
    if sys.flags.optimize:
        raise RuntimeError("optimized Python is forbidden")
    module, source_sha = load_target()
    compared = 0
    mismatches = []

    # The exact exhaustive menu used in the prior independent audit.
    for labels in MOTIFS:
        distinct = tuple(dict.fromkeys(labels))
        assignments = [{}]
        for mask in range(1, 1 << len(distinct)):
            bound = tuple(distinct[j] for j in range(len(distinct)) if mask & (1 << j))
            assignments.extend(dict(zip(bound, values))
                               for values in product(UNIT_MENU, repeat=len(bound)))
        for n in range(1, 6):
            for chars in product(ALPHABET, repeat=n):
                text = "".join(chars)
                for key in assignments:
                    expected = independent_exhaustive(labels, text, key)
                    observed = module.regex_exists(labels, text, key)
                    compared += 1
                    if expected != observed:
                        mismatches.append({"kind": "exhaustive", "labels": labels,
                                           "text": text, "key": key,
                                           "expected": expected, "observed": observed})
                        if len(mismatches) >= 5:
                            raise AssertionError(mismatches)

    rng = random.Random(SEED)
    for trial in range(RANDOM_CASES):
        labels = rng.choice(MOTIFS)
        text = "".join(rng.choice(ALPHABET) for _ in range(rng.randint(1, 12)))
        key = {}
        for label in dict.fromkeys(labels):
            if rng.random() < 0.55:
                key[label] = rng.choice(UNIT_MENU)
        expected = independent_exhaustive(labels, text, key)
        observed = module.regex_exists(labels, text, key)
        compared += 1
        if expected != observed:
            mismatches.append({"kind": "seeded", "trial": trial, "labels": labels,
                               "text": text, "key": key,
                               "expected": expected, "observed": observed})

    # Both malformed irrelevant-key orders must be rejected; a legal cached
    # result must then remain available after malformed input is rejected.
    bodies = [[0, 1, 0, 2]]
    sources = ["aba"]
    motif_a, allowed_a, metrics_a = module.make_gate(bodies, sources)
    valid = {0: "a", 1: "b"}
    valid_irrelevant = {0: "a", 1: "b", 2: "c"}
    invalid_irrelevant = {0: "a", 1: "b", 2: ""}
    valid_then_invalid = [allowed_a(valid), allowed_a(invalid_irrelevant)]
    motif_b, allowed_b, metrics_b = module.make_gate(bodies, sources)
    invalid_then_valid = [allowed_b(invalid_irrelevant), allowed_b(valid)]
    # Same relevant tuple and an additional legal irrelevant value should reuse
    # the result; changing a relevant value must evaluate the predicate anew.
    relevant_changed = {0: "b", 1: "a", 2: "c"}
    valid_cache_transitions = [allowed_a(valid_irrelevant),
                               allowed_a(relevant_changed),
                               allowed_a(valid)]
    expected_cache_orders = ([True, False], [False, True], [True, False, True])
    observed_cache_orders = (valid_then_invalid, invalid_then_valid,
                             valid_cache_transitions)
    if observed_cache_orders != expected_cache_orders:
        mismatches.append({"kind": "cache_transitions",
                           "expected": expected_cache_orders,
                           "observed": observed_cache_orders})
    if motif_a[0][2] != (0, 1, 0) or motif_b[0][2] != (0, 1, 0):
        mismatches.append({"kind": "cache_motif", "a": motif_a, "b": motif_b})

    # Compare all valid cache calls against direct motif predicates and invalid
    # inputs against the public validator's documented False behavior.
    direct_checks = {
        "valid": module.regex_exists(motif_a[0][2], sources[0], valid),
        "valid_irrelevant": module.regex_exists(motif_a[0][2], sources[0], valid_irrelevant),
        "relevant_changed": module.regex_exists(motif_a[0][2], sources[0], relevant_changed),
        "invalid_irrelevant": module.regex_exists(motif_a[0][2], sources[0], invalid_irrelevant),
    }
    if direct_checks != {"valid": True, "valid_irrelevant": True,
                         "relevant_changed": False, "invalid_irrelevant": False}:
        mismatches.append({"kind": "cache_direct_predicates", "observed": direct_checks})

    # Public gate schema controls requested for this correction.
    schema_checks = []
    bad_cases = [
        ([], [], 3),
        ([[0]], [], 3),
        ([[0], [1]], ["x"], 3),
        ([[]], ["x"], 3),
        ([[0]], [1], 3),
        ([[0]], ["x"], 0),
        ([[0]], ["x"], 4),
        ("bad", ["x"], 3),
    ]
    for bodies_bad, sources_bad, width_bad in bad_cases:
        try:
            module.make_gate(bodies_bad, sources_bad, width_bad)
        except ValueError:
            schema_checks.append(True)
        except Exception as error:
            schema_checks.append(False)
            mismatches.append({"kind": "schema_wrong_exception", "case": repr((bodies_bad, sources_bad, width_bad)),
                               "exception": type(error).__name__})
        else:
            schema_checks.append(False)
            mismatches.append({"kind": "schema_not_rejected", "case": repr((bodies_bad, sources_bad, width_bad))})

    report = {
        "status": "PASS" if not mismatches else "FAIL",
        "python_optimize": sys.flags.optimize,
        "pinned_source_sha256": source_sha,
        "oracle_comparisons": compared,
        "oracle_mismatches": mismatches,
        "cache_orders": {
            "valid_then_malformed_irrelevant": valid_then_invalid,
            "malformed_irrelevant_then_valid": invalid_then_valid,
            "valid_irrelevant_then_relevant_change_then_restore": valid_cache_transitions,
            "direct_predicates": direct_checks,
            "valid_call_metrics": metrics_a,
            "malformed_first_metrics": metrics_b,
        },
        "schema_rejections": {"cases": len(bad_cases), "all_value_error": all(schema_checks),
                              "per_case": schema_checks},
        "seed": SEED,
        "random_cases": RANDOM_CASES,
    }
    (HERE / "EXECUTION.json").write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(report, indent=2))
    if mismatches:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
