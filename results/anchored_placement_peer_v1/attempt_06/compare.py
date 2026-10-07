"""Synthetic comparison: scalar oracle vs pinned anchored-placement gate."""
import hashlib
import importlib.util
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
ORACLE_PATH = HERE.parent / 'attempt_04' / 'oracle.py'
GATE_PATH = Path(__file__).resolve().parents[2] / 'anchored_placement_v1' / 'gate.py'


def load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def occurrence_index(text, width):
    index = {}
    for start in range(len(text)):
        for size in range(1, min(width, len(text) - start) + 1):
            index.setdefault(text[start:start + size], []).append(start)
    return index


def main():
    oracle = load('pinned_scalar_oracle', ORACLE_PATH)
    gate = load('pinned_anchored_gate', GATE_PATH)
    checked = []
    for row in oracle.CASES:
        name, body, left, right, assigned, text, lo, hi, width, expected = row
        index = occurrence_index(text, width)
        prefix = gate.half_possible(reversed(body[:left + 1]), lo, len(text), index,
                                    assigned, width, -1)
        suffix = gate.half_possible(body[right:], hi, len(text), index,
                                    assigned, width, 1)
        scalar_prefix = oracle.prefix_ending(body[:left + 1], assigned, text, lo, width)
        scalar_suffix = oracle.suffix_starting(body[right:], assigned, text, hi, width)
        combined = gate.anchored_possible(body, len(text), index, assigned,
                                          left, right, lo, hi, width)
        scalar_combined = scalar_prefix and scalar_suffix
        helper_matches = ((not 0 <= lo <= len(text) or prefix == scalar_prefix)
                          and (not 0 <= hi <= len(text) or suffix == scalar_suffix))
        if not helper_matches or combined != scalar_combined:
            raise AssertionError(
                f'{name}: gate {(prefix, suffix, combined)} != '
                f'scalar {(scalar_prefix, scalar_suffix, scalar_combined)}')
        if scalar_combined != expected:
            raise AssertionError(f'{name}: frozen expected {expected}, scalar got {scalar_combined}')
        checked.append(name)
    print(json.dumps({'status': 'PASS', 'case_count': len(checked),
                      'prefix_cases': len(checked), 'suffix_cases': len(checked),
                      'cases': checked}, separators=(',', ':')))


if __name__ == '__main__':
    main()
