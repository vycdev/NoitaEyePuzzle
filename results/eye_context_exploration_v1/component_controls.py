"""Independent physical controls for atomic consecutive-ABA moves."""
import hashlib
import itertools
import json
from pathlib import Path
import sys

OUT = Path(__file__).resolve().parent
ROOT = OUT.parents[1]
sys.path.insert(0, str(ROOT / 'scripts'))
import context_rerank_v1 as base
import recency_component_refiner_v1 as component


def physical(bodies, mapping):
    for body in bodies:
        projected = {}
        for label in body:
            projected.setdefault(mapping[label], []).append(label)
        if any(a == b for values in projected.values() for a, b in zip(values, values[1:])):
            return False
    return True


def main():
    if sys.flags.optimize:
        raise RuntimeError('Controls require assertions enabled')
    assignments = legal_assignments = 0
    for n in range(7):
        for word in itertools.product(range(3), repeat=n):
            groups = component.recency_components([list(word)])
            for values in itertools.product(range(3), repeat=3):
                key = tuple(values) + (0,) * 80
                assignments += 1
                if physical([word], key):
                    legal_assignments += 1
                    assert all(len({key[label] for label in group}) == 1 for group in groups)
    assert component.recency_components([[0, 1], [0]]) == []
    assert component.recency_components([[0, 1, 2, 0]]) == []
    assert physical([[0, 1, 2, 0]], (0, 0, 1))
    counts = [{'tokens': [0], 'count': 1}] + [{'tokens': [1] * n, 'count': 101-n} for n in range(1, 7)]
    model = base.WittenBellModel({'format': 'context-rerank-ngram-v1', 'alphabet': 'AB',
                                 'max_context': 5, 'counts': counts})
    bodies, key = [[0, 1, 0]], (0,) * 83
    old_map, old_score, _ = base.refine(bodies, key, model, legal_only=True)
    new_map, new_score, changes = component.refine(
        bodies, key, model, component.recency_components(bodies), legal_only=True, include_single_labels=True)
    assert old_map[:2] == (0, 0) and new_map[:2] == (1, 1)
    assert physical(bodies, old_map) and physical(bodies, new_map) and new_score > old_score
    result = {'status': 'PASS', 'assignments_checked': assignments, 'legal_assignments': legal_assignments,
              'word_lengths': [0, 6], 'labels': 3, 'plaintext_classes': 3,
              'body_reset_and_long_gap_controls': 'PASS', 'old_score': old_score,
              'component_score': new_score, 'component_changes': changes,
              'scope': 'Generated physical and implemented-refinement controls, not full natural-text recovery or an Eye result.'}
    with (OUT / 'COMPONENT_CONTROL_RESULT.json').open('x', encoding='utf-8', newline='\n') as handle:
        json.dump(result, handle, indent=2)
        handle.write('\n')
    print(json.dumps(result))


if __name__ == '__main__':
    main()
