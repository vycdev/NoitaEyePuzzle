"""Extend one short calibration miss and check six fresh carry plants."""

from random import Random
from time import perf_counter, process_time

from controls import positive
from decision import binary_witness, canonical, decide, independent_cnf, projection
from framing import GEN, RESULTS, digest, indexed, indexed_scan, native_layout, read, save, uninterrupted


def query(packet, seed, arm, phase):
    start = process_time()
    tapes = uninterrupted(indexed(packet, phase), arm)
    replay = uninterrupted(indexed_scan(packet, phase), arm)
    assert tapes == replay
    clauses, top, flags, states = projection(tapes)
    other, other_top = independent_cnf(replay)
    assert top == other_top and canonical(clauses) == canonical(other)
    row, _ = decide(
        clauses, top, start + 60, start + 45, f"timing_{seed}_{arm}_{phase}",
        lambda model: binary_witness(replay, model, flags, states), other,
    )
    return {**row, "seed": seed, "arm": arm, "phase": phase}


def main():
    wall = perf_counter()
    original = RESULTS / "controls.json"
    baseline = read(original)
    assert baseline["grades"] == {
        "carry_free_hits": 11, "carry_hits": 12, "negative_rejections": 72, "restart_hits": 12,
    }
    initial = next(row["branches"]["free_1"] for row in baseline["outcomes"] if row["seed"] == 359101)
    assert initial["status"] == "UNKNOWN"
    missed = read(GEN / "synthetic_359101.json")
    retry = query(missed["packet"], 359101, "free", 1)
    assert retry["formula_sha256"] == initial["formula_sha256"]
    print(359101, retry["status"], round(retry["cpu_seconds"], 3), flush=True)
    checks = [retry]
    widths = native_layout()
    for seed in range(359500, 359506):
        rng = Random(seed)
        phase = (seed - 359500) % 3
        for attempt in range(1, 1025):
            plant = positive(widths, rng, phase, "carry")
            if plant is not None:
                packet, truth = plant
                save(GEN / f"timing_{seed}.json", {"packet": packet, "truth": truth, "attempt": attempt})
                break
        else:
            raise ValueError("fresh timing qualification exhausted its construction budget")
        for arm in ("free", "carry"):
            result = query(packet, seed, arm, phase)
            checks.append(result)
            print(seed, arm, result["status"], round(result["cpu_seconds"], 3), flush=True)
    passed = all(row["status"] == "SAT" for row in checks)
    save(RESULTS / "timing_qualification.json", {
        "pass": passed, "original_controls_sha256": digest(original), "checks": checks,
        "wall_seconds": perf_counter() - wall,
    })
    if not passed:
        raise ValueError("the extended timing qualification failed")


if __name__ == "__main__":
    main()
