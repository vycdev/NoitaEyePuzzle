"""Independent replay of W762 certificates (pure Python, no shared code with the C++ search).

Each 'C <bits> e:c ...' line says: with the selector bits <bits> on the first len(bits) ranks of the static order,
the GF(3) combination sum c_e * (T[a_e] - H_{b(s_e)}[o_e] - w[t_e mod m] - k0[t_e]) of the listed event equations
has every unknown coefficient zero and a nonzero constant, so those decided events are inconsistent.
Coverage: the closed paths (plus any leaf lines) must be prefix-free and have Kraft measure exactly the searched
space (1/2 with the global table-swap symmetry fixing the first bit to 0, else 1)."""
from collections import defaultdict
from fractions import Fraction


def check(cert_path, ev, d, order, mode, m, word=None, symmetric=True):
    closed = 0
    paths = []
    other = []
    with open(cert_path) as f:
        for line in f:
            parts = line.split()
            kind, bits = parts[0], parts[1] if len(parts) > 1 else ''
            if kind != 'C':
                other.append((kind, bits))
                paths.append(bits)
                continue
            sel = {order[i]: int(b) for i, b in enumerate(bits)}
            coef = defaultdict(int)
            const = 0
            for tok in parts[2:]:
                e, c = map(int, tok.split(':'))
                t, a, s, o = ev[e]
                assert s in sel, 'event selector not decided on this path'
                b = sel[s]
                coef[('T', a)] += c
                coef[('H', b, o)] -= c
                k0 = d[t] + (word[t % m] if mode == 0 else 0)
                if mode == 1:
                    coef[('W', t % m)] -= c
                const += c * k0
            assert all(v % 3 == 0 for v in coef.values()), 'unknowns do not cancel'
            assert const % 3 != 0, 'constant cancels: no contradiction'
            closed += 1
            paths.append(bits)
    # prefix-free + Kraft sum
    sp = sorted(paths)
    for x, y in zip(sp, sp[1:]):
        assert not y.startswith(x), 'paths not prefix-free'
    if symmetric:
        assert all(p.startswith('0') for p in paths)
    kraft = sum(Fraction(1, 2 ** len(p)) for p in paths)
    full = Fraction(1, 2) if symmetric else Fraction(1)
    return dict(closed=closed, other=len(other), kraft_complete=(kraft == full), kraft=str(kraft))
