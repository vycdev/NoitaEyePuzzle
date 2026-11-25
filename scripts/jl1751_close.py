"""Record the workspace retention and queued-job protection checks."""

from pathlib import Path
from shutil import disk_usage

from ft1578_runtime import pin
from jl1751_run import GIB, REPORT, WORK, awake, checkpoint, protected, read


def changed(before, after):
    return sorted(path for path in before.keys() | after.keys() if before.get(path) != after.get(path))


def close():
    start = read(REPORT / "START.json")
    assert awake() < start["awake_deadline"]
    stage1 = read(REPORT / "STAGE1.json")
    assert stage1["status"] == "LEGAL_NULL_KEY" or any(
        (REPORT / name).is_file() for name in ("STAGE2.json", "STAGE2_FINAL.json"))
    checkpoint("STAGE3_START", status="VERIFYING", hard_deadline_awake=start["awake_deadline"],
               disk_available_bytes=disk_usage(".").free)

    original = read(REPORT / "STAGE0_START.json")["protected"]
    after = protected()
    hashed_changes = changed(original["hashed"], after["hashed"])
    closed_changes = changed(original["unopened"], after["unopened"])
    files = sorted(path for path in WORK.rglob("*") if path.is_file())
    retained = {path: pin(path) for path in files}
    removed = []
    size = sum(spec["bytes"] for spec in retained.values())
    disposable = [path for path in files
                  if path.is_relative_to(WORK / "tmp") or path.is_relative_to(WORK / "v6/tmp")]
    for path in sorted(disposable, key=lambda p: -retained[p]["bytes"]):
        if size <= GIB:
            break
        assert not path.is_symlink()
        spec = retained.pop(path)
        size -= spec["bytes"]
        removed.append(spec)
        path.unlink()
    assert size < GIB, "Retained working inputs exceed 1 GiB"
    status = "PASS" if not hashed_changes and not closed_changes else "PROTECTED_FILES_CHANGED"
    checkpoint("CLOSEOUT", status=status, git_push="See the report commit",
               protected_files_hashed=len(after["hashed"]), byte_hash_changes=hashed_changes,
               unopened_metadata_checks=len(after["unopened"]), unopened_metadata_changes=closed_changes,
               unopened_policy="Published SHA-256 pins tracked; no sealed packet or answer bytes read.",
               retained_bytes=size, retained=list(retained.values()), removed=removed,
               replay="In an isolated copy with the pinned local inputs and Python 3.12/PySAT, reset "
                      "jl1751_run.STARTED to the replay UTC, then call start() and regression(). "
                      "Run jl1751_controls.py and, only on its PASS, jl1751_ladder.py. "
                      "For the observed memory cap, run jl1751_recover.py using the existing checkpoints. "
                      "Plant and null seeds are recorded in the stage receipts.")
    assert status == "PASS", (hashed_changes, closed_changes)


if __name__ == "__main__":
    close()
