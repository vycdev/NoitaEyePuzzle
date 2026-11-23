"""Copy pinned 43-card practice inputs and build the new opened comparison."""
from cl1466_engine import load_case
from ds1484_packets import graph
from h43_1607_packets import shuffle_checks
from nj1606_common import CUTS_960, check_packet, protected_positions, shuffle
from px1695_packets import answer_path, build, select_sources
from px1695_runtime import (ASSETS, OUT, PRIOR, ROOT, TMP, awake, boundary, checkpoint, child, committed,
                            copy, inputs, pin, read, setup, success, verify)

OPENED = ("43-fi-960", "43-pilot-en-960", "43-pilot-en-new-960")
LONG_STATUS = "long job: fulltextlong_1578_20261122 running, accepted 11-22 00:21Z, cap 48.0 h, log ~/eyeloop/longjob/job.log"


def null_for(tag, seed):
    path, root = inputs(tag)
    null_path, null_root = inputs(tag + "-shuffle")
    plant = read(path)
    protected = protected_positions()
    null, messages = shuffle(plant, CUTS_960, protected, seed)
    changed = shuffle_checks(plant, null, CUTS_960, protected, messages)
    from px1695_runtime import write

    write(null_path, null)
    check_packet(null, 43)
    assert graph(load_case(path).packet()) == graph(load_case(null_path).packet())
    if not null_root.exists():
        null_root.hardlink_to(root)
    assert pin(root)["sha256"] == pin(null_root)["sha256"]
    return dict(packet=pin(null_path), root=pin(null_root),
                shuffle=dict(seed=seed, protected=len(protected), changed=changed, messages=messages))


def run():
    end = boundary("STAGE0")
    prior_freeze = PRIOR / "FREEZE.json"
    freeze_commit = committed(prior_freeze)
    frozen = read(prior_freeze)
    for spec in frozen["dependencies"].values():
        verify(spec)
    assets = [copy(spec, ASSETS / name.rsplit("/", 1)[1]) for name, spec in frozen["dependencies"].items()
              if name.startswith("generated/smoothseed43_1691/assets/")]
    assert len(assets) == 7
    opened_receipt = read(PRIOR / "STAGE0.json")
    rows, answers = {}, {}
    for index, tag in enumerate(OPENED[:2]):
        historical = opened_receipt["inputs"][tag]
        packet, root = inputs(tag)
        answer = historical.get("answer") or opened_receipt["english_builder"]["answer_commitments"][tag]
        rows[tag] = dict(packet=copy(historical["packet"], packet), root=copy(historical["root"], root))
        answers[tag] = copy(answer, answer_path(tag))
        answer_path(tag).chmod(0o600)
        rows[tag + "-shuffle"] = null_for(tag, 1695000900 + index)
    source = OUT / "PILOT_SOURCES.json"
    if not source.exists():
        select_sources(("pilot-en-new",), source)
    assert read(source)["works"]["pilot-en-new"]["id"] != "PG:76681"
    prepared = TMP / "opened-build.json"
    if not prepared.exists():
        build(43, source, prepared, end, matched=True)
    fresh = read(prepared)
    rows.update(fresh["inputs"])
    answers.update(fresh["answer_commitments"])
    checks = {}
    for tag in OPENED:
        packet, root = inputs(tag)
        result = TMP / f"{tag}.known-key.json"
        timing = child("sp1665_checks.py", ("keyed", result, packet, root, answer_path(tag)),
                       f"known-{tag}", min(180, end-awake()))
        success(timing)
        record = read(result)
        assert record["status"] == "PASS" and record["planted_prefix_sat"] and record["changed_prefix_unsat"]
        assert record["physical"] == dict(messages=9, letters=1027, decoded=True, forward=True, reverse=True)
        assert sum(x is not None for body in read(packet)["crib"] for x in body) == 960
        checks[tag] = record | dict(timing=timing, supplied=960)
    checkpoint("STAGE0", status="PASS", assets=assets, checks=checks, inputs=rows, answers=answers,
               new_plant_controls=fresh["controls"], freeze_1691=pin(prior_freeze),
               verified_frozen_dependencies=len(frozen["dependencies"]), freeze_1691_commit=freeze_commit,
               long_job_status=LONG_STATUS)


if __name__ == "__main__":
    setup()
    run()
