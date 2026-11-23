"""Apply the owner floor formula when a correct singleton has no stock margin."""

from pathlib import Path

from ca1670_calibrate import OUT, WORK, configure, outcomes_for, protocol, stage_check
from fm1577_common import read, utc, write
from se1669_run import committed
from sr1652_runtime import checked, pin, stage


def apply_singleton_clarification():
    stage_check()
    prior = protocol()
    correction = committed(OUT / "SINGLETON_CLARIFICATION.json")
    assert read(checked(correction))["harness"] == pin(Path(__file__).resolve())
    original = read(OUT / "CALIBRATION.json")
    outcomes = outcomes_for(prior["calibration"])
    singletons = []
    for label in original["eligible_but_without_comparable_leader"]:
        query = outcomes[label]["pools"]["query"]
        if (query["stock"]["candidates"] == 1 and query["stock"]["lift"] is None
                and query["leader_grade"]["qualified"] and query["leader_grade"]["exact_messages"] == 9):
            singletons.append(label)
    blocked = sorted(set(original["eligible_but_without_comparable_leader"]) - set(singletons))
    gap = original["gap"]
    eligible = (len(original["usable"]) >= 2 and not blocked and gap is not None
                and gap >= prior["rule"]["minimum_gap"])
    floor = ((original["weakest_correct_leader"][0] + original["strongest_control"][0]) / 2
             if eligible else None)
    result = original | dict(utc=utc(), status="PASS" if eligible else "STOP", floor=floor,
        original_calibration=pin(OUT / "CALIBRATION.json"), clarification=correction,
        qualified_singletons_without_margin=singletons, eligible_but_without_comparable_leader=blocked)
    write(OUT / "FLOOR_DECISION.json", result)
    if eligible:
        base = read(checked(prior["prior_freeze"]))
        stock = base["stock"]
        revised = base | dict(stock=stock | dict(rule=stock["rule"] | dict(min_lift=floor)))
        for directory in (OUT, WORK):
            path = directory / "FREEZE840.json"
            if path.exists():
                assert read(path) == revised
            else:
                write(path, revised)


if __name__ == "__main__":
    configure()
    with stage("Stage 2 owner floor formula and singleton clarification"):
        apply_singleton_clarification()
