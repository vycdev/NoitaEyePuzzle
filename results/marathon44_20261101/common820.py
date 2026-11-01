"""Literal recipes and observations; no historical scientific imports."""
import hashlib
import json
import math
from collections import Counter

CELLS = ((7, 5), (11, 7), (101, 83))


def dump(path, obj):
    path.write_text(json.dumps(obj, sort_keys=True, separators=(',', ':')) + '\n')


def digest(obj):
    return hashlib.sha256((json.dumps(obj, sort_keys=True, separators=(',', ':')) + '\n').encode()).hexdigest()


def bits(r, k):
    return [(r >> i) & 1 for i in range(k - 1, -1, -1)]


def pattern(word):
    seen = {}
    return [seen.setdefault(x, len(seen)) for x in word]


def rename(word, n, name):
    return list(word) if name == 0 else [n - 1 - x for x in word]


def pf_specs(domain):
    for n in ((4,) if domain == 'fixture' else (4, 5, 7, 83)):
        k = ((n - 1) * math.factorial(n - 1)).bit_length() - 1
        ranks = (0, 1, 15) if domain == 'fixture' else (range(1 << k) if n < 83 else (0, 1, 2, (1 << k) - 1))
        for name in (0, 1):
            for r in ranks:
                yield {'id': f'PF/{n}/{name}/{r}', 'n': n, 'k': k, 'name': name, 'r': r,
                       'source': [0, r, 0, 1], 'source_bits': [bits(v, k) for v in (0, r, 0, 1)],
                       'reset': 0, 'protected': [2 * n, 3 * n]}


def tc_cells(domain):
    return ((7, 5),) if domain == 'fixture' else CELLS


def binary_words():
    for length in range(6):
        for r in range(1 << length):
            yield bits(r, length)


def frame_observer(out, n, decoded, reencoded):
    return {'output': out, 'decoded': decoded, 'reencoded': reencoded,
            'no_double': all(a != b for a, b in zip(out, out[1:])),
            'histogram': [out.count(v) for v in range(n)],
            'distinct': [len(set(out[i:i+n])) for i in range(0, len(out), n)],
            'protected_pattern': pattern(out[2*n:3*n]), 'opening': out[:n]}


def histogram(values):
    return {str(k): v for k, v in sorted(Counter(values).items())}


def summary(obj):
    """Production observer aggregation, used identically in controls and main."""
    pf = []
    for n, name in sorted({(c['spec']['n'], c['spec']['name']) for c in obj['pf']}):
        rows = [c for c in obj['pf'] if (c['spec']['n'], c['spec']['name']) == (n, name)]
        ph = histogram(d for c in rows for d in c['arms']['PF']['distinct'])
        jh = histogram(d for c in rows for d in c['arms']['JP']['distinct'])
        first = next((c['spec']['id'] for c in rows if c['arms']['JP']['distinct'][1] != n), None)
        structure = all(c['arms']['PF']['protected_pattern'] == c['arms']['JP']['protected_pattern'] == list(range(n))
                        and c['arms']['PF']['opening'] == c['arms']['JP']['opening'] for c in rows)
        decoded = all(a['decoded'] == c['spec']['source'] and a['reencoded'] == a['output']
                      and a['no_double'] for c in rows for a in c['arms'].values())
        pf.append({'n': n, 'name': name, 'cases': len(rows), 'PF_distinct_hist': ph, 'JP_distinct_hist': jh,
                   'JP_unbalanced_fork_cases': sum(c['arms']['JP']['distinct'][1] != n for c in rows),
                   'first_JP_witness': first, 'structure': structure, 'roundtrips': decoded,
                   'pass': ph == {str(n): 4*len(rows)} and first is not None and structure and decoded})
    tc = []
    for cell in obj['tc']:
        tc.append({'p': cell['p'], 'n': cell['n'], 'name': cell['name'],
                   'pair_rows': len(cell['pairs']),
                   'F_commutator_hist': histogram(c['F']['different'] for c in cell['pairs']),
                   'G_commutator_hist': histogram(c['G']['different'] for c in cell['pairs']),
                   'first_F_witness': next((c for c in cell['pairs'] if c['F']['different']), None),
                   'F_collision_groups': sum(len(v) for v in cell['collisions']['F']),
                   'G_collision_groups': sum(len(v) for v in cell['collisions']['G']),
                   'packets': len(cell['packets']), 'binary_words': len(cell['binary']),
                   'max_raw_hops': max(max(t) for t in cell['hops']),
                   'pass': cell['legal'] and cell['matched'] and cell['binary_valid']
                   and any(c['F']['different'] for c in cell['pairs'])
                   and all(c['G']['different'] == 0 for c in cell['pairs'])})
    return {'PF': pf, 'TC': tc, 'PF_cases': len(obj['pf']),
            'TC_pairs': sum(len(c['pairs']) for c in obj['tc']),
            'TC_packets': sum(len(c['packets']) for c in obj['tc']),
            'TC_binary_words': sum(len(c['binary']) for c in obj['tc'])}
