"""Conservative GF(83) necessary checker for source-window compatibility.

The checker receives only ciphertext labels and a proposed plaintext window.
It has no access to planted maps, source offsets, or corpus text.
"""
from __future__ import annotations

import hashlib
import itertools
import json
import random
import re
import unicodedata
from pathlib import Path

MOD = 83
WINDOW = 98


class PotentialUF:
    """Weighted union-find; weight[v] = potential(v) - potential(parent[v])."""
    def __init__(self, mod=MOD):
        self.mod = mod
        self.parent = {}
        self.weight = {}
        self.kind = {}

    def add(self, v, kind):
        if v not in self.parent:
            self.parent[v] = v
            self.weight[v] = 0
            self.kind[v] = kind

    def find(self, v):
        p = self.parent[v]
        if p == v:
            return v, 0
        root, above = self.find(p)
        self.weight[v] = (self.weight[v] + above) % self.mod
        self.parent[v] = root
        return root, self.weight[v]

    def equation(self, a, b, delta):
        """Add pot(a)-pot(b)=delta; return false on contradiction/collision."""
        ra, da = self.find(a)
        rb, db = self.find(b)
        delta %= self.mod
        if ra == rb:
            if (da - db) % self.mod != delta:
                return False
        else:
            # pot(ra)-pot(rb) = delta - da + db.
            self.parent[ra] = rb
            self.weight[ra] = (delta - da + db) % self.mod
        return self.no_forced_collisions()

    def no_forced_collisions(self):
        seen = {"c": {}, "p": {}}
        for v in self.parent:
            root, d = self.find(v)
            k = self.kind[v]
            prior = seen[k].get((root, d))
            if prior is not None and prior != v:
                return False
            seen[k][(root, d)] = v
        return True


def compatible(cipher, plain, mod=MOD):
    """Exact all-position GF83 consistency plus forced type collisions only."""
    if len(cipher) != len(plain):
        return False
    uf = PotentialUF(mod)
    for c in cipher:
        uf.add(("c", c), "c")
    for p in plain:
        uf.add(("p", p), "p")
    for i, (c, p) in enumerate(zip(cipher, plain)):
        if not uf.equation(("c", c), ("p", p), i):
            return False
    return True


def brute_exists(cipher, plain, prime):
    """Small-prime exact injective-witness oracle for synthetic controls."""
    cs = sorted(set(cipher))
    ps = sorted(set(plain))
    if len(cs) > prime or len(ps) > prime:
        return False
    for cv in itertools.permutations(range(prime), len(cs)):
        x = dict(zip(cs, cv))
        for qv in itertools.permutations(range(prime), len(ps)):
            q = dict(zip(ps, qv))
                if all((x[c] - q[p]) % prime == i % prime
                   for i, (c, p) in enumerate(zip(cipher, plain))):
                return True
    return False


def synthetic_controls():
    # Exhaustively compare the relaxed checker with the exact oracle over a
    # bounded set; every exact witness must be accepted (one-sided guarantee).
    tested = accepted = exact_yes = false_positive = 0
    alphabet = (0, 1, 2)
    for n in range(1, 7):
        for cipher in itertools.product(alphabet, repeat=n):
            for plain in itertools.product(alphabet, repeat=n):
                exact = brute_exists(cipher, plain, 5)
                relaxed = compatible(cipher, plain, 5)
                tested += 1
                exact_yes += bool(exact)
                accepted += bool(relaxed)
                false_positive += bool(relaxed and not exact)
                if exact and not relaxed:
                    raise AssertionError(("false rejection", cipher, plain))

    # Explicit contradictory cycle and a positive cycle, both under GF83.
    pos = PotentialUF()
    for v, k in [("c0", "c"), ("p0", "p"), ("c1", "c"), ("p1", "p")]:
        pos.add(v, k)
    assert pos.equation("c0", "p0", 2)
    assert pos.equation("c1", "p0", 4)
    assert pos.equation("c1", "p1", 7)
    assert pos.equation("c0", "p1", 5)
    neg = PotentialUF()
    for v, k in [("c0", "c"), ("p0", "p"), ("c1", "c"), ("p1", "p")]:
        neg.add(v, k)
    assert neg.equation("c0", "p0", 2)
    assert neg.equation("c1", "p0", 4)
    assert neg.equation("c1", "p1", 7)
    assert not neg.equation("c0", "p1", 6)

    # Injectivity-only forced collision within a connected component.
    col = PotentialUF()
    for v, k in [("c0", "c"), ("c1", "c"), ("p0", "p")]:
        col.add(v, k)
    assert col.equation("c0", "p0", 1)
    assert not col.equation("c1", "p0", 1)

    # Final eligible window is included by the scanner interval convention.
    scan = "ABCDEFGHIJ"
    w = 4
    offsets = list(range(len(scan) - w + 1))
    assert offsets[-1] == len(scan) - w
    assert scan[offsets[-1]:offsets[-1] + w] == "GHIJ"
    # Fixed known-substring control is completed before any corpus plant.
    fixed = "ABRACADABRA"
    fixed_rng = random.Random(2026100708)
    fixed_qvals = fixed_rng.sample(range(MOD), len(set(fixed)))
    fixed_q = dict(zip(sorted(set(fixed)), fixed_qvals))
    fixed_x = list(range(MOD))
    fixed_rng.shuffle(fixed_x)
    fixed_xinv = {residue: label for label, residue in enumerate(fixed_x)}
    fixed_cipher = [fixed_xinv[(i + fixed_q[p]) % MOD]
                    for i, p in enumerate(fixed)]
    assert compatible(fixed_cipher, fixed)
    return {
        "oracle_prime": 5,
        "oracle_cases": tested,
        "oracle_exact_witness_cases": exact_yes,
        "oracle_relaxed_survivors": accepted,
        "oracle_false_positives": false_positive,
        "positive_cycle": "passed",
        "negative_cycle": "rejected",
        "forced_injective_collision": "rejected",
        "final_offset_boundary": "passed",
        "fixed_known_substring_control_before_source_plant": "passed",
    }


def normalize_book(path, expected_sha, alphabet_size):
    raw = Path(path).read_bytes()
    got = hashlib.sha256(raw).hexdigest()
    if got != expected_sha:
        raise ValueError(f"source hash mismatch: {got}")
    text = raw.decode("utf-8-sig")
    # Strip Gutenberg wrapper using the first start and last end marker.
    start = re.search(r"\*\*\*\s*START OF (?:THE|THIS) PROJECT GUTENBERG EBOOK[^\n]*\*\*\*", text, re.I)
    end_matches = list(re.finditer(r"\*\*\*\s*END OF (?:THE|THIS) PROJECT GUTENBERG EBOOK[^\n]*\*\*\*", text, re.I))
    if not start or not end_matches or end_matches[-1].start() <= start.end():
        raise ValueError("Gutenberg start/end markers unavailable or reversed")
    body = text[start.end():end_matches[-1].start()]
    body = unicodedata.normalize("NFC", unicodedata.normalize("NFC", body).upper())
    body = unicodedata.normalize("NFC", body)
    letters = "".join(ch for ch in body if unicodedata.category(ch).startswith("L"))
    alphabet = sorted(set(letters))
    if len(alphabet) != alphabet_size:
        raise ValueError(f"normalized alphabet size {len(alphabet)} != {alphabet_size}")
    return letters


def plant_and_scan(text, alphabet_size, seed):
    if len(text) < WINDOW:
        raise ValueError("normalized source shorter than fixed window")
    planted_offset = int(0.70 * len(text))
    if planted_offset + WINDOW > len(text):
        raise ValueError("fixed 70% source window overruns end")
    source_window = text[planted_offset:planted_offset + WINDOW]
    rng = random.Random(seed)
    # Random injective Q for the observed plaintext alphabet; random bijective
    # X over all 83 residue slots, then generate labels from i+Q[p].
    qvals = rng.sample(range(MOD), alphabet_size)
    q = dict(zip(sorted(set(text)), qvals))
    x = list(range(MOD))
    rng.shuffle(x)
    x_inverse = {residue: label for label, residue in enumerate(x)}
    cipher = [x_inverse[(i + q[p]) % MOD] for i, p in enumerate(source_window)]
    # Matcher call sees only candidate plaintext and numeric ciphertext.
    survivors = [off for off in range(len(text) - WINDOW + 1)
                 if compatible(cipher, text[off:off + WINDOW])]
    return {
        "normalized_length": len(text),
        "fixed_planted_offset": planted_offset,
        "window_length": WINDOW,
        "eligible_offsets": len(text) - WINDOW + 1,
        "survivor_count": len(survivors),
        "survivor_offsets": survivors,
        "planted_offset_recovered": planted_offset in survivors,
        "target_window_exact_self_control": compatible(cipher, source_window),
    }


if __name__ == "__main__":
    print(json.dumps(synthetic_controls(), sort_keys=True, indent=2))
