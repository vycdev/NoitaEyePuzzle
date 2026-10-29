"""Separate scalar implementation: no imports from primary shape implementation."""
import json
import math
from pathlib import Path


def recompute(bodies):
    starts = (24, 24, 24, 5, 9, 5, 20, 20, 20)
    histogram = [0]*83
    for row in range(9):
        for column in range(starts[row], len(bodies[row])):
            histogram[bodies[row][column]] += 1
    assert sum(histogram) == 876
    mean = sum(histogram)/83
    variance = math.fsum((x-mean)**2 for x in histogram)/83
    if not variance:
        return histogram, 0.0
    standardized = [(x-mean)/math.sqrt(variance) for x in histogram]
    best = -.5*math.fsum(x*x for x in standardized)
    base = best
    for grid in range(1, 200):
        radius = grid/200
        residual_variance = 1-radius*radius
        distance = radius/math.sqrt((41/83)*(42/83))
        terms = []
        for x in standardized:
            lo = math.log(42/83) - (x+(41/83)*distance)**2/(2*residual_variance)
            hi = math.log(41/83) - (x-(42/83)*distance)**2/(2*residual_variance)
            maximum = max(lo, hi)
            terms.append(maximum + math.log(math.exp(lo-maximum)+math.exp(hi-maximum))
                         -.5*math.log(residual_variance))
        best = max(best, math.fsum(terms))
    return histogram, max(0.0, 2*(best-base))


if __name__ == '__main__':
    folder = Path(__file__).resolve().parent
    outputs = []
    for line in (folder/'generated/audit_inputs.jsonl').open():
        row = json.loads(line)
        hist, value = recompute(row['S'])
        assert hist == row['counts']
        error = abs(value-row['statistic'])
        assert error < 1e-9, (row['cohort'], row['trial'], error)
        outputs.append({'cohort': row['cohort'], 'trial': row['trial'],
                        'statistic': value, 'absolute_error': error,
                        'counts_exact': True})
    assert len([x for x in outputs if x['cohort'] != 'Eye']) == 32
    result = {'pass': True, 'implementation': 'pure scalar math, separately written histogram and mixture loop',
              'cohort_values': 32, 'Eye_values': sum(x['cohort']=='Eye' for x in outputs),
              'max_absolute_error': max(x['absolute_error'] for x in outputs), 'rows': outputs}
    (folder/'RECOUNT.json').write_text(json.dumps(result, indent=2)+'\n')
    print(json.dumps({k:v for k,v in result.items() if k != 'rows'}))
