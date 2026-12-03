"""Count natural windows free of forced doubles under either ragged width."""

import itertools
from bisect import bisect_left
from collections import Counter

import gate
import rank_tail
import replay
import solver
import support


def tag_stream(text):
    seen = Counter()
    tape = []
    for symbol in text:
        block = replay.RANKS[symbol]
        tape.append(block[seen[symbol] % len(block)])
        seen[symbol] += 1
    return tape


def occurrence_positions(text):
    positions = {symbol: [] for symbol in replay.SYMBOLS}
    for i, symbol in enumerate(text):
        positions[symbol].append(i)
    return positions


def contacts_from_occurrences(positions, lag):
    contacts = []
    for symbol, sites in positions.items():
        number = {site: i for i, site in enumerate(sites)}
        block_width = len(replay.RANKS[symbol])
        for i, site in enumerate(sites):
            later = number.get(site + lag)
            if later is not None and (later - i) % block_width == 0:
                contacts.append(site)
    return sorted(contacts)


def prefix_from_intervals(contacts, width, body_length, count):
    lag = width * width
    delta = [0] * (count + 1)
    for left in contacts:
        lo = max(0, left + lag + 1 - body_length)
        hi = min(count - 1, left)
        if lo <= hi:
            delta[lo] += 1
            delta[hi + 1] -= 1
    active, prefix = 0, [0]
    for change in delta[:-1]:
        active += change
        prefix.append(prefix[-1] + (active == 0))
    return prefix


def prefix_from_next_contact(contacts, lag, length, count):
    prefix = [0]
    j = 0
    for start in range(count):
        j = bisect_left(contacts, start, lo=j)
        ok = j == len(contacts) or contacts[j] + lag >= start + length
        prefix.append(prefix[-1] + ok)
    return prefix


def weighted_intervals(positions, length, prefix):
    frequencies = [0] * 83
    for symbol, block in replay.RANKS.items():
        sites = positions[symbol]
        for k, rank in enumerate(block):
            emitted = 0
            for first, last in zip(sites, sites[k:]):
                lo = max(last - length + 1, emitted)
                hi = min(first + 1, len(prefix) - 1)
                if lo < hi:
                    frequencies[rank] += prefix[hi] - prefix[lo]
                    emitted = hi
    return frequencies


def weighted_sliding(text, length, weights):
    ranks = replay.RANKS
    active = {}
    frequencies = [0] * 83
    letter_counts = Counter(text[:length])
    for symbol, block in ranks.items():
        active.update((rank, 0) for rank in block[:letter_counts[symbol]])
    for offset, (removed, added) in enumerate(zip(text, text[length:]), 1):
        if removed == added:
            continue
        letter_counts[removed] -= 1
        index = letter_counts[removed]
        if index < len(ranks[removed]):
            rank = ranks[removed][index]
            frequencies[rank] += weights[offset] - weights[active.pop(rank)]
        index = letter_counts[added]
        if index < len(ranks[added]):
            active[ranks[added][index]] = offset
        letter_counts[added] += 1
    for rank, start in active.items():
        frequencies[rank] += weights[-1] - weights[start]
    return frequencies


def witness(width, text):
    lag = width * width
    tape = tag_stream(text)
    pairs = [i for i in range(len(tape) - lag) if tape[i] == tape[i + lag]]
    assert pairs
    start = pairs[0]
    orders = list(itertools.permutations(range(width)))
    for order in orders:
        first_tape = replay.forward(range(len(text)), order)
        a = first_tape.index(start)
        b = first_tape.index(start + lag)
        assert b - a == width
        # A second-pass column is always emitted as one uninterrupted list.
        column = first_tape[a % width::width]
        j = a // width
        assert column[j:j + 2] == [start, start + lag]
    return {"start_zero_based": start, "lag": lag, "equal_rank": tape[start],
            "contacts": len(pairs), "first_orders_verified": len(orders)}


def run():
    texts = gate.runes()[24:49]
    sole_third_x = rank_tail.locate()
    records = {}
    for width in solver.WIDTHS:
        lag = width * width
        totals = {length: [0] * 83 for length in solver.LENGTHS}
        viable = Counter()
        for text in texts:
            tape = tag_stream(text)
            direct = [i for i, (left, right) in enumerate(zip(tape, tape[lag:])) if left == right]
            positions = occurrence_positions(text)
            other = contacts_from_occurrences(positions, lag)
            assert direct == other
            for length in solver.LENGTHS:
                candidates = len(text) - length + 1
                p = prefix_from_intervals(direct, width, length, candidates)
                q = prefix_from_next_contact(other, lag, length, candidates)
                assert p == q
                first = weighted_intervals(positions, length, p)
                second = weighted_sliding(text, length, q)
                assert first == second
                viable[length] += p[-1]
                totals[length] = [a + b for a, b in zip(totals[length], first)]
        absent = [support.rank_name(rank) for rank in range(83)
                  if not any(count[rank] for count in totals.values())]
        assert any(row["rank"] == rank_tail.REQUIRED_RANK for row in absent)
        records[width] = {"unavoidable_lag": lag, "viable_by_length": dict(viable),
                          "rank_opportunities_by_length": totals, "absent_ranks": absent,
                          "rank_support_upper_bound": 83 - len(absent),
                          "third_x_witness": witness(width, sole_third_x)}
        print(width, "upper bound", 83 - len(absent), "missing", absent, flush=True)
    gate.seal(gate.RESULT / "unavoidable_doubles.json", {
        "utc": gate.now(), "source": gate.pin(gate.BOOK), "results": records,
        "independent_rank_count_cells": 2 * len(solver.LENGTHS) * 83,
    })


if __name__ == "__main__":
    run()
