"""Supplied-text key identifiability and exact constant-core palette support."""

from collections import Counter, defaultdict
from itertools import permutations, product
from time import process_time

import replay
from model import A_VALUES, B_VALUES, BULK, LENGTHS, OUT, PALETTES, RADIX, read, utc, write


def ceiling():
    results = defaultdict(int)
    for a, a2, b, b2 in product(A_VALUES, A_VALUES, B_VALUES, B_VALUES):
        if b == b2:
            continue
        category = a == a2, abs(b - b2)
        for kdiff in range(RADIX):
            valid = {glyph for glyph in range(RADIX + 1) for p in range(PALETTES["FI"])
                     if (kdiff + (a - a2) * p + (b - b2) * glyph) % RADIX == 0}
            results[category] = max(len(valid), results[category])
    assert max(results.values()) == 59
    return [[*category, width] for category, width in sorted(results.items())]


def known_keys(text, wire, charts):
    assert tuple(map(len, text)) == LENGTHS
    first = text[0][0]
    assert all(body[0] == first for body in text)
    rows = []
    for plain, cipher in zip(text, wire):
        for t in range(1, len(plain)):
            r = charts[cipher[t - 1]].index(cipher[t])
            z = (r - plain[t] - cipher[t - 1]**2) % RADIX
            rows.append((plain[t - 1], cipher[t - 2] if t > 1 else 0, z))
    x0, y0, z0 = rows[0]
    return sorted(((z0 - a * x0 - b * y0) % RADIX, a, b, first)
                  for a, b in product(A_VALUES, B_VALUES)
                  if all((a * (x - x0) + b * (y - y0) - (z - z0)) % RADIX == 0
                         for x, y, z in rows))


def augmenting(allowed, slots):
    occupants = {}

    def add(glyph, seen):
        for slot in allowed[glyph]:
            if slot in seen:
                continue
            seen.add(slot)
            if slot not in occupants or add(occupants[slot], seen):
                occupants[slot] = glyph
                return True
        return False

    for glyph in sorted(allowed, key=lambda g: (len(allowed[g]), g)):
        if not add(glyph, set()):
            return None
    assert len(occupants) <= slots
    return occupants


def subset_allocate(allowed, slots):
    reachable = {0: {}}
    for glyph, choices in allowed.items():
        following = {}
        for used, matched in reachable.items():
            for slot in choices:
                if not used & (1 << slot):
                    following[used | (1 << slot)] = {**matched, slot: glyph}
        reachable = following
    return next(iter(reachable.values()), None)


def tiny_matching():
    choices = [[i for i in range(3) if mask & (1 << i)] for mask in range(8)]
    tested = 0
    for rows in product(choices, repeat=3):
        allowed = dict(enumerate(rows))
        literal = any(all(slot in allowed[glyph] for glyph, slot in enumerate(trial))
                      for trial in permutations(range(3)))
        assert (augmenting(allowed, 3) is not None) == literal
        assert (subset_allocate(allowed, 3) is not None) == literal
        tested += 1
    return tested


def exact_cores(charts):
    stats = defaultdict(Counter)
    examples = {}
    for b, shift in product(B_VALUES, range(RADIX)):
        core = replay.emit([0] * (max(LENGTHS) - 1), (shift, 1, b, 0), charts=charts)
        missing = sorted(set(range(RADIX + 1)) - set(core))
        for language, size in PALETTES.items():
            record = stats[(language, b)]
            for letter in range(size):
                record["tested_cores"] += 1
                if len(missing) > len(LENGTHS):
                    record["too_many_missing"] += 1
                    continue
                choices = {}
                for glyph in missing:
                    allowed = []
                    for i, length in enumerate(LENGTHS):
                        older, last = core[length - 3:length - 1]
                        if glyph == last:
                            continue
                        needed = (charts[last].index(glyph) - shift + letter - b * older - last**2) % RADIX
                        if needed < size:
                            allowed.append(i)
                        options = [rank for rank in range(size)
                                   if charts[last][(rank + shift - letter + b * older + last**2)
                                                   % RADIX] == glyph]
                        assert options == ([needed] if needed < size else [])
                    choices[glyph] = allowed
                constructive = augmenting(choices, len(LENGTHS))
                independent = subset_allocate(choices, len(LENGTHS))
                assert (constructive is None) == (independent is None)
                if constructive is None:
                    record["matching_failed"] += 1
                    continue
                record["full_palette"] += 1
                triple = sorted(((shift - (a + 1) * letter) % RADIX, a, b, letter) for a in A_VALUES)
                ways = []
                for solution in (constructive, independent):
                    p = []
                    for i, length in enumerate(LENGTHS):
                        final = letter
                        if i in solution:
                            older, last = core[length - 3:length - 1]
                            final = (charts[last].index(solution[i]) - shift + letter
                                     - b * older - last**2) % RADIX
                        assert 0 <= final < size
                        p.append([letter] * (length - 1) + [final])
                    wire = [replay.emit(body, triple[0], charts=charts) for body in p]
                    assert wire[4][:-1] == core
                    assert len(set().union(*map(set, wire))) == RADIX + 1
                    assert known_keys(p, wire, charts) == triple
                    assert all([replay.emit(body, trial, charts=charts) for body in p] == wire
                               for trial in triple)
                    ways.append((p, wire))
                if (language, b) not in examples:
                    text, wire = ways[0]
                    examples[language, b] = {"language": language, "b": b, "shift": shift,
                                             "letter": letter, "keys": triple, "missing": missing,
                                             "source": text, "wire": wire}
    write(BULK / "constant_core_examples.json", list(examples.values()))
    return [{"language": language, "b": b, **counts,
             "example": {key: value for key, value in examples.get((language, b), {}).items()
                         if key not in {"source", "wire"}}}
            for (language, b), counts in sorted(stats.items())]


def main():
    start = process_time()
    charts = replay.charts_for(RADIX)
    qualification = []
    for row in read(BULK / "development.json"):
        roots = known_keys(row["plain"], row["wire"], charts)
        assert roots == [tuple(row["key"])]
        qualification.append(roots)
    details = {
        "lag_width_maxima": ceiling(),
        "natural_legal_keys": qualification,
        "tiny_matchings": tiny_matching(),
        "constant_cores": exact_cores(charts),
    }
    write(OUT / "known_text.json", {"utc": utc(), "cpu_seconds": process_time() - start,
                                    **details})


if __name__ == "__main__":
    main()
