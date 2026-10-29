"""Independent small probability checks; historical plants only, before freeze."""
import itertools
import json
import math
import random
import numpy as np
from common import *
from objective import SourcePrior, legal, old

def brute_column(prior, pt, t, mapping, motif):
    """Enumerate all base/fork/BE values explicitly, including masked latents."""
    a = prior.a; group, children = prior.forks.get(t, ([], []))
    assignments = list(itertools.permutations(range(a), len(children)))
    choices = prior.blocks.get(t, [[]]); total = 0.0
    for base in range(a):
        for values in assignments:
            before = [base] * 9
            for child, value in zip(children, values):
                for i in child:
                    before[i] = value
            for child in choices:
                for block in range(a):
                    prob = 1.0 / (a * len(assignments) * len(choices) * a)
                    for i, row in enumerate(pt):
                        if t >= len(row):
                            continue
                        if i in child:
                            prob *= int(row[t] == block)
                        elif i in mapping:
                            prob *= int(row[t] == motif[mapping[i]])
                        elif t > prior.opens[i]:
                            prob *= .88 if row[t] == before[i] else .12 / (a - 1)
                        else:
                            prob *= int(row[t] == before[i])
                    total += prob
    return total

def main():
    clock('before_development_objective_validation')
    p = old.params(11); prior = SourcePrior(p); r = random.Random(157)
    historical = json.loads((ROOT / 'generated/precheck/N11_answers.json').read_text())
    checks = 0; max_error = 0.0; scores = []
    for answer in historical.values():
        pt = answer['plaintext']; assert legal(answer['key'])
        s = prior.score_text(tuple(map(tuple, pt))); assert math.isfinite(s)
        scores.append(s)
        permutation = [2, 0, 3, 1]
        renamed = [[permutation[x] for x in row] for row in pt]
        assert abs(prior.score_text(tuple(map(tuple, renamed))) - s) < 1e-12
        for _ in range(40):
            t = r.randrange(max(map(len, pt)))
            mapping = {i: r.randrange(3) for i in [1, 2] if t < len(pt[i]) and r.random() < .6}
            motifs = np.asarray(list(itertools.product(range(4), repeat=3)), dtype=np.int8)
            vector = prior.column(pt, t, mapping, motifs, {})
            index = r.randrange(len(motifs))
            direct = brute_column(prior, pt, t, mapping, motifs[index])
            error = abs(float(vector[index]) - direct); max_error = max(max_error, error)
            assert error < 1e-12
            checks += 1
    # A two-symbol toy column: sum the exact likelihood over all 2^9 outputs.
    # This tests probability normalization with substitutions, forks, motif and BE.
    toy = {**p, 'a': 2, 'prefix': [0] * 36, 'forks': [(1, list(range(9)), [list(range(4)), list(range(4, 9))])],
           'motif_min': 1, 'motif_max': 1, 'block_length': 1}
    test = SourcePrior(toy); sums = []
    for t, mapping in [(0, {}), (1, {}), (2, {}), (2, {1: 0, 2: 0}), (3, {1: 0, 2: 0})]:
        total = 0.0
        for values in itertools.product(range(2), repeat=9):
            pt = [[0] * t + [value] for value in values]
            total += float(test.column(pt, t, mapping, np.asarray([[1]], dtype=np.int8), {})[0])
        assert abs(total - 1) < 1e-12
        sums.append({'clock': t, 'motif_mask': list(mapping), 'total_probability': total})
    save('VALIDATION.json', {'verdict': 'PASS', 'column_comparisons': checks,
        'max_absolute_probability_error': max_error, 'normalization_checks': sums,
        'historical_finite_source_scores': scores, 'global_renaming_invariance': '4/4',
        'fresh_plants_generated': 0, 'checkpoint': clock('objective_validation_checkpoint')})
    print(json.dumps({'validation': 'PASS', 'column_comparisons': checks, 'normalization_checks': len(sums)}))

if __name__ == '__main__':
    main()
