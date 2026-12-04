"""Count required plaintext ranks under all affine means, without naming ranks."""

import json
import random
import time
from itertools import product

import mean_bijection as mb
import mean_screen as screen
import replay
import trial as literal
from trial import ALPHABET, COUNT, RESULTS, SEED, inverse

PRIME = 83
FULL = (1 << PRIME) - 1
WIDTH = 5
MEAN_INVERSE = pow(WIDTH, -1, PRIME)
SLOPES = [tuple(a * x % PRIME for x in range(PRIME)) for a in range(1, PRIME)]
THRESHOLD = 66


def exact_support(groups, phase, transpose, independent=False):
    """Minimize an aggregate rank count while discarding all parameter choices."""
    best = PRIME
    feasible = 0
    for diagonal in range(PRIME):
        if independent:
            undo = mb.quotient_inverse_independent(phase, WIDTH, transpose, diagonal)
        else:
            undo = inverse(mb.quotient(phase, WIDTH, transpose, diagonal))
        if undo is None:
            continue
        feasible += PRIME - 1
        recovered = []
        for mean, patterns in groups:
            residues = {value for pattern in patterns for value in mb.centered(undo, pattern, MEAN_INVERSE)}
            recovered.append((mean, residues))
        recovered.sort(key=lambda group: (-len(group[1]), group[0]))
        if independent:
            for slopes in SLOPES:
                seen = set()
                for mean, residues in recovered:
                    shift = slopes[mean]
                    seen.update((value + shift) % PRIME for value in residues)
                    if len(seen) >= best:
                        break
                best = min(best, len(seen))
        else:
            packed = [(mean, sum(1 << value for value in residues)) for mean, residues in recovered]
            for slopes in SLOPES:
                seen = 0
                for index, (mean, mask) in enumerate(packed):
                    shift = slopes[mean]
                    seen |= ((mask << shift) & FULL) | (mask >> (PRIME - shift))
                    if index % 4 == 3 and bin(seen).count("1") >= best:
                        break
                best = min(best, bin(seen).count("1"))
    return best, feasible


def small_normalizations():
    rng = random.Random(SEED + 7 * 65536)
    prime = 7
    gain_values = range(1, prime)
    for draw in range(96):
        width = 2 + draw % 2
        scale_mean = pow(width, -1, prime)
        cells = []
        for _ in range(3 + draw % 4):
            random_cells = [rng.randrange(prime) for _ in range(width)]
            mean = sum(random_cells) * scale_mean % prime
            cells.append((rng.randrange(prime), [(value - mean) % prime for value in random_cells]))
        direct = []
        for gain, slope, offset in product(gain_values, gain_values, range(prime)):
            direct.append(len({(gain * value + slope * mean + offset) % prime
                               for mean, residues in cells for value in residues}))
        normalized = [len({(value + slope * mean) % prime for mean, residues in cells for value in residues})
                      for slope in gain_values]
        assert sorted(direct) == sorted(normalized * (prime * (prime - 1)))


def positives():
    rng = random.Random(SEED + 8 * 65536)
    tails = [set(), set()]
    true_support = []
    for draw in range(24):
        origin = draw % 6
        _, starts = screen.STARTS[(draw // 2) % len(screen.STARTS)]
        transpose = bool(draw % 2)
        chart = list(range(PRIME))
        if draw >= 12:
            rng.shuffle(chart)
        ranks = {glyph: rank for rank, glyph in enumerate(chart)}
        diagonal = [rng.randrange(PRIME) for _ in range(2)]
        gains = [rng.randrange(1, PRIME) for _ in range(2)]
        slopes = [rng.randrange(1, PRIME) for _ in range(2)]
        intercept = [rng.randrange(PRIME) for _ in range(2)]
        frames = []
        occupied = [set(), set()]
        actual = []
        for panel in range(9):
            original = (literal.EN, literal.FI)[panel % 2][(draw + panel) % 3]
            limit = 104 + 2 * panel + (draw + panel) % WIDTH
            text = original[:limit].upper()
            assert len(text) == limit
            clear = [117] + [chart[66]] * origin
            result = clear[:]
            positions = range(origin, len(text) - WIDTH + 1, WIDTH)
            for block, first in enumerate(positions):
                phase = starts[panel] ^ (block % 2)
                plain = tuple(ALPHABET.index(char) for char in text[first:first + WIDTH])
                occupied[phase].update(plain)
                target_mean = (slopes[phase] * screen.mean(plain) + intercept[phase]) % PRIME
                emitted = replay.convolve(plain, replay.SOURCE_PITCHES[phase],
                                          transpose, diagonal[phase])
                emitted_center = [(value - screen.mean(emitted)) % PRIME for value in emitted]
                cipher = tuple((value * gains[phase] + target_mean) % PRIME for value in emitted_center)
                result.extend(chart[value] for value in cipher)
                actual.append((panel, block, first, cipher))
            full_count, tail = divmod(len(text) - origin, WIDTH)
            tails[starts[panel] ^ (full_count % 2)].add(tail)
            result.extend(chart[0] for _ in range(tail))
            frames.append(tuple(result))
        observed = screen.complete_blocks(frames, ranks, WIDTH, origin)
        assert observed == actual
        checked = []
        for phase, groups in enumerate(mb.group_differences(observed, starts, WIDTH)):
            inferred, legal = exact_support(groups, phase, transpose)
            assert inferred <= len(occupied[phase]) <= 41 and legal == 6806
            checked.append({"true": len(occupied[phase]), "minimum": inferred})
        true_support.append(checked)
    assert tails == [set(range(5)), set(range(5))]
    return true_support


def run_scope(blocks, starts, transpose, audit):
    minima = []
    groups = mb.group_differences(blocks, starts, WIDTH)
    for phase in range(2):
        result = exact_support(groups[phase], phase, transpose)
        if audit:
            assert exact_support(groups[phase], phase, transpose, independent=True) == result
        assert result[1] == 6806
        minima.append(result[0])
    return minima


def main():
    start = time.monotonic()
    small_normalizations()
    plant_counts = positives()
    print("96 exhaustive finite normalizations and 24 bilingual support controls passed.", flush=True)
    raw, _, chart = literal.load_eyes()
    ranks = {glyph: rank for rank, glyph in enumerate(chart)}
    prefix_nulls = list(literal.null_packets(raw))
    mean_receipt = json.loads((RESULTS / "means.json").read_text(encoding="utf-8"))
    rng = random.Random(screen.SEED_SUMS)
    rows = []
    null_sums = {cohort: [0] * COUNT for cohort in ("prefix24", "block_sum")}
    for width in range(2, 6):
        for origin in range(width + 1):
            summed = list(screen.blocks_matched_nulls(raw, width, origin, rng))
            expected = next(row["draws"] for row in mean_receipt["block_sum_null_seeds_and_attempts"]
                            if row["width"] == width and row["origin"] == origin)
            assert [list(record) for _, record in summed] == expected
            if width != WIDTH:
                continue
            all_arms = {"prefix24": prefix_nulls, "block_sum": summed}
            cohorts = {arm: [screen.complete_blocks(packet, ranks, width, origin) for packet, _ in cohort]
                       for arm, cohort in all_arms.items()}
            eye_blocks = screen.complete_blocks(raw, ranks, width, origin)
            for (name, starts), transpose in product(screen.STARTS, (False, True)):
                eye = run_scope(eye_blocks, starts, transpose, audit=True)
                arms = {}
                for arm, cohort in cohorts.items():
                    observed = [max(run_scope(blocks, starts, transpose, audit=False)) for blocks in cohort]
                    arms[arm] = {"minimum": min(observed), "maximum": max(observed),
                                 "at_most_66": sum(count <= THRESHOLD for count in observed)}
                    for draw, value in enumerate(observed):
                        null_sums[arm][draw] += value <= THRESHOLD
                rows.append({"origin": origin, "schedule": name, "transpose": transpose,
                             "minimum_by_melody": eye, "packet_lower_bound": max(eye),
                             "null_ranges": arms})
            print(f"Completed origin {origin}: 10 geometries, 39+39 control packets in each.", flush=True)

    assert len(rows) == 60
    receipt = {"regenerate": "python3 -B scripts/work/W300/alphabet_bound.py",
               "script_seconds": time.monotonic() - start,
               "finite_checks": 96, "bilingual_plants": plant_counts,
               "geometries": rows, "null_survivor_counts": null_sums}
    (RESULTS / "alphabet_support.json").write_text(json.dumps(receipt, separators=(",", ":")) + "\n",
                                                   encoding="utf-8")
    print(f"Alphabet support screen complete in {receipt['script_seconds']:.2f}s.", flush=True)


if __name__ == "__main__":
    main()
