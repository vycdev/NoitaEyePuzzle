"""Exact reduced-source likelihood, conditional on the fixed opening tree.

The tree-rejection normalizer is constant across keys and is omitted. All
source latents, including motif placements, are summed, never supplied.
"""
import functools
import itertools
import math
import numpy as np
from common import load_old

old = load_old()

class SourcePrior:
    def __init__(self, p):
        self.p = p
        self.a = p['a']
        mat = [[0] * 9 for _ in range(9)]; z = 0
        for i in range(9):
            for j in range(i + 1, 9):
                mat[i][j] = mat[j][i] = p['prefix'][z]; z += 1
        self.opens = list(map(max, mat))
        self.forks = {t: (g, ch) for t, g, ch in p['forks']}
        self.blocks = {}
        for t, g, ch in p['forks']:
            for k in range(p['block_length']):
                assert t + 1 + k not in self.blocks, 'this scorer supports nonoverlapping BE clocks'
                self.blocks[t + 1 + k] = ch
        self.motifs = {}
        for length in range(p['motif_min'], p['motif_max'] + 1):
            self.motifs[length] = np.asarray(list(itertools.product(range(self.a), repeat=length)), dtype=np.int8)
        self.score_text = functools.lru_cache(maxsize=16384)(self._score_text)

    def background(self, pt, t, observed):
        """Marginal column likelihood before motif/BE overwrites."""
        a = self.a
        fork = self.forks.get(t)
        if fork:
            group, children = fork
            assignments = itertools.permutations(range(a), len(children))
            assignments = list(assignments)
            parent = {i: k for k, child in enumerate(children) for i in child}
        else:
            assignments = [()]; parent = {}
        total = 0.0
        for base in range(a):
            for values in assignments:
                prob = 1.0
                for i in observed:
                    before = values[parent[i]] if i in parent else base
                    if t > self.opens[i]:
                        prob *= .88 if pt[i][t] == before else .12 / (a - 1)
                    elif pt[i][t] != before:
                        prob = 0.0; break
                total += prob
        return total / (a * len(assignments))

    def column(self, pt, t, mapping, motifs, bg_cache):
        """Vector of probabilities for every shared motif token assignment."""
        bodies = [i for i, row in enumerate(pt) if t < len(row)]
        choices = self.blocks.get(t, [[]])
        result = np.zeros(len(motifs), dtype=np.float64)
        for child in choices:
            active = set(child) & set(bodies)
            # A BE block token is uniform and shared across its selected child.
            if active:
                if len({pt[i][t] for i in active}) != 1:
                    continue
                mass = 1.0 / self.a
            else:
                mass = 1.0
            motif_cells = {i: k for i, k in mapping.items() if i not in active}
            observed = tuple(i for i in bodies if i not in active and i not in motif_cells)
            cache_key = (t, observed)
            if cache_key not in bg_cache:
                bg_cache[cache_key] = self.background(pt, t, observed)
            mass *= bg_cache[cache_key] / len(choices)
            if not mass:
                continue
            if not motif_cells:
                result += mass
            else:
                match = np.ones(len(motifs), dtype=bool)
                for i, k in motif_cells.items():
                    match &= motifs[:, k] == pt[i][t]
                result += mass * match
        return result

    def _score_text(self, pt):
        if old.tree(pt) != self.p['prefix']:
            return -math.inf
        p = self.p; mixture = 0.0; bg_cache = {}
        for length, motifs in self.motifs.items():
            starts = [range(self.opens[i] + 1, len(pt[i]) - length - off + 1)
                      for i, off in zip([1, 2], p['motif_offsets'])]
            count = len(starts[0]) * len(starts[1])
            if not count:
                raise ValueError('empty motif geometry')
            for s1, s2 in itertools.product(*starts):
                mappings = [{} for _ in range(max(map(len, pt)))]
                for i, start, off in zip([1, 2], [s1, s2], p['motif_offsets']):
                    for shift in [0, off]:
                        for k in range(length):
                            assert i not in mappings[start + shift + k], 'overlapping motif copies'
                            mappings[start + shift + k][i] = k
                prob = np.ones(len(motifs), dtype=np.float64)
                for t, mapping in enumerate(mappings):
                    prob *= self.column(pt, t, mapping, motifs, bg_cache)
                    if not np.any(prob):
                        break
                mixture += float(prob.mean()) / count / len(self.motifs)
        return math.log(mixture) if mixture > 0 else -math.inf

    def evaluate(self, key, ct):
        pt = old.decode(key, ct)
        if pt is None:
            return -math.inf, None
        assert old.encode(key, pt) == ct
        return self.score_text(tuple(map(tuple, pt))), pt

def legal(k):
    n = k['n']; sites = list(range(n)); reads = k['read']; S = k['S']
    if sorted(S) != sites or len(set(reads)) != k['a']:
        return False
    for a, (U, pairs) in enumerate(zip(k['actions'], k['pairs'])):
        T = sites.copy()
        if len(pairs) != k['m']:
            return False
        for x, y in pairs:
            if x == y or not (0 <= x < n and 0 <= y < n):
                return False
            T[x], T[y] = T[y], T[x]
        if U != [S[x] for x in T] or reads[a] in {U[x] for x in reads}:
            return False
    return True

def changed_key(k, replacements):
    """A factor-table entry is one transposition pair, not one permutation cell."""
    ps = [[list(pair) for pair in row] for row in k['pairs']]
    for a, j, pair in replacements:
        ps[a][j] = list(pair)
    actions = []
    for row in ps:
        U = k['S'].copy()
        for x, y in row:
            U[x], U[y] = U[y], U[x]
        actions.append(U)
    return {**k, 'pairs': ps, 'actions': actions}

def physical(k):
    return tuple(k['read']) + tuple(x for row in k['actions'] for x in row)

def number(x):
    return x if math.isfinite(x) else ('+inf' if x > 0 else '-inf')
