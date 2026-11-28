"""Reader layouts and one adapter to the step 2034 practice-sheet generator."""

from collections import Counter
from functools import cache
from hashlib import sha256
from itertools import combinations
from math import gcd
from random import Random

import tz2034_model as base
from bg2036_profile import N, SHORT, brute, clock_shuffle, glyph_shuffle, pairs, profile, representatives
from nj1775_model import bank, separated

SPACE = base.SPACE
K = SPACE + 1
ARMS = ("RANDOM", "AP2", "AP3", "BLOCK", "SYM", "MISS", "ORDER")


def seed(label):
    return int.from_bytes(sha256(f"bg2036-v1/{label}".encode()).digest()[:16], "big")


def miss_coordinates(n, distance):
    def centered(x):
        x %= n
        return min(x, n - x)

    choices = [(max(centered(s), centered(s * distance)), centered(s), s)
               for s in range(1, n) if gcd(s, n) == 1]
    _, _, scale = min(choices)
    other, width = sorted((centered(scale), centered(scale * distance)))
    return width, other, scale


def miss_bank(n, count, distance, rng=None, check=lambda: None):
    """Count then sample uniformly from sets with neither gap 1 nor gap distance."""
    width, other, scale = miss_coordinates(n, distance)
    forbidden = (1 << (width - 1)) | (1 << (other - 1))
    limit = (1 << width) - 1

    def add(state, bit):
        return ((state << 1) | bit) & limit

    def valid(bit, state):
        return not (bit and state & forbidden)

    def counter(first):
        check()
        initial = sum(bit << (width - j - 1) for j, bit in enumerate(first))

        @cache
        def closes(state):
            for bit in first:
                if not valid(bit, state):
                    return False
                state = add(state, bit)
            return True

        @cache
        def ways(t, state, left):
            if left < 0 or left > n - t:
                return 0
            if t == n:
                return int(closes(state))
            total = ways(t + 1, add(state, 0), left)
            if left and valid(1, state):
                total += ways(t + 1, add(state, 1), left - 1)
            return total

        return ways, initial

    options = []
    for selected in range(1 << width):
        first = tuple((selected >> j) & 1 for j in range(width))
        state = 0
        for bit in first:
            if not valid(bit, state):
                break
            state = add(state, bit)
        else:
            ways, initial = counter(first)
            assert initial == state
            size = ways(width, state, count - sum(first))
            if size:
                options.append((first, size))
            ways.cache_clear()
    total = sum(size for _, size in options)
    if rng is None:
        return total, None
    rank = rng.randrange(total)
    for first, size in options:
        if rank < size:
            break
        rank -= size
    ways, state = counter(first)
    chosen = list(first)
    left = count - sum(first)
    for t in range(width, n):
        zeros = ways(t + 1, add(state, 0), left)
        bit = int(rank >= zeros)
        assert valid(bit, state)
        if bit:
            left -= 1
            rank -= zeros
        chosen.append(bit)
        state = add(state, bit)
    assert not left and not rank and ways(n, state, left) == 1
    inverse = pow(scale, -1, n)
    sites = [(j * inverse) % n for j, bit in enumerate(chosen) if bit]
    assert len(sites) == count and separated(sites, n)
    assert all((x + distance) % n not in sites for x in sites)
    return total, sites


def readers(arm, label, target, check):
    rng = Random(seed(f"{label}/bank/{arm}"))
    offset = rng.randrange(N)
    eligible_miss = None
    if arm == "RANDOM":
        return list(bank("no-adjacent", seed(f"{label}/bank/RANDOM"), n=N, k=K)), eligible_miss
    if arm in ("AP2", "AP3", "ORDER"):
        step = 3 if arm == "AP3" else 2
        sites = [(offset + step * j) % N for j in range(K)]
    elif arm == "BLOCK":
        # Three runs of nine. Each of their external gaps is at least three.
        spare = N - 3 * (8 * 2 + 3)
        a, b = sorted(rng.sample(range(spare + 2), 2))
        gaps = (3 + a, 3 + b - a - 1, 3 + spare - b + 1)
        sites = []
        start = offset
        for gap in gaps:
            sites.extend((start + 2 * j) % N for j in range(9))
            start += 16 + gap
        assert start == offset + N
    elif arm == "SYM":
        # A central site and thirteen reflected pairs. Radial sites 1 and
        # 41 conflict with the center or with their own reflected partner.
        radial = [value + j for j, value in enumerate(sorted(rng.sample(range(2, 29), 13)))]
        sites = [offset] + [(offset + sign * r) % N for r in radial for sign in (1, -1)]
        assert {(2 * offset - x) % N for x in sites} == set(sites)
    elif arm == "MISS":
        eligible_miss, sites = miss_bank(N, K, target, rng, check)
    else:
        raise ValueError(arm)
    assert len(sites) == K and separated(sites, N)
    if arm != "ORDER":
        rng.shuffle(sites)
    return sites, eligible_miss


def difference_counts(sites):
    return dict(Counter((a - b) % N for a in sites for b in sites))


class Generator:
    def __init__(self, phase, check):
        self.parent = base.Generator(phase, base.book_specs())
        self.layout = self.parent.layout
        self.check = check

    def source(self, label, lang):
        return base.draw_source(self.layout, self.parent.corpora[lang], f"bg2036-v1/{label}",
                                self.parent.parts)

    def sheet(self, arm, label, plain, target):
        sites, eligible_miss = readers(arm, label, target, self.check)
        reset = Random(seed(f"{label}/reset")).sample(range(N), N)
        rng = Random(seed(f"{label}/space_move"))
        identity = list(range(N))
        for rejected in range(20_000):
            self.check()
            move = base.derangement(rng, rng.sample(range(N), 16))
            if not base.universal_no_double(move, SPACE, sites):
                continue
            rows = [identity] * SPACE + [move]
            cipher = base.encrypt(plain, reset, rows, sites)
            if len({g for line in cipher for g in line}) == N:
                break
        else:
            raise RuntimeError(f"Separator16 key rejection limit for {label}/{arm}")
        assert all(base.universal_no_double(row, a, sites) for a, row in enumerate(rows))
        assert sum(i != old for i, old in enumerate(move)) == 16
        assert base.decrypt(cipher, reset, rows, sites) == plain
        assert base.independent_encrypt(sites, reset, rows, plain) == cipher
        assert len(base.validate_sheet(self.layout, cipher)) == 18
        assert all(plain[i][s] == plain[j][t]
                   for (i, s), (j, t) in self.parent.prefix_edges + self.parent.copy_edges)
        return cipher, dict(readers=sites, difference_counts=difference_counts(sites),
                            key_rejections=rejected, eligible_miss_banks=eligible_miss)


def displacement_audit(sheet, leaders):
    """Push individual cards and track each actual displacement by the space row."""
    cipher, text, key = (sheet[k] for k in ("ciphertext", "plaintext", "known_key"))
    reset, rows, sites = (key[k] for k in ("q", "moves", "readers"))
    assert key["shared_advance"] == 1
    assert all(row == list(range(N)) for row in rows[:SPACE])
    assert sum(i != old for i, old in enumerate(rows[SPACE])) == 16
    assert separated(sites, N)
    push = [rows[SPACE].index(old) for old in range(N)]
    histories = []
    for body, emitted in zip(text, cipher, strict=True):
        pos = [reset.index(g) for g in range(N)]
        seen = [[0] * N]
        for letter, glyph in zip(body, emitted, strict=True):
            assert pos[glyph] == sites[letter]
            rotated = [(p - 1) % N for p in pos]
            pos = [push[p] for p in rotated] if letter == SPACE else rotated
            seen.append([count + (new != old)
                         for count, new, old in zip(seen[-1], pos, rotated, strict=True)])
        histories.append(seen)

    def counts():
        return dict(pairs=0, undisplaced=0, geometry_matches=0, bank_matches=0,
                    geometry_misses_with_space_displacement=0,
                    bank_misses_with_space_displacement=0)

    totals = {"all": counts(), "short": counts()}
    bank_diffs = difference_counts(sites)
    for i, t, u in pairs(cipher, leaders):
        gap = u - t
        glyph = cipher[i][t]
        undisplaced = histories[i][u][glyph] == histories[i][t][glyph]
        geometry = (sites[text[i][t]] - sites[text[i][u]]) % N == gap % N
        in_bank = gap % N in bank_diffs
        assert not undisplaced or geometry
        assert not geometry or in_bank
        for group in (("all", "short") if gap in SHORT else ("all",)):
            out = totals[group]
            out["pairs"] += 1
            out["undisplaced"] += undisplaced
            out["geometry_matches"] += geometry
            out["bank_matches"] += in_bank
            out["geometry_misses_with_space_displacement"] += not geometry and not undisplaced
            out["bank_misses_with_space_displacement"] += not in_bank and not undisplaced
    for out in totals.values():
        out["undisplaced_share"] = out["undisplaced"] / out["pairs"]
        out["reader_difference_share"] = out["geometry_matches"] / out["pairs"]
        out["bank_difference_share"] = out["bank_matches"] / out["pairs"]
        assert out["geometry_matches"] + out["geometry_misses_with_space_displacement"] == out["pairs"]
        assert out["bank_matches"] + out["bank_misses_with_space_displacement"] == out["pairs"]
    return totals


def preflight_toy():
    rows = [[4, 1, 4, 5, 4], [4, 1, 4, 6, 4], [4, 3, 4, 3, 4]]
    forks = [(0, 1, 3), (0, 2, 1), (1, 2, 1)]
    leads = representatives(list(map(len, rows)), forks)
    raw = profile(rows, leads, modulus=3)
    assert raw == brute(rows, modulus=3)
    assert raw["exact"] == [0, 0, 6, 0, 3] and raw["residue"] == [0, 3, 6]
    clocks = clock_shuffle(leads, forks, Random(seed("toy/clocks")))
    assert profile(rows, leads, clocks, 3) == brute(rows, clocks, 3)

    class FixedRank:
        def __init__(self, value):
            self.value = value

        def randrange(self, upper):
            assert 0 <= self.value < upper
            return self.value

    bank_cases = 0
    for n, k, d in ((9, 3, 2), (11, 3, 4), (13, 4, 5)):
        legal = {tuple(s) for s in combinations(range(n), k)
                 if separated(s, n) and all((a + d) % n not in s for a in s)}
        count, _ = miss_bank(n, k, d)
        assert count == len(legal)
        found = set()
        for index in range(count):
            _, result = miss_bank(n, k, d, FixedRank(index))
            found.add(tuple(sorted(result)))
        assert found == legal
        bank_cases += count
    return dict(exact=raw["exact"], residue=raw["residue"], miss_toy_sets=bank_cases)
