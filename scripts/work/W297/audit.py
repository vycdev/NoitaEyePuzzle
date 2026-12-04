"""Independent clock, corpus parser, rotation counter, and exact census."""

import itertools
import math
import unicodedata
from collections import Counter
from fractions import Fraction
from functools import lru_cache

from protocol import (
    ALPHABET, DOSE, HALF, INCREMENTS, LENGTHS, MOD, PALETTES, PREFIX,
    SIZE, SOURCES, TERMS, TRAIN, difference, rng_for, validate_key,
)


def clock(length, increments=INCREMENTS, modulus=MOD):
    phase, half, shift = 0, 0, 0
    for _ in range(length):
        yield half, phase, shift
        shift = (shift + increments[phase]) % modulus
        phase += 1
        if phase == len(increments):
            phase, half, shift = 0, 1 - half, 0


def physical(text, second):
    return [
        [(plain + shift + half * second.get(phase, 0)) % MOD
         for plain, (half, phase, shift) in zip(body, clock(len(body)))]
        for body in text
    ]


def inverse(packet, second):
    return [
        [(cipher - shift - half * second.get(phase, 0)) % MOD
         for cipher, (half, phase, shift) in zip(body, clock(len(body)))]
        for body in packet
    ]


def grouped(packet, increments=INCREMENTS, modulus=MOD):
    half = len(increments)
    bins = [[] for _ in range(2 * half)]
    for body in packet:
        for cipher, (bank, phase, shift) in zip(body, clock(len(body), increments, modulus)):
            bins[bank * half + phase].append((cipher, shift))
    return bins


@lru_cache(maxsize=None)
def subset_lanes(half, dose):
    options = tuple(itertools.combinations(range(half), dose))
    # One bit per subset. A phase constraint can clear an entire lane in one AND.
    lanes = tuple(sum(1 << i for i, phases in enumerate(options) if phase in phases)
                  for phase in range(half))
    return options, lanes


def independent_census(bins, palette, half=HALF, modulus=MOD, dose=DOSE, exhaustive=False):
    subsets, lanes = subset_lanes(half, dose)
    fixed = [all((value - shift) % modulus in palette for value, shift in cells)
             for cells in bins]
    tail = bins[half:]
    if not exhaustive and not all(fixed[:half]):
        return set()
    outcomes = set()
    all_lanes = (1 << len(subsets)) - 1
    for delta in range(1, modulus):
        changed = [all((value - shift - delta) % modulus in palette for value, shift in cells)
                   for cells in tail]
        if exhaustive:
            for phases in subsets:
                if all(fixed[:half]) and all(
                    (changed[phase] if phase in phases else fixed[half + phase])
                    for phase in range(half)
                ):
                    outcomes.add((delta, phases))
            continue
        remaining = all_lanes
        for phase, lane in enumerate(lanes):
            if not fixed[half + phase]:
                remaining &= lane
            if not changed[phase]:
                remaining &= all_lanes ^ lane
        while remaining:
            lowest = remaining & -remaining
            outcomes.add((delta, subsets[lowest.bit_length() - 1]))
            remaining ^= lowest
    return outcomes


def rotation_bins(packet):
    cells = [[] for _ in range(2 * HALF)]
    for body in packet:
        for t, value in enumerate(body):
            cells[t % (2 * HALF)].append(value)
    return [
        (Counter((b - a) % MOD for a in cells[r] for b in cells[r + HALF]),
         len(cells[r]) * len(cells[r + HALF]))
        for r in range(HALF)
    ]


def rotation_gains(packet):
    training = rotation_bins(packet[:6])
    exposure_lcm = math.lcm(*(exposure for _, exposure in training))
    return exposure_lcm, [
        tuple((histogram[delta] - histogram[0]) * (exposure_lcm // exposure)
              for delta in range(MOD))
        for histogram, exposure in training
    ]


def check_rotation(packet, row, keys):
    _, gains = rotation_gains(packet)
    held = rotation_bins(packet[6:])
    hypotheses = []
    for delta in range(1, MOD):
        positive = [(phase, gains[phase][delta]) for phase in range(HALF)
                    if gains[phase][delta] > 0]
        top = sorted(positive, key=lambda pair: (-pair[1], pair[0]))[:DOSE]
        merit = sum(amount for _, amount in top)
        hypotheses.append((-merit, delta, [phase for phase, _ in top]))
    _, predicted, phases = min(hypotheses)
    forecast = sum(
        (Fraction(held[r][0][predicted] - held[r][0][0], held[r][1]) for r in phases),
        Fraction(),
    ) / DOSE
    assert row["rotation"] == {
        "delta": predicted, "phases": phases, "held": [forecast.numerator, forecast.denominator],
    }

    subsets, _ = subset_lanes(HALF, DOSE)
    assert row["accounted_keys"] == SIZE and row["accounted_key_palette_cells"] == 2 * SIZE
    ordered = []
    for delta in range(1, MOD):
        positive = [max(0, gain[delta]) for gain in gains]
        for phases in subsets:
            merit = sum(positive[phase] for phase in phases)
            ordered.append((-merit, delta, phases))
    ordered.sort()
    ranks = {(delta, phases): rank
             for rank, (_, delta, phases) in enumerate(ordered, 1)
             if (delta, phases) in keys}
    assert ranks.keys() == keys
    return ranks


def independent_books():
    books = {}
    roman_letters = {"I": 1, "V": 5, "X": 10, "L": 50}
    for language, path in SOURCES.items():
        chapters, subtitle = [], False
        for line in path.read_text(encoding="utf-8-sig").splitlines():
            if line.startswith("*** END OF THE PROJECT GUTENBERG"):
                break
            if language == "EN":
                if line == "EPILOGUE":
                    break
                if line.startswith("RUNE ") and line.rstrip().endswith("."):
                    digits = [roman_letters[ch] for ch in line.rstrip()[5:-1]]
                    rung = sum(-value if value < nxt else value
                               for value, nxt in zip(digits, digits[1:] + [0]))
                    assert rung == len(chapters) + 1
                    chapters.append([])
                    subtitle = True
                    continue
                if subtitle:
                    if line.strip():
                        subtitle = False
                    continue
            else:
                heading = line.strip().split()
                indent = len(line) - len(line.lstrip(" "))
                if (2 <= indent <= 4 and len(heading) == 2 and heading[-1] == "runo"
                        and heading[0].isalpha() and heading[0].istitle()):
                    chapters.append([])
                    continue
            if chapters:
                chapters[-1].append(line)
        assert len(chapters) == 50
        legal = {ALPHABET[rank] for rank in PALETTES[language]}
        books[language] = {}
        for number, chapter in enumerate(chapters, 1):
            normalized = unicodedata.normalize("NFC", "\n".join(chapter)).upper()
            clean = " ".join("".join(ch if ch in legal else " " for ch in normalized).split())
            books[language][number] = bytes(ALPHABET.index(ch) for ch in clean)
    return books


def independent_counts(books):
    result = {}
    for language, edition in books.items():
        tally = Counter()
        for number in TRAIN:
            body = edition[number]
            tally.update(tuple(body[t:t + 3]) for t in range(len(body) - 2))
        result[language] = [list(triple) + [n] for triple, n in sorted(tally.items())]
    return result


def independent_scores(counts):
    tables = {}
    for language, palette in PALETTES.items():
        triple = {tuple(row[:3]): row[-1] for row in counts[language]}
        pairs = Counter()
        for (one, two, _), n in triple.items():
            pairs[one, two] += n
        tables[language] = {
            (a, b, c): math.log((1 + triple.get((a, b, c), 0)) / (len(palette) + pairs[a, b]))
            for a, b, c in itertools.product(palette, repeat=3)
        }
    return tables


def check_solution(packet, row, score_tables, cutoffs, exhaustive=False, truth=None):
    if row["status"] != "complete":
        assert not row["census"] and row["offer"] is None
        return
    assert tuple(map(len, packet)) == LENGTHS
    bins = grouped(packet)
    certified = {language: independent_census(bins, palette, exhaustive=exhaustive)
                 for language, palette in PALETTES.items()}
    keys = set().union(*certified.values())
    if truth is not None:
        keys.add((truth[0], tuple(truth[1])))
    ranks = check_rotation(packet, row, keys)
    observed = {language: set() for language in PALETTES}
    passing = []
    for candidate in row["census"]:
        language, key = candidate["language"], candidate["key"]
        validate_key(key)
        delta, phases = key
        pair = delta, tuple(phases)
        assert pair not in observed[language]
        observed[language].add(pair)
        second = dict.fromkeys(phases, delta)
        decoded = inverse(packet, second)
        assert candidate["text"] == decoded and physical(decoded, second) == packet
        assert all(value in PALETTES[language] for body in decoded for value in body)
        assert candidate["rotation_rank"] == ranks[pair]
        score = math.fsum(score_tables[language][tuple(body[t:t + 3])]
                          for body in decoded for t in range(len(body) - 2)) / TERMS
        assert score == candidate["score"]
        if cutoffs[language] is None or score >= cutoffs[language]:
            passing.append(candidate)
    assert observed == certified
    passing.sort(key=lambda c: (-c["score"], c["key"], c["language"]))
    assert row["offer"] == (passing[0] if passing else None)
    if truth is not None:
        return ranks[(truth[0], tuple(truth[1]))]


def check_source(case, books, used):
    language = case["language"]
    for window, observed, length in zip(case["windows"], case["text"], LENGTHS):
        rune, start, end = window
        assert rune in case["runes"] and end - start == length
        assert observed == list(books[language][rune][start:end])
        assert all(rune != other or end <= lo or start >= hi
                   for other, lo, hi in used.setdefault(language, []))
        used[language].append(window)


def edges(body):
    return Counter(zip(body, body[1:]))


def check_null(parent, child, kind):
    changed = difference(parent, child)
    assert changed
    for a, b in zip(parent, child):
        assert a[:PREFIX] == b[:PREFIX] and Counter(a) == Counter(b)
        ae, be = edges(a), edges(b)
        assert sum(n for (x, y), n in ae.items() if x == y) == sum(
            n for (x, y), n in be.items() if x == y
        )
        if kind == "euler":
            assert a[PREFIX] == b[PREFIX] and a[-1] == b[-1] and ae == be
    return changed


def tiny_exhaustion():
    # Keep the independent literal subset oracle distinct from shift intersections.
    from clock_search import palette_domains, permitted, phase_masks

    def compare(packet, half, modulus, dose, palette):
        bins = grouped(packet, (0,) * half, modulus)
        exact = independent_census(bins, palette, half, modulus, dose, exhaustive=True)
        assert independent_census(bins, palette, half, modulus, dose) == exact
        bounds = phase_masks(palette_domains(packet, palette, half, modulus), half, modulus)
        received = set()
        for phases in itertools.combinations(range(half), dose):
            mask = sum(1 << phase for phase in phases)
            for delta in range(1, modulus):
                if permitted(mask, delta, bounds):
                    received.add((delta, phases))
        assert received == exact

    n = 0
    for stream in itertools.product(range(3), repeat=8):
        for palette in ({0, 1}, {0, 2}):
            compare([stream[:4], stream[4:]], 2, 3, 1, palette)
            n += 1
    rng = rng_for("tiny")
    for _ in range(512):
        half = rng.randrange(2, 6)
        modulus = rng.randrange(2, 10)
        dose = rng.randrange(half + 1)
        palette = set(rng.sample(range(modulus), rng.randrange(1, modulus + 1)))
        packet = [[rng.randrange(modulus) for _ in range(rng.randrange(1, 4 * half))]
                  for _ in range(rng.randrange(1, 4))]
        compare(packet, half, modulus, dose, palette)
        n += 1
    return n
