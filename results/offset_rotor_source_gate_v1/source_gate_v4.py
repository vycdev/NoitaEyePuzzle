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
import time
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
        self.coords = {}

    def add(self, v, kind):
        if v not in self.parent:
            self.parent[v] = v
            self.weight[v] = 0
            self.kind[v] = kind
            self.coords[v] = {"c": {}, "p": {}}
            self.coords[v][kind][0] = v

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
            return True
        # pot(ra)-pot(rb) = shift. Check collisions only across components;
        # each component's maps are already internally collision-free.
        shift = (delta - da + db) % self.mod
        if len(self.parent) and sum(map(len, self.coords[ra].values())) > sum(map(len, self.coords[rb].values())):
            # Attach rb under ra, translating rb coordinates by -shift.
            for kind in ("c", "p"):
                for value, node in self.coords[rb][kind].items():
                    translated = (value - shift) % self.mod
                    if translated in self.coords[ra][kind]:
                        return False
            self.parent[rb] = ra
            self.weight[rb] = (-shift) % self.mod
            for kind in ("c", "p"):
                for value, node in self.coords[rb][kind].items():
                    self.coords[ra][kind][(value - shift) % self.mod] = node
            del self.coords[rb]
        else:
            # Attach ra under rb, translating ra coordinates by +shift.
            for kind in ("c", "p"):
                for value, node in self.coords[ra][kind].items():
                    translated = (value + shift) % self.mod
                    if translated in self.coords[rb][kind]:
                        return False
            self.parent[ra] = rb
            self.weight[ra] = shift
            for kind in ("c", "p"):
                for value, node in self.coords[ra][kind].items():
                    self.coords[rb][kind][(value + shift) % self.mod] = node
            del self.coords[ra]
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
    for n in range(1, 4):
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

    # Every witness in this seeded family is generated from actual injective
    # X/Q maps first; the matcher receives only the resulting c and p strings.
    witness_rng = random.Random(2026100708)
    witness_count = 0
    for _ in range(100):
        n = witness_rng.randrange(4, 9)
        pseq = tuple(witness_rng.randrange(3) for _ in range(n))
        xperm = witness_rng.sample(range(5), 5)
        qvals = witness_rng.sample(range(5), 3)
        qmap = dict(zip((0, 1, 2), qvals))
        xinv = {residue: label for label, residue in enumerate(xperm)}
        cseq = tuple(xinv[(i + qmap[p]) % 5] for i, p in enumerate(pseq))
        if not compatible(cseq, pseq, 5):
            raise AssertionError(("generated valid witness rejected", cseq, pseq))
        witness_count += 1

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
    # A deterministic 10k-window throughput gate using no corpus text.
    bench_rng = random.Random(2026100709)
    bench_text = "".join(bench_rng.choice("ABCDEFGHIJKLMNOPQRSTUVWXYZ") for _ in range(10097))
    bench_cipher = tuple(bench_rng.randrange(83) for _ in range(WINDOW))
    t0 = time.perf_counter()
    for off in range(10000):
        compatible(bench_cipher, bench_text[off:off + WINDOW])
    bench_seconds = time.perf_counter() - t0
    if bench_seconds >= 60:
        raise AssertionError(("synthetic throughput gate exceeded 60s", bench_seconds))

    return {
        "oracle_prime": 5,
        "oracle_cases": tested,
        "oracle_exact_witness_cases": exact_yes,
        "oracle_relaxed_survivors": accepted,
        "oracle_false_positives": false_positive,
        "seeded_valid_witnesses": witness_count,
        "positive_cycle": "passed",
        "negative_cycle": "rejected",
        "forced_injective_collision": "rejected",
        "final_offset_boundary": "passed",
        "fixed_known_substring_control_before_source_plant": "passed",
        "synthetic_10000_window_seconds": round(bench_seconds, 6),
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
    alphabet = "ABCDEFGHIJKLMNOPQRSTUVWXYZ" if alphabet_size == 26 else "ABCDEFGHIJKLMNOPQRSTUVWXYZÅÄÖ"
    letters = "".join(ch for ch in body if ch in alphabet)
    return letters


def plant_and_scan(text, alphabet_size, seed):
    if len(text) < WINDOW:
        raise ValueError("normalized source shorter than fixed window")
    planted_offset = (7 * len(text)) // 10
    if planted_offset + WINDOW > len(text):
        raise ValueError("fixed 70% source window overruns end")
    source_window = text[planted_offset:planted_offset + WINDOW]
    rng = random.Random(seed)
    # Random injective Q for the observed plaintext alphabet; random bijective
    # X over all 83 residue slots, then generate labels from i+Q[p].
    qvals = rng.sample(range(MOD), alphabet_size)
    alphabet = "ABCDEFGHIJKLMNOPQRSTUVWXYZ" if alphabet_size == 26 else "ABCDEFGHIJKLMNOPQRSTUVWXYZÅÄÖ"
    q = dict(zip(alphabet, qvals))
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
