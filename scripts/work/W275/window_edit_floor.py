"""Count isolated-window disagreements with exact joint local completions."""

import time
from itertools import product

import copy_windows as copies
import hole_bounds as holes
import model
import periodic_bounds as periods
import recheck as trial
import short_certificates as certificates


def jointly_possible(first, second, repeat_left, repeat_right):
    if repeat_left != repeat_right or not first or not second:
        return False
    if repeat_left:
        return True
    union = first | second
    return bool(union & (union - 1))


def jointly_possible_by_pairs(first, second, repeat_left, repeat_right):
    return any(
        (a == b) == repeat_left and (a == b) == repeat_right
        for a in first for b in second
    )


def bits(source):
    return sum(1 << rank for rank in source)


def tiny_controls():
    subsets = [frozenset(rank for rank in range(3) if mask & (1 << rank)) for mask in range(8)]
    checked = 0
    for first, second, repeat_left, repeat_right in product(subsets, subsets, (False, True), (False, True)):
        if repeat_left and repeat_right and first != second:
            continue
        assert jointly_possible(bits(first), bits(second), repeat_left, repeat_right) == (
            jointly_possible_by_pairs(first, second, repeat_left, repeat_right)
        )
        checked += 1
    return checked


def prepare_sets(order, arm, fast):
    packed = [[bits(row) for row in frames] for frames in fast[0]]
    if arm == "free-holes":
        raw = tuple(certificates.raw_possibilities(order))
    else:
        raw = tuple(
            tuple(frozenset((model.walk(cipher, order, -dr, -dc)[0],)) for cipher in range(83))
            for dr, dc in periods.DISPLACEMENTS
        )
    unpacked = list(zip(*raw))
    assert packed == [[bits(row) for row in frames] for frames in unpacked]
    return packed, unpacked


def scores(labels, packed, unpacked):
    assert len(labels) in (1, 2)
    a, b = labels[0]
    c, d = labels[-1]
    single = len(labels) == 1
    repeat_left, repeat_right = a == c, b == d
    counts = [0, 0, 0]
    cases = 0
    for shift_a, (aa, cc, a_set, c_set) in enumerate(zip(packed[a], packed[c], unpacked[a], unpacked[c])):
        for shift_b, (bb, dd, b_set, d_set) in enumerate(zip(packed[b], packed[d], unpacked[b], unpacked[d])):
            first = aa & bb
            check_first = a_set & b_set
            assert bool(first) == bool(check_first)
            if single:
                supported = int(bool(first))
            else:
                second = cc & dd
                check_second = c_set & d_set
                both = jointly_possible(first, second, repeat_left, repeat_right)
                assert bool(second) == bool(check_second)
                assert both == jointly_possible_by_pairs(check_first, check_second, repeat_left, repeat_right), (
                    labels, shift_a, shift_b,
                )
                supported = 2 if both else int(bool(first or second))
            counts[supported] += 1
            cases += 1
    assert cases == periods.SHIFTS ** 2
    return counts


def check_window(cipher, pairs, sets):
    grouped = periods.grouped_edges(dict.fromkeys(pairs, 1), "panel")
    total = 0
    details = []
    seen_a, seen_b = set(), set()
    for (a, b), edges in grouped.items():
        assert a[0] != b[0] and a not in seen_a and b not in seen_b
        seen_a.add(a)
        seen_b.add(b)
        labels = [(cipher[first], cipher[last]) for first, last, _ in edges]
        counts = scores(labels, *sets)
        required = len(labels) - max(k for k, count in enumerate(counts) if count)
        total += required
        details.append((a[1], b[1], len(labels), counts))
    return total, details


def run():
    started = trial.utc_now()
    begin = time.monotonic()
    tiny = tiny_controls()
    windows = copies.atlas_edges()
    known_maps = holes.qualify_maps()
    transport = {
        (order, arm): periods.source_tables(order, arm, known_maps)
        for order, arm in product(periods.FILLS, periods.ARMS)
    }
    inputs = {key: prepare_sets(*key, fast) for key, fast in transport.items()}
    controls = []

    def audit(order, arm, sharing, cipher):
        if sharing != "panel":
            return
        for window in windows.values():
            assert check_window(cipher, window, inputs[order, arm])[0] == 0
        controls.append((order, arm))

    conditions = tuple(product(periods.FILLS, periods.ARMS, periods.SHARING))
    masks = periods.row_masks(windows)
    groupings = {sharing: periods.grouped_edges(masks, sharing) for sharing in periods.SHARING}
    periods.qualify(conditions, known_maps, masks, groupings, transport, audit)
    assert len(controls) == 4
    bodies, _, chart = trial.read_eye(trial.CSV.read_bytes(), trial.JSON.read_bytes())
    cipher = copies.ranks(bodies, chart)
    outcome = {}
    for label, window in windows.items():
        arms = {}
        for (order, arm), source_sets in inputs.items():
            cost, groups = check_window(cipher, window, source_sets)
            arms[f"{order}/{arm}"] = {"minimum_disagreeing_pairs": cost, "phase_pair_counts": groups}
        outcome[label] = arms
    trial.finish_json(trial.RESULTS / "window_edit_floor.json", {
        "started_utc": started,
        "finished_utc": trial.utc_now(),
        "elapsed_seconds": time.monotonic() - begin,
        "tiny_source_sets": tiny,
        "controls": controls,
        "outcome": outcome,
    })


if __name__ == "__main__":
    run()
