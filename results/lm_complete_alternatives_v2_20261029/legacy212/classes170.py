"""Global letter classes, exact best relabelling, and constrained key walks."""
import collections
import itertools
import math
import random
from common import *
from objective import SourcePrior, changed_key, legal, old, number, physical

LENGTHS = [1, 2, 4, 8, 16]

def canonical(pt):
    names = {}
    return tuple(tuple(names.setdefault(a, len(names)) for a in row) for row in pt)

def class_hash(pt):
    return hashlib.sha256(json.dumps(canonical(pt), separators=(',', ':')).encode()).hexdigest()

def accuracy(guess, truth, a):
    counts = [[0] * a for _ in range(a)]
    for xs, ys in zip(guess, truth):
        assert len(xs) == len(ys)
        for x, y in zip(xs, ys):
            counts[x][y] += 1
    best = max(itertools.permutations(range(a)), key=lambda perm: sum(counts[x][perm[x]] for x in range(a)))
    correct = sum(counts[x][best[x]] for x in range(a))
    total = sum(map(len, truth))
    return {'correct': correct, 'characters': total, 'accuracy': correct / total,
            'hamming': total - correct, 'alignment': list(best)}

def rng(tag, purpose):
    return random.Random(int.from_bytes(hashlib.sha256(f'170000000:{purpose}:{tag}'.encode()).digest()[:8], 'little'))

class Walk:
    """Independent restarts; accept a uniform single-factor proposal iff complete.

    Endpoint fractions use all recorded complete endpoints, including duplicate
    states and the true class. Root enumeration proves an isolated start early.
    """
    def __init__(self, key, ciphertext, tag, purpose):
        self.key = key
        self.ct = ciphertext
        self.r = rng(tag, purpose)
        self.pairs = list(itertools.combinations(range(key['n']), 2))
        self.entries = list(itertools.product(range(key['a']), range(key['m'])))
        self.proposals = self.legal_proposals = self.complete_proposals = 0
        self.accepted_wrong_class = 0
        self.truth = canonical(old.decode(key, ciphertext))
        self.root_neighbors = []
        for a, j in self.entries:
            for pair in self.pairs:
                if set(pair) == set(key['pairs'][a][j]):
                    continue
                candidate = changed_key(key, [(a, j, pair)])
                if legal(candidate) and old.decode(candidate, ciphertext) is not None:
                    self.root_neighbors.append((a, j, pair))

    def endpoint(self, length, deadline):
        current = self.key
        pt = old.decode(current, self.ct)
        for _ in range(length):
            while time.monotonic() < deadline:
                self.proposals += 1
                a, j = self.r.choice(self.entries)
                pair = self.r.choice(self.pairs)
                if set(pair) == set(current['pairs'][a][j]):
                    continue
                candidate = changed_key(current, [(a, j, pair)])
                if not legal(candidate):
                    continue
                self.legal_proposals += 1
                decoded = old.decode(candidate, self.ct)
                if decoded is None:
                    continue
                self.complete_proposals += 1
                self.accepted_wrong_class += canonical(decoded) != self.truth
                current, pt = candidate, decoded
                break
            else:
                return None
        return current, pt

    def counters(self):
        return {'proposals': self.proposals, 'legal_proposals': self.legal_proposals,
                'accepted_complete_moves': self.complete_proposals,
                'accepted_wrong_class_moves': self.accepted_wrong_class,
                'accepted_move_wrong_class_fraction': self.accepted_wrong_class / self.complete_proposals if self.complete_proposals else None,
                'complete_single_factor_root_neighbors': len(self.root_neighbors)}

def make_endpoint(key, pt, truth, length, ordinal):
    return {'ordinal': ordinal, 'walk_length': length, 'key': key, 'plaintext': pt,
            'class_sha256': class_hash(pt), 'wrong_class': canonical(pt) != canonical(truth)}

def reachable(key):
    R = set(key['read'])
    while True:
        after = R | {U[x] for U in key['actions'] for x in R}
        if after == R:
            return sorted(R)
        R = after

def equivalence(key, truth, pt, actual, ct):
    assert legal(key) and legal(truth)
    exact = old.encode(key, pt) == ct and old.encode(truth, actual) == ct
    R = reachable(truth)
    same_graph = key['read'] == truth['read'] and all(U[x] == V[x] for U, V in zip(key['actions'], truth['actions']) for x in R)
    return {'exact_full_reencryption': exact,
            'difference_certificate': 'two legal complete plaintext/key witnesses re-encrypt to the same full ciphertext' if exact else None,
            'R_closure_all_plaintexts': same_graph, 'reader_reachable_sites': R}
