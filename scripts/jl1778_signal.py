"""Rank a replacement reader by short, shared-history card observations."""

from collections import defaultdict
from itertools import combinations
from math import log, log1p
from random import Random

from jl1778_data import used_counts
from nj1775_model import separated

N = 83
HORIZON = 64
SURVIVAL = 1 - 4 / N
PERTURB_SEED = 1778001


def legal_replacements(sites, letter):
    neighbors = {(s + d) % N for i, s in enumerate(sites) if i != letter for d in (-1, 0, 1)}
    return [s for s in range(N) if s not in neighbors]


def perturbations(packet, sites, seed):
    """Select both single-site probes and nested wrong layouts without scoring them."""
    rng = Random(seed)
    letters = rng.sample(sorted(used_counts(packet)), 4)
    changed = sites.copy()
    results = {"true": sites}
    for i, letter in enumerate(letters):
        wrong = [site for site in legal_replacements(changed, letter) if site != sites[letter]]
        changed[letter] = rng.choice(wrong)
        if i == 0:
            results["k1a"] = changed.copy()
        if i == 1:
            single = sites.copy()
            wrong = [site for site in legal_replacements(sites, letter) if site != sites[letter]]
            single[letter] = rng.choice(wrong)
            results["k1b"] = single
            results["k2"] = changed.copy()
        if i == 3:
            results["k4"] = changed.copy()
    for name, layout in results.items():
        assert separated(layout, N)
        assert sum(a != b for a, b in zip(sites, layout, strict=True)) == (
            0 if name == "true" else int(name[1]))
    return letters, results


def shared_depth(left, right):
    for depth, (a, b) in enumerate(zip(left, right)):
        if a != b:
            return depth
    return min(len(left), len(right))


class Residual:
    """Pair likelihood conditional on common plaintext history and pure advance.

    A pair has baseline alignment when r_a+t == r_b+u (mod N). Paths after
    their last shared state have h nonidentity updates. Score alignment from
    an undisturbed path with probability (1-4/N)^h and a uniform fallback.
    Zero-update alignments/inequalities are scored as exact constraints.
    """

    def __init__(self, packet):
        text, cipher = packet["crib"], packet["ciphertext"]
        depths = [[shared_depth(a, b) for b in text] for a in text]
        steps = []
        observations = {}
        for m, (letters, glyphs) in enumerate(zip(text, cipher, strict=True)):
            path = ()
            count = [0]
            for t, (letter, glyph) in enumerate(zip(letters, glyphs, strict=True)):
                obs = observations.setdefault((path, letter), (m, t, letter, glyph))
                assert obs[3] == glyph
                path += (letter,)
                count.append(count[-1] + (letter != 0))
            steps.append(count)

        scores = defaultdict(float)
        exact_equal = defaultdict(lambda: [0] * N)
        exact_different = defaultdict(lambda: [0] * N)
        terms = [0, 0]
        likelihood = {h: (log((1 - SURVIVAL**h) * (N - 1) / (N - 1 + SURVIVAL**h)),
                          log1p(N * SURVIVAL**h / (1 - SURVIVAL**h)))
                      for h in range(1, HORIZON + 1)}
        for (m, t, a, g), (k, u, b, z) in combinations(observations.values(), 2):
            if a == b:
                continue
            common = min(t, u, depths[m][k])
            h = steps[m][t] + steps[k][u] - 2 * steps[m][common]
            if h > HORIZON:
                continue
            small, large, offset = (a, b, (t - u) % N) if a < b else (b, a, (u - t) % N)
            if h:
                scores[small, large, offset] += likelihood[h][g == z]
                terms[1] += 1
            else:
                table = exact_equal if g == z else exact_different
                table[small, large][offset] += 1
                terms[0] += 1

        self.pairs = {}
        for a, b in combinations(range(packet["a"]), 2):
            equal, different = exact_equal[a, b], exact_different[a, b]
            required = sum(equal)
            self.pairs[a, b] = [(required - equal[d] + different[d], scores[a, b, d]) for d in range(N)]
        self.terms = dict(unique_observations=len(observations), hard_pairs=terms[0], soft_pairs=terms[1])

    def score(self, sites, letter=None):
        costs = (cost[(sites[b] - sites[a]) % N] for (a, b), cost in self.pairs.items()
                 if letter is None or letter in (a, b))
        violations, support = zip(*costs, strict=True)
        return sum(violations), -round(sum(support), 10)

    def rank(self, sites, letter):
        proposal = sites.copy()
        scores = []
        for site in legal_replacements(sites, letter):
            proposal[letter] = site
            scores.append((*self.score(proposal, letter), site))
        return sorted(scores)
