"""Split the frozen post-search replay into independent timed plant audits."""
import sys

import cf1453_evaluate as evaluator
import cf1453_run as runner
from cf1453_data import OUT, WORK, PLANTS, check, publish_check, verified
from cf1453_watch import Job, PYTHON, checkpoint, setup, supervise
from cn1420_stages import load_numpy
from sc1409_replay_io import pin, read


AMENDMENT = OUT / "UNION_AUDIT_RETRY.json"
SCRIPT = "scripts/cf1453_shards.py"


def lane(tags, suffix, include_fi0):
    results = {}
    for tag in tags:
        name = f"{suffix}_{tag}"
        timing = yield Job(
            f"union_{name}", runner.GRADING_SECONDS,
            lambda _: [PYTHON, "-B", SCRIPT, "one", tag, name, str(int(include_fi0))],
        )
        check(timing["returncode"] == 0, f"{tag} union audit timed out")
        path = WORK / "outputs" / f"union_{name}.json"
        results[tag] = dict(timing=timing, report=read(path), output=pin(path))
    return results


def sharded_union(suffix, include_fi0=False):
    shards = supervise(
        english=lane(("en0", "en1"), suffix, include_fi0),
        finnish=lane(("fi0", "fi1"), suffix, include_fi0),
    )
    shards = shards["english"] | shards["finnish"]
    controls = shards[PLANTS[0]]["report"]["controls"]
    check(all(s["report"]["controls"] == controls for s in shards.values()),
          "Control checks disagree between replay children")
    cases = {tag: shards[tag]["report"]["cases"][tag] for tag in PLANTS}
    scrambled = {tag: shards[tag]["report"]["scrambled"][tag] for tag in PLANTS}
    passes = sum(item["pass_98"] for item in cases.values())
    wrong = [tag for tag, result in cases.items() if result["union"]["c1"] and not result["pass_98"]]
    clean = all(result["c1"] is None for result in (*scrambled.values(), *controls.values()))
    children = {tag: {k: entry[k] for k in ("timing", "output")} for tag, entry in shards.items()}
    return dict(status="PASS_OPENED_PRACTICE" if passes >= 3 and clean and not wrong else "BELOW_HANDOFF",
                passes=passes, denominator=len(PLANTS), clean_controls=clean, wrong_returns=wrong, cases=cases,
                scrambled=scrambled, controls=controls, oracle_included=False, fi0_clause_included=include_fi0,
                children=children)


def main():
    action, *args = sys.argv[1:]
    if action == "one":
        tag, name, include_fi0 = args
        check(tag in PLANTS, "Unknown opened plant")
        load_numpy()
        evaluator.PLANTS = (tag,)
        evaluator.union(name, bool(int(include_fi0)))
        return
    if action == "freeze":
        failed = WORK / "outputs/union_primary.timing.json"
        timing = read(failed)
        check(timing["watchdog"] == "time" and timing["reaped"], "Unexpected prior audit failure")
        checkpoint("UNION_AUDIT_RETRY", status="FROZEN_REPLAY_ONLY", first_child=timing,
                   first_timing_pin=pin(failed), original_freeze=pin(OUT / "FREEZE.json"),
                   implementation=pin(SCRIPT),
                   change="Use the unchanged evaluator in one child per plant, two children at once. "
                          "Keep 240 s per child, replay all witnesses, and merge case results under C1. "
                          "The original combined evaluator did not reach an output before its watchdog.",
                   frozen_scope="Same settings, certificates, per-case decision rule, and grade. "
                                "No repeat of any search, repair, or control.")
        return
    publish_check(AMENDMENT, "origin/main")
    verified(read(AMENDMENT)["implementation"])
    def stage_checkpoint(name, **fields):
        return checkpoint("STAGE3_RETRY_START" if name == "STAGE3_START" else name, **fields)

    runner.union = sharded_union
    runner.checkpoint = stage_checkpoint
    runner.main()


if __name__ == "__main__":
    setup()
    main()
