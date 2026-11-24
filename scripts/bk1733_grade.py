"""Grade only the published run cases and compare their saved puzzle proposals."""

from contextlib import contextmanager
import os
import sys

import bk1726_runtime as rt
from bk1726_sealed import ORDER, classify, locked, path
from bk1730_preflight import evaluator_metadata
from bk1733_session import SHUFFLES, HOLDOUTS, FUTILITY, revision_for, verify_publication
from fl1714_develop import cpu_seconds
import ld1719_pipeline as pipeline
import ld1719_runtime as frozen
from ld1719_run import pair


@contextmanager
def opened_answer(spec):
    file = rt.ROOT / spec["path"]
    file.chmod(0o600)
    try:
        yield frozen.at(spec)
    finally:
        file.chmod(0o000)


def stored_menus(tag, case, truth, packet):
    from ss1686_moves import prefix_hits

    original = case.get("original_selection", case["selection"])
    selections = {"original": original, "final": case["selection"]}
    used = {letter for line in truth["plaintext"] for letter in line[:-1]}
    starts = [row["index"] for row in original["scores"] if "prefix_hits" in row]
    saved = [rt.read(rt.output(f"{tag}.start-{index:02d}")) for index in starts]
    assert saved and all(proposal and len(proposal["rankings"]) == len(truth["T"]) for proposal in saved)
    metrics = {}
    for route, selection in selections.items():
        proposal = rt.read(frozen.at(selection["proposal"]))
        wrong_rows = [i for i in sorted(used) if proposal["T"][i] != truth["T"][i]]
        missing = [i for i in wrong_rows if truth["T"][i] not in proposal["rankings"][i]]
        all_missing = [i for i in wrong_rows if all(truth["T"][i] not in candidate["rankings"][i]
                                                    for candidate in (*saved, proposal))]
        metrics[route] = dict(
            wrong_reset_names=[i for i, (left, right) in enumerate(zip(proposal["q"], truth["q"], strict=True))
                               if left != right],
            wrong_used_rows=wrong_rows, absent_from_selected_menu=missing,
            absent_from_all_completed_starts_and_selected=all_missing, completed_starts=starts,
            supplied_hits=prefix_hits(packet, proposal),
            planted_names_supplied_hits=prefix_hits(packet, dict(q=truth["q"], T=proposal["T"])),
            planted_rows_supplied_hits=prefix_hits(packet, dict(q=proposal["q"], T=truth["T"])),
        )
    return metrics


def diagnose(tag, pair_paths, answer, case, end):
    """Run the same two planted-component probes with launch margins on both arms."""
    selected = case["selection"]
    proposal = frozen.at(selected["proposal"])
    comparison = rt.output(f"{tag}.comparison")
    timing = rt.launch("ld1719_oracle.py", (pair_paths[0], answer, proposal, comparison),
                       f"{tag}-comparison", 60, end)
    if not frozen.good(timing):
        raise RuntimeError(f"Comparison worker failed: {timing['log']['path']}")
    result = rt.read(comparison) | dict(comparison_timing=timing)
    truth, packet = rt.read(answer), rt.read(pair_paths[0])
    for index, (field, key_field) in enumerate((("rows", "T"), ("names", "q"))):
        now = rt.awake()
        field_end = now + (end - now) / (2 - index)
        cap = min(180, field_end - now - 4)
        if cap < 3:
            result[field] = dict(status="UNRUN_HARD_LIMIT")
            continue
        target = rt.output(f"{tag}.oracle-{field}")
        args = lambda invoked: ("oracle", *pair_paths, proposal, answer, target, field, invoked, cap, os.getpid())
        timing = rt.launch("ld1719_worker.py", args, f"{tag}-oracle-{field}", cap, field_end)
        raw = rt.read(target) or {}
        status = raw.get("status", "ERROR")
        if timing["watchdog"] == "time" and status != "REPLAY":
            status = "TIME_CAP"
        check = result[field] = dict(status=status, timing=timing)
        if status == "REPLAY":
            assert raw["certificate"]["witness"][key_field] == truth[key_field]
            check["grade"] = pipeline.grade(dict(primary=dict(status=status, raw=rt.pin(target))),
                                            packet, truth, f"{tag}.oracle-{field}-engine")
        if check.get("grade", {}).get("qualifying"):
            continue
        root = rt.read(pair_paths[1])
        n = len(truth["q"])
        start = len(truth["T"]) * n if field == "names" else 0
        fixed = truth["q"] if field == "names" else [(x + 1) % n for row in truth["T"] for x in row]
        for i, x in enumerate(fixed, start):
            assert root["root_domains"][i] & (1 << x)
            root["root_domains"][i] = 1 << x
        fixed_root = rt.output(f"{tag}.oracle-{field}-root")
        rt.write(fixed_root, root)
        cap = min(180, field_end - rt.awake() - 4)
        if cap < 3:
            check["repair_status"] = "UNRUN_HARD_LIMIT"
            continue
        repair = pipeline.repair(f"{tag}.oracle-{field}", (pair_paths[0], fixed_root), selected, cap, field_end)
        check["repair"] = repair
        if repair["status"] == "LEGAL_KEY":
            assert rt.read(frozen.at(repair["raw"]))["key"][key_field] == truth[key_field]
            check["repair_grade"] = pipeline.grade(dict(repair=repair), packet, truth, f"{tag}.oracle-{field}-repair")
    return result


def grade(session, seal):
    full = seal["status"] == "ALL_DECISIONS_PUSHED"
    stopped = seal["status"] == "FUTILITY_DECISIONS_PUSHED"
    assert (full or stopped) and not seal["remaining"]
    assert set(seal["finished"]) == set(ORDER) - (set(HOLDOUTS) if stopped else set())
    assert seal["held_out"] == (list(HOLDOUTS) if stopped else [])
    end = frozen.hard_end() - 240
    assert rt.awake() < end
    free = rt.free_disk()
    protocol, intake = map(rt.read, (path("FREEZE"), path("SEALED_INPUTS")))
    assert rt.bind() == protocol["budgets"]
    paths = [(revision, path(seal["tags"][label])) for label, revision in seal["finished"].items()]
    checkpoint = path(f"SESSION{session}")
    paths.append((revision_for(checkpoint), checkpoint))
    if stopped:
        paths.append((seal["futility_commit"], FUTILITY))
    remote = verify_publication(paths)
    decisions = {label: rt.read(path(seal["tags"][label])) for label in ORDER if label in seal["finished"]}
    controls = {label: decisions[label]["case"] for label in SHUFFLES}
    tiers = classify(controls)
    assert sum(map(len, tiers.values())) == len(controls) == 2
    assert all(case["timing"]["cap_awake_seconds"] == protocol["budgets"]["shuffle_cap"]
               for case in controls.values())
    if stopped:
        assert all(decisions[label]["status"] == "NO_KEY" for label in ("en0", "fi0"))
    plant_labels = [label for label in decisions if label not in SHUFFLES]
    specs = {label: intake["answer_commitments"][seal["tags"][label]] for label in plant_labels}
    pairs = {label: pair(intake["inputs"][seal["tags"][label]]) for label in plant_labels}
    metadata = evaluator_metadata(intake, rt.read(path("SESSION1")))
    untouched = {spec["path"].rsplit("/", 1)[-1] for spec in intake["answer_commitments"].values()
                 if spec not in specs.values()}
    untouched.add(intake["source_commitment"]["path"].rsplit("/", 1)[-1])
    untouched_before = {name: metadata[name] for name in sorted(untouched)}
    rt.checkpoint(f"STAGE2_S{session}_START", status="RUN_DECISIONS_VERIFIED_ON_ORIGIN", origin_main=remote,
                  decisions=seal["finished"], deadline_awake=end, free_bytes=free,
                  answers_to_open=plant_labels, untouched_metadata=untouched_before)
    os.environ.pop("BK1726_CLOSED", None)
    results = {}
    for label, spec in specs.items():
        tag = seal["tags"][label]
        with opened_answer(spec) as file:
            results[label] = pipeline.grade(decisions[label]["case"], rt.read(pairs[label][0]), rt.read(file), tag)
        check = results[label]
        if check["qualifying"]:
            assert check["correct"] >= 1007 and check["forward"] and check["reverse"] and check["messages"] == 9
    locked(intake)
    count = sum(row["qualifying"] for row in results.values())
    passed = full and count >= protocol["acceptance"]["min_plants"] and not tiers["legal_key"]
    panel_cpu = cpu_seconds([decision["case"] for decision in decisions.values()])
    grade_receipt = f"STAGE2_S{session}_GRADE"
    rt.checkpoint(grade_receipt, status="PASS_PRACTICE" if passed else "DID_NOT_PASS",
                  qualifying=count, graded_plants=len(results), panel_plants=4, held_out=seal["held_out"],
                  grades=results, shuffles=tiers, decisions=seal["finished"], panel_cpu_seconds=panel_cpu,
                  readability="Legal puzzle replay exists" if any(d["status"] == "LEGAL_KEY" for d in decisions.values())
                  else "No legal replay produced by the frozen panel.")
    oracle_receipt = f"STAGE2_S{session}_ORACLE"
    misses = [label for label, row in results.items() if not row["qualifying"]]
    diagnoses = {}
    for index, label in enumerate(misses):
        tag = seal["tags"][label]
        case = decisions[label]["case"]
        with opened_answer(specs[label]) as answer:
            packet = rt.read(pairs[label][0])
            menus = stored_menus(tag, case, rt.read(answer), packet)
            now = rt.awake()
            case_end = min(now + 425, now + (end - now) / (len(misses) - index))
            try:
                diagnosis = diagnose(tag, pairs[label], answer, case, case_end)
                assert diagnosis["wrong_names"] == menus["final"]["wrong_reset_names"]
                assert diagnosis["wrong_used_rows"] == menus["final"]["wrong_used_rows"]
                diagnosis["status"] = "COMPLETE"
            except TimeoutError as exc:
                diagnosis = dict(status="AWAKE_LIMIT", reason=str(exc))
            diagnoses[label] = dict(diagnosis, menus=menus)
        locked(intake)
        rt.checkpoint(oracle_receipt, status="RUNNING", diagnoses=diagnoses)
    untouched_after = {}
    for name, previous in untouched_before.items():
        file = frozen.EVALUATOR / name
        meta = file.stat()
        untouched_after[name] = dict(mode="000", bytes=meta.st_size, atime=meta.st_atime,
                                     mtime=meta.st_mtime, ctime=meta.st_ctime)
        assert untouched_after[name] == previous
    locked(intake)
    assert rt.awake() < end
    rt.checkpoint(oracle_receipt, status="COMPLETE" if all(row["status"] == "COMPLETE" for row in diagnoses.values())
                  else "AWAKE_LIMIT", diagnoses=diagnoses, report_only=True, probe_awake_seconds_per_miss=425,
                  launcher_margin_awake_seconds=4,
                  oracle_cpu_seconds=cpu_seconds(list(diagnoses.values())),
                  untouched_metadata=untouched_after, evaluator_relocked=True)
    return frozen.publish([path(f"STAGE2_S{session}_START"), path(grade_receipt), path(oracle_receipt),
                           rt.ROOT / "scripts/bk1733_grade.py"],
                          f"Grade the sealed 720-letter practice panel after session {session}")


def main(session):
    rt.setup(path(f"STAGE0_S{session}_START"))
    seal = rt.read(path(f"SESSION{session}"))
    if seal["status"] in ("ALL_DECISIONS_PUSHED", "FUTILITY_DECISIONS_PUSHED"):
        print("Grade pushed", grade(session, seal), flush=True)


if __name__ == "__main__":
    main(int(sys.argv[1]))
