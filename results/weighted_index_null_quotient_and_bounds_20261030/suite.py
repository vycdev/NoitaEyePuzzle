"""Prospective deterministic suite: size/source rules do not inspect reduction."""
from copy import deepcopy


def span(i, j, a=0, b=0, length=1):
    return dict(i=i, j=j, start=a, other_start=b, length=length)


def carrier(name, n, m, kind='ordinary', counts=None):
    a = (n-1)//2
    b, d = (a+1) % n, (a+2) % n
    s = [[a, b, a, d], [b, a, d, a], [d, a, b, a]]
    op, h = [-1]*3, [span(0, 1, 2, 3)]
    if kind == 'empty':
        h = []
    elif kind == 'fixed':
        s, op, h = [[0, 1, 2, 0] for _ in range(2)], [0]*2, [span(0, 1, length=2)]
    elif kind == 'zero':
        s = [[1, 0, 1] for _ in range(3)]
        h = [span(0, 1)]
    elif kind == 'unequal':
        s = [[1, 0, 1, 2] for _ in range(3)]
        h = [span(0, 1)]
    elif kind == 'disconnected':
        s = [[0, 1, 0, 1], [0, 2, 0, 2], [2, 1, 2, 1]]
        h = [span(0, 2, 2, 1), span(0, 1, 0, 3)]
    z = dict(name=name, N=n, S=s, OPEN=op, H=h, law='floor', word_modulus=m,
             finite_horizons=[0, 1, 2, 8], fill_caps=[1, 3], source_kind=kind)
    if counts is not None:
        z.update(law='rational_atoms', word_counts=counts)
        del z['word_modulus']
    return z


def controls():
    return [carrier('dev_uniform_divisible', 4, 12),
            carrier('dev_two_classes', 4, 6),
            carrier('dev_three_classes', 4, 10, counts=[1, 1, 2, 3]),
            carrier('dev_unused_colors', 4, 6, 'empty'),
            carrier('dev_fixed', 5, 7, 'fixed'),
            carrier('dev_disconnected', 4, 5, 'disconnected'),
            carrier('dev_zero_completion', 3, 4, 'zero'),
            carrier('dev_unequal_completion', 3, 4, 'unequal'),
            carrier('dev_zero_support', 4, 2, 'empty'),
            carrier('dev_singletons', 3, 6, 'empty', counts=[1, 2, 3])]


def scientific():
    out = []
    for n in range(3, 7):
        for r in (1, 2):
            out.append(carrier(f'fresh_N{n}_remainder{r}', n, 5*n+r))
        out.append(carrier(f'fresh_N{n}_equal', n, 6*n))
        out.append(carrier(f'fresh_N{n}_disconnected', n, 5*n+1, 'disconnected'))
    out += [carrier('fresh_N5_fixed', 5, 28, 'fixed'),
            carrier('fresh_N3_zero_completion', 3, 17, 'zero'),
            carrier('fresh_N6_three_classes', 6, 28, counts=[2, 2, 5, 5, 7, 7]),
            carrier('fresh_N6_empty', 6, 31, 'empty'),
            carrier('fresh_N4_zero_support', 4, 1, 'empty')]
    return deepcopy(out)

PILOT = ['fresh_N4_remainder1', 'fresh_N6_remainder2']
