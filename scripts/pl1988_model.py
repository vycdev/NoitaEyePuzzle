"""Matched physical Noita sheets and the pl1988-v1 post-fork profile."""

from hashlib import sha256
from math import log
from random import Random

import numpy as np
from scipy.special import logsumexp

from cz1759_model import physical_windows, prefix_lengths
from cz1760_packets import practice_recipe
from el1774_model import paired_moves, universal_no_double
from fm1577_common import decrypt as check_decrypt, encrypt as check_encrypt
from mk1961_practice import (N, SPACE, build_bank, canonical, decrypt, encrypt,
                             step)
from nc1957_model import Components
from pr1963_practice import separator_key

ARMS = ('Separator16', 'W4', 'L1249', 'C0nd')
LANGUAGES = ('en', 'fi')
K = 24
BANDS = ((1, 2), (3, 8), (9, 16), (17, 24))
LOG_BAR = log(10)


def seed(label):
    return int.from_bytes(sha256(f'pl1988-v1/{label}'.encode()).digest(), 'big')


class Profile:
    def __init__(self, geometry):
        frame = geometry['frame']
        self.forks = list(map(tuple, frame['opening_pairs']))
        masks = list(map(set, geometry['masks']))
        self.lengths = frame['lengths']
        self.edges = [(i, j, d + k, d) for i, j, d in self.forks for k in range(1, K + 1)
                      if d + k < min(self.lengths[i], self.lengths[j])]
        self.eligible = [edge for edge in self.edges
                         if edge[2] not in masks[edge[0]] | masks[edge[1]]]
        self.exposure = self.count(self.eligible)

    @staticmethod
    def count(edges):
        counts = [0] * K
        for _, _, clock, fork in edges:
            counts[clock - fork - 1] += 1
        return counts

    def matched(self, glyphs, *, include_masked=False):
        return [edge for edge in (self.edges if include_masked else self.eligible)
                if glyphs[edge[0]][edge[2]] == glyphs[edge[1]][edge[2]]]

    def per_pair(self, glyphs):
        eligible = set(self.eligible)
        return [[None if (i, j, t, fork) not in eligible else int(glyphs[i][t] == glyphs[j][t])
                 for t in range(fork + 1, fork + K + 1)] for i, j, fork in self.forks]

    @staticmethod
    def summary(counts):
        return [sum(counts[start - 1:end]) for start, end in BANDS]


class Sheets:
    def __init__(self, frame, known_fragments):
        self.frame = frame
        self.forks = list(map(tuple, frame['opening_pairs']))
        tree = [(d, children) for d, children in frame['opening_tree']]
        recipe = practice_recipe(self.forks, tree)
        recipe['A'] = SPACE + 1
        self.tree_source = recipe['tree_source']
        self.known_fragments = set(known_fragments)
        self.width = max(frame['lengths'])
        copies = Components()
        for i, start, j, other, width in frame['planted_windows']:
            for t in range(width):
                copies.join((i, start + t), (j, other + t))
        self.copies = [(cell, copies.root(cell)) for cell in sorted(copies.parents)]
        assert all(t > max(f for a, b, f in self.forks if i in (a, b))
                   for (i, t), _ in self.copies)

    def source(self, middle, label, check):
        # Reject exact duplicate source fragments before any key or glyph score is drawn.
        for attempt in range(1000):
            check()
            rows, offsets = self.tree_source(middle, seed(f'{label}/source/{attempt}'), 'P')
            fragments = {sha256(bytes(middle[o:o + self.width])).hexdigest() for o in offsets}
            if len(fragments) == len(offsets) and fragments.isdisjoint(self.known_fragments):
                self.known_fragments.update(fragments)
                break
        else:
            raise RuntimeError(f'Practice source duplicate cap reached for {label}')
        rows = list(map(list, rows))
        for (i, t), (j, s) in self.copies:
            rows[i][t] = rows[j][s]
        assert prefix_lengths(rows) == self.forks
        return rows, offsets, attempt

    def packet(self, source, arm, readers, key_seed, check, *, full_audit=False):
        if arm == 'Separator16':
            key = separator_key(readers, Random(key_seed), guarded=False)
            reset, moves = key.reset, [key.ordinary] * SPACE + [key.space]
            glyphs = [encrypt(row, key) for row in source]
            if full_audit:
                assert [decrypt(row, key) for row in glyphs] == source
                assert glyphs == check_encrypt(source, reset, moves, readers)
        else:
            reset, _, moves, _, _ = paired_moves(arm, readers, readers, key_seed, check)
            glyphs = check_encrypt(source, reset, moves, readers)
        assert all(universal_no_double(row, rank, readers) for rank, row in enumerate(moves))
        assert list(map(len, glyphs)) == self.frame['lengths'] and prefix_lengths(glyphs) == self.forks
        assert all(a != b for row in glyphs for a, b in zip(row, row[1:]))
        for i, a, j, b, n in self.frame['planted_windows']:
            assert canonical(glyphs[i][a:a+n]) == canonical(glyphs[j][b:b+n])
        decoded = check_decrypt(glyphs, reset, moves, readers)
        assert decoded == source and check_encrypt(decoded, reset, moves, readers) == glyphs
        if full_audit:
            assert not physical_windows(dict(n=N, ciphertext=glyphs),
                                        dict(q=reset, T=moves, plaintext=source),
                                        self.frame['planted_windows'])
        return glyphs


def toy_checks():
    """Verify equality and inequality on the exact pre-read boundary."""
    rng = Random(seed('toy'))
    checks = dict(no_space_checks=0, equal_letters=0, unequal_letters=0,
                  current_space_checks=0, unilateral_moves=0, shared_space_checks=0)
    for i in range(96):
        key = separator_key(build_bank(rng), rng, guarded=False)
        prefix = [rng.randrange(SPACE + 1) for _ in range(i % 7)]
        fork = len(prefix)
        a, b = rng.sample(range(SPACE), 2)
        left = prefix + [a]
        right = prefix + [b]
        for _ in range(15):
            x = rng.randrange(SPACE)
            left.append(x)
            right.append(x if rng.randrange(2) else rng.randrange(SPACE))
        left += [SPACE, rng.randrange(SPACE)]
        right += [SPACE if i % 2 else rng.randrange(SPACE), rng.randrange(SPACE)]
        gl, gr = encrypt(left, key), encrypt(right, key)
        for t in range(fork, fork + 17):
            same = left[t] == right[t]
            assert (gl[t] == gr[t]) == same
            checks['no_space_checks'] += 1
            checks['equal_letters' if same else 'unequal_letters'] += 1
        checks['current_space_checks'] += 1
        if right[-2] == SPACE:
            assert (gl[-1] == gr[-1]) == (left[-1] == right[-1])
            checks['shared_space_checks'] += 1
        state = key.reset
        for rank in left[:-2]:
            state = step(state, key, rank, state[key.readers[rank]])
        advanced = step(state, key, a, state[key.readers[a]])
        moved = step(state, key, SPACE, state[key.readers[SPACE]])
        assert sum(x != y for x, y in zip(advanced, moved, strict=True)) == 16
        checks['unilateral_moves'] += 1
        # A legal fork may itself emit a space on just one branch.
        assert prefix_lengths([encrypt(prefix + [SPACE, a], key), encrypt(prefix + [b, a], key)]) == [(0, 1, fork)]
    return checks


def fit(rows):
    classes = {lang: {arm: np.array(rows[lang][arm], dtype=float) for arm in ARMS} for lang in LANGUAGES}
    groups = [class_rows for arms in classes.values() for class_rows in arms.values()]
    residuals = np.concatenate([group - group.mean(axis=0) for group in groups])
    covariance = residuals.T @ residuals / (len(residuals) - len(groups))
    n, d = groups[0].shape
    assert all(group.shape == (n, d) for group in groups)
    bandwidth = n ** (-2 / (d + 4)) * covariance + np.eye(d)
    return dict(bandwidth=bandwidth.tolist(), samples=rows)


class Likelihood:
    def __init__(self, reference):
        self.inverse = np.linalg.inv(reference['bandwidth'])
        self.groups = {lang: {arm: np.array(rows) for arm, rows in by_arm.items()}
                       for lang, by_arm in reference['samples'].items()}

    def scores(self, profile):
        logs = {}
        for lang, groups in self.groups.items():
            logs[lang] = {}
            for arm, rows in groups.items():
                delta = rows - profile
                squared = np.einsum('ij,jk,ik->i', delta, self.inverse, delta)
                logs[lang][arm] = float(logsumexp(-0.5 * squared) - log(len(rows)))
        logs['mix'] = {arm: float(logsumexp([logs[lang][arm] for lang in LANGUAGES]) - log(len(LANGUAGES)))
                       for arm in ARMS}
        return logs
