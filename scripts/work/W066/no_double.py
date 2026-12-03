"""Analyze when a fixed gear and a bijective chart can avoid ciphertext doubles."""

import itertools
import math
import random
import re
import time
import unicodedata
from fractions import Fraction

from extend_support import bit_count
from screen import ALPHABET, CORE, LENGTHS, MASTER_SEED, MODULUS, RESULTS, ROOT, pin, write_json
from support import SCHEDULES

SOURCES = {
    "en": ROOT / "data/reference_texts/kalevala_english_pg5186.txt",
    "fi": ROOT / "data/reference_texts/kalevala_finnish_pg7000.txt",
}
SEED = MASTER_SEED + 5_000_000
SKIPS = (0, 24)
SHUFFLES = 39
DELTA = {i % MODULUS for steps in SCHEDULES.values() for d in steps for i in (d, -d)}
BYTE_WEIGHTS = bytes(bit_count(value) for value in range(256))


def mask_count(mask):
    packed = mask.to_bytes((mask.bit_length() + 7) // 8, "little")
    return sum(packed.translate(BYTE_WEIGHTS))


def has_forbidden_differences(palette, forbidden, modulus):
    return any((value + d) % modulus in palette for d in forbidden for value in palette)


def circular_gap_bound(modulus, forbidden):
    small, large = min(forbidden), max(forbidden)
    assert forbidden == set(range(small, large + 1)) and 2 * small - 2 <= large
    assert modulus > 2 * large
    size, clusters = max(
        (min(c * small, modulus - c * large), c)
        for c in range(1, modulus // (large + 1) + 1)
    )
    rank = 0
    left = size
    palette = set()
    for remaining_clusters in range(clusters - 1, -1, -1):
        size_here = min(small, left - remaining_clusters)
        palette.update(range(rank, rank + size_here))
        rank += size_here + large
        left -= size_here
    assert len(palette) == size and rank <= modulus and left == 0
    assert not has_forbidden_differences(palette, forbidden, modulus)
    return size, sorted(palette)


def circular_occupancy_dp(modulus, forbidden):
    width = max(forbidden)
    assert modulus > 2 * width
    newest = 1 << (width - 1)
    prior_conflicts = sum(1 << (width - d) for d in forbidden)
    best = 0
    for prefix in range(1 << width):
        if any(prefix & (prefix >> d) for d in forbidden):
            continue
        states = {prefix: bit_count(prefix)}
        for _ in range(width, modulus):
            step = {}
            for tail, count in states.items():
                shifted = tail >> 1
                step[shifted] = max(step.get(shifted, 0), count)
                if tail & prior_conflicts == 0:
                    value = shifted | newest
                    step[value] = max(step.get(value, 0), count + 1)
            states = step
        for tail, count in states.items():
            wrap_conflict = any(
                prefix & (1 << front) and tail & (1 << back)
                and (front + width - back) in forbidden
                for front in range(width) for back in range(width)
            )
            if not wrap_conflict:
                best = max(best, count)
    return best


def universal_controls():
    for modulus in range(3, 10):
        distances = range(1, (modulus + 1) // 2)
        for quantity in range(1, len(distances) + 1):
            for diffs in itertools.combinations(distances, quantity):
                maximum = max(
                    len(palette) for code in range(1 << modulus)
                    for palette in [{i for i in range(modulus) if code & (1 << i)}]
                    if not has_forbidden_differences(palette, diffs, modulus)
                )
                assert circular_occupancy_dp(modulus, diffs) == maximum
    output = {}
    for name, steps in SCHEDULES.items():
        forbidden = set(steps)
        maximum, witness = circular_gap_bound(MODULUS, forbidden)
        assert maximum == circular_occupancy_dp(MODULUS, forbidden)
        for sign in (-1, 1):
            assert all((a - b) % MODULUS != sign * step % MODULUS
                       for a, b, step in itertools.product(witness, witness, steps))
            for step in steps:
                assert not direct_no_double((sign * step % MODULUS, 0), (step,), 0, sign, 0)
        output[name] = {"forbidden_distances": sorted(forbidden),
                        "maximum_universal_inventory": maximum, "synthetic_witness": witness}
    return output


def read_verse(path, language, with_spaces):
    lines = path.read_text(encoding="utf-8-sig").splitlines()
    if language == "en":
        heads = [i for i, line in enumerate(lines) if re.fullmatch(r"RUNE [IVXL]+\.\s*", line)]
        end = next(i for i in range(heads[-1], len(lines)) if lines[i].strip() == "EPILOGUE")
    else:
        heads = [i for i, line in enumerate(lines)
                 if re.fullmatch(r"\s*[A-ZÄÖÅ][a-zäöå]+ runo\s*", line)]
        end = next(i for i in range(heads[-1], len(lines)) if lines[i].startswith("*** END OF"))
    assert len(heads) == 50 and end > heads[-1]
    verses = []
    for start, stop in zip(heads, heads[1:] + [end]):
        first = start + 1
        if language == "en":
            while not lines[first].strip() or lines[first].strip().isupper():
                first += 1
        verse = unicodedata.normalize("NFC", "\n".join(lines[first:stop])).upper()
        verse = re.sub(r"[^A-ZÅÄÖ]+", " " if with_spaces else "", verse).strip()
        verses.append(bytes(CORE.index(letter) for letter in verse))
    return verses


def position_masks(stream):
    masks = {d: bytearray((len(stream) + 7) // 8) for d in DELTA}
    for i, (a, b) in enumerate(zip(stream, stream[1:])):
        bucket = masks.get((a - b) % MODULUS)
        if bucket is not None:
            bucket[i // 8] |= 1 << (i % 8)
    return {d: int.from_bytes(mask, "little") for d, mask in masks.items()}


def start_masks(lengths, segments):
    masks = dict.fromkeys(lengths, 0)
    location = 0
    for segment in segments:
        for length in lengths:
            count = max(0, len(segment) - length + 1)
            masks[length] |= ((1 << count) - 1) << location
        location += len(segment)
    return masks


def legal_starts(positions, eligible, steps, phase, sign, skips):
    forbidden = dict.fromkeys(skips, 0)
    found = {skip: {} for skip in skips}
    for t in range(max(eligible) - 1):
        shifted = positions[sign * steps[(phase + t) % len(steps)] % MODULUS] >> t
        length = t + 2
        for skip in skips:
            if t >= skip:
                forbidden[skip] |= shifted
            if length in eligible:
                found[skip][length] = eligible[length] & ~forbidden[skip]
    return found


def direct_no_double(window, steps, phase, sign, skip):
    shift, encoded = 0, []
    for t, rank in enumerate(window):
        encoded.append((37 * ((rank + shift) % MODULUS) + 11) % MODULUS)
        shift += sign * steps[(t + phase) % len(steps)]
    return all(encoded[t] != encoded[t + 1] for t in range(skip, len(encoded) - 1))


def tiny_replay():
    tests = 0
    for values in itertools.product(range(3), repeat=5):
        positions = position_masks(values)
        eligible = start_masks(range(2, 6), [values])
        steps = (1, 2)
        for sign, phase in itertools.product((-1, 1), range(len(steps))):
            masks = legal_starts(positions, eligible, steps, phase, sign, skips=(0, 1))
            for skip, length_map in masks.items():
                for length, got in length_map.items():
                    expected = sum(
                        1 << start for start in range(len(values) - length + 1)
                        if direct_no_double(values[start:start + length], steps, phase, sign, skip)
                    )
                    assert got == expected
                    tests += 1
    for step in DELTA:
        assert not direct_no_double((step, 0), (step,), 0, 1, 0)
        assert direct_no_double(((step + 1) % MODULUS, 0), (step,), 0, 1, 0)
    return tests


def sample_starts(segments, rng):
    starts = list(itertools.accumulate([0, *map(len, segments)]))[:-1]
    samples = {}
    for length in LENGTHS:
        allowed = [(origin, len(verse)) for origin, verse in zip(starts, segments)
                   if len(verse) >= length]
        selected = [rng.choice(allowed) for _ in range(8)]
        samples[length] = [origin + rng.randrange(size - length + 1) for origin, size in selected]
    return samples


def packet_intervals(stream, eligible, samples=None, detail=False):
    positions = position_masks(stream)
    denominator = math.prod(mask_count(eligible[n]) for n in LENGTHS)
    shared = {skip: [] for skip in SKIPS}
    individual = {skip: [] for skip in SKIPS}
    checks = 0
    for (name, steps), sign in itertools.product(SCHEDULES.items(), (1, -1)):
        any_phase = {skip: dict.fromkeys(LENGTHS, 0) for skip in SKIPS}
        for phase in range(len(steps)):
            starts = legal_starts(positions, eligible, steps, phase, sign, SKIPS)
            for skip, length_map in starts.items():
                counts = [mask_count(length_map[n]) for n in LENGTHS]
                shared[skip].append((name, sign, phase, counts))
                for length, bits in length_map.items():
                    any_phase[skip][length] |= bits
                    if samples is not None:
                        for start in samples[length]:
                            ok = direct_no_double(stream[start:start + length], steps,
                                                  phase, sign, skip)
                            assert ok == bool((bits >> start) & 1)
                            checks += 1
        for skip, length_map in any_phase.items():
            individual[skip].append((name, sign, [mask_count(length_map[n]) for n in LENGTHS]))
    result = {}
    for skip in SKIPS:
        result[skip] = {}
        for policy, menu in (("shared_phase", shared), ("independent_phase", individual)):
            numerators = [math.prod(s[-1]) for s in menu[skip]]
            item = {"lower": float(Fraction(max(numerators), denominator)),
                    "upper": float(Fraction(min(denominator, sum(numerators)), denominator))}
            if detail:
                item["menu"] = menu[skip]
            result[skip][policy] = item
    return result, checks


def main():
    start = time.perf_counter()
    universal = universal_controls()
    tiny_checks = tiny_replay()
    check_rng = random.Random(SEED + 2)
    for width in range(0, 900_001, 4_500):
        test = check_rng.getrandbits(width)
        assert mask_count(test) == bit_count(test)
    rng = random.Random(SEED)
    permuted_ranks = [bytes(rng.sample(range(MODULUS), MODULUS)) for _ in range(SHUFFLES)]
    sample_rng = random.Random(SEED + 1)
    arms = []
    for (language, path), with_spaces in itertools.product(SOURCES.items(), (False, True)):
        begin = time.perf_counter()
        segments = read_verse(path, language, with_spaces)
        stream = b"".join(segments)
        eligible = start_masks(LENGTHS, segments)
        samples = sample_starts(segments, sample_rng)
        intervals, replays = packet_intervals(stream, eligible, samples, detail=True)
        print(language, with_spaces, {skip: {policy: (v["lower"], v["upper"])
                                               for policy, v in policies.items()}
                                      for skip, policies in intervals.items()}, flush=True)
        shuffled = [
            packet_intervals(stream.translate(bytes.maketrans(bytes(range(MODULUS)), ranks)),
                             eligible)[0]
            for ranks in permuted_ranks
        ]
        arms.append({
            "language": language, "with_spaces": with_spaces, "input": pin(path),
            "rune_lengths": list(map(len, segments)), "lengths": LENGTHS,
            "eligible_windows": [mask_count(eligible[n]) for n in LENGTHS],
            "probability_intervals": intervals, "replay_count": replays,
            "validation_starts": samples, "shuffled_rank_intervals": shuffled,
            "elapsed_seconds": time.perf_counter() - begin,
        })
        print(f"{language} spaces={with_spaces}: {SHUFFLES} rank shuffles complete", flush=True)
    receipt = {
        "command": "python3 -B scripts/work/W066/no_double.py",
        "master_seed": SEED, "rank_shuffles": SHUFFLES, "skips": SKIPS,
        "universal_rule": universal, "tiny_direct_comparisons": tiny_checks,
        "large_integer_count_checks": 201,
        "shared_settings": 2 * sum(map(len, SCHEDULES.values())),
        "independent_phase_groups": 2 * len(SCHEDULES),
        "arms": arms, "elapsed_seconds": time.perf_counter() - start,
    }
    write_json(RESULTS / "no_double.json", receipt)


if __name__ == "__main__":
    main()
