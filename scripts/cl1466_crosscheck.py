"""Rerun the published LAYOUTDEC watchdog cases with the frozen compact solver."""
import json
from pathlib import Path
import shutil
import subprocess
import sys

from cl1466_engine import LayoutCase
from cl1466_inputs import encode_case, packet_path
from cl1466_run import DRIVER, batches, committed_freeze, grade_job, replay_job
from cl1466_watch import OUT, WORK, checkpoint, remaining, setup
from sc1409_replay_io import parse, pin, read, verify, write

OWNER = Path("/Users/vycdev/code/NoitaEyePuzzle")
ARCHIVE = Path("results/layoutdec_1460_20261119")
REPORT = "notes/LAYOUTDEC_20261119.md"
PUBLISHED = "bb79c2f19"


def git_bytes(ref, path):
    return subprocess.check_output(["git", "show", f"{ref}:{path}"])


def published_json(path):
    return json.loads(git_bytes(PUBLISHED, path))


def archived(spec):
    path = OWNER / spec["path"]
    assert path.is_relative_to(OWNER / "generated/ld1460"), path
    return verify(spec | {"path": str(path)})


def prepare():
    main = committed_freeze()
    assert read(OUT / "STAGE4.json")["status"] in ("PASS", "FAIL")
    subprocess.run(["git", "merge-base", "--is-ancestor", PUBLISHED, "origin/main"], check=True)
    assert git_bytes(PUBLISHED, REPORT) == git_bytes("origin/main", REPORT)
    checkpoint("CROSSCHECK_START", status="PINNING", source_commit=PUBLISHED)
    protocol = published_json(ARCHIVE / "PROTOCOL.json")
    source_pins = published_json(ARCHIVE / "STAGE0_PINS.json")
    families = json.loads(git_bytes(PUBLISHED, protocol["family"]["path"]))["29"]
    by_id = {row["id"]: row["readers"] for row in families}
    assets = {Path(spec["path"]).name: spec for spec in main["selector"]["assets"]}
    original_assets = {Path(spec["path"]).name: spec for spec in source_pins["files"]
                       if spec["path"].startswith("generated/lf1458/assets/")}
    for name, row in assets.items():
        assert all(row[k] == original_assets[name][k] for k in ("bytes", "sha256"))

    cases = {}
    all_targets = set()
    for stage, tags in (("STAGE2", ("fi0_family_gate",)),
                        ("STAGE3", ("panel_en0", "panel_en1", "panel_null"))):
        historical = published_json(ARCHIVE / f"{stage}.json")["cases"]
        watchers = {tag for tag, row in historical.items()
                    if row.get("clause", {}).get("child", {}).get("watchdog") == "RSS_4_GiB"}
        assert watchers == set(tags)
        for tag in tags:
            entry = protocol["cases"][tag]
            old = historical[tag]["clause"]["child"]
            assert old["reaped"] and old["cap_seconds"] == main["solver_seconds_per_arm"]
            argv = old["argv"]
            packet = archived(entry["runtime"])
            expected_root = OWNER / "generated/ld1460/runs" / tag / "clause/root.json"
            expected_layout = expected_root.parent.parent / "readers.json"
            assert (Path(argv[5]), Path(argv[6]), Path(argv[10])) == (
                Path(packet["path"]), expected_root, expected_layout)
            sites = read(expected_layout)
            layout = (entry if "layout" in entry else protocol["cases"][entry["matched_to"]])["layout"]
            assert sites == by_id[layout]
            old_case = parse(packet["path"])
            assert not old_case.names and old_case.moves == {0: list(range(29))}
            assert [sum(x is not None for x in body) for body in old_case.crib] == main["known_prefixes"]
            assert read(expected_root)["status"] == "ROOT_COMPLETE"
            case = LayoutCase(**(vars(old_case) | {
                "lm": assets[Path(old_case.lm).name]["path"],
                "source_model": assets[Path(old_case.source_model).name]["path"],
            }), sites=sites)
            label = f"cross_{tag}"
            write(packet_path(label), encode_case(case))
            cases[label] = dict(layout=layout, old=old, runtime=packet, layout_source=pin(expected_layout),
                                root=pin(expected_root), adapted=pin(packet_path(label)),
                                answer=entry.get("answer"))
            all_targets.add(tag)
    assert len(all_targets) == 4
    checkpoint("CROSSCHECK_FREEZE", status="FROZEN", experiment=pin(main["pins"]["path"]),
               main_freeze=pin(OUT / "FREEZE.json"), script=pin(__file__), source_commit=PUBLISHED,
               worker_cap=main["solver_seconds_per_arm"], candidate_limit=main["candidate_limit"],
               cases=cases, source_packets_read_only=True)


def run():
    main = committed_freeze()
    freeze_path = OUT / "CROSSCHECK_FREEZE.json"
    assert git_bytes("HEAD", freeze_path) == freeze_path.read_bytes()
    freeze = read(freeze_path)
    verify(freeze["script"])
    verified = read(OUT / "STAGE4.json")
    assert verified["status"] in ("PASS", "FAIL")
    checkpoint("CROSSCHECK_RUN_START", status="RUNNING")
    cases = list(freeze["cases"])
    results, deferred = {}, []
    cap = freeze["worker_cap"]
    for i in range(0, len(cases), 2):
        if remaining() < cap + 500:
            deferred.extend(cases[i:])
            break
        labels = cases[i:i + 2]
        jobs = []
        for label in labels:
            row = freeze["cases"][label]
            verify(row["runtime"])
            root, case = verify(row["root"])["path"], verify(row["adapted"])["path"]
            jobs.append(replay_job(f"{label}_lean", DRIVER, cap, case, root,
                                   main["candidate_limit"], "lean"))
        measured = batches(jobs)
        outputs = {}
        for label in labels:
            out = WORK / "outputs" / f"{label}_lean.json"
            outputs[label] = pin(out) if out.exists() else None
        checkpoint(f"CROSSCHECK_BATCH{i//2 + 1}_SEALED", status="SEALED_BEFORE_GRADING",
                   children=measured, outputs=outputs)

        for label in labels:
            answer = freeze["cases"][label]["answer"]
            if answer:
                source = archived(answer)["path"]
                target = WORK / "answers" / f"{label}.json"
                shutil.copyfile(source, target)
                target.chmod(0o600)
                verify(answer | {"path": str(target)})
        grades = batches([grade_job(label, "lean") for label in labels])
        for label in labels:
            assert grades[f"grade_{label}_lean"]["returncode"] == 0
            results[label] = dict(child=measured[f"{label}_lean"], grader=grades[f"grade_{label}_lean"],
                                  **read(WORK / "outputs" / f"{label}_lean.grade.json"))
    checkpoint("CROSSCHECK", status="COMPLETE" if not deferred else "AWAKE_CAP_DEFERRED",
               cases=results, deferred=deferred)


if __name__ == "__main__":
    setup()
    try:
        {"prepare": prepare, "run": run}[sys.argv[1]]()
    except Exception as error:
        checkpoint("CROSSCHECK_ERROR", status="ERROR", reason=repr(error))
        raise
