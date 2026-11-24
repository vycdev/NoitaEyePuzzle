"""Freeze, package, and request the blind panel after the opened comparison passes."""

import argparse
from pathlib import Path
import shutil
import subprocess
import sys

from jp1746_blind import INTAKE, JOB_BUDGET_HOURS, PROTOCOL, git
from jp1746_checks import REPORT, record
from jp1746_heldout import SEALED, V6_RULE
from jp1746_model import GEOMETRY, REPAIRS
from jp1746_solver import BRIDGE, RUN, awake, digest, read, sync_write


REQUEST_PATH = Path("results/longjob/generated/REQUEST.json")
NATIVE = Path("generated/shuffleproof43_1710/sp1710_assets")
BUNDLE = REPORT / "SEALED_BUNDLE.json"


def check_gate():
    assert read(REPORT / "STAGE3A.json")["status"] == "PASS"
    end = read(REPORT / "START.json")["awake_deadline"]
    if awake() >= end:
        raise TimeoutError("Task's measured awake deadline reached")


def published(path):
    revision = git("log", "-1", "--format=%H", "--", str(path), capture=True)
    assert revision and git("show", f"{revision}:{path}", capture=True) == path.read_text().strip()
    assert not subprocess.run(["git", "merge-base", "--is-ancestor", revision, "origin/main"]).returncode
    return revision


def freeze():
    from ft1578_runtime import pin, verify
    from jp1746_heldout import ALTERNATE_PUBLIC, PUBLIC
    import pysolvers

    check_gate()
    if PROTOCOL.exists():
        raise FileExistsError(PROTOCOL)
    record("STAGE3B_START", status="OPENED_PASS")
    v6 = read(V6_RULE)
    controls = [GEOMETRY, REPAIRS, V6_RULE, Path("results/hidden57_1712_20261124/FREEZE.json")]
    step_sources = [source for source in sorted(Path("scripts").glob("jp1746_*"))
                    if source.suffix in {".py", ".cpp"}]
    dependencies = ("cg1426_pool", "cl1466_engine", "cs1464_engine", "dc1483_lean",
                    "fm1577_common", "ft1578_runtime", "kn25_1493_eager", "sc1409_replay_io",
                    "sc1409_replay_sat", "sc1409_sat", "w4r1482_paths", "dt1568_prepare",
                    "px1695_packets", "eg1279_generator", "cr1413_prepare", "nj1606_common")
    code = [pin(source) for source in step_sources + [Path(f"scripts/{x}.py") for x in dependencies]]
    sources = {label: pin(root / f"{label[:2]}1.txt") for root, index in (
        (PUBLIC, "0"), (ALTERNATE_PUBLIC, "1")) for label in (f"en{index}", f"fi{index}")}
    assets = [verify(v6["memory"]), verify(v6["order_library"]),
              *[pin(NATIVE / name) for name in ("rank.dylib", "deadline.dylib", "sp1710_root.dylib")],
              pin(BRIDGE)]
    # The existing native artifacts are executable libraries and remain ignored.
    record("SEALED_PROTOCOL", status="FROZEN_BEFORE_DRAWS", cards=57, supplied=760,
           order=SEALED, plants=dict(en=2, fi=2), matched_shuffles=2, workers=2,
           max_job_awake_hours=JOB_BUDGET_HOURS, case_cpu_seconds=9 * 3600,
           case_awake_seconds=14 * 3600, v6_proposal_cpu_budget=1800, code=code, assets=assets,
           controls=[pin(path) for path in controls], sources=sources,
           python=sys.version.split()[0], native_sat=pin(Path(pysolvers.__file__)),
           success_rule="At least three of four synthetic plants with 1,007/1,027 or better and "
                        "legal exact re-encryption of all nine messages, with no key from either shuffle.",
           source_rule="Pinned local public prose, independent fresh openings and full S3 copy projection "
                       "with two source edits, L1249 and the 57-card floor readers.",
           null_rule="Repeat the opened comparison's histogram-preserving matched suffix shuffle. Allocate "
                     "the same full budget as for plants. A completed proof may finish before the cap.",
           search_rule="Unrestricted joint model. Use the frozen v6 proposal or proceed without preferences "
                       "if proposal preparation consumes its allocation.",
           publication_rule="Push each solver-only decision in the listed order. Keep evaluator files "
                            "closed until every decision has been pushed. Results are synthetic practice.")


def package():
    from ft1578_runtime import pin, verify

    check_gate()
    commitment = published(PROTOCOL)
    protocol = read(PROTOCOL)
    entries = []
    destination = RUN / "sealed" / "assets"
    destination.mkdir(exist_ok=True)
    intake = read(INTAKE)
    assert intake["status"] == "DRAWN_NO_SOLVER_RUNS"
    for spec in protocol["assets"]:
        original = Path(verify(spec)["path"])
        target = destination / original.name
        if not target.exists():
            shutil.copyfile(original, target)
        verify(spec, target)
        entries.append(pin(target))
    record("SEALED_BUNDLE", status="LOCAL", protocol_commit=commitment,
           protocol_sha256=digest(PROTOCOL), intake_sha256=digest(INTAKE),
           solver_packets=6, closed_answers=4, local_assets=entries)


def request():
    check_gate()
    protocol_commit, packet_commit = published(PROTOCOL), published(INTAKE)
    assert read(BUNDLE)["intake_sha256"] == digest(INTAKE)
    spec = dict(name="jointpair_1746", step=1746, workers=2, max_hours=JOB_BUDGET_HOURS,
                command=[sys.executable, "-B", "scripts/jp1746_blind.py", "--resume"],
                purpose="Run the six frozen synthetic 760-letter puzzles, including both matched shuffles, "
                        "and push solver-only decisions in the frozen order.")
    try:
        REQUEST_PATH.parent.mkdir(parents=True, exist_ok=True)
        draft = RUN / "jointpair_1746.REQUEST.json"
        sync_write(draft, spec)
        # Same checkout and filesystem. Link the completed request without clobbering a queue entry.
        import os

        os.link(draft, REQUEST_PATH)
    except FileExistsError:
        record("STAGE3B", status="QUEUE_FILE_OCCUPIED", request=str(REQUEST_PATH),
               protocol_commit=protocol_commit, packet_commit=packet_commit)
    else:
        record("STAGE3B", status="REQUEST_WRITTEN", request=spec, path=str(REQUEST_PATH),
               protocol_commit=protocol_commit, packet_commit=packet_commit,
               request_sha256=digest(draft))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=["freeze", "package", "request"])
    action = parser.parse_args().stage
    {"freeze": freeze, "package": package, "request": request}[action]()
