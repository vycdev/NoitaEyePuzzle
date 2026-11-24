"""Run the frozen 760-letter panel and publish blind decisions in order."""

import argparse
import os
from pathlib import Path
import shutil
import signal
import subprocess
import sys

from jp1746_checks import REPORT, geometry
from jp1746_heldout import SEALED, bind_baseline, pair
import jp1746_solver as joint
from jp1746_solver import BASE, RUN, awake, digest, read, solve_case, sync_write, utc


PROTOCOL = REPORT / "SEALED_PROTOCOL.json"
INTAKE = REPORT / "SEALED_INPUTS.json"
DATA = BASE / "blind"
JOB_BUDGET_HOURS = 47


def git(*args, capture=False):
    result = subprocess.run(["git", *args], text=True, check=True, capture_output=capture, timeout=60)
    return result.stdout.strip() if capture else None


def publish(path):
    """Commit one decision and wait for that commit's push before the next."""
    if not subprocess.run(["git", "diff", "--quiet", "HEAD", "--", str(path)]).returncode:
        if subprocess.run(["git", "ls-files", "--error-unmatch", "--", str(path)],
                          stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL).returncode == 0:
            revision = git("log", "-1", "--format=%H", "--", str(path), capture=True)
            git("fetch", "origin", "main")
            if not subprocess.run(["git", "merge-base", "--is-ancestor", revision, "FETCH_HEAD"]).returncode:
                return revision
    git("add", "--", str(path))
    subprocess.run([sys.executable, "-B", "scripts/check_artifact_budget.py"], check=True, timeout=60)
    if subprocess.run(["git", "diff", "--cached", "--quiet", "--", str(path)]).returncode:
        git("commit", "--only", "-m",
            f"Seal joint 760-letter decision for {path.stem.removeprefix('BLIND_')}", "--", str(path))
    for _ in range(6):
        try:
            git("push", "origin", "main")
        except subprocess.CalledProcessError:
            git("pull", "--rebase", "origin", "main")
        else:
            return git("rev-parse", "HEAD", capture=True)
    raise RuntimeError("Decision commit could not be pushed after six attempts")


def verified():
    from ft1578_runtime import verify
    import pysolvers

    protocol, intake = read(PROTOCOL), read(INTAKE)
    assert protocol["status"] == "FROZEN_BEFORE_DRAWS"
    assert intake["status"] == "DRAWN_NO_SOLVER_RUNS" and tuple(intake["order"]) == SEALED
    for spec in (*protocol["code"], *protocol["controls"]):
        verify(spec)
    assert sys.version.split()[0] == protocol["python"]
    verify(protocol["native_sat"], Path(pysolvers.__file__))
    assets = RUN / "sealed" / "assets"
    for spec in protocol["assets"]:
        file = Path(spec["path"])
        bundled = assets / file.name
        verify(spec, bundled)
        if not file.exists():
            file.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(bundled, file)
        verify(spec)
    for item in intake["inputs"].values():
        verify(item["packet"])
        verify(item["root"])
    return protocol, intake


def answer_guard(event, args):
    if event == "open" and isinstance(args[0], (str, bytes, Path)):
        path = Path(os.path.abspath(os.fsdecode(args[0])))
        if "evaluator" in path.parts or any(part.endswith("-evaluator") for part in path.parts):
            raise PermissionError("Blind comparison uses solver-only inputs")


def prepare(intake, protocol, wall):
    from jp1746_heldout import BaselineBudget

    caps = protocol["v6_proposal_cpu_budget"]
    assert caps == 1800
    destination = DATA / "proposal"
    proposals = {}
    for label in SEALED:
        path = destination / f"{label}.json"
        if path.exists():
            proposals[label] = read(path)
            continue
        if joint.STOP or awake() >= wall:
            return None
        study, rule, limits, ladder, costs = bind_baseline()
        p, r = pair(intake, label)
        tag = f"jp1746-sealed-{label}-760"
        base, selected = None, None
        status = "READY"
        try:
            if label.endswith("-shuffle"):
                entry = proposals[label.removesuffix("-shuffle")]
                base = read(entry["base"]) if entry["base"] else None
                if base is None:
                    status = "NO_PARENT_PROPOSAL"
            else:
                base = study.select(tag, (p, r), limits, wall)
            if base:
                selected = study.revisions(tag, (p, r), base, rule, wall)
        except BaselineBudget:
            status = "PROPOSAL_CAP"
        base_path = ladder.output(tag + ".v3-selection")
        value = dict(label=label, base=str(base_path) if base_path.is_file() else None,
                     proposal=selected["proposal"]["path"] if selected else base["proposal"]["path"] if base else None,
                     cpu_seconds=sum(cost["cpu_seconds"] for cost in costs), status=status)
        sync_write(path, value)
        proposals[label] = value
    return proposals


def search(labels, proposals, intake, protocol, wall, resume):
    g = geometry()
    for label in labels:
        if joint.STOP or awake() >= wall:
            return
        output = DATA / label
        path = output / "PROGRESS.json"
        old = read(path) if path.exists() else None
        p, r = pair(intake, label)
        cpu = protocol["case_cpu_seconds"]
        cap = protocol["case_awake_seconds"]
        if old and (old["status"] in joint.DONE or old["cpu_seconds"] >= cpu or old["awake_seconds"] >= cap):
            continue
        if old and not resume:
            raise ValueError("Resume existing blind puzzle with --resume")
        limit = min(wall, awake() + cap - (old["awake_seconds"] if old else 0))
        job = dict(label=label, packet=str(p), root=str(r), proposal=proposals[label]["proposal"])
        solve_case(job, output, g, resume=bool(old), cpu_budget=cpu, wall=limit)


def seal(intake, protocol):
    decisions = {}
    for label in SEALED:
        folder = DATA / label
        path = folder / "PROGRESS.json"
        if not path.exists():
            break
        state = read(path)
        if state["status"] not in joint.DONE and state["cpu_seconds"] < protocol["case_cpu_seconds"] and (
                state["awake_seconds"] < protocol["case_awake_seconds"]):
            break
        witness = folder / "witness_0.json"
        decision = REPORT / f"BLIND_{label}.json"
        proposal = read(DATA / "proposal" / f"{label}.json")
        if not decision.exists():
            sync_write(decision, dict(case=label, status=state["status"], utc=utc(),
                                      packet=intake["inputs"][label]["packet"],
                                      root=intake["inputs"][label]["root"],
                                      witness_sha256=digest(witness) if witness.exists() else None,
                                      cpu_seconds=state["cpu_seconds"], awake_seconds=state["awake_seconds"],
                                      allocation_cpu_seconds=protocol["case_cpu_seconds"],
                                      allocation_awake_seconds=protocol["case_awake_seconds"],
                                      reason=state.get("reason"),
                                      proposal_cpu_seconds=proposal["cpu_seconds"],
                                      solver_sha256=state["fingerprint"]["solver"],
                                      completed_queries=state["completed_queries"], evaluator_opens=0))
        decisions[label] = publish(decision)
    return decisions


def run(resume):
    protocol, intake = verified()
    sys.addaudithook(answer_guard)
    workers = int(os.environ.get("LONGJOB_WORKERS", "1"))
    if workers not in (1, 2):
        raise ValueError("LONGJOB_WORKERS must be 1 or 2")
    signal.signal(signal.SIGTERM, joint.request_stop)
    signal.signal(signal.SIGINT, joint.request_stop)
    wall = awake() + JOB_BUDGET_HOURS * 3600 - 600
    manifest = dict(workers=workers, order=SEALED, phase="PROPOSALS", utc=utc(),
                    checkpoints={label: str(DATA / label / "PROGRESS.json") for label in SEALED})
    sync_write(DATA / "PROGRESS.json", manifest)
    proposals = prepare(intake, protocol, wall)
    if proposals is None:
        return
    manifest.update(phase="SEARCH", utc=utc())
    sync_write(DATA / "PROGRESS.json", manifest)
    child = None
    if workers == 2:
        child = os.fork()
        if child == 0:
            try:
                search(SEALED[1::2], proposals, intake, protocol, wall, resume)
            except BaseException:
                import traceback

                traceback.print_exc()
                os._exit(1)
            os._exit(0)
    try:
        search(SEALED[::workers], proposals, intake, protocol, wall, resume)
    finally:
        if child:
            if joint.STOP or sys.exc_info()[0] is not None:
                os.kill(child, signal.SIGTERM)
            _, status = os.waitpid(child, 0)
            if status:
                raise RuntimeError(f"Second blind worker exit status {status}")
    decisions = seal(intake, protocol)
    manifest.update(phase="DONE" if tuple(decisions) == SEALED else "CHECKPOINTED", utc=utc(),
                    published=decisions)
    sync_write(DATA / "PROGRESS.json", manifest)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--resume", action="store_true")
    run(parser.parse_args().resume)
