"""Screen displaced or separated words under three relaxed W364 models."""

import json
import random
from bisect import bisect_right
from collections import Counter, defaultdict
from time import perf_counter

from replay import SLOTS, physical_bodies
from screen import CAP, LENGTHS, MARKER, MODULUS, NULL_COUNT, ORDER, OUT, ROUNDS
from screen import SEED, TARGET, WIDTH, no_doubles, read_eye_bodies, suffix_shuffle
from work.W306.sampling import euler_reorder


ARMS = ("word_chart", "affine_within_word", "shared_slot_offsets")
PAYLOAD_COUNTS = (955, 523)
DRAW_PER_ARM = 12
PROTECTED = 24


def has_partition(word):
    return word[1] == word[6] and word[2] == word[7] and len(set(word)) == 6


def residues(word):
    return ((word[6] - word[1]) % MODULUS, (word[7] - word[2]) % MODULUS)


def affine_compatible(word, difference):
    e_step, d_step = difference
    if e_step != d_step:
        return False
    slope = (50 * e_step) % MODULUS
    return has_partition(tuple((rank - slope * slot) % MODULUS
                               for slot, rank in enumerate(word)))


def groups_for_body(body):
    plain, affine, shifted = [], [], defaultdict(list)
    for start in range(1, len(body) - WIDTH + 1):
        word = body[start:start + WIDTH]
        difference = residues(word)
        if has_partition(word):
            plain.append(start)
        if affine_compatible(word, difference):
            affine.append(start)
        shifted[difference].append(start)
    return ({None: plain}, {None: affine}, shifted)


def disjoint_starts(starts):
    chosen = []
    after = 1
    for start in starts:
        if start >= after:
            chosen.append(start)
            after = start + WIDTH
            if len(chosen) == ROUNDS:
                break
    return chosen


def contiguous_length(starts):
    available = set(starts)
    longest = 0
    for start in starts:
        if start - WIDTH in available:
            continue
        length = 1
        while length < ROUNDS and start + length * WIDTH in available:
            length += 1
        longest = max(longest, length)
    return longest


def summarize_groups(groups):
    winner, winning_difference, sequential = [], None, 0
    for difference, starts in groups.items():
        selected = disjoint_starts(starts)
        if len(selected) > len(winner):
            winning_difference, winner = difference, selected
        sequential = max(sequential, contiguous_length(starts))
    return {"gapped": len(winner), "contiguous": sequential, "starts": winner,
            "signature": winning_difference}


def scan(packet):
    panels = [tuple(summarize_groups(groups) for groups in groups_for_body(body)) for body in packet]
    qualifiers = [sum(panel[arm]["gapped"] == ROUNDS for panel in panels)
                  for arm in range(len(ARMS))]
    return panels, qualifiers


def equals_by_pairs(candidate):
    """Direct pair test independent of the six-distinct counting shortcut."""
    for i, rank in enumerate(candidate):
        for j in range(i):
            if (rank == candidate[j]) != (SLOTS[i] == SLOTS[j]):
                return False
    return True


def shared_offsets_witness(words):
    """Construct an exact certificate for the selected repeat-residue group."""
    first = words[0]
    chosen = []
    for slot in range(6):
        forbidden = {(word[slot] - word[j] + old) % MODULUS
                     for word in words for j, old in enumerate(chosen)}
        assert len(forbidden) <= slot * len(words) < MODULUS
        chosen.append(next(x for x in range(MODULUS) if x not in forbidden))
    for high, low in ((6, 1), (7, 2)):
        chosen.append((chosen[low] + first[high] - first[low]) % MODULUS)
    assert all(equals_by_pairs(tuple((rank - offset) % MODULUS
                                     for rank, offset in zip(word, chosen))) for word in words)
    return chosen


def interval_dp(starts):
    optimum = [0]
    run_length = {}
    for i, start in enumerate(starts):
        before = bisect_right(starts, start - 8, 0, i)
        optimum.append(max(optimum[-1], 1 + optimum[before]))
        run_length[start] = 1 + run_length.get(start - 8, 0)
    return (min(7, optimum[-1]), min(7, max(run_length.values(), default=0)))


def independent_panel(body, rows):
    plain, affine, shared = [], [], defaultdict(list)
    for end in range(9, len(body) + 1):
        start = end - 8
        word = body[start:end]
        if equals_by_pairs(word):
            plain.append(start)
        # Try all would-be offsets directly and derive a unique legal slope by counting.
        slopes = [step for step in range(83)
                  if equals_by_pairs(tuple((value + step * j) % 83
                                           for j, value in enumerate(word)))]
        assert len(slopes) <= 1
        if slopes:
            affine.append(start)
        # Two directed pair differences, evaluated in the opposite direction.
        backward = ((word[1] - word[6]) % 83, (word[2] - word[7]) % 83)
        shared[backward].append(start)
    options = ([plain], [affine], list(shared.values()))
    for row, groups in zip(rows, options):
        pair_counts = [interval_dp(g) for g in groups]
        assert (row["gapped"], row["contiguous"]) == (
            max(n for n, _ in pair_counts), max(n for _, n in pair_counts)
        )
    starts = rows[2]["starts"]
    return shared_offsets_witness([body[start:start + 8] for start in starts])


def verify_packet(packet, rows):
    return [independent_panel(body, panel) for body, panel in zip(packet, rows)]


def filler(n, rng, previous):
    values = []
    for _ in range(n):
        rank = rng.randrange(MODULUS - 1)
        rank += rank >= previous
        values.append(rank)
        previous = rank
    return values


def plant_panel(length, rng, arm):
    for draw in range(1, CAP + 1):
        start = rng.randrange(1, length - ROUNDS * WIDTH + 1)
        shifts = [0] * WIDTH
        slopes = [0] * ROUNDS
        if arm == 1:
            slopes = rng.sample(range(MODULUS), ROUNDS)
        if arm == 2:
            shifts = [rng.randrange(MODULUS) for _ in range(WIDTH)]
            steps = residues(shifts)
            if steps[0] == steps[1]:
                continue
        grid = []
        for slope in slopes:
            chart = rng.sample(range(MODULUS), len(set(SLOTS)))
            grid.extend((chart[letter] + shifts[j] + slope * j) % MODULUS
                        for j, letter in enumerate(SLOTS))
        carrier = [MARKER, *filler(start - 1, rng, MARKER), *grid,
                   *filler(length - start - len(grid), rng, grid[-1])]
        if not no_doubles(carrier):
            continue
        last_start = start + (ROUNDS - 1) * WIDTH
        last_d = last_start + 7
        for slot in (0, 3, 4, 5):
            other = last_start + slot
            if carrier[other] == carrier[last_d]:
                continue
            decoy = carrier.copy()
            decoy[other], decoy[last_d] = decoy[last_d], decoy[other]
            if no_doubles(decoy):
                return carrier, decoy, start, draw
    raise RuntimeError("Follow-up carrier draw cap")


def anchored_counts(bodies, starts):
    results = [0, 0, 0]
    for body, first in zip(bodies, starts):
        words = [body[start:start + WIDTH]
                 for start in range(first, first + ROUNDS * WIDTH, WIDTH)]
        differences = [residues(word) for word in words]
        results[0] += all(has_partition(word) for word in words)
        results[1] += all(affine_compatible(word, step) for word, step in zip(words, differences))
        results[2] += len(set(differences)) == 1
    return results


def controls():
    rng = random.Random(SEED + 100)
    rows = []
    for arm in range(len(ARMS)):
        for _ in range(DRAW_PER_ARM):
            exact, decoy, starts, draws = zip(*(plant_panel(n, rng, arm) for n in LENGTHS))
            assert all(a[0] == b[0] == MARKER and Counter(a) == Counter(b)
                       for a, b in zip(exact, decoy))
            exact_anchored = anchored_counts(exact, starts)
            decoy_anchored = anchored_counts(decoy, starts)
            if arm in (1, 2):
                assert exact_anchored[3 - arm] == 0
            exact_rows, exact_full = scan(exact)
            decoy_rows, decoy_full = scan(decoy)
            verify_packet(exact, exact_rows)
            verify_packet(decoy, decoy_rows)
            rows.append({"arm": ARMS[arm], "draws": draws, "known_starts": starts,
                         "anchored_positive": exact_anchored, "anchored_negative": decoy_anchored,
                         "unanchored_positive": exact_full, "unanchored_negative": decoy_full,
                         "positive_call": exact_anchored[arm] >= TARGET,
                         "negative_call": decoy_anchored[arm] >= TARGET})
    return rows


def null_rows(bodies, kind):
    seeds = random.Random(SEED if kind == "histogram" else SEED + 200)
    for replicate in range(NULL_COUNT):
        seed = seeds.getrandbits(64)
        if kind == "histogram":
            packet, _ = suffix_shuffle(bodies, seed)
        else:
            rng = random.Random(seed)
            packet = [euler_reorder(body, rng, protected=PROTECTED - 1) for body in bodies]
            for body, original in zip(packet, bodies):
                assert body[:PROTECTED] == original[:PROTECTED] and body[-1] == original[-1]
                assert Counter(zip(body, body[1:])) == Counter(zip(original, original[1:]))
        assert [Counter(body) for body in packet] == [Counter(body) for body in bodies]
        assert all(body[0] == MARKER and no_doubles(body) for body in packet)
        rows, calls = scan(packet)
        if replicate in (0, NULL_COUNT - 1):
            verify_packet(packet, rows)
        yield {"seed": seed, "calls": calls,
               "changed_cells": sum(a != b for body, original in zip(packet, bodies)
                                    for a, b in zip(body, original))}


def main():
    start = perf_counter()
    control_rows = controls()
    control_time = perf_counter() - start
    bodies = physical_bodies()
    assert bodies == read_eye_bodies()
    observed_windows = sum(len(body) - 8 for body in bodies)
    observed_grid_starts = sum(len(body) - 56 for body in bodies)
    assert PAYLOAD_COUNTS == (observed_windows, observed_grid_starts)
    labels = sorted({glyph for body in bodies for glyph in body})
    assert labels == list(range(MODULUS))
    start = perf_counter()
    eye, calls = scan(bodies)
    verified = len(verify_packet(bodies, eye))
    nulls = {kind: list(null_rows(bodies, kind)) for kind in ("histogram", "euler")}
    tail_counts = {kind: 1 + sum(max(row["calls"]) >= max(calls) for row in samples)
                   for kind, samples in nulls.items()}
    positives = {arm: sum(row["positive_call"] for row in control_rows if row["arm"] == arm)
                 for arm in ARMS}
    negatives = {arm: sum(row["negative_call"] for row in control_rows if row["arm"] == arm)
                 for arm in ARMS}
    if min(positives.values()) < 10 or max(negatives.values()) > 1:
        verdict = "UNCLEAR"
    elif max(calls) < TARGET:
        verdict = "NOTHING"
    else:
        verdict = "SIGNAL" if max(tail_counts.values()) / (NULL_COUNT + 1) <= .05 else "UNCLEAR"
    receipt = {
        "arms": ARMS, "order": ORDER, "eight_cell_windows": observed_windows,
        "contiguous_grid_starts": observed_grid_starts, "eye": eye,
        "eye_calls": calls, "eye_certified_shared_offset_witnesses": verified,
        "control_rows": control_rows, "positive_calls": positives, "negative_calls": negatives,
        "controls_seconds": control_time, "nulls": nulls, "tail_count_inclusive": tail_counts,
        "eye_and_null_seconds": perf_counter() - start, "verdict": verdict,
    }
    (OUT / "placement.json").write_text(json.dumps(receipt, indent=2) + "\n", encoding="utf-8")
    print({"eye_calls": calls, "positive_calls": positives, "negative_calls": negatives,
           "tail_count_inclusive": tail_counts, "verdict": verdict})


if __name__ == "__main__":
    main()
