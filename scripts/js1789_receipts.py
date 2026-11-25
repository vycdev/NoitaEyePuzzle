"""Copy the named long-job receipts after its runner has stopped it."""
from pathlib import Path
from shutil import copyfile
import subprocess

from ft1578_runtime import ROOT, free_disk, pin, read
import ho1783_run as h
from js1789_replay import setup, stage

JOB = "wholetextlong_1700"
NEXT = "jointpair_1746"
DESTINATION = ROOT / "results/wholetextlong_1700_receipts"
SOURCE = ROOT.with_name(f"NoitaEyePuzzle-longjob-{JOB}") / "results" / JOB / "generated"
CASE_NAMES = ("57-fi-full", "57-fi-null", "57-en-full", "43-en-full")


def stage3():
    setup()
    stage("STAGE3", reserve=45)
    free_disk()
    status = subprocess.run([str(Path.home() / "eyeloop/longjob_runner.sh"), "status"],
                            text=True, capture_output=True, timeout=30, check=True).stdout.strip()
    assert status.startswith("long job:"), status
    fields = status.split()
    active = len(fields) >= 4 and fields[3].rstrip(",") in {"running", "starting"}
    accepted = len(fields) >= 3 and fields[2] == NEXT
    if active and fields[2] == JOB:
        return h.checkpoint("STAGE3", status="RUNNING_SKIPPED", runner=status,
                            runner_accepted_jointpair=accepted, certified_57=None, copied=[])
    if not SOURCE.is_dir():
        return h.checkpoint("STAGE3", status="RECEIPT_DIRECTORY_MISSING", runner=status,
                            runner_accepted_jointpair=accepted, certified_57=None, copied=[],
                            missing_path=str(SOURCE))
    names = [Path("RESULT.json"), Path("PROGRESS.json")]
    for relative in (Path("."), *map(Path, CASE_NAMES)):
        directory = SOURCE / relative
        if not directory.is_dir():
            continue
        names.extend(relative / item.name for item in sorted(directory.iterdir())
                     if item.suffix == ".json" and (
                        "DECISION" in item.stem.upper() or "CERTIFICATE" in item.stem.upper() or
                        item.name in {"CHECKPOINT.json", "GRADE.json"}) and not item.is_symlink())
    artifacts = []
    result = {}
    for name in names:
        source = SOURCE / name
        if not source.is_file() or source.stat().st_size >= (1 << 20):
            continue
        target = DESTINATION / name
        target.parent.mkdir(parents=True, exist_ok=True)
        if target.exists() and target.read_bytes() != source.read_bytes():
            raise FileExistsError(f"Existing long-job receipt differs: {target}")
        if not target.exists():
            copyfile(source, target)
        original, copied = pin(source), pin(target)
        assert original["sha256"] == copied["sha256"]
        artifacts.append(copied)
        data = read(target)
        if name in (Path("RESULT.json"), Path("PROGRESS.json")):
            for case, row in data.get("cases", {}).items():
                result.setdefault(case, row)
        elif name.name == "GRADE.json":
            result[name.parent.name] = data
    certified = {case: dict(exact_messages=row["exact_messages"], letters=row["letters_replayed"])
                 for case, row in result.items() if case.startswith("57-") and
                 row.get("status") == "CERTIFIED" and
                 row.get("exact_messages") == 9 and row.get("letters_replayed") == 1027}
    return h.checkpoint("STAGE3", status="COPIED" if artifacts else "RECEIPTS_MISSING", runner=status,
                        runner_accepted_jointpair=accepted, certified_57=certified if artifacts else None,
                        cases={case: row.get("status") for case, row in result.items()}, copied=artifacts)


if __name__ == "__main__":
    stage3()
