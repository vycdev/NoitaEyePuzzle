"""Predeclared synthetic finite carriers and N83 panel. No external data."""


def cover(a, ta, b, tb, length=1):
    return dict(i=a, start=ta, j=b, other_start=tb, length=length)


def finite():
    out = []
    shapes = {
        'balanced': ([[0, 1, 2, 0, 1], [1, 0, 2, 1, 0], [2, 0, 1, 2]],
                     [-1, -1, -1], [cover(0, 2, 1, 2)]),
        'concentrated_zero': ([[0, 1, 0, 1, 0], [0, 1, 0, 1, 0], [0, 1, 0]],
                              [-1, -1, -1], [cover(0, 2, 1, 2)]),
        'boundary_gaps': ([[0, 1, 2, 0, 2], [0, 2, 1, 0, 2], [1, 0, 1, 2]],
                          [0, 0, 0], [cover(0, 2, 1, 2)]),
        'disconnected': ([[0, 1, 0, 1], [1, 2, 1, 2], [2, 0, 2, 0]],
                         [-1, -1, -1], [cover(0, 0, 1, 0), cover(1, 0, 2, 0)])}
    for n in range(3, 8):
        for name, (S, opening, H) in shapes.items():
            for tag, M in (('unequal_small', 7*n+1), ('word32', 2**32)):
                out.append(dict(name=f'N{n}_{name}_{tag}', N=n, M=M,
                                S=S, OPEN=opening, H=H, h=[0, 1, 8], C=[1, 3, 8]))
    return out


def pilot():
    # Different sources/framing from main. Includes the largest N and free count.
    return [dict(name=f'pilot_N{n}', N=n, M=65539,
                 S=[[0, 1, 2, 1, 0], [0, 2, 1, 2, 0], [1, 0, 2, 1]],
                 OPEN=[-1, -1, -1], H=[cover(0, 0, 1, 0)],
                 h=[0, 1, 8], C=[1, 3, 8]) for n in (3, 5, 7)]


def panel():
    out = []
    for kind, source in (
            ('balanced', [0, 1, 2, 0, 1, 2, 0, 1, 2]),
            ('near_saturated', [0, 1, 0, 1, 0, 1, 0, 2, 0])):
        for density in ('sparse', 'dense'):
            positions = [4] if density == 'sparse' else (
                list(range(6)) if kind == 'balanced' else [0, 2, 4, 6, 8])
            H = [cover(0, t, i, t) for i in range(1, 9) for t in positions]
            out.append(dict(name=f'N83_{kind}_{density}', N=83, M=2**32,
                            S=[source[:] for _ in range(9)], OPEN=[-1]*9, H=H,
                            h=[0, 1, 8, 2048], C=[1, 3, 8],
                            method='all feasible placements uniform minimum; identity-protected subset escape bound'))
    return out


def hand_bodies():
    return [
        ('distinct', (0, 1, 2), (None,)*3, 6, '1'),
        ('impossible', (0, 0), (None,)*2, 5, '0'),
        ('001', (0, 0, 1), (None,)*3, 6, '1/3'),
        ('boundary', (0, 0, 1, 2), (0, None, None, None), 11, None),
        ('multiple_gaps', (0, 1, 0, 2, 1), (None, 1, None, 2, None), 13, None),
        ('repeated_unequal', (0, 0, 1, 1, 2), (None,)*5, 17, None),
        ('feasible_uncompletable', (0, 1, 0), (1, None, None), 7, '0'),
        ('fixed_adjacency', (0, 0, 1), (0, 0, None), 5, '0'),
        ('zero_support', (0, 0, 1), (None,)*3, 1, None)]
