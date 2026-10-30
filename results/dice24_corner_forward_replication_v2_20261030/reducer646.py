"""Step 646 paired endpoint reducer; input is serialized per-block booleans."""
import math

def exact_p(plus, minus):
    n = plus + minus
    return sum(math.comb(n, i) for i in range(plus, n + 1)) / (2 ** n) if n else 1.0

def reduce_pairs(pairs):
    counts = [0, 0, 0, 0]
    for original, null in pairs:
        counts[2 * int(original) + int(null)] += 1
    n = sum(counts)
    p = exact_p(counts[2], counts[1])
    return {'counts_00_01_10_11': counts, 'plus': counts[2], 'minus': counts[1], 'p': p,
            'difference': (counts[2] - counts[1]) / n if n else None,
            'verdict': ('CONTRAST_REPLICATES' if p <= .05 else 'CONTRAST_NOT_ESTABLISHED') if n else 'EMPTY'}
