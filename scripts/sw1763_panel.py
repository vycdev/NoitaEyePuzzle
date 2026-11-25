"""Verify, run and grade the locked six-packet W4 practice panel."""
from collections import deque
from datetime import datetime
from hashlib import sha256
from pathlib import Path
import subprocess
import sys
import time

from ft1578_runtime import (
    GIB, ROOT, awake, environment, free_disk, interruptible, pin, read, utc, write,
)

WORK = ROOT / "generated/sealw4_1763"
OUT = ROOT / "results/sealw4_1763_20261125"
ARCHIVE = ROOT / "results/width83_1758_20261125"
PROTOCOL = "914cb3be0"
COMMITMENTS = "891417baf"
CONTROL_PAIRS = (
    ("sealed-w4-en0-shuffle", "sealed-w4-fi0-shuffle"),
    ("sealed-w4-en0", "sealed-w4-fi0"),
    ("sealed-w4-en1", "sealed-w4-fi1"),
)
TAGS = tuple(tag for pair in CONTROL_PAIRS for tag in pair)
TERMINAL = {"CERTIFIED", "PROVED_KEYLESS"}
CAPS = {"TIME_CAP", "CPU_CAP", "FOOTPRINT_CAP"}
START_UTC = "2026-11-25T07:14:42+00:00"


def git(*args):
    return subprocess.check_output(["git", *args], cwd=ROOT)


def digest(data):
    return dict(bytes=len(data), sha256=sha256(data).hexdigest())


def entries(node):
    if isinstance(node, dict):
        if {"path", "bytes", "sha256"} <= node.keys():
            yield node
        for item in node.values():
            yield from entries(item)
    elif isinstance(node, list):
        for item in node:
            yield from entries(item)


def configure():
    import w83_1758_run as run
    import w83_1758_runtime as runtime

    # Keep the frozen inputs and binary assets in their original locations.
    # Redirect only controller outputs, logs and scratch to this step.
    runtime.OUT = run.OUT = OUT
    runtime.WORK = run.WORK = WORK
    for path in (OUT, WORK / "logs", WORK / "solve"):
        path.mkdir(parents=True, exist_ok=True)
    ignore = WORK / ".gitignore"
    if not ignore.exists():
        ignore.write_text("*\n")
    environment(WORK / "tmp")
    interruptible()
    return run


def preflight(run):
    if not (OUT / "START.json").exists():
        elapsed = (datetime.fromisoformat(utc()) - datetime.fromisoformat(START_UTC)).total_seconds()
        write(OUT / "START.json", dict(start_utc=START_UTC, start_awake=awake() - elapsed,
                                      hard_awake_seconds=14400))
    run.begin("STAGE0")
    errors, checked = [], {}
    revisions = {
        PROTOCOL: ARCHIVE / "FREEZE.json",
        COMMITMENTS: ARCHIVE / "SEALED_INPUTS.json",
    }

    def compare(relative, reference, expected, actual):
        if expected != actual:
            errors.append(dict(path=relative, reference=reference, expected=expected, actual=actual))

    def check(spec, *, revisions=()):
        relative = spec["path"]
        if "evaluator" in Path(relative).parts:
            raise ValueError(f"Preflight attempted to access a deferred path: {relative}")
        path = ROOT / relative
        assert path.resolve().is_relative_to(ROOT)
        expected = {k: spec[k] for k in ("sha256", "bytes")}
        actual = pin(path) if path.is_file() else None
        compare(relative, "working tree", expected,
                {k: actual[k] for k in expected} if actual else None)
        git_revisions = []
        for revision in revisions:
            if git("ls-tree", revision, "--", relative):
                compare(relative, revision, expected, digest(git("show", f"{revision}:{relative}")))
                git_revisions.append(revision)
        checked[relative] = dict(**expected, git_revisions=git_revisions)

    for revision, path in revisions.items():
        subprocess.run(["git", "merge-base", "--is-ancestor", revision, "origin/main"],
                       cwd=ROOT, check=True)
        relative = str(path.relative_to(ROOT))
        compare(relative, revision, digest(git("show", f"{revision}:{relative}")),
                digest(path.read_bytes()) if path.is_file() else None)

    if not errors:
        frozen, sealed = (read(path) for path in revisions.values())
        assert sealed["protocol_commit"] == git("rev-parse", PROTOCOL).decode().strip()
        assert set(sealed["packets"]) == set(TAGS)
        answers = [entry["evaluator_commitment"] for entry in sealed["packets"].values()
                   if "evaluator_commitment" in entry]
        assert len(answers) == 4
        for spec in (*entries(frozen), *entries(sealed)):
            if spec not in answers:
                check(spec, revisions=revisions)
        if not errors:
            from sd1716_packets import source_info

            for src in frozen["sources"].values():
                _, replay = source_info(ROOT / src["source"]["path"])
                compare(src["source"]["path"], "frozen normalized source",
                        src["normalized_sha256"], replay["normalized_sha256"])
            baseline = read(ROOT / frozen["baseline"]["path"])
            for spec in entries(baseline):
                check(spec, revisions=("9a573a639",))
            check(dict(path="scripts/sh1723_footprint.c",
                       **digest(git("show", "6ceee4c52:scripts/sh1723_footprint.c"))),
                  revisions=("6ceee4c52",))
        assert frozen["width"] == 4 and frozen["cards"] == 83
        assert frozen["starts"] == list(range(16)) and frozen["start_awake_cap"] == run.START_CAP
        assert frozen["workers"] == 2 and frozen["exact_cpu_cap"] == run.EXACT_CAP
        assert frozen["combined_cpu_cap"] == run.SEARCH_CAP
        assert frozen["launch_disk_floor_bytes"] == 6 * GIB
        assert frozen["pre_exec_footprint_bytes"] == run.runtime.LIMIT == 5 * GIB

    guard = None
    disk = free_disk()
    if not errors:
        # The existing helper sets the hard limit in posix_spawn's exec attributes.
        # This process checks the inherited limit without running any search.
        launcher = run.ASSETS / "footprint"
        python = ("import sys; sys.path.insert(0, 'scripts'); "
                  "from w83_1758_runtime import check_limit; check_limit(5368709120)")
        guard = subprocess.run([str(launcher), str(5 * GIB), "10", sys.executable, "-B", "-c", python],
                               cwd=ROOT, capture_output=True, text=True)
        guard = dict(returncode=guard.returncode, stdout=guard.stdout, stderr=guard.stderr)
        if (guard["returncode"] or "FOOTPRINT_ACTIVE 5368709120\n" not in guard["stdout"]
                or "task_footprint_limit_bytes=5368709120" not in guard["stderr"]):
            errors.append(dict(path=str(launcher.relative_to(ROOT)), reference="pre-exec guard",
                               actual=guard))
    run.checkpoint("STAGE0", status="BLOCKED" if errors else "PASS", mismatches=errors,
                   checks=checked, checked_paths=len(checked), checked_commit_manifests=list(revisions),
                   free_bytes=disk, guard=guard, evaluator_files_opened=0)
    return not errors


def run_packet(run, tag):
    run.begin(f"CASE_{tag}")
    shuffle = tag.endswith("-shuffle")
    outcomes = {}
    for index in range(16):
        timing = yield run.launch_start(tag, 4, index)
        outcomes[index] = timing
        print(f"{tag} start {index:02d} {timing['status']} {timing['cpu_seconds']:.2f} CPU s",
              flush=True)
        if timing["status"] in {"ERROR", "STAGE_TIME_LIMIT"}:
            break
    selection = run.select_proposals(tag, outcomes)
    trials = []
    if selection["status"] == "SELECTED" and run.remaining() > run.runtime.RESERVE:
        timing = yield run.launch_engine(tag, 4, "exact", run.EXACT_CAP)
        exact = run.engine_verdict(tag, 4, "exact", timing)
        trials.append(exact)
        if (shuffle or exact["status"] not in TERMINAL) and run.remaining() > run.runtime.RESERVE:
            cap = min(run.SEARCH_CAP, max(1, run.SEARCH_CAP - timing["cpu_seconds"]))
            timing = yield run.launch_engine(tag, 4, "ranked", cap)
            trials.append(run.engine_verdict(tag, 4, "ranked", timing))

    final = next((trial for trial in trials if trial["status"] == "CERTIFIED"), None)
    if final is None:
        final = next((trial for trial in trials if trial["status"] == "PROVED_KEYLESS"),
                     trials[-1] if trials else dict(status=selection["status"]))
    search_cpu = sum(trial["worker"]["cpu_seconds"] for trial in trials)
    decided = selection["status"] == "SELECTED" and final["status"] in TERMINAL | CAPS
    if shuffle and (len(trials) != 2 or (final["status"] in CAPS and search_cpu < run.SEARCH_CAP - 2)):
        decided = False
    if any(trial["status"] in {"STAGE_TIME_LIMIT", "INTERRUPTED"} for trial in trials):
        decided = False
    seals = read(ARCHIVE / "SEALED_INPUTS.json")["packets"][tag]
    record = dict(
        status=final["status"], packet_tag=tag, cards=83, width=4, shuffle=shuffle,
        packet=seals["packet"], root=seals["root"], starts_completed=selection["completed"],
        proposal_hits=selection.get("best", {}).get("hits"),
        proposal_cpu=selection["cpu_seconds"], repair_and_ranked_cpu=search_cpu,
        total_worker_cpu=selection["cpu_seconds"] + search_cpu,
        proposal_receipt=pin(OUT / f"PROPOSAL_{tag}.json"),
        phase_receipts=[pin(OUT / f"SEARCH_{tag}-{trial['engine']}.json") for trial in trials],
        phases=[{k: trial[k] for k in ("engine", "status", "worker")} for trial in trials],
        witness=final.get("witness"), ciphertext_only_replay=final.get("roundtrip"),
        decision_locked_before_oracle=decided,
    )
    label = "DECISION" if decided else "PENDING"
    return run.checkpoint(f"{label}_{tag}", **record)


def search(run):
    assert read(OUT / "STAGE0.json")["status"] == "PASS"
    run.begin("STAGE1")
    pending = deque(tag for tag in TAGS if not (OUT / f"DECISION_{tag}.json").exists())
    plans, errors = {}, {}
    with run.owned_workers() as running:
        while pending or running:
            while pending and len(running) < 2 and run.remaining() > run.runtime.RESERVE:
                tag = pending.popleft()
                plans[tag] = run_packet(run, tag)
                running[tag] = next(plans[tag])
            for tag, child in list(running.items()):
                timing = child.poll()
                if timing is None:
                    continue
                try:
                    running[tag] = plans[tag].send(timing)
                except StopIteration:
                    del running[tag]
                except TimeoutError:
                    del running[tag]
                    errors[tag] = "Awake limit"
                except RuntimeError as error:
                    del running[tag]
                    errors[tag] = str(error)
                    print(f"{tag} stopped: {error}", flush=True)
            if running:
                time.sleep(.2)
            elif run.remaining() <= run.runtime.RESERVE:
                break
    decided = [tag for tag in TAGS if (OUT / f"DECISION_{tag}.json").exists()]
    run.checkpoint("STAGE1", status="COMPLETE" if len(decided) == 6 else "INCOMPLETE",
                   decided=decided, pending=[tag for tag in TAGS if tag not in decided], errors=errors,
                   evaluator_files_opened=0)
    return len(decided) == 6


def publish_decisions(run):
    stage = read(OUT / "STAGE1.json")
    assert stage and stage["decided"]
    allowed = ("START", "STAGE0", "STAGE1", "CASE_", "PROPOSAL_", "SEARCH_", "DECISION_", "PENDING_")
    receipts = [path for path in sorted(OUT.glob("*.json")) if path.stem.startswith(allowed)]
    paths = [*receipts, "scripts/sw1763_panel.py", "scripts/sw1763_grade.py"]
    commit = run.publish("Seal frozen W4 practice decisions before grading", paths)
    run.checkpoint("DECISIONS_PUSHED", status=stage["status"], commit=commit,
                   decided=stage["decided"], pending=stage["pending"])
    return commit


if __name__ == "__main__":
    run = configure()
    action = sys.argv[1:]
    if action == ["integrity"]:
        sys.exit(0 if preflight(run) else 1)
    if action == ["search"]:
        sys.exit(0 if search(run) else 1)
    if action == ["publish"]:
        print(publish_decisions(run))
        sys.exit(0)
    raise SystemExit("Specify integrity, search or publish")
