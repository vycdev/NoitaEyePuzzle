"""Test whether fixed long-cycle bank shapes transfer when labels may move."""

from itertools import combinations
import json
import time

import numpy as np
from scipy.sparse import csr_matrix
from scipy.sparse.csgraph import maximum_bipartite_matching

from closeout315 import save, utc
from continuation315 import eye_frames
from fixtures315 import SEED, full_fixture
from frames import (HOLD, PARTITION, RESULTS, inverse_trace, make_cycles,
                    placement_report, w251)


PERIODS = PARTITION[-2:]


def banks_from(witness):
    return tuple(sum(1 << cycle.index(address) for address in sites)
                 for cycle, sites in zip(witness["cycle_orders"][-2:], witness["sites"][-2:],
                                         strict=True))


class BankGraph:
    def __init__(self, ticks):
        self.labels = sorted(ticks)
        self.ticks = ticks
        self.required = []
        self.residues = []
        self.inverse_residue = []
        for p in PERIODS:
            residues = [{tick % p for tick in ticks[label]} for label in self.labels]
            by_origin = np.array([
                [sum(1 << ((r + origin) % p) for r in pattern) for pattern in residues]
                for origin in range(p)
            ], dtype=np.uint64)
            self.required.append(by_origin)
            self.residues.append(np.array([sum(2**r for r in pattern) for pattern in residues],
                                          dtype=np.uint64))
            self.inverse_residue.append(tuple(tuple((site - origin) % p for site in range(p))
                                              for origin in range(p)))

    def check(self, banks):
        arrays = [(requirements & np.uint64(((1 << p) - 1) ^ bank)) == 0
                  for p, bank, requirements in zip(PERIODS, banks, self.required, strict=True)]
        graph = np.concatenate(arrays)
        match = maximum_bipartite_matching(csr_matrix(graph), perm_type="column")
        if np.all(match >= 0):
            order = [self.labels[i] for i in match]
            for p, bank, cycle in zip(PERIODS, banks, (order[:35], order[35:]), strict=True):
                if any(not (bank >> ((i + t) % p)) & 1
                       for i, label in enumerate(cycle) for t in self.ticks[label]):
                    raise ValueError("Fixed-shape matching requires a disallowed site")
            return order, None

        owner = {label: row for row, label in enumerate(match) if label >= 0}
        visited = set(np.flatnonzero(match < 0))
        pending = list(visited)
        while pending:
            row = pending.pop()
            for label in np.flatnonzero(graph[row]):
                next_row = owner[int(label)]
                if next_row not in visited:
                    visited.add(next_row)
                    pending.append(next_row)

        # Independently derive the available labels of each failed origin
        # from literal subtraction of the omitted bank addresses.
        united = np.zeros(len(self.labels), dtype=bool)
        for row in visited:
            group = int(row >= 35)
            p = PERIODS[group]
            origin = row - 35 if group else row
            banned = sum(1 << self.inverse_residue[group][origin][site]
                         for site in range(p) if not banks[group] & (1 << site))
            united |= (self.residues[group] & np.uint64(banned)) == 0
        possible = [self.labels[index] for index in np.flatnonzero(united)]
        if len(possible) >= len(visited):
            raise ValueError("Fixed-shape rejection has no independent Hall obstruction")
        return None, {"origins": sorted(map(int, visited)), "labels": possible,
                      "deficiency": len(visited) - len(possible)}


def frame_for_appended_prefix(frames, count):
    panels = frames[2][:-1] + [frames[2][-1][:count]]
    return inverse_trace(panels, HOLD, 83)


def prefix_loss(frames, banks):
    start, end = 0, len(frames[2][-1])
    tested = {}
    while start < end:
        middle = (start + end) // 2
        check = BankGraph(frame_for_appended_prefix(frames, middle)[0]).check(banks)
        tested[middle] = check[0] is not None
        if check[0] is None:
            end = middle
        else:
            start = middle + 1
    leading = frame_for_appended_prefix(frames, start)
    last_pass = frame_for_appended_prefix(frames, start - 1)
    failure = BankGraph(leading[0]).check(banks)[1]
    full_order = BankGraph(last_pass[0]).check(banks)[0]
    if failure is None or full_order is None:
        raise ValueError("First failing E5 prefix did not reproduce")
    last_literal = (*w251.literal_trace(last_pass[2], HOLD, 83), last_pass[2])
    checked = placement_report(make_cycles(full_order, PARTITION, leading[0]),
                               last_literal, last_pass)
    if checked["total"] > 10 + sum(bank.bit_count() for bank in banks):
        raise ValueError("Prefix witness exceeds the fixed-shape budget")
    return {"first_failing_prefix": start, "normalized_label": leading[1][-1][-1],
            "raw_index": start + 1, "tested": tested, "failure": failure, "prior_witness": checked}


def extensions(first, second, banks, deadline):
    graph = BankGraph(first[0])
    holes = [(group, site) for group, p in enumerate(PERIODS)
             for site in range(p) if not banks[group] & (1 << site)]
    census = []
    for count in range(3):
        tested = 0
        for places in combinations(holes, count):
            if time.process_time() >= deadline:
                return {"tested_by_tier": census, "open_tier": [count, tested], "capped": True}
            masks = list(banks)
            for group, site in places:
                masks[group] |= 1 << site
            order, failure = graph.check(masks)
            tested += 1
            if order is not None:
                cycles = make_cycles(order, PARTITION, first[0])
                witness = placement_report(cycles, first, second)
                if witness["total"] > 10 + sum(bank.bit_count() for bank in masks):
                    raise ValueError("Expanded shape witness exceeded its allowance")
                return {"tested_by_tier": census + [tested], "added_sites": places,
                        "minimum_additions_in_frozen_shapes": count, "witness": witness}
        census.append(tested)
    return {"tested_by_tier": census, "minimum_additions_lower_bound": 3, "capped": False}


def controls():
    result = []
    for ordinal in range(2):
        cycles, support, left, right = full_fixture(SEED + ordinal, bool(ordinal))
        witness = {"cycle_orders": cycles, "sites": support}
        banks = banks_from(witness)
        old = BankGraph(frame_for_appended_prefix(left, 0)[0]).check(banks)
        complete = BankGraph(left[0]).check(banks)
        if old[0] is None or (complete[0] is not None) != (ordinal == 0):
            raise ValueError("Fixed-shape full-size control disagrees with known capacity")
        fail_at = None
        if ordinal:
            fail_at = prefix_loss(left, banks)["first_failing_prefix"]
            reference = next(count for count in range(1, len(left[2][-1]) + 1)
                             if BankGraph(frame_for_appended_prefix(left, count)[0])
                             .check(banks)[0] is None)
            if fail_at != reference:
                raise ValueError("The fixed-shape prefix search disagrees with the linear scan")
        result.append({"compatible": ordinal == 0, "bank_sizes": list(map(int.bit_count, banks)),
                       "matched_first_eight": True, "full_hall": complete[1],
                       "first_failing_prefix": fail_at})
    return result


def main():
    start = utc()
    before = time.process_time()
    qualification = controls()
    sealed = json.loads((RESULTS / "first_eight_seal.json").read_bytes())
    nine = json.loads((RESULTS / "nine.json").read_bytes())
    independent = json.loads((RESULTS / "independent_replay.json").read_bytes())
    available = min(3.0, nine["cpu_limit"] - nine["cpu_seconds"]
                    - independent["reports"][1]["cpu_seconds"] - 2.5)
    deadline = before + available
    witness = sealed["selected_witness"]
    banks = banks_from(witness)
    left, right = eye_frames(ninth=True)
    old = BankGraph(frame_for_appended_prefix(left, 0)[0]).check(banks)
    full = BankGraph(left[0]).check(banks)
    if old[0] is None:
        raise ValueError("The fixed bank lost its known first-eight witness")
    prefix = prefix_loss(left, banks) if full[0] is None else None
    opened = extensions(left, right, banks, deadline)
    result = {"utc_started": start, "utc_finished": utc(), "control": qualification,
              "cpu_seconds": time.process_time() - before, "bank_sizes": list(map(int.bit_count, banks)),
              "first_eight_cost": witness["total"], "full_unexpanded_hall": full[1],
              "prefix": prefix, "extensions": opened}
    save(RESULTS / "fixed_banks.json", result)
    print(json.dumps({key: value for key, value in result.items() if key != "control"}),
          flush=True)


if __name__ == "__main__":
    main()
