"""Check the sealed core traces with a separate exact hitting-set recursion."""

from functools import lru_cache

from ch1704_inputs import MAIN, REGRESSION, taskfile
from ch1704_run import OUT, journal, stamp
from ft1578_runtime import read, verify


def mask(rows):
    return sum(1 << row for row in rows)


def bits(value):
    while value:
        bit = value & -value
        yield bit
        value ^= bit


@lru_cache(maxsize=None)
def can_hit(cores, bound):
    if not cores:
        return True
    if not cores[0] or not bound:
        return False
    # Any hitting set must take at least one row from this shortest core.
    return any(can_hit(tuple(core for core in cores if not core & row), bound - 1)
               for row in bits(cores[0]))


def verify_decision(trial, grade):
    label = trial["label"]
    if not trial.get("journal"):
        return dict(label=label, status=trial["status"])
    verify(trial["journal"], taskfile(label, "events.jsonl"))
    history = journal(label)
    cores = set()
    supported_by_grade = grade is not None
    truth = mask(grade["first"]["used_wrong"]) if supported_by_grade else None
    for event in history:
        chosen = mask(event["freed"])
        assert all(core & chosen for core in cores)
        if event["status"] == "UNSAT":
            core, raw = mask(event["core"]), mask(event["raw_core"])
            assert not (chosen & raw or core & ~raw) and core not in cores
            assert truth is None or truth & core
            cores.add(core)
    assert len(cores) == trial["distinct_cores"]
    ordered = tuple(sorted(cores, key=lambda x: (x.bit_count(), x)))
    lower = trial["lower_bound"]
    if lower is None:
        assert 0 in cores
    else:
        witness = mask(trial["witnessed_minimum_hit"])
        assert witness.bit_count() == lower and all(witness & core for core in ordered)
        if lower:
            assert not can_hit(ordered, lower - 1)
    if trial["status"] == "CERTIFIED":
        branch = trial["certificate_branch"]
        assert branch["independent"]["legal"] and len(branch["freed"]) >= lower
        assert grade and grade["certified"]["same_plaintext"]
    can_hit.cache_clear()
    return dict(label=label, status="VERIFIED", cores=len(ordered), lower_bound=lower,
                every_core_met_by_graded_used_errors=supported_by_grade)


def verify_all():
    pilot = read(OUT / "STAGE2.json")
    main = read(OUT / "STAGE3.json")
    optional = read(OUT / "STAGE4.json")
    grade = read(OUT / "GRADE.json")["cases"]
    cases = [read(OUT / "STAGE0.json")["prior_pilot"], *pilot["trials"], pilot["real_first"]]
    if main.get("decisions_sealed"):
        pair = main["trials"][:2]
        assert [row["label"] for row in pair] == list(MAIN[:2])
        if all("timing" in row for row in pair):
            assert pair[0]["timing"]["cap_awake_seconds"] == pair[1]["timing"]["cap_awake_seconds"]
        cases.extend(main["trials"])
    if optional["status"] == "REPORTED":
        cases.append(optional["trial"])
    assert cases[0]["label"] == REGRESSION
    checks = [verify_decision(trial, grade.get(trial["label"])) for trial in cases]
    stamp("VERIFY", status="PASS", trials=checks)


if __name__ == "__main__":
    verify_all()
