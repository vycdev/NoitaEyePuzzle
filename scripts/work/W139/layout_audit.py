#!/usr/bin/env python3
"""Explain the capped word-length sampler by exactly counting its body menu."""

from collections import Counter
from functools import lru_cache
from itertools import combinations, permutations, product
from math import factorial, prod

from experiment import CAPACITY, PANELS, RESULTS, SCRATCH, read_json, timed_phase, write_json
from prior_rank import run_lengths
from spacing import SpacingDAG, routes_for_mask


def build_mask(lengths):
    position = -1
    cuts = []
    for length in lengths[:-1]:
        position += length + 1
        cuts.append(position)
    return tuple(cuts)


def exact_layouts(glyphs, lengths, incoming, capacity):
    remaining_by_length = Counter(lengths[2:-1])
    options = sorted(remaining_by_length)
    initial = tuple(remaining_by_length[length] for length in options)
    before_tail = len(glyphs) - lengths[-1]
    dag = SpacingDAG(glyphs, capacity)

    def works(left, middle, right):
        old = dag.edges[left].get(middle)
        following = dag.edges[middle].get(right)
        return bool(old is not None and following is not None and old[0][incoming] & following[1])

    @lru_cache(maxsize=None)
    def suffix(remaining, recent):
        middle = before_tail - sum(count * (length + 1) for count, length in zip(remaining, options))
        left = middle - recent - 1
        if not any(remaining):
            return int(works(left, middle, dag.terminal))
        count = 0
        for index, (length, available) in enumerate(zip(options, remaining)):
            if available and works(left, middle, middle + length + 1):
                rest = (*remaining[:index], available - 1, *remaining[index + 1:])
                count += suffix(rest, length)
        return count

    first = lengths[0] + 1
    second = first + lengths[1] + 1
    feasible = suffix(initial, lengths[1]) if works(0, first, second) else 0
    population = factorial(sum(initial)) // prod(map(factorial, initial))
    assert 0 <= feasible <= population
    return feasible, population, suffix.cache_info().currsize


def tiny():
    cases = 0
    for width in range(2, 7):
        for glyphs in product(range(2), repeat=width):
            for count in range(2, width + 1):
                for known_mask in combinations(range(width), count):
                    lengths = run_lengths(known_mask, width)
                    layouts = [build_mask((*lengths[:2], *middle, lengths[-1]))
                               for middle in set(permutations(lengths[2:-1]))]
                    votes = [routes_for_mask([glyphs], [mask], 1) for mask in layouts]
                    for incoming in (0, 1):
                        valid, total, _ = exact_layouts(glyphs, lengths, incoming, 1)
                        assert total == len(layouts) and valid == sum(bool(mode & (1 << incoming))
                                                                     for mode in votes)
                        cases += 1
    return cases


def main():
    grade = read_json(RESULTS / "prior_rank.json")
    packets = {row["id"]: row for row in read_json(SCRATCH / "rank_packets.json")}
    answers = {row["id"]: row for row in read_json(SCRATCH / "rank_answers.json")}
    caps = []
    for row in grade["packets"]:
        panel = row["draw"]["capped_body"]
        if panel is None:
            continue
        for arm in ("fixed", "varying"):
            key = row["id"].split("-")[0] + "-" + arm
            packet = packets[key]
            glyphs = packet["bodies"][panel]
            lengths = run_lengths(answers[key]["mask"][panel], len(glyphs))
            feasible, population, states = exact_layouts(glyphs, lengths, packet["incoming"], CAPACITY)
            assert feasible >= 1
            caps.append(dict(id=key, panel=PANELS[panel], feasible=feasible,
                             population=population, states=states,
                             expected_10k_accepts=10000 * feasible / population,
                             lengths=lengths, incoming="AB"[packet["incoming"]]))
    assert len(caps) == 2, caps
    checks = tiny()
    write_json(RESULTS / "rank_cap_audit.json", dict(tiny_checks=checks, exact_counts=caps))
    print(caps, flush=True)


if __name__ == "__main__":
    with timed_phase("layout_audit"):
        main()
