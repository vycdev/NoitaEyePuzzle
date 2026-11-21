"""Run the frozen SEEDPORT29 practice-puzzle portfolios and seal replayed outputs."""
from pathlib import Path
import sys

from ds1484_packets import replay
from nm1399_run import physical
from sc1409_replay_io import parse, pin, read, text_hash, verify, write
from sd1540_inputs import EN391, EN400, P1, P3, P4, SHUFFLE, frozen_plan, stage0
from sd1540_watch import GIB, OUT, SEEDS, WORK
from sd1540_watch import awake, check_stage, checkpoint, configure, seed_job, supervise


def collect(label, name, seed, timing):
    path = WORK / "outputs" / f"{name}.json"
    expect_output = path.exists()
    raw = read(path) if expect_output else {}
    assert not raw.get("replay_rejections"), name
    spec = read(WORK / "manifest.json")[label]
    case = parse(verify(spec["packet"])["path"])
    valid, excluded = [], []
    for index, record in enumerate(raw.get("certificates", [])):
        key = record["witness"]
        flat = replay(case.packet(), key)
        physical(case.packet(), key, key["plaintext"], case.names, case.moves)
        assert len(flat) == 1027 and text_hash(key["plaintext"]) == record["text_sha256"]
        elapsed = record["seconds"] + raw["solver_startup_seconds"]
        if elapsed <= timing["cap_seconds"] and record["peak_rss_bytes"] < 4 * GIB:
            valid.append(dict(index=index, sha256=record["text_sha256"], seconds=elapsed))
        else:
            excluded.append(index)
    assert len({record["sha256"] for record in valid}) == len(valid) <= 400
    if raw:
        assert raw["arm"] == "E+P"
    return dict(seed=seed, timing=timing, raw=pin(path) if expect_output else None,
                status=raw.get("status", "BEFORE_SNAPSHOT"),
                evaluable=expect_output and (timing["returncode"] == 0 or timing["watchdog"] == "time")
                and timing["watchdog"] in (None, "time"),
                certificates=len(valid), exact_messages_replayed=9 * (len(valid) + len(excluded)),
                first_certificate_seconds=valid[0]["seconds"] if valid else None,
                conflicts=raw.get("sat", {}).get("conflicts"),
                decisions=raw.get("sat", {}).get("decisions"),
                sat_snapshot_seconds=(raw["elapsed"] + raw["solver_startup_seconds"]) if raw else None,
                valid=valid, excluded=excluded)


def duration(seeds, cap, workers):
    return ((len(seeds) + workers - 1) // workers) * (cap + 2) + 4


def portfolio(label, seeds, cap, workers, deadline, stage):
    assert awake() + duration(seeds, cap, workers) <= deadline
    checkpoint(label.upper() + "_START", status="RUNNING", seeds=seeds,
               cap_seconds=cap, simultaneous_children=workers)
    sealed = []
    for first in range(0, len(seeds), workers):
        pair = seeds[first:first + workers]
        jobs = [seed_job(label, seed, cap) for seed in pair]
        reports = supervise(jobs, workers, deadline, stage)
        for seed, job in zip(pair, jobs, strict=True):
            name = job[0]
            sealed.append(collect(label, name, seed, reports[name]))
            row = sealed[-1]
            print(label, seed, row["certificates"], row["first_certificate_seconds"],
                  row["conflicts"], flush=True)
        write(WORK / "outputs" / f"{label}.sealed.json", sealed)
    return checkpoint(label.upper() + "_SEAL",
                      status="SEALED" if all(s["evaluable"] for s in sealed) else "CHILD_ERROR",
                      seeds=[{k: v for k, v in s.items() if k not in ("valid", "excluded")} for s in sealed],
                      seal=pin(WORK / "outputs" / f"{label}.sealed.json"))


def solve():
    frozen_plan()
    first = read(OUT / "STAGE0.json")
    if first["status"] != "PASS":
        checkpoint("STAGE1", status="STOPPED_AT_SEED_CHECK", roots=[])
        checkpoint("STAGE2", status="NOT_TRIGGERED", roots=[])
        return
    threads = first["solver_threads"]
    workers = 2 // threads
    seeds, cap = (SEEDS, 700) if threads == 1 else (SEEDS[:4], 1050)

    deadline = check_stage("STAGE1", 4500)
    power = portfolio(EN400, seeds, cap, workers, deadline, "STAGE1")
    roots = [EN400]
    if not any(row["certificates"] for row in power["seeds"]):
        passed = power["status"] == "SEALED"
        checkpoint("STAGE1", status="NO_CERTIFICATE_POWER_GATE" if passed else "CHILD_ERROR",
                   roots=roots, power_gate=False, remaining_roots_skipped=True)
        checkpoint("STAGE2", status="NOT_TRIGGERED", roots=[], power_gate=False)
        return

    for english_seeds in (seeds, SEEDS[:4]):
        if awake() + duration(english_seeds, cap, workers) <= deadline:
            portfolio(EN391, english_seeds, cap, workers, deadline, "STAGE1")
            roots.append(EN391)
            break
    checkpoint("STAGE1", status="DONE" if EN391 in roots else "EN1_TIME_LIMIT",
               roots=roots, power_gate=True)

    deadline = check_stage("STAGE2", 4800)
    available = deadline - awake()
    required = duration(seeds, cap, workers) + duration(SEEDS[:2], 700, workers)
    checkpoint("STAGE2_SCHEDULE", mandatory_seconds=required, seconds_available=available,
               order=[P3, SHUFFLE, P4, P1])
    roots, skipped = [], {}
    for label, schedule, seconds in ((P3, seeds, cap), (SHUFFLE, SEEDS[:2], 700),
                                    (P4, seeds, cap), (P1, SEEDS[:2], 600)):
        if label == P1 and P4 in skipped:
            skipped[label] = "The no-loss arm is first in the frozen drop order"
            continue
        if awake() + duration(schedule, seconds, workers) > deadline:
            skipped[label] = "The complete arm cannot fit in the remaining Stage 2 awake time"
            continue
        portfolio(label, schedule, seconds, workers, deadline, "STAGE2")
        roots.append(label)
    checkpoint("STAGE2", status="DONE" if not skipped else "TIME_LIMIT", roots=roots, skipped=skipped)


if __name__ == "__main__":
    configure()
    action = sys.argv[1]
    if action == "stage0":
        stage0()
    elif action == "solve":
        solve()
    else:
        assert action == "campaign"
        solve()
        from sd1540_grade import grade
        grade()
