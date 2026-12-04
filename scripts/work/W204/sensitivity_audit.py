"""Independent checks of the relaxation and dual-mechanism controls."""

import argparse
from collections import Counter
from itertools import permutations, product
import json
from pathlib import Path
from time import perf_counter


def trace_from_rows(eye, panel):
    trace = []
    for r in eye["letters"]:
        (row,) = [row for row in r["transitions"] if row["panel"] == panel]
        previous, current = row["edge"]
        if not trace:
            trace = [previous]
        assert trace[-1] == previous
        trace.append(current)
    return trace


def audit_relaxation(eye, result):
    left = trace_from_rows(eye, "east3")
    right = trace_from_rows(eye, "west3")
    same = [a == b for a, b in zip(left, right)]
    splits = [i for i in range(len(same) - 1) if same[i] > same[i + 1]]
    changes = [i for i in range(len(same) - 1) if same[i] != same[i + 1]]
    assert result["forward"] == {"minimum_dropped": len(splits), "minimizing_sets": [splits]}
    assert result["reversible"] == {"minimum_dropped": len(changes), "minimizing_sets": [changes]}

    retained = [i for i in range(len(same) - 1) if i not in changes]
    reachable_columns = set(retained) | {i + 1 for i in retained}
    arcs = {(left[i], right[i]) for i in reachable_columns}
    starts = {u for u, _ in arcs}
    ends = {v for _, v in arcs}
    assert len(arcs) == len(starts) == len(ends) and starts.isdisjoint(ends)
    (cyclic,) = result["common_cyclic_transport"]
    assert cyclic["drop"] == changes
    assert cyclic["C_compatible"] and cyclic["nonidentity_cycle_compatible"]
    assert arcs == set(map(tuple, cyclic["transport_edges"]))

    blocks = []
    for event in retained:
        if not blocks or event != blocks[-1][-1] + 1:
            blocks.append([])
        blocks[-1].append(event)
    common_pairs = set.intersection(*[
        set(zip(left[block[0]:block[-1] + 2], right[block[0]:block[-1] + 2])) for block in blocks
    ])
    return {"forward_split_offsets": splits, "reversible_status_change_offsets": changes,
            "transport_disjoint_edges": len(arcs), "retained_event_blocks": blocks,
            "aligned_pairs_linking_blocks": sorted(common_pairs)}


def direct_cyclic_compatibility(left, right, retained, coordinates, degree):
    if not retained:
        return True
    slots = sorted(set(retained) | {i + 1 for i in retained})
    first = slots[0]
    for chart in coordinates:
        distance = (chart[right[first]] - chart[left[first]]) % degree
        if all((chart[right[i]] - chart[left[i]]) % degree == distance for i in slots):
            return True
    return False


def cyclic_controls():
    from family import analyze
    from sensitivity import trace_rows, transport

    totals = {}
    for p, width in ((3, 3), (5, 2)):
        charts = [(0,) + rest for rest in permutations(range(1, p))]
        traces = list(product(range(p), repeat=width + 1))
        masks = [[i for i in range(width) if mask & (1 << i)] for mask in range(1 << width)]
        tested, accepted = 0, 0
        for left in traces:
            for right in traces:
                moves = trace_rows(left, right)
                for retained in masks:
                    reference = direct_cyclic_compatibility(left, right, retained, charts, p)
                    computed = transport([moves[i] for i in retained], p)["C_compatible"]
                    assert computed == reference, (p, left, right, retained)
                    tested += 1
                    accepted += computed
        totals[p] = {"tested": tested, "accepted": accepted, "depth": width}

    witnesses = (
        ("proper_cycle", (0, 1, 2), (1, 2, 0)),
        ("repeated_input_globally", (0, 1, 0), (2, 3, 4)),
        ("repeated_output_globally", (2, 3, 4), (0, 1, 0)),
    )
    pure_charts = [(0,) + rest for rest in permutations(range(1, 5))]
    for name, left, right in witnesses:
        moves = trace_rows(left, right)
        assert all(analyze(5, pair)["groups"]["C"] for pair in moves), name
        assert not transport(moves, 5)["C_compatible"], name
        assert not direct_cyclic_compatibility(left, right, [0, 1], pure_charts, 5), name
    return {"exhaustive": totals, "per_letter_pass_but_joint_fail": [w[0] for w in witnesses]}


def equality_kernel(values):
    return {(i, j) for i in range(len(values)) for j in range(i) if values[i] == values[j]}


def audit_packets(synthetic):
    counts = Counter()
    assert synthetic["degree"] == 83 and synthetic["seed"] == 20420261204
    attempts = []
    for packet in synthetic["packets"]:
        attempts.append(packet["attempts"])
        left, right = packet["traces_with_predecessor"]
        shared = packet["two_state_common_source_ids"]
        first, second = packet["one_state_source_ids"]
        bank = packet["one_state_shifts"]
        assert first == shared == list(range(14))
        assert sorted(second) == shared and second[6:8] == [7, 6]
        assert all(second[i] == first[i] for i in range(14) if i not in (6, 7))

        def verify_edges(observed, word, shifts):
            for old, new, action in zip(observed, observed[1:], word):
                assert new == (old + shifts[action]) % 83
                assert shifts.index((new - old) % 83) == action
                counts["observed_transitions"] += 1

        verify_edges(left, first, bank)
        verify_edges(right, second, bank)
        for trace, shifts in zip((left, right), packet["two_state_shifts_by_track"]):
            verify_edges(trace, shared, shifts)

        assert equality_kernel(left[1:]) == equality_kernel(right[1:]) == {(5, 3), (13, 0)}
        assert [i for i, (x, y) in enumerate(zip(left, right)) if x == y] == [7]
        assert all(old != new for trace in (left, right) for old, new in zip(trace, trace[1:]))
        assert left[6] != right[6] and left[8] != right[8]

        # Check inverse, one-step plaintext identifiability and no-doubles on
        # every internal state, including the unused track-flipping letter.
        for hidden, banks in ((False, [bank]), (True, packet["two_state_shifts_by_track"])):
            for track, shifts in enumerate(banks):
                assert len(shifts) == 15
                for old in range(83):
                    emitted = {}
                    for action, shift in enumerate(shifts):
                        change = hidden and action == packet["two_state_flip_letter"]
                        new_state = ((old + shift) % 83, track ^ change)
                        recovered_track = new_state[1] ^ change
                        recovered_old = (new_state[0] - banks[recovered_track][action]) % 83
                        assert (recovered_old, recovered_track) == (old, track)
                        assert new_state[0] != old and new_state[0] not in emitted
                        emitted[new_state[0]] = action
                        counts["full_state_action_replays"] += 1
            if hidden:
                # The spare move advances by a nonzero step and flips the bit.
                # On this prime domain its orbit must reach all 166 states.
                states = {(0, 0)}
                current = (0, 0)
                spare = packet["two_state_flip_letter"]
                for _ in range(1, 167):
                    old, track = current
                    current = ((old + banks[track][spare]) % 83, track ^ 1)
                    states.add(current)
                assert len(states) == 166 and current == (0, 0)
                counts["full_hidden_reachability_checks"] += 1

    assert len(attempts) == 48 and max(attempts) <= synthetic["max_draws_per_case"]
    return {"matched_pairs": len(attempts), "total_draws": sum(attempts), "maximum_draws": max(attempts),
            **counts}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("eye_receipt", type=Path)
    parser.add_argument("sensitivity_receipt", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    started = perf_counter()
    eye = json.loads(args.eye_receipt.read_text(encoding="utf-8"))
    data = json.loads(args.sensitivity_receipt.read_text(encoding="utf-8"))
    result = {"sensitivity": audit_relaxation(eye, data["eye_sensitivity"]),
              "controls": cyclic_controls(), "synthetic": audit_packets(data["synthetic"])}
    result["seconds"] = perf_counter() - started
    args.output.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
