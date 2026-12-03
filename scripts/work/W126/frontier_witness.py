"""Verify compatible abstract 60-rank unions after G's resource exits."""

from random import Random
from time import perf_counter, process_time

import physical
from run import DRIVERS, NAMES, RESULT, euler_draw, json_bytes, load_corpus, now
from union_support import most_frequent


def grow_union_support(packet, driver, letter, cap, width):
    starts = range(len(driver))
    frontier = {frozenset()}
    peak = 1
    for body in packet:
        options = {
            frozenset(rank for t, rank in enumerate(body) if driver[(phase + t) % len(driver)] == letter)
            for phase in starts
        }
        expanded = {left | right for left in frontier for right in options if len(left | right) <= cap}
        frontier = set(sorted(expanded, key=lambda x: (len(x), sorted(x)))[:width])
        peak = max(peak, len(frontier))
    if not frontier:
        return None, peak
    return min(frontier, key=lambda x: (len(x), sorted(x))), peak


def independently_verify(witness, original_packet, driver, letter):
    checks = 0
    for body in original_packet:
        width = len(driver)
        slices = [set(body[start::width]) for start in range(width)]
        allowable = []
        for phase in range(width):
            uses = [ranks for i, ranks in enumerate(slices) if driver[(phase + i) % width] == letter]
            allowable.append(set.union(*uses).issubset(witness))
        assert any(allowable)
        checks += len(allowable)
    return checks


def main():
    start, wall, cpu = now(), perf_counter(), process_time()
    messages, cipher = load_corpus()
    reconstructed = tuple(
        bytes(triangle[-1] for triangle in list(physical.physical_triangles(messages[name]["rows"]))[1:])
        for name in NAMES
    )
    inputs = [("eye", cipher, reconstructed)]
    for seed in (126200, 126201):
        rng = Random(seed)
        draw = tuple(bytes(euler_draw(body, rng)) for body in cipher)
        assert all(physical.same_trail(a, b) for a, b in zip(cipher, draw))
        inputs.append((str(seed), draw, draw))
    driver = DRIVERS[1]
    letter = most_frequent(driver)
    cases = {}
    for key, packet, replay in inputs:
        witness, frontier = grow_union_support(packet, driver, letter, cap=60, width=128)
        result = {"peak_frontier": frontier, "status": "unknown"}
        if witness is not None:
            result.update({
                "status": "verified_compatible",
                "union_size": len(witness),
                "independent_body_phase_options_checked": independently_verify(witness, replay, driver, letter),
            })
        cases[key] = result
    report = {
        "start_utc": start, "driver": driver, "letter": letter, "cases": cases,
        "end_utc": now(), "wall_seconds": perf_counter() - wall, "cpu_seconds": process_time() - cpu,
    }
    (RESULT / "frontier_witness.json").write_bytes(json_bytes(report))


if __name__ == "__main__":
    main()
