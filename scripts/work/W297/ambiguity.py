"""Follow-up A. Sweep the entire generating menu under fixed natural text."""

import math
import time
from collections import Counter
from functools import lru_cache

from audit import clock, grouped, independent_census, inverse, physical, subset_lanes
from protocol import (
    BASE, CALIBRATION, DOSE, HALF, LENGTHS, MOD, OUT, PALETTES, PERIOD, SIZE,
    SUBSETS, difference, rng_for, utc, write,
)
from sampling import encode, load_books, sample_text

ALL_PHASES = (1 << HALF) - 1
POP = tuple(bin(x).count("1") for x in range(1 << HALF))
N_SOURCES = 16
DIRECT_PER_OFFSET = 4


def allowable_additions(text):
    palette = PALETTES["FI"]
    phases = [
        {char for body in text for t, char in enumerate(body) if t % PERIOD == HALF + phase}
        for phase in range(HALF)
    ]
    return [
        sum(1 << phase for phase, observed in enumerate(phases)
            if all((char + change) % MOD in palette for char in observed))
        for change in range(MOD)
    ]


def independent_additions(text):
    bits = [(1 << MOD) - 1] * HALF
    palette = PALETTES["FI"]
    for body in text:
        for char, (half, phase, _) in zip(body, clock(len(body))):
            if half:
                bits[phase] &= sum(1 << ((rank - char) % MOD) for rank in palette)
    return [
        sum(1 << phase for phase, allowed in enumerate(bits) if allowed >> change & 1)
        for change in range(MOD)
    ]


def number(required, allowed):
    if required & ~allowed:
        return 0
    left = DOSE - POP[required]
    free = POP[allowed ^ required]
    return math.comb(free, left) if 0 <= left <= free else 0


def lane_reader():
    subsets, lanes = subset_lanes(HALF, DOSE)
    full = (1 << len(subsets)) - 1

    @lru_cache(maxsize=16384)
    def includes(mask):
        if not mask:
            return full
        bit = mask & -mask
        return lanes[bit.bit_length() - 1] & includes(mask ^ bit)

    @lru_cache(maxsize=16384)
    def excludes(mask):
        if not mask:
            return full
        bit = mask & -mask
        return (full ^ lanes[bit.bit_length() - 1]) & excludes(mask ^ bit)

    def supports(required, allowed):
        return includes(required) & excludes(ALL_PHASES ^ allowed)

    return supports


def offset_options(additions, delta):
    return [
        (other, additions[(delta - other) % MOD], additions[-other % MOD])
        for other in range(1, MOD)
        if POP[additions[(delta - other) % MOD] | additions[-other % MOD]] >= DOSE
    ]


def count_case(text, language, ordinal):
    adds = allowable_additions(text)
    independent = independent_additions(text)
    assert adds == independent and adds[0] == ALL_PHASES
    supports = lane_reader()
    distribution = Counter()
    by_offset = []
    audit_packets, replayed_alternatives, max_edit = 0, 0, 0
    immutable = 0
    for body in text:
        cipher = encode(body, {})
        main = [a == b and t % PERIOD < HALF - 1
                for t, (a, b) in enumerate(zip(cipher, cipher[1:]))]
        bank = list(clock(len(body)))
        literal = [a == b and h == next_h == 0
                   for a, b, (h, _, _), (next_h, _, _) in
                   zip(cipher, cipher[1:], bank, bank[1:])]
        assert main == literal
        immutable += sum(main)
    for delta in range(1, MOD):
        required_shift = ALL_PHASES ^ adds[delta]
        options = offset_options(adds, delta)
        audited_subsets = set(rng_for("ambiguity-literal", language, ordinal, delta)
                              .sample(range(len(SUBSETS)), DIRECT_PER_OFFSET))
        same_only = moved_site = alternatives = unique = witnesses = 0
        for index, (phases, mask) in enumerate(SUBSETS):
            required = mask & required_shift
            by_key, legal = [], 0
            same_set = 0
            for other, active, inactive in options:
                allowed = (active & mask) | (inactive & (ALL_PHASES ^ mask))
                n = number(required, allowed)
                matches = supports(required, allowed)
                assert bit_count(matches) == n
                if n:
                    by_key.append((other, matches))
                    legal += n
                    same_set += bool(matches & (1 << index))
            assert legal >= 1 and same_set >= 1
            unique += legal == 1
            same_only += legal > 1 and same_set == legal
            moved_site += legal > same_set
            alternatives += legal - 1
            distribution[legal] += 1
            if index not in audited_subsets:
                continue
            audit_packets += 1
            second = dict.fromkeys(phases, delta)
            cipher = [encode(body, second) for body in text]
            assert physical(text, second) == cipher
            census = independent_census(grouped(cipher), PALETTES["FI"])
            expected = set()
            for other, matches in by_key:
                while matches:
                    bit = matches & -matches
                    expected.add((other, SUBSETS[bit.bit_length() - 1][0]))
                    matches ^= bit
            assert expected == census and len(census) == legal
            for other, sites in census:
                if (other, sites) == (delta, phases):
                    continue
                candidate_key = dict.fromkeys(sites, other)
                candidate = inverse(cipher, candidate_key)
                edit = difference(text, candidate)
                assert edit and physical(candidate, candidate_key) == cipher
                max_edit = max(max_edit, edit)
                replayed_alternatives += 1
                witnesses += 1
        assert unique + same_only + moved_site == len(SUBSETS)
        by_offset.append([delta, unique, same_only, moved_site, alternatives, witnesses])

    assert sum(distribution.values()) == SIZE
    return {
        "language": language, "ordinal": ordinal, "distribution": dict(sorted(distribution.items())),
        "by_offset": by_offset, "immutable_repeats": immutable, "direct_packets": audit_packets,
        "direct_alias_replays": replayed_alternatives, "largest_direct_edit": max_edit,
    }


def bit_count(mask):
    return mask.bit_count() if hasattr(mask, "bit_count") else bin(mask).count("1")


def main():
    started = utc()
    cpu_start = time.process_time()
    books = load_books()
    records = []
    for language in PALETTES:
        for ordinal in range(1, N_SOURCES + 1):
            case = sample_text(books[language], CALIBRATION, [],
                               rng_for("ambiguity", language, ordinal, "source"))
            row = count_case(case["text"], language, ordinal)
            records.append({**row, "windows": case["windows"]})
            print(language, ordinal, "unique", row["distribution"].get(1, 0),
                  "immutable repeats", row["immutable_repeats"], flush=True)
    write(OUT / "ambiguity.json", {
        "started": started, "finished": utc(), "cpu_seconds": time.process_time() - cpu_start,
        "offset_columns": ["offset", "unique", "aliases_same_sites_only", "alias_moves_a_site",
                           "total_alternates", "direct_alias_replays"],
        "generating_settings": len(records) * SIZE, "rows": records,
    })


if __name__ == "__main__":
    main()
