"""Qualify the batch wrapper against all archived bank pilot and probe verdicts."""

import json
from statistics import mean, median

from eb2125_pool import PerCallPool, packet, pool
from eb2125_protocol import (
    OUT, PREVIOUS, REFUTED, awake, check, checkpoint, deadlines, environment, pin, read,
    verify_archive,
)


def jobs():
    sampler = read(PREVIOUS / "SAMPLER.json")
    patterns = {row["bank_index"]: row["pattern"] for row in sampler["ordered_sample"]}
    sheets = read(PREVIOUS / "PILOT_SHEETS.json")["sheets"]
    for stage in ("PILOT", "PROBE"):
        journal = PREVIOUS / f"{stage}_CALLS.jsonl"
        for line in journal.read_text().splitlines():
            row = json.loads(line)
            if row["crib_id"] == "true":
                continue
            info = {key: row[key] for key in ("sheet", "crib_id")}
            expected = {key: row[key] for key in ("status", "crib_closure", "proof_horizon")}
            sheet = sheets[row["sheet"]]
            yield dict(info, cohort=stage), packet(sheet["ciphertext"], patterns[row["crib_id"]]), expected


def replay(archive, deadline):
    cases = list(jobs())
    assert len(cases) == 253 + 10
    begun = awake()
    path = OUT / "STAGE0_CALLS.jsonl"
    wanted = {(info["cohort"], info["sheet"], info["crib_id"]): expected
              for info, _, expected in cases}
    assert len(wanted) == len(cases)
    observed = []
    error = None
    with pool(archive, "replay", batch=True) as workers, path.open("x") as stream:
        try:
            for row in workers.run([(info, case) for info, case, _ in cases], deadline):
                key = (row["cohort"], row["sheet"], row["crib_id"])
                expected = wanted.pop(key)
                comparable = {field: row.get(field) for field in expected}
                saved = dict(row, matches=comparable == expected)
                observed.append(saved)
                stream.write(json.dumps(saved, separators=(",", ":")) + "\n")
                stream.flush()
        except (OSError, RuntimeError, AssertionError, ValueError) as exc:
            error = f"{type(exc).__name__}: {exc}"
    check(deadline)
    passed = error is None and not wanted and all(row["matches"] for row in observed)
    costs = [row["cpu_s"] for row in observed if row["status"] == REFUTED]
    previous_toy = OUT / "STAGE0_TOYS.json"
    checkpoint("STAGE0_REPLAY", status="PASS" if passed else "PER_CALL_FALLBACK",
               checks=len(observed), exact_matches=sum(row["matches"] for row in observed),
               compared_pilot=sum(row["cohort"] == "PILOT" for row in observed),
               compared_probe=sum(row["cohort"] == "PROBE" for row in observed),
               worker_cpu_s=sum(row["cpu_s"] for row in observed),
               mean_refuted_cpu_s=mean(costs) if costs else None,
               median_refuted_cpu_s=median(costs) if costs else None,
               elapsed_awake_s=awake()-begun, error=error,
               toys=pin(previous_toy), calls=pin(path), resources=workers.stats())

    # Check the original executable path and time one archived refutation under the
    # original launcher configuration as a direct baseline for the warm batch.
    probe = [(info, case) for info, case, _ in cases if info["cohort"] == "PROBE"][:1]
    original = PerCallPool(archive, "guard")
    baseline = list(original.run(probe, deadline))
    assert len(baseline) == 1 and baseline[0]["status"] == REFUTED
    expected = next(expected for info, _, expected in cases if info == probe[0][0])
    assert all(baseline[0].get(field) == value for field, value in expected.items())
    checkpoint("STAGE0", status="PASS", use_batch=passed, original_guard_probe=baseline[0],
               audit=pin(OUT / "STAGE0_REPLAY.json"))
    return passed


if __name__ == "__main__":
    environment()
    try:
        assert read(OUT / "STAGE0_TOYS.json")["status"] == "PASS"
        _, stop = deadlines()
        check(stop)
        replay(verify_archive(), stop)
    except Exception as exc:
        checkpoint("STAGE0_REPLAY_ERROR", status="STOPPED", error=f"{type(exc).__name__}: {exc}")
        raise
