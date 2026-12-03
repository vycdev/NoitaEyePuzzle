#!/usr/bin/env python3
"""Check the exact range of transport counts guaranteed by short runs."""

from collections import Counter
import json

from experiment import CAPACITY, RESULTS, SCRATCH, cardinality, read_json, timed_phase, write_json
from spacing import routes_for_mask
from transport import A, B, Transports, bank_domains, mask_boundaries, replay_domains, replay_support


def max_run(mask, width):
    boundaries = (-1, *mask, width)
    return max(right - left - 1 for left, right in zip(boundaries, boundaries[1:]))


def certified_tables(menu, incoming, run_limit):
    """Sufficient Hall bounds from run lengths, with both J moves reserved.

    Each destination bank can have at most its run's ordinary parity count
    pinned among the remaining cards. A row can have one extra pin from the
    preceding separator, where the parity determines its bank. The largest
    row occurs at an even-length run, or at a neighboring odd length.
    """
    destination = ((run_limit + 1) // 2, run_limit // 2)
    origin = (destination[0], destination[1] + 1)
    origin = (max(origin), max(origin))
    admitted = 0
    for bit, (aa, ab, ba, bb, _, _) in zip(menu.indices[incoming], menu.tables[incoming]):
        cells = ((aa, ab), (ba, bb))
        row = tuple(map(sum, cells))
        column = (aa + ba, ab + bb)
        if any(origin[i] > row[i] or destination[i] > column[i] for i in range(2)):
            continue
        if any(cells[i][j] < min(origin[i], destination[j]) for i in range(2) for j in range(2)):
            continue
        if any(sum(row) - cells[i][j] < origin[1 - i] + destination[1 - j]
               for i in range(2) for j in range(2)):
            continue
        admitted |= bit
    return admitted


def report_tables(menu, limit):
    report = {}
    for incoming, name in ((A, "A"), (B, "B")):
        allowed = certified_tables(menu, incoming, limit)
        entries = [table[0] for bit, table in zip(menu.indices[incoming], menu.tables[incoming])
                   if allowed & bit]
        assert entries and entries == list(range(entries[0], entries[-1] + 1))
        report[name] = dict(AA=entries, count=len(entries))
    return report


def saturation_witness(menu):
    # At boundary 42 the left run has odd length 41. Its odd reads and
    # the previous J card occupy A just before the separator. Its even
    # reads occupy B. Make one of these sets the right run's 21 A reads.
    left = list(range(2, 43))
    forced_a = [0, *left[1::2]]
    forced_b = left[::2]
    remote_b = list(range(43, 63))
    bodies = [
        [0, *left, 1, *(item for pair in zip(forced[:-1], remote_b) for item in pair), forced[-1]]
        for forced in (forced_a, forced_b)
    ]
    mask = (0, 42)
    assert all(len(body) == 84 and max_run(mask, len(body)) == 41 for body in bodies)
    assert routes_for_mask(bodies, [mask, mask], menu.capacity) == 3
    supports = []
    checks = Counter()
    for index, body in enumerate(bodies):
        common = menu.all_bits
        boundary_records = []
        for left_start, separator, right_end in mask_boundaries(body, mask):
            before, after = bank_domains(body, left_start, separator, right_end, menu.cards)
            independent = replay_domains(body, left_start, separator, right_end, menu.cards)
            assert (before, after) == independent
            bitset = menu.hall_support(before, after)
            duplicate = replay_support(menu, *independent)
            assert bitset == duplicate
            boundary_records.append(dict(separator=separator, supported=hex(bitset)))
            if separator == 42:
                origin = (A, B)[index]
                forced_count = sum(a == origin and b == A for a, b in zip(before, after))
                assert forced_count == 21
                assert all(not bitset & bit or table[(0, 2)[index]] >= 21
                           for route in (A, B)
                           for bit, table in zip(menu.indices[route], menu.tables[route]))
                for bit_number in range(2 * menu.capacity):
                    if not duplicate & (1 << bit_number):
                        checks[bit_number] += 1
            common &= bitset
        assert common
        supports.append(dict(body=body, mask=mask, common=hex(common), boundaries=boundary_records))
    assert not int(supports[0]["common"], 16) & int(supports[1]["common"], 16)
    assert len(checks) == 2 * menu.capacity
    return dict(bodies=supports, route_bits=3, matrix_contradictions_replayed=len(checks))


def main():
    menu = Transports(CAPACITY)
    table_range = {limit: report_tables(menu, limit) for limit in (20, 23, 40)}
    assert table_range[40]["A"]["AA"] == [20] and table_range[40]["B"]["AA"] == [21]
    assert all(table_range[20][route]["count"] == 21 for route in "AB")
    assert all(table_range[23][route]["count"] == 18 for route in "AB")
    input_packets = read_json(SCRATCH / "packets.json")
    scores = read_json(SCRATCH / "scores.json")
    counts = Counter()
    for packet, score in zip(input_packets, scores):
        assert packet["id"] == score["id"]
        for masks, row in zip(packet["candidates"], score["candidates"]):
            largest_run = max(max_run(mask, len(body)) for mask, body in zip(masks, packet["bodies"]))
            counts["candidate_masks"] += 1
            counts["largest_run_seen"] = max(counts["largest_run_seen"], largest_run)
            limit = 20 if packet["id"].startswith("EN") else 23
            for label, bound in (("general", 40), ("edition", limit)):
                if largest_run > bound:
                    counts[label + "_outside_scope"] += 1
                    continue
                counts[label + "_checked"] += 1
                for route, bank in enumerate((A, B)):
                    if row["baseline"] & (1 << route):
                        expected = certified_tables(menu, bank, bound)
                        assert cardinality(expected) > 0
                        assert int(row["common"], 16) & expected == expected
                        counts[label + "_supported_matrices_confirmed"] += cardinality(expected)
    result = dict(guaranteed_ranges=table_range, scores_checked=counts, sharp_witness=saturation_witness(menu))
    write_json(RESULTS / "short_runs.json", result)
    print(json.dumps({"scores_checked": counts, "guaranteed_ranges": table_range}), flush=True)


if __name__ == "__main__":
    with timed_phase("short_runs"):
        main()
