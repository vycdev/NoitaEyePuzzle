"""Count aliases of hypothetical double-pass break profiles at W159 lengths."""

from collections import Counter
from hashlib import sha256
from itertools import combinations, permutations, product
from math import factorial, prod
import signal
from time import perf_counter

import replay
from trial import ARMS, KEYWORDS, NOTE, PACKET_LENGTHS, ROOT, menu
from rank_transfer import arithmetic_maps, pin, write


PROTOCOL_HEADER = "### Follow-up 3 as fixed before running\n"
RESULT = ROOT / "results/work/W159/break_aliases.json"
LENGTHS = tuple(sorted(PACKET_LENGTHS, reverse=True))


def binary_break_tape(forward, stride):
    # One at a nonbreak's left rank. Append zero at the last rank for segment parsing.
    if not forward:
        return b""
    return bytes(b - a == stride for a, b in zip(forward, forward[1:])) + b"\x00"


def height_profile(n, order):
    full, remainder = divmod(n, len(order))
    return tuple(full + (column < remainder) for column in order)


def intermediate_marks(heights):
    width = len(heights)
    return b"".join(bytes([1]) * max(0, height - width) + bytes(min(width, height))
                    for height in heights)


def second_segments(n, heights):
    marks = intermediate_marks(heights)
    width = len(heights)
    return [marks[column:n:width] for column in range(width)]


def symbolic_profile(n, orders):
    first, second = orders
    segments = second_segments(n, height_profile(n, first))
    return b"".join(segments[column] for column in second)


def candidate_second_orders(n, width, target):
    full, remainder = divmod(n, width)
    result = set()

    def match(offset, remaining, chosen, segments):
        if not remaining:
            assert offset == n
            result.add(chosen)
            return
        for column in remaining:
            segment = segments[column]
            if target.startswith(segment, offset):
                match(offset + len(segment), remaining - {column}, chosen + (column,), segments)

    for selected in combinations(range(width), remainder):
        heights = tuple(full + (i in selected) for i in range(width))
        match(0, set(range(width)), (), second_segments(n, heights))
    return result


def recover_heights(n, second, target):
    width = len(second)
    assert n > width**2
    marks = replay.grid_inverse(target, (second,))
    full, remainder = divmod(n, width)
    start = 0
    heights = []
    while start < n and len(heights) < width:
        after = start
        while after < n and marks[after]:
            after += 1
        height = width + after - start
        if height not in (full, full + 1):
            return None
        heights.append(height)
        start += height
    if start != n or len(heights) != width or heights.count(full + 1) != remainder:
        return None
    segments = second_segments(n, heights)
    if b"".join(segments[column] for column in second) != target:
        return None
    return heights


def first_orders_summary(second, informative):
    width = len(second)
    by_length = []
    for n, target in informative:
        heights = recover_heights(n, second, target)
        if heights is None:
            return None
        full, _ = divmod(n, width)
        by_length.append(tuple(height > full for height in heights))
    needed = list(zip(*by_length))
    signatures = [tuple(column < n % width for n, _ in informative) for column in range(width)]
    groups = Counter(signatures)
    if Counter(needed) != groups:
        return None
    multiplicity = prod(factorial(count) for count in groups.values())
    reused = [signatures[column] for column in second] == needed
    reversed_order = [signatures[column] for column in second[::-1]] == needed
    return multiplicity, reused, reversed_order


def sieve(anchor, width, informative):
    length, observed = anchor
    candidates = candidate_second_orders(length, width, observed)
    matched = {}
    for second in sorted(candidates):
        summary = first_orders_summary(second, informative)
        if summary is not None:
            matched[second] = summary
    return matched, len(candidates)


def exhaustive_small(width, targets):
    orders = list(permutations(range(width)))
    ranks = {n: {order: arithmetic_maps(n, (order,))[0] for order in orders} for n in LENGTHS}
    found = {name: {} for name in targets}
    for first, second in product(orders, repeat=2):
        remaining = list(targets)
        for index, n in enumerate(LENGTHS):
            first_ranks = ranks[n][first]
            forward = [first_ranks[rank] for rank in ranks[n][second]]
            binary = binary_break_tape(forward, width**2)
            remaining = [name for name in remaining if targets[name][index] == binary]
            if not remaining:
                break
        for name in remaining:
            counts = found[name].setdefault(second, [0, False, False])
            counts[0] += 1
            counts[1] |= first == second
            counts[2] |= first == second[::-1]
    return {name: {order: tuple(counts) for order, counts in second_orders.items()}
            for name, second_orders in found.items()}


def tiny_controls():
    checks = Counter()
    for width in (2, 3, 4):
        orders = list(permutations(range(width)))
        for n in range(width**2 + 3):
            for chosen in product(orders, repeat=2):
                symbolic = symbolic_profile(n, chosen)
                assert sum(symbolic) == max(0, n - width**2)
                raw, _ = arithmetic_maps(n, chosen)
                assert symbolic == binary_break_tape(raw, width**2)
                physical = replay.grid_encode(range(n), chosen)
                assert raw == physical
                if n > width**2:
                    assert recover_heights(n, chosen[1], symbolic) == list(height_profile(n, chosen[0]))
                checks[width] += 1
    return dict(checks)


def grade_titles():
    relevant = {name.removesuffix("/occurrence"): passes for name, passes, tag in menu()
                if tag == "occurrence" and name.split("/")[1] in (ARMS[0], ARMS[1], ARMS[3])}
    results = {}
    for keyword in KEYWORDS:
        width = len(keyword)
        families = {name: passes for name, passes in relevant.items() if name.split("/")[0] == keyword}
        targets = {name: [symbolic_profile(n, passes) for n in LENGTHS]
                   for name, passes in families.items()}
        exhaustive = exhaustive_small(width, targets) if width in (4, 5) else None
        for name, passes in families.items():
            target = targets[name]
            for n, binary in zip(LENGTHS, target):
                assert binary == binary_break_tape(replay.grid_encode(range(n), passes), width**2)
            informative = [(n, binary) for n, binary in zip(LENGTHS, target) if n > width**2]
            counts = {"nonbreaks_by_length": {n: sum(binary) for n, binary in zip(LENGTHS, target)}}
            if not informative:
                assert all(not any(binary) for binary in target)
                counts.update({"all_pairs": factorial(width)**2, "matching_second_orders": factorial(width),
                               "given_title_second": factorial(width), "reused": factorial(width),
                               "reversed": factorial(width), "enumeration": "all-break identity"})
            else:
                matched, first_anchor_candidates = sieve(informative[0], width, informative)
                assert passes[1] in matched
                if exhaustive is not None:
                    assert matched == exhaustive[name]
                counts.update({"all_pairs": sum(row[0] for row in matched.values()),
                               "matching_second_orders": len(matched),
                               "given_title_second": matched[passes[1]][0],
                               "reused": sum(row[1] for row in matched.values()),
                               "reversed": sum(row[2] for row in matched.values()),
                               "anchor_candidate_counts": {informative[0][0]: first_anchor_candidates},
                               "surviving_second_orders": [[order, *row] for order, row in matched.items()]})
                if width == 10:
                    independent, second_anchor_candidates = sieve(informative[1], width, informative)
                    assert independent == matched
                    counts["anchor_candidate_counts"][informative[1][0]] = second_anchor_candidates
            results[name] = counts
    return results


def main():
    signal.alarm(120)
    started = perf_counter()
    note = NOTE.read_text(encoding="utf-8")
    protocol = note.split(PROTOCOL_HEADER, 1)[1].split("\n### ", 1)[0].split("\n## ", 1)[0].strip()
    tiny = tiny_controls()
    titles = grade_titles()
    write(RESULT, {"protocol_sha256": sha256(protocol.encode("utf-8")).hexdigest(),
                   "implementation": pin(ROOT / "scripts/work/W159/break_aliases.py"),
                   "tiny": tiny, "lengths": LENGTHS, "titles": titles})
    print({"tiny": tiny, "all_pairs": {name: item["all_pairs"] for name, item in titles.items()},
           "seconds": round(perf_counter() - started, 6)})
    signal.alarm(0)


if __name__ == "__main__":
    main()
