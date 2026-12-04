"""Exhaustive coupled 7/3 fixtures and fixed-address physical controls."""

from itertools import permutations
import time

from geometry import BULK, proof_files, prior, read_sites, replay_sites, w251
from controls import (TINY_LENGTHS, encoded_members, exhaustive_members, exhaustive_menu,
                      must_reject, qualify as archived_controls)
from tiny_gap import MENU, TICKS, incremental_closure


def saturated_fixture():
    # The canonical long cycle needs every address. Pad the short support from
    # one demanded site to two by exercising the second site at tick zero.
    long_cycle = list(range(7))
    members = tuple(range(7, 10))
    short_cycle = next(list(order) for order in permutations(members)
                       if len({(origin + tick) % 3 for origin, label in enumerate(order)
                               for tick in TICKS[label]}) == 1)
    short_used, = {(origin + tick) % 3 for origin, label in enumerate(short_cycle)
                   for tick in TICKS[label]}
    extra = short_cycle[next(index for index in range(3) if index != short_used)]
    traces = [[*([0] * tick), label]
              for label, residues in enumerate(TICKS) for tick in sorted(residues)] + [[extra]]
    cycles = [long_cycle, short_cycle]
    sites = read_sites(cycles, traces)
    cipher, recovered = w251.physical_emit(cycles, traces, 10, (7, 2))
    other, direct = replay_sites(cycles, sites, 10, (7, 2), cipher)
    normalized, decoded = w251.literal_trace(other, 10, 11)
    if recovered != [7, 2] or recovered != direct or decoded != traces or any(
        not TICKS[label] <= normalized[label] for label in normalized
    ):
        raise ValueError("Saturated fixture did not round-trip its requested embedded tick demands")
    swapped = long_cycle.copy()
    swapped[0], swapped[1] = swapped[1], swapped[0]
    return {"read_sites": recovered, "events": sum(map(len, sites)),
            "wrong_origin_rejected": must_reject(
                lambda: replay_sites([swapped, short_cycle], sites, 10, (7, 2), cipher)
            )}


def qualify(libraries):
    native, literal, _, support, alternate, checker = libraries
    deadline = time.process_time() + 140
    base = archived_controls(literal, native, support, alternate, deadline)
    checker_control = proof_files.qualify_checker(checker)
    widths = exhaustive_menu(TICKS, TINY_LENGTHS)
    canonical = (tuple(range(7)), tuple(range(7, 10)))
    expected = {(5, 2): [0, None], (6, 2): [6, None], (7, 2): [None, None]}
    rows = []
    for ceilings in MENU:
        states = exhaustive_members(TICKS, TINY_LENGTHS, ceilings, widths)
        if ceilings in expected and states[canonical] != expected[ceilings]:
            raise ValueError("Canonical 7/3 fixture has the wrong smallest conflict")
        rows.append({**encoded_members(TICKS, TINY_LENGTHS, ceilings, states,
                                       literal, native, deadline),
                     "canonical_first_failures": states[canonical]})
        if ceilings == (5, 2):
            closure = incremental_closure(states, literal, native, deadline)
    # Replay every canonical origin threshold using the two native routines,
    # against exhaustive distinct-origin permutations in each cycle.
    origins = []
    for index, (length, members) in enumerate(zip(TINY_LENGTHS, canonical, strict=True)):
        minimum = widths[index][members]
        timings = [TICKS[label] for label in members]
        for cap in (minimum - 1, minimum):
            expected_status = "WITNESS" if cap == minimum else "EXHAUSTED"
            first = w251.simultaneous.exhaustive_supports(support, timings, cap, 3)
            second = alternate(timings, cap, 3)
            if first["status"] != expected_status or second["status"] != expected_status:
                raise ValueError("Origin engines fail an exhaustive tiny threshold")
            origins.append({"length": length, "ceiling": cap, "minimum": minimum,
                            "first": first["status"], "second": second["status"]})
    prior.guard(deadline)
    return {"status": "QUALIFIED", "standard": base, "standalone_rup": checker_control,
            "7_3_menu": rows, "7_3_thresholds": origins, "incremental_closure": closure,
            "saturated": saturated_fixture()}
