"""Upper-bound contiguous copied spans under the literal cyclic shifts."""

from collections import Counter
import itertools
from random import Random
from time import perf_counter, process_time

import physical
from copy_checks import graph_obstruction, signed_arrows, union_obstruction
from run import RANKS, RESULT, json_bytes, load_corpus, load_passages, now, settings


def max_span(arrows):
    """Maintain the largest suffix without an algebraic contradiction."""
    left = best_start = best_length = 0
    for right in range(1, len(arrows) + 1):
        while union_obstruction(arrows[left:right]) != "unresolved":
            left += 1
        length = right - left
        if length > best_length:
            best_start, best_length = left, length
    return best_start, best_length


def measured_window(cipher, passage, setting):
    key, left, a, right, b, length, _, _ = passage
    first = cipher[left][a:a + length]
    second = cipher[right][b:b + length]
    ranges = range(len(setting.shifts))
    trials = []
    for phase_a, phase_b in itertools.product(ranges, repeat=2):
        arrows = signed_arrows(first, second, a, b, setting.shifts, phase_a, phase_b)
        start, bound = max_span(arrows)
        trials.append((phase_a, phase_b, start, bound))

    def verify_sweep(phases, upper):
        checks = 0
        for phase_a, phase_b in phases:
            arrows = signed_arrows(first, second, a, b, setting.shifts, phase_a, phase_b)
            for offset in range(length - upper):
                assert graph_obstruction(arrows[offset:offset + upper + 1])[0] != "unresolved"
                checks += 1
        return checks

    fixed = trials[0]
    best = max(trials, key=lambda row: row[3])
    for phase_a, phase_b, start, span in (fixed, best):
        arrows = signed_arrows(first, second, a, b, setting.shifts, phase_a, phase_b)
        assert graph_obstruction(arrows[start:start + span])[0] == "unresolved"
    fixed_checks = verify_sweep([(0, 0)], fixed[3])
    phase_checks = verify_sweep(itertools.product(ranges, repeat=2), best[3])
    return {
        "atlas_id": key,
        "registered_length": length,
        "bound_at_canonical_clocks": fixed[3],
        "bound_over_independent_phases": best[3],
        "example_of_unresolved_maximum": {
            "phase_starts": best[:2], "start_within_window": best[2], "length": best[3],
        },
        "independent_longer_spans_checked": fixed_checks + phase_checks,
        "bounds_across_independent_phases": Counter(row[3] for row in trials),
    }


def controls(menu, passages):
    output = []
    for i in range(8):
        seed = 126400 + i
        rng = Random(seed)
        setting = menu[2 * (i % 3)]
        chart = list(RANKS)
        rng.shuffle(chart)
        rows = physical.swapped_rows(tuple(chart))
        shifts = setting.shifts
        results = []
        for key, _, a, _, b, length, _, _ in passages:
            plain = [rng.randrange(83) for _ in range(length)]
            left = [rows[shifts[(a + j) % len(shifts)]][x] for j, x in enumerate(plain)]
            right = [rows[shifts[(b + j) % len(shifts)]][x] for j, x in enumerate(plain)]
            renaming = list(RANKS)
            rng.shuffle(renaming)  # Keep the draws paired with the original control.
            encoded_arrows = signed_arrows(left, right, a, b, shifts)
            assert max_span(encoded_arrows)[1] == length
            assert graph_obstruction(encoded_arrows)[0] == "unresolved"
            changed = length // 2
            right[changed] = (right[changed] + 1) % 83
            edited_arrows = signed_arrows(left, right, a, b, shifts)
            off, bound = max_span(edited_arrows)
            assert max(changed, length - changed - 1) <= bound <= length
            assert graph_obstruction(edited_arrows[off:off + bound])[0] == "unresolved"
            for off in range(length - bound):
                assert graph_obstruction(edited_arrows[off:off + bound + 1])[0] != "unresolved"
            results.append({
                "atlas_id": key, "length": length, "mutated_offset": changed, "edited_bound": bound,
            })
        output.append({"chart_seed": seed, "driver": setting.driver, "windows": results})
    return output


def main():
    start, wall, cpu = now(), perf_counter(), process_time()
    menu = tuple(settings())
    passages = load_passages()
    known = controls(menu, passages)
    _, cipher = load_corpus()
    result = {
        "start_utc": start, "known_copies_and_one_edit": known,
        "eye": {setting.driver: [measured_window(cipher, window, setting) for window in passages]
                for setting in menu[::2]},
    }
    result["end_utc"] = now()
    result["wall_seconds"] = perf_counter() - wall
    result["cpu_seconds"] = process_time() - cpu
    (RESULT / "trim.json").write_bytes(json_bytes(result))


if __name__ == "__main__":
    main()
