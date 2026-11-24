"""Recheck the 1719 pins and archived 43-card controls before a sealed session."""

from datetime import datetime, timezone
import os
from stat import S_IMODE
import subprocess
import sys

import ld1719_runtime as runtime
from s4_1724_run import FREEZE_COMMIT, INPUT_COMMIT, WORK


def preflight(session, start_utc):
    free = runtime.free_disk()
    elapsed = (datetime.now(timezone.utc) - datetime.fromisoformat(start_utc)).total_seconds()
    start = runtime.awake() - elapsed
    end = start + 900
    runtime.TMP = WORK / "tmp"
    runtime.environment(runtime.TMP)
    runtime.interruptible()
    os.environ["GIT_TERMINAL_PROMPT"] = "0"
    from ld1719_run import evaluator_files, pair, receipt
    from nj1606_common import replay
    from sc1409_replay_io import text_hash

    def git(*args, **kwargs):
        left = end - runtime.awake()
        if left < 1:
            raise TimeoutError("The preflight window has expired")
        return subprocess.run(["git", *map(str, args)], capture_output=True, timeout=min(left, 60), **kwargs)

    remote = git("ls-remote", "origin", "refs/heads/main", check=True).stdout.decode().split()[0]
    if git("cat-file", "-e", remote).returncode:
        git("fetch", "origin", "main", check=True)
    for revision, name in ((FREEZE_COMMIT, "FREEZE"), (INPUT_COMMIT, "SEALED_INPUTS")):
        git("merge-base", "--is-ancestor", revision, remote, check=True)
        path = receipt(name)
        assert git("show", f"{revision}:{path.relative_to(runtime.ROOT)}", check=True).stdout == path.read_bytes()

    freeze, intake = (runtime.read(receipt(name)) for name in ("FREEZE", "SEALED_INPUTS"))
    parent = runtime.read(runtime.at(freeze["parent"]))
    commitments = [*intake["answer_commitments"].values(), intake["source_commitment"]]
    boundary = {}
    for path, spec in zip(evaluator_files(intake), commitments, strict=True):
        info = path.stat()
        assert S_IMODE(info.st_mode) == 0 and not os.access(path, os.R_OK), path
        assert info.st_size == spec["bytes"], path
        boundary[path.name] = "unreadable; size matches"
    specs = [
        intake["protocol"], *(freeze[k] for k in ("parent", "reranker", "reranker_registration", "opened")),
        *freeze["dependencies"], *freeze["assets"].values(),
        *(row[k] for row in intake["inputs"].values() for k in ("packet", "root")), parent["pysolvers"],
    ]
    for spec in specs:
        runtime.verify(spec)
    for name, spec in parent["native"].items():
        runtime.verify(spec, runtime.ASSETS / name)

    opened = runtime.read(runtime.at(freeze["opened"]))["cases"]["opened-en0-840"]
    packet_path, root_path = pair(opened["input"])
    answer_path = runtime.at(opened["answer"])
    packet = runtime.read(packet_path)
    key = runtime.read(runtime.at(opened["grade"]["key"]))
    assert runtime.read(runtime.at(opened["repair"]["raw"]))["key"] == key
    assert key["plaintext"] == runtime.read(answer_path)["plaintext"]
    assert text_hash(key["plaintext"]) == opened["grade"]["text_sha256"]
    archived = replay(packet, key, freeze["law"])
    assert archived == runtime.read(receipt("OPENED_REPLAY"))["cases"]["opened-en0-840"]["selected_replay"]
    controls = {}
    for name, args, cap in (("versions", (), 30), ("known", (packet_path, root_path, answer_path), 170)):
        output = WORK / f"session{session}-{name}.json"
        timing = runtime.launch("ld1719_worker.py", (name, output, *args), f"s4_1724_preflight-{name}", cap, end)
        assert runtime.good(timing), timing
        controls[name] = dict(timing=timing, result=runtime.read(output))
    versions = controls["versions"]["result"]
    for field in ("python", "numpy", "scipy", "pysolvers"):
        assert versions[field] == parent[field], field
    change = runtime.read(runtime.at(freeze["reranker"]))
    assert versions["rerank"] == [change[k] for k in ("extra_awake_cap", "candidates", "sweeps", "tested_per_row")]
    assert versions["repair"] == [freeze["budgets"][k] for k in ("exact_row_bound", "branch_cap")]
    assert controls["known"]["result"]["status"] == "PASS"
    assert runtime.awake() < end
    target = WORK / ("STAGE0.json" if session == 1 else "STAGE0_SESSION2.json")
    row = dict(status="PASS", start_utc=start_utc, start_awake=start, hard_awake_seconds=14400,
               utc=runtime.utc(), awake_seconds=round(runtime.awake() - start, 3), free_bytes=free,
               origin_main=remote, freeze_commit=FREEZE_COMMIT, input_commit=INPUT_COMMIT,
               verified_hashes=len(specs), archived_exact_read=archived,
               evaluator_permissions=boundary, controls=controls)
    runtime.write(target, row)
    print(target.relative_to(runtime.ROOT), row["status"], row["utc"], flush=True)


if __name__ == "__main__":
    session = int(sys.argv[1])
    if session not in (1, 2):
        raise ValueError("The freeze allows two sessions")
    preflight(session, sys.argv[2] if len(sys.argv) > 2 else runtime.utc())
