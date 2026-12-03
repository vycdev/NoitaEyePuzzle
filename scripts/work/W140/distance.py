"""Reset-membership distance from two forced ordinary runs, with no reset output."""

from collections import Counter
from itertools import combinations, product
import random
import signal
from time import perf_counter, process_time

import replay
from trial import (
    ALPHABET, CSV_PATH, J, JSON_PATH, MENU, NOTE, NULL_SEED, ORDINARY, PLANT_PHRASES,
    RESULTS, WIDTH, WIDTHS, no_doubles, utc, write_json,
)


CPU_LIMIT = 180


def cardinality(mask):
    return bin(mask).count("1")


def prefix_banks(bodies, separator):
    seen = [0, 0]
    tails = {}
    for body in bodies:
        for index, glyph in enumerate(body):
            if glyph == separator:
                prefix = tuple(body[:index + 1])
                tails.setdefault(prefix, []).append(body[index + 1:])
                break
            seen[index % 2] |= 1 << glyph
    return seen, tails


def distance(required, references, width):
    a, b, j = required
    if a & b or (a | b) & j:
        return None
    margins = (width, width, 1)
    remaining = [capacity - cardinality(mask) for capacity, mask in zip(margins, required)]
    if min(remaining) < 0:
        return None
    unassigned = ~(a | b | j)
    return tuple(
        sum(cardinality(assigned & ~origin) for assigned, origin in zip(required, reference))
        + sum(max(0, free - cardinality(origin & unassigned))
              for free, origin in zip(remaining, reference))
        for reference in references
    )


def combine(left, right, operation):
    if left is None:
        return right
    return tuple(operation(x, y) for x, y in zip(left, right))


def second_run(tails, t, j, prior, references, width):
    before_a, before_b = prior[t % 2], prior[1 - t % 2]
    best = None
    for a in range(2 * width + 1):
        a_bit = 1 << a
        if a_bit & (j | before_b):
            continue
        (after_a, after_b), _ = prefix_banks(tails, a)
        if after_a & (j | after_b) or before_a & after_b:
            continue
        after_b &= ~j
        for b in range(2 * width + 1):
            b_bit = 1 << b
            if b_bit & (j | a_bit | before_a | after_b):
                continue
            need_a = before_a | a_bit | (after_a & ~b_bit)
            need_b = before_b | b_bit | after_b
            required = (need_a, need_b, j) if t % 2 == 0 else (need_b, need_a, j)
            value = distance(required, references, width)
            if value is not None:
                best = combine(best, value, min)
    return best


def projected(bodies, j, references, width):
    seen, groups = prefix_banks(bodies, j)
    j_bit = 1 << j
    first = distance((*seen, j_bit), references, width)
    if first is None:
        return None, None
    weakest = first
    for prefix, tails in groups.items():
        value = second_run(tails, len(prefix) - 1, j_bit, seen, references, width)
        if value is None:
            return first, None
        weakest = combine(weakest, value, max)
    return first, weakest


def independent_prefix(bodies, j):
    forced = {}
    groups = {}
    for row in bodies:
        i = row.index(j) if j in row else len(row)
        for clock, card in enumerate(row[:i]):
            side = clock % 2
            if card in forced and forced[card] != side:
                return None, {}
            forced[card] = side
        if i < len(row):
            groups.setdefault(tuple(row[:i]), []).append(row[i + 1:])
    forced[j] = 2
    return forced, groups


def independent_cost(forced, references, width):
    used = Counter(forced.values())
    capacities = (width, width, 1)
    free = [size - used[category] for category, size in enumerate(capacities)]
    if min(free) < 0:
        return None
    costs = []
    for origin in references:
        can_keep = sum(origin[card] == side for card, side in forced.items())
        free_origins = Counter(side for card, side in enumerate(origin) if card not in forced)
        can_keep += sum(min(free[side], free_origins[side]) for side in range(3))
        costs.append(len(origin) - can_keep)
    return tuple(costs)


def independent_group(tails, phase, j, forced, references, width):
    best = None
    for a in range(2 * width + 1):
        if a == j:
            continue
        aft = {}
        conflict = False
        for row in tails:
            i = row.index(a) if a in row else len(row)
            for clock, card in enumerate(row[:i]):
                side = clock % 2
                if card in aft and aft[card] != side:
                    conflict = True
                    break
                aft[card] = side
            if conflict:
                break
        if conflict or aft.get(j, 1) != 1:
            continue
        for b in range(2 * width + 1):
            if b in (j, a) or aft.get(b, 0) != 0:
                continue
            before = {card: (side + phase) % 2 for card, side in aft.items()
                      if card not in (j, b)}
            before[a], before[b] = phase, 1 - phase
            if any(card in forced and forced[card] != side for card, side in before.items()):
                continue
            value = independent_cost({**forced, **before}, references, width)
            if value is not None:
                best = combine(best, value, min)
    return best


def independent(bodies, j, references, width):
    forced, groups = independent_prefix(bodies, j)
    if forced is None:
        return None, None
    first = independent_cost(forced, references, width)
    if first is None:
        return None, None
    weakest = first
    for prefix, tails in groups.items():
        value = independent_group(tails, len(prefix) % 2, j, forced, references, width)
        if value is None:
            return first, None
        weakest = combine(weakest, value, max)
    return first, weakest


def reference_partitions(width):
    count = 2 * width + 1
    normal = [0] * width + [1] * width + [2]
    reversed_banks = [1] * width + [0] * width + [2]
    categories = (normal, reversed_banks)
    masks = tuple(
        tuple(sum(1 << card for card, side in enumerate(reference) if side == category)
              for category in range(3))
        for reference in categories
    )
    assert 1 << (count - 1) == masks[0][2]
    return masks, categories


def brute_ordinary(glyphs, a, b, j):
    for glyph in glyphs:
        if glyph == j:
            return a, b
        if glyph not in a:
            return None
        a, b = b, a
    return a, b


def brute(bodies, j, references):
    cards = set(range(5)) - {j}
    first, minima = None, {}
    for initial_a in combinations(cards, 2):
        a = set(initial_a)
        b = cards - a
        if not all(brute_ordinary(body, a, b, j) for body in bodies):
            continue
        actual = [0 if card in a else 1 if card in b else 2 for card in range(5)]
        cost = tuple(sum(left != right for left, right in zip(actual, ref)) for ref in references)
        first = combine(first, cost, min)
        groups = {}
        for body in bodies:
            if j in body:
                cut = body.index(j)
                groups.setdefault(tuple(body[:cut + 1]), []).append(body[cut + 1:])
        for head, tails in groups.items():
            minima.setdefault(head, None)
            at_a, at_b = brute_ordinary(head, a, b, j)
            for from_a, from_b in product(at_a, at_b):
                next_a = at_a - {from_a} | {from_b}
                next_b = at_b - {from_b} | {j}
                if all(brute_ordinary(tail, next_a, next_b, from_a) for tail in tails):
                    minima[head] = combine(minima[head], cost, min)
    bound = first
    for value in minima.values():
        if value is None:
            return first, None
        bound = combine(bound, value, max)
    return first, bound


def tiny_controls():
    bit_refs, references = reference_partitions(2)
    single = [(body,) for length in range(1, 6) for body in product(range(5), repeat=length)]
    rng = random.Random(NULL_SEED)
    multiple = [
        tuple(tuple(rng.randrange(5) for clock in range(rng.randint(1, 9)))
              for body in range(rng.randint(2, 4)))
        for _ in range(450)
    ]
    for packet in single + multiple:
        for j in range(5):
            exact = brute(packet, j, references)
            assert projected(packet, j, bit_refs, 2) == exact
            assert independent(packet, j, references, 2) == exact
    return {
        "single_bodies": len(single), "multi_body_packets": len(multiple),
        "candidate_j_cases": 5 * (len(single) + len(multiple)), "seed": NULL_SEED,
    }


def full_controls(bit_refs, references):
    rng = random.Random(NULL_SEED)
    chart = list(range(J + 1))
    summary = []
    for mode_name, prefix in (
        ("initial", lambda _: " "),
        ("shared_delayed", lambda _: "KOLME "),
        ("different_histories", lambda index: ORDINARY[index] * (1 + index % 4) + " "),
    ):
        for swaps in range(3):
            actual_costs, first_bounds, second_bounds = [], [], []
            bodies = []
            for index, (width, phrase) in enumerate(zip(WIDTHS, PLANT_PHRASES)):
                text = prefix(index) + phrase * (width // len(phrase) + 1)
                bodies.append(text[:width])
            for keyword, h in MENU:
                deck = replay.reset(keyword, ALPHABET, chart)
                slots = rng.sample(range(WIDTH), 2)
                if swaps > 0:
                    deck[slots[0]], deck[J] = deck[J], deck[slots[0]]
                if swaps > 1:
                    remote = rng.randrange(WIDTH, J)
                    deck[slots[1]], deck[remote] = deck[remote], deck[slots[1]]
                packet = [replay.encode(text, deck, ORDINARY, h)[0] for text in bodies]
                assert all(no_doubles(row) for row in packet)
                membership = {card: min(site // WIDTH, 2) for site, card in enumerate(deck)}
                actual = tuple(sum(membership[card] != side for card, side in enumerate(ref))
                               for ref in references)
                first, second = projected(packet, deck[J], bit_refs, WIDTH)
                assert (first, second) == independent(packet, deck[J], references, WIDTH)
                assert first is not None and second is not None
                assert all(low <= middle <= high for low, middle, high in zip(first, second, actual))
                assert actual[0] == 2 * swaps
                actual_costs.append(actual[0])
                first_bounds.append(first[0])
                second_bounds.append(second[0])
            summary.append({
                "first_separator": mode_name, "swaps": swaps, "packets": len(MENU),
                "real_costs": actual_costs, "first_run_bounds": first_bounds,
                "two_run_bounds": second_bounds,
            })
    return summary


def profiles(values):
    result = {"infeasible": sum(cost is None for cost in values)}
    for orientation in (0, 1):
        finite = [cost[orientation] for cost in values if cost is not None]
        result["normal" if orientation == 0 else "bank_swapped"] = {
            "minimum": min(finite, default=None), "cost_histogram": dict(Counter(finite)),
        }
    return result


def eye_certificate(bit_refs, references):
    csv_raw, physical = replay.read_physical(CSV_PATH, JSON_PATH)
    chart = tuple(sorted(set().union(*(row[1:] for row in csv_raw))))
    rank = {glyph: index for index, glyph in enumerate(chart)}
    result = []
    for offset in (0, 1):
        bodies = [tuple(rank[glyph] for glyph in raw[1 + offset:]) for raw in csv_raw]
        alternate = [tuple(chart.index(glyph) for glyph in raw[1 + offset:]) for raw in physical]
        first, second = [], []
        for j in range(J + 1):
            low, high = projected(bodies, j, bit_refs, WIDTH)
            assert (low, high) == independent(alternate, j, references, WIDTH), (offset, j)
            first.append(low)
            second.append(high)
        result.append({
            "body_offset": offset, "opening_j_categories": J + 1,
            "first_run": profiles(first), "first_two_runs": profiles(second),
            "fixed_original_j_costs": [first[J], second[J]],
        })
    return result


def stop_at_cap(signum, frame):
    raise TimeoutError("W140 two-run projection reached its 180 CPU-second cap")


def main():
    assert "## Follow-up — Bound reset changes" in NOTE.read_text(encoding="utf-8")
    started = utc()
    wall, cpu = perf_counter(), process_time()
    signal.signal(signal.SIGPROF, stop_at_cap)
    signal.setitimer(signal.ITIMER_PROF, CPU_LIMIT)
    tiny = tiny_controls()
    bit_refs, references = reference_partitions(WIDTH)
    controls = full_controls(bit_refs, references)
    eyes = eye_certificate(bit_refs, references)
    signal.setitimer(signal.ITIMER_PROF, 0)
    write_json(RESULTS / "distance.json", {
        "utc_start": started, "utc_end": utc(), "wall_seconds": perf_counter() - wall,
        "cpu_seconds": process_time() - cpu, "cpu_cap": CPU_LIMIT, "tiny_controls": tiny,
        "full_controls": controls, "eyes": eyes,
    })
    for row in eyes:
        print(row)


if __name__ == "__main__":
    main()
