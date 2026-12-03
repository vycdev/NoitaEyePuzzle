"""Find and independently certify the nearest competing tag sequences."""

import itertools
import operator
import resource
import sys
from collections import Counter
from functools import partial
from time import process_time

import gate
import replay
import solver


def scan_cost(ranks, positions):
    expected = bytearray(solver.HEADS)
    cost = 0
    for i in positions:
        rank = ranks[i]
        letter = solver.LETTER_OF[rank]
        required = expected[letter]
        cost += rank != required
        expected[letter] = solver.NEXT[required]
    return cost


def deletion_masks(row):
    counts = Counter(replay.CHART[rank] for rank in row)
    return [(replay.RANKS[symbol], count, bytes(rank for rank in range(83) if replay.CHART[rank] != symbol))
            for symbol, count in counts.most_common()]


def subsequence_cost(ranks, masks, bound):
    mismatches = 0
    for block, count, delete in masks:
        occurrences = ranks.translate(None, delete)
        assert len(occurrences) == count
        matches = sum(occurrences[phase::len(block)].count(rank) for phase, rank in enumerate(block))
        mismatches += count - matches
        if mismatches > bound:
            break
    return mismatches


def bounded_subsequences(middle, layout, masks, bound):
    for row, place, mask in zip(middle, layout, masks):
        mismatches = subsequence_cost(bytes(place(row)), mask, bound)
        yield mismatches
        bound -= mismatches
        if bound < 0:
            return


def arithmetic_trials(ciphertext, width):
    orders = list(itertools.permutations(range(width)))
    maps = [[solver.inverse_map(len(row), order) for row in ciphertext] for order in orders]
    for second, second_maps in zip(orders, maps):
        middle = [bytes(row[i] for i in indices) for row, indices in zip(ciphertext, second_maps)]
        for first, first_maps in zip(orders, maps):
            yield (width, first, second), (
                scan_cost(row, positions) for row, positions in zip(middle, first_maps)
            )


def literal_trials(ciphertext, width, bounds=None):
    orders = list(itertools.permutations(range(width)))
    ranks_to_middle = [
        [operator.itemgetter(*replay.undo(range(len(row)), order)) for row in ciphertext]
        for order in orders
    ]
    masks = [deletion_masks(row) for row in ciphertext]
    bound = sum(map(len, ciphertext)) if bounds is None else bounds[width]
    for second, second_maps in zip(orders, ranks_to_middle):
        middle = [place(row) for row, place in zip(ciphertext, second_maps)]
        for first, first_maps in zip(orders, ranks_to_middle):
            yield (width, first, second), bounded_subsequences(middle, first_maps, masks, bound)


def projected(row, key):
    _, first, second = key
    ranks = replay.undo(replay.undo(row, second), first)
    return "".join(replay.CHART[i] for i in ranks)


def direct_costs(rows, key):
    return [
        sum(a != b for a, b in zip(row, replay.encode(projected(row, key), key)))
        for row in rows
    ]


def tiny_checks():
    checks = 0
    for width in (2, 3, 4):
        key = (width, tuple(reversed(range(width))), tuple(range(width)))
        rows = [bytes(replay.encode(text, key)) for text in
                ("A BB B", " ABBCBD A", "AAABBCCCCDDDDD", "     AB A  ")]
        for (one, cost), (two, independent) in zip(arithmetic_trials(rows, width), literal_trials(rows, width)):
            assert one == two
            assert list(cost) == list(independent) == direct_costs(rows, one)
            checks += len(rows)
    return checks


def scan(rows, widths, original, trials, start, bounds=None):
    result = {}
    for width in widths:
        minimum = sum(map(len, rows)) if bounds is None else bounds[width]
        ties = visited = 0
        winner = None
        for key, body_costs in trials(rows, width):
            if key == original:
                continue
            visited += 1
            if visited % 256 == 0 and process_time() - start >= solver.CPU_LIMIT:
                raise TimeoutError("Margin scan reached its CPU cap")
            cost = 0
            for body_cost in body_costs:
                cost += body_cost
                if cost > minimum:
                    break
            else:
                if cost < minimum:
                    minimum, ties, winner = cost, 0, key
                if winner is None or key < winner:
                    winner = key
                ties += 1
        per_body = direct_costs(rows, winner)
        assert sum(per_body) == minimum and ties
        result[width] = {"minimum": minimum, "ties": ties, "key": winner,
                         "ciphertext_mismatches_by_body": per_body, "keys": visited}
    return result


def swap_control(rows, original):
    body = list(rows[0])
    for a, b in itertools.combinations(range(len(body)), 2):
        if body[a] == body[b] or replay.CHART[body[a]] != replay.CHART[body[b]]:
            continue
        changed = body.copy()
        changed[a], changed[b] = changed[b], changed[a]
        if gate.no_doubles(changed):
            break
    else:
        raise RuntimeError("No admissible same-letter block swap")
    swapped = [changed] + [list(row) for row in rows[1:]]
    assert projected(changed, original) == projected(body, original)
    assert direct_costs(swapped, original) == [2] + [0] * (len(rows) - 1)
    packet = {"id": "development-tag-swap", "ciphertext": swapped}
    output, timing = gate.solve(packet)
    verification = gate.verify_packet(packet, output, gate.load(gate.SCORE))
    return {"body": 1, "positions_zero_based": [a, b], "ranks": [body[a], body[b]],
            "status": output["status"], "timing": timing, "verification": verification}


def main(stage):
    source = gate.load(gate.BULK / "development.json")
    dev = source["case"]
    original = (dev["key"][0], tuple(dev["key"][1]), tuple(dev["key"][2]))
    packet = next(packet for packet in source["packets"] if packet["id"] == dev["packet_ids"]["plant"])
    rows = [bytes(row) for row in packet["ciphertext"]]
    if stage == "compare":
        arithmetic = gate.load(gate.BULK / "margin_arithmetic.json")
        literal = gate.load(gate.BULK / "margin_literal.json")
        assert arithmetic["distances"] == literal["distances"]
        swap = swap_control(rows, original)
        qualifies = all(row["minimum"] > 2 for row in literal["distances"].values())
        qualifies &= swap["status"] == "no_legal_key" and swap["verification"]["pass"]
        gate.seal(gate.RESULT / "tag_margin.json", {
            "utc": gate.now(), "full_menu": solver.MENU, "matched": True, "separated": qualifies,
            "arithmetic": arithmetic, "literal": literal, "swap": swap,
            "initial_literal_attempt": {"cap_cpu_seconds": 180, "exit_status": 152, "outcome": "UNKNOWN"},
        })
        print("Exact independent margins and swap control:", qualifies, literal["distances"], swap["status"])
        return
    start = process_time()
    resource.setrlimit(resource.RLIMIT_CPU, (solver.CPU_LIMIT, solver.CPU_LIMIT + 1))
    tiny = tiny_checks()
    if stage == "arithmetic":
        bounds = None
        trials = arithmetic_trials
    else:
        primary = gate.load(gate.BULK / "margin_arithmetic.json")["distances"]
        bounds = {int(width): row["minimum"] for width, row in primary.items()}
        for width, info in primary.items():
            assert sum(direct_costs(rows, info["key"])) == bounds[int(width)]
        trials = partial(literal_trials, bounds=bounds)
    result = scan(rows, solver.WIDTHS, original, trials, start, bounds)
    gate.seal(gate.BULK / f"margin_{stage}.json", {
        "utc": gate.now(), "distances": result, "tiny_ciphertext_body_keys": tiny,
        "cpu_seconds": process_time() - start,
    })
    print(stage, result, flush=True)


if __name__ == "__main__":
    main(sys.argv[1])
