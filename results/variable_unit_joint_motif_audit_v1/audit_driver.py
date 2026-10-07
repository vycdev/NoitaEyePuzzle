"""Independent synthetic-only audit of joint_motif_gate.py."""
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
TARGET = ROOT / "results" / "variable_unit_joint_motif_v1" / "joint_motif_gate.py"
PINNED_TARGET_SHA256 = "a80712eb8191323b26d149be76a4e79b57f5b2438b358afeeec3a4942eeae1af"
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
    """Enumerate literal tokenizations independently of the regex strategy."""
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
                if text.startswith(unit, char_index):
                    return visit(token_index + 1, char_index + len(unit))
                return False
            for width in range(1, max_width + 1):
                unit = text[char_index:char_index + width]
                if len(unit) != width:
                    continue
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
        raise RuntimeError(f"source digest changed: expected {PINNED_TARGET_SHA256}, observed {observed}")
    spec = importlib.util.spec_from_file_location("joint_motif_gate_pinned", TARGET)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module, observed


def main():
    if sys.flags.optimize:
        raise RuntimeError("optimized Python is forbidden for this audit")
    module, target_sha = load_target()
    compared = 0
    mismatches = []

    # Exhaustively compare tiny strings, fixed motif menus, partial assignments,
    # and metacharacter-bearing literal unit strings.
    for labels in MOTIFS:
        distinct = tuple(dict.fromkeys(labels))
        assignments = [{}]
        for mask in range(1, 1 << len(distinct)):
            bound_labels = tuple(distinct[j] for j in range(len(distinct)) if mask & (1 << j))
            assignments.extend(dict(zip(bound_labels, values))
                               for values in product(UNIT_MENU, repeat=len(bound_labels)))
        for n in range(1, 6):
            for chars in product(ALPHABET, repeat=n):
                text = "".join(chars)
                for key in assignments:
                    expected = independent_exhaustive(labels, text, key)
                    observed = module.regex_exists(labels, text, key)
                    compared += 1
                    if expected != observed:
                        mismatches.append({"kind": "exhaustive", "labels": labels, "text": text,
                                           "key": key, "expected": expected, "observed": observed})
                        if len(mismatches) >= 5:
                            raise AssertionError(mismatches)

    # Fixed random menu was frozen in STARTED before running this driver.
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
                               "text": text, "key": key, "expected": expected,
                               "observed": observed})

    # Correctly assert a final legal start and an overlapping match.
    final_case = ((0, 1, 0), "zzaba", {0: "a", 1: "b"})
    overlap_case = ((0, 1, 0), "ababa", {0: "a", 1: "b"})
    final_found = module.regex_exists(*final_case)
    overlap_found = module.regex_exists(*overlap_case)
    if not final_found or not overlap_found:
        mismatches.append({"kind": "offset", "final_case": final_found,
                           "overlap_case": overlap_found})

    # Check template policy on deliberately separated cases.
    selected = module.select_local_template([[0, 0, 0, 0], [1, 2, 1]])
    tie_selected = module.select_local_template([[4, 5, 4], [8, 9, 8]])
    if selected != (0, 0, (0, 0, 0, 0), 3, 3):
        mismatches.append({"kind": "template_threshold", "observed": selected})
    if tie_selected != (0, 0, (4, 5, 4), 1, 1):
        mismatches.append({"kind": "template_tie", "observed": tie_selected})

    # Candidate strict witness: unary domains pass for each fixed unit, while
    # their concatenated ABA motif occurs nowhere in the source.
    witness_body = [0, 1, 0]
    witness_source = "aXabYa"
    witness_key = {0: "a", 1: "b"}
    unary = module.unary_domains_nonempty(witness_body, witness_source)
    joint = module.regex_exists(tuple(witness_body), witness_source, witness_key)
    fixed_unary = {}
    for label in dict.fromkeys(witness_body):
        unit = witness_key[label]
        occurrences = [i for i in range(len(witness_source))
                       if witness_source.startswith(unit, i)]
        indices = [i for i, value in enumerate(witness_body) if value == label]
        fixed_unary[label] = module.chain_possible(
            indices, occurrences, len(unit), len(witness_body), len(witness_source))
    if not unary or not all(fixed_unary.values()) or joint:
        mismatches.append({"kind": "unary_joint_witness", "unary": unary,
                           "fixed_unit_unary": fixed_unary, "joint": joint})

    # Cache soundness under the function's current validation semantics. Label
    # 2 is absent from the selected local motif but invalid assignments are
    # rejected by regex_exists, so cache hit order must not change the result.
    gate_bodies = [[0, 1, 0, 2]]
    gate_sources = ["aba"]
    motifs, allowed, metrics = module.make_gate(gate_bodies, gate_sources)
    valid = {0: "a", 1: "b"}
    irrelevant_invalid = {0: "a", 1: "b", 2: ""}
    legal_then_invalid = [allowed(valid), allowed(irrelevant_invalid)]
    motifs2, allowed2, metrics2 = module.make_gate(gate_bodies, gate_sources)
    invalid_then_legal = [allowed2(irrelevant_invalid), allowed2(valid)]
    direct_invalid = module.regex_exists(motifs[0][2], gate_sources[0], irrelevant_invalid)
    if legal_then_invalid != [True, False] or invalid_then_legal != [False, True] or direct_invalid:
        cache_bug = {"motif": motifs[0][2], "legal_then_invalid": legal_then_invalid,
                     "invalid_then_legal": invalid_then_legal, "direct_invalid": direct_invalid,
                     "metrics_legal_first": metrics, "metrics_invalid_first": metrics2}
    else:
        cache_bug = None

    report = {
        "status": "PASS_WITH_CACHE_SEMANTIC_BUG" if not mismatches and cache_bug else
                  ("PASS" if not mismatches else "FAIL"),
        "python_optimize": sys.flags.optimize,
        "pinned_source_sha256": target_sha,
        "regex_oracle_comparisons": compared,
        "mismatches": mismatches,
        "final_offset_fixture": {"text": final_case[1], "expected_start": 2,
                                 "matched": final_found},
        "overlap_fixture": {"text": overlap_case[1], "expected_starts": [0, 2],
                            "matched": overlap_found},
        "unary_joint_witness": {"body": witness_body, "source": witness_source,
                                "key": witness_key, "unary_domains_nonempty": unary,
                                "fixed_unit_unary_domains": fixed_unary,
                                "joint_motif_exists": joint},
        "cache_semantics": cache_bug or "no order-dependent inconsistency detected",
        "random_seed": SEED,
        "random_cases": RANDOM_CASES,
    }
    out = HERE / "EXECUTION.json"
    out.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(report, indent=2))
    if mismatches:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
