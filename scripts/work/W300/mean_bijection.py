"""Palette feasibility for reversible and affine block-mean maps, without key selection."""

import json
import random
import time
from functools import lru_cache
from itertools import permutations, product

import mean_screen as screen
import replay
import trial as literal
from trial import (
    ALPHABET, ALL_A, COUNT, EAST_WEST, PITCHES, RESULTS, SEED, bareiss, inverse,
    matrix, multiply,
)

PRIME = 83
FULL = (1 << PRIME) - 1


def bits(mask):
    while mask:
        bit = mask & -mask
        yield bit.bit_length() - 1
        mask ^= bit


def matching(allowed, modulus=PRIME):
    """Certify a full injection, or verify the Hall witness for a failed augment."""
    owner = [-1] * modulus

    def augment(left):
        nonlocal reached_right
        reached_left.add(left)
        for right in bits(allowed[left]):
            flag = 1 << right
            if reached_right & flag:
                continue
            reached_right |= flag
            if owner[right] == -1 or augment(owner[right]):
                owner[right] = left
                return True
        return False

    for pending in sorted(range(len(allowed)), key=lambda index: bin(allowed[index]).count("1")):
        reached_left = set()
        reached_right = 0
        if not augment(pending):
            neighbors = 0
            for left in reached_left:
                neighbors |= allowed[left]
            assert neighbors == reached_right
            assert bin(neighbors).count("1") < len(reached_left)
            return False

    assigned = [left for left in owner if left != -1]
    assert len(assigned) == len(set(assigned)) == len(allowed)
    assert all(allowed[left] & (1 << right) for right, left in enumerate(owner) if left != -1)
    return True


def matching_independent(allowed, modulus=PRIME):
    """Breadth-first alternating paths, represented as explicit sets."""
    edges = [tuple(bits(mask)) for mask in allowed]
    assign = {}
    owner = {}
    for pending in range(len(edges)):
        path = {}
        queue = [pending]
        visited = {pending}
        free = None
        for left in queue:
            for right in edges[left]:
                if right in path:
                    continue
                path[right] = left
                if right not in owner:
                    free = right
                    break
                next_left = owner[right]
                if next_left not in visited:
                    queue.append(next_left)
                    visited.add(next_left)
            if free is not None:
                break
        if free is None:
            return False
        while free is not None:
            left = path[free]
            previous = assign.get(left)
            assign[left] = free
            owner[free] = left
            free = previous
    return True


def affine(allowed, modulus=PRIME):
    """Test presence of an affine bijection through rotated intercept masks."""
    all_shifts = (1 << modulus) - 1
    groups = sorted(allowed.items(), key=lambda entry: bin(entry[1]).count("1"))
    for slope in range(1, modulus):
        intercepts = all_shifts
        for source, mask in groups:
            offset = slope * source % modulus
            intercepts &= (mask >> offset) | ((mask << (modulus - offset)) & all_shifts)
            if not intercepts:
                break
        if intercepts:
            return True
    return False


def affine_independent(allowed, modulus=PRIME):
    groups = {source: set(bits(mask)) for source, mask in allowed.items()}
    if not groups:
        return True
    if not all(groups.values()):
        return False
    if len(groups) == 1:
        return True
    first, second = sorted(groups, key=lambda source: len(groups[source]))[:2]
    inv_gap = pow(second - first, -1, modulus)
    for first_target, second_target in product(groups[first], groups[second]):
        if first_target != second_target:
            slope = (second_target - first_target) * inv_gap % modulus
            intercept = (first_target - slope * first) % modulus
            if all((slope * source + intercept) % modulus in targets for source, targets in groups.items()):
                return True
    return False


def finite_checks():
    rng = random.Random(SEED + 3 * 65536)
    residues = 5
    arbitrary = list(permutations(range(residues)))
    linear = [
        tuple((scale * x + bias) % residues for x in range(residues))
        for scale, bias in product(range(1, residues), range(residues))
    ]
    for draw in range(160):
        values = sorted(rng.sample(range(residues), draw % residues + 1))
        allowed = {value: rng.randrange(1 << residues) for value in values}
        brute_match = any(all(mask & (1 << mapping[key]) for key, mask in allowed.items()) for mapping in arbitrary)
        brute_affine = any(all(mask & (1 << mapping[key]) for key, mask in allowed.items()) for mapping in linear)
        assert matching(list(allowed.values()), residues) == brute_match
        assert matching_independent(list(allowed.values()), residues) == brute_match
        assert affine(allowed, residues) == brute_affine
        assert affine_independent(allowed, residues) == brute_affine

    assert not matching([1, 1], residues)
    witness = {source: 1 << outcome for source, outcome in enumerate([0, 1, 2, 4, 3])}
    assert matching(list(witness.values()), residues) and not affine(witness, residues)


@lru_cache(maxsize=None)
def quotient(phase, width, transpose, diagonal):
    full = matrix(PITCHES[phase], width, transpose, diagonal)
    return tuple(tuple(full[i][j] - full[0][j] for j in range(1, width)) for i in range(1, width))


@lru_cache(maxsize=None)
def quotient_inverse_independent(phase, width, transpose, diagonal):
    """Adjugate of the source-derived quotient, from integer cofactors."""
    row = replay.SOURCE_PITCHES[phase]

    def entry(i, j):
        shift = (i - j if transpose else j - i) % width
        return row[shift] + diagonal * (i == j)

    right = tuple(tuple(entry(i, j) - entry(0, j) for j in range(1, width)) for i in range(1, width))
    size = len(right)
    determinant = bareiss(right)
    if determinant % PRIME == 0:
        return None
    scale = pow(determinant, -1, PRIME)
    converted = []
    for omit_col in range(size):
        row_output = []
        for omit_row in range(size):
            minor = tuple(tuple(value for j, value in enumerate(row) if j != omit_col)
                          for i, row in enumerate(right) if i != omit_row)
            cofactor = (bareiss(minor) if minor else 1) * (-1) ** (omit_col + omit_row)
            row_output.append(scale * cofactor % PRIME)
        converted.append(tuple(row_output))
    return tuple(converted)


def source_basis_checks():
    checks = 0
    singular = []
    for width, phase, transpose, diagonal in product(range(2, 6), range(2), (False, True), range(PRIME)):
        operator = quotient(phase, width, transpose, diagonal)
        undo = inverse(operator)
        other = quotient_inverse_independent(phase, width, transpose, diagonal)
        assert undo == other
        if undo is None:
            singular.append((width, "AB"[phase], "transpose" if transpose else "forward", diagonal))
        for column in range(1, width):
            unit = tuple(int(index == column) for index in range(width))
            mapped = replay.convolve(unit, replay.SOURCE_PITCHES[phase], transpose, diagonal)
            differences = tuple((value - mapped[0]) % PRIME for value in mapped[1:])
            assert differences == tuple(row[column - 1] % PRIME for row in operator)
            if undo is not None:
                relative = multiply(undo, differences)
                assert relative == unit[1:]
            checks += 1
    return checks, singular


def centered(undo, relative_cipher, width_scale):
    relative_plain = multiply(undo, relative_cipher)
    center = sum(relative_plain) * width_scale % PRIME
    return tuple((value - center) % PRIME for value in (0,) + relative_plain)


def group_differences(blocks, starts, width):
    """Collect distinct relative patterns, grouped by the ciphertext mean."""
    groups = ({}, {})
    scale = pow(width, -1, PRIME)
    for panel, block_index, _, block in blocks:
        phase = starts[panel] ^ (block_index % 2)
        cipher_mean = sum(block) * scale % PRIME
        relative_cipher = tuple((value - block[0]) % PRIME for value in block[1:])
        groups[phase].setdefault(cipher_mean, set()).add(relative_cipher)
    return tuple(sorted(group.items(), key=lambda entry: (-len(entry[1]), entry[0])) for group in groups)


def allowed_means(groups, undo, width_scale, independent=False):
    """Compute one palette row. The verification route uses no bitset shifts."""
    allowed = {}
    if independent:
        palette = screen.PALETTES[1]
        for cipher_mean, relatives in groups:
            differences = set()
            for relative in relatives:
                differences.update(centered(undo, relative, width_scale))
            mask = sum(1 << shift for shift in range(PRIME)
                       if all((value + shift) % PRIME in palette for value in differences))
            if not mask:
                return None
            allowed[cipher_mean] = mask
    else:
        for cipher_mean, relatives in groups:
            mask = FULL
            for relative in relatives:
                mask &= screen.allowances(centered(undo, relative, width_scale), 1)
                if not mask:
                    return None
            allowed[cipher_mean] = mask
    return allowed


def positive_packets():
    count = 0
    rng = random.Random(SEED + 4 * 65536)
    zero_mean_diagonal = tuple(-sum(row) % PRIME for row in PITCHES)
    for origin, starts, transpose, mean_kind in product((0, 1), (ALL_A, EAST_WEST),
                                                        (False, True), ("affine", "cubic")):
        diagonal = zero_mean_diagonal if origin == 0 else tuple(rng.randrange(PRIME) for _ in range(2))
        gamma = 1 if mean_kind == "affine" else 3
        functions = tuple(tuple((a * source ** gamma + b) % PRIME for source in range(PRIME))
                          for a, b in ((5, 37), (9, 61)))
        inverse_means = [{target: source for source, target in enumerate(fn)} for fn in functions]
        assert all(len(entry) == PRIME for entry in inverse_means)
        blocks = []
        for panel in range(9):
            text = (literal.EN, literal.FI)[panel % 2][panel % 3]
            ranks = [ALPHABET.index(char) for char in text]
            for index, first in enumerate(range(origin, len(ranks) - 4, 5)):
                phase = starts[panel] ^ (index % 2)
                plain = tuple(ranks[first:first + 5])
                value = screen.mean(plain)
                original = replay.convolve(plain, replay.SOURCE_PITCHES[phase], transpose, diagonal[phase])
                offset = functions[phase][value] - screen.mean(original)
                cipher = tuple((x + offset) % PRIME for x in original)
                blocks.append((panel, index, first, cipher))
                operator = quotient_inverse_independent(phase, 5, transpose, diagonal[phase])
                relative_cipher = tuple((x - cipher[0]) % PRIME for x in cipher[1:])
                projected = centered(operator, relative_cipher, pow(5, -1, PRIME))
                recovered_mean = inverse_means[phase][screen.mean(cipher)]
                assert tuple((x + recovered_mean) % PRIME for x in projected) == plain

        for phase, groups in enumerate(group_differences(blocks, starts, 5)):
            operator = inverse(quotient(phase, 5, transpose, diagonal[phase]))
            allowed = allowed_means(groups, operator, pow(5, -1, PRIME))
            assert allowed is not None and matching(list(allowed.values()))
            assert all(mask & (1 << inverse_means[phase][target]) for target, mask in allowed.items())
            if mean_kind == "affine":
                assert affine(allowed)
        count += 1
    return count


def original_decisions(cell, blocks, audit):
    _, _, _, starts, transpose, diagonal = cell
    _, masks, groups = screen.evaluate(blocks, starts, transpose, diagonal, retain=audit)
    if audit:
        independent, seen = screen.independent_masks(groups, transpose, diagonal)
        assert independent == masks and seen == sum(len(block) for _, _, _, block in blocks)
    decisions = []
    for palette in range(2):
        separate = [[mask[palette] for (row, _), mask in masks.items() if row == phase]
                    for phase in range(2)]
        if all(all(choices) for choices in separate):
            matches = [matching(choices) for choices in separate]
            if audit:
                assert matches == [matching_independent(choices) for choices in separate]
            decisions.append(all(matches))
        else:
            decisions.append(False)
    return decisions


def diagonals(blocks, starts, transpose, audit):
    width = 5
    scale = pow(width, -1, PRIME)
    groups = group_differences(blocks, starts, width)
    phase_results = []
    for phase in range(2):
        permutations_pass, affine_pass = set(), set()
        for diagonal in range(PRIME):
            operator = inverse(quotient(phase, width, transpose, diagonal))
            if operator is None:
                assert not audit or quotient_inverse_independent(phase, width, transpose, diagonal) is None
                continue
            allowed = allowed_means(groups[phase], operator, scale)
            if audit:
                independent = quotient_inverse_independent(phase, width, transpose, diagonal)
                assert allowed_means(groups[phase], independent, scale, independent=True) == allowed
            if allowed is None:
                continue
            match = matching(list(allowed.values()))
            if audit:
                assert matching_independent(list(allowed.values())) == match
            if match:
                permutations_pass.add(diagonal)
                linear = affine(allowed)
                if audit:
                    assert affine_independent(allowed) == linear
                if linear:
                    affine_pass.add(diagonal)
        phase_results.append((permutations_pass, affine_pass))
    results = {}
    for index, kind in enumerate(("bijective", "affine")):
        left, right = phase_results[0][index], phase_results[1][index]
        results[kind] = {"shared": len(left & right), "independent": len(left) * len(right),
                         "individual_phase_counts": [len(left), len(right)]}
    return results


def main():
    start = time.monotonic()
    finite_checks()
    basis, singular = source_basis_checks()
    positives = positive_packets()
    print(f"Preflight passed: 160 exhaustive small instances, {basis} quotient basis checks, "
          f"{positives} bilingual controls.", flush=True)

    raw, _, chart = literal.load_eyes()
    ranks = {glyph: rank for rank, glyph in enumerate(chart)}
    prefix = list(literal.null_packets(raw))
    mean_receipt = json.loads((RESULTS / "means.json").read_text(encoding="utf-8"))
    rng = random.Random(screen.SEED_SUMS)
    rows = []
    widened = []
    passing_by_draw = {cohort: [[0, 0] for _ in range(COUNT)] for cohort in ("prefix24", "block_sum")}
    diagonals_by_draw = {
        cohort: [{law: [0, 0] for law in ("affine", "bijective")} for _ in range(COUNT)]
        for cohort in ("prefix24", "block_sum")
    }

    configs = tuple(screen.menu())
    for width in range(2, 6):
        for origin in range(width + 1):
            summed = list(screen.blocks_matched_nulls(raw, width, origin, rng))
            expected = next(row["draws"] for row in mean_receipt["block_sum_null_seeds_and_attempts"]
                            if row["width"] == width and row["origin"] == origin)
            assert [list(record) for _, record in summed] == expected
            all_arms = {"prefix24": prefix, "block_sum": summed}
            nulls = {arm: [screen.complete_blocks(packet, ranks, width, origin) for packet, _ in cohort]
                     for arm, cohort in all_arms.items()}
            eye_blocks = screen.complete_blocks(raw, ranks, width, origin)
            for cell in configs:
                if cell[:2] != (width, origin):
                    continue
                _, _, schedule, _, transpose, diagonal = cell
                eye = original_decisions(cell, eye_blocks, audit=True)
                cohort_passes = {}
                for arm, cohort in nulls.items():
                    arm_counts = [0, 0]
                    for draw, blocks in enumerate(cohort):
                        for palette, accepted in enumerate(original_decisions(cell, blocks, audit=False)):
                            if accepted:
                                arm_counts[palette] += 1
                                passing_by_draw[arm][draw][palette] += 1
                    cohort_passes[arm] = arm_counts
                rows.append({"width": width, "origin": origin, "schedule": schedule,
                             "transpose": transpose, "diagonal": diagonal,
                             "eye": eye, "null_pass_counts": cohort_passes})

            if width == 5 and origin in (0, 1):
                for (name, starts), transpose in product((("allA", ALL_A), ("eastA-westB", EAST_WEST)),
                                                         (False, True)):
                    score = diagonals(eye_blocks, starts, transpose, audit=True)
                    arms = {}
                    for arm, cohort in nulls.items():
                        scores = [diagonals(blocks, starts, transpose, audit=False) for blocks in cohort]
                        arms[arm] = {
                            law: {
                                key: [min(row[law][key] for row in scores), max(row[law][key] for row in scores)]
                                for key in ("shared", "independent")
                            }
                            for law in ("bijective", "affine")
                        }
                        for draw, score_row in enumerate(scores):
                            for law, values in score_row.items():
                                diagonals_by_draw[arm][draw][law][0] += values["shared"]
                                diagonals_by_draw[arm][draw][law][1] += values["independent"]
                    widened.append({"origin": origin, "schedule": name, "transpose": transpose,
                                    "eye": score, "null_count_ranges": arms})
                    print(f"Width-five origin {origin}, {name}, transpose={transpose}: {score}", flush=True)

            screen.centered_plain.cache_clear()
            screen.quotient_coordinates.cache_clear()

    assert len(rows) == 330 and len(widened) == 8
    receipt = {"script_seconds": time.monotonic() - start,
               "regenerate": "python3 -B scripts/work/W300/mean_bijection.py",
               "finite_checks": 160, "basis_checks": basis,
               "singular_quotients": singular, "bilingual_packets": positives,
               "original_menu": rows, "all_diagonals": widened,
               "original_null_totals": passing_by_draw, "all_diagonal_null_totals": diagonals_by_draw}
    target = RESULTS / "bijections.json"
    target.write_text(json.dumps(receipt, ensure_ascii=False, separators=(",", ":")) + "\n", encoding="utf-8")
    print(f"Bijection screens finished in {receipt['script_seconds']:.2f}s.", flush=True)


if __name__ == "__main__":
    main()
