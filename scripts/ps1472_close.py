"""Pin POOLSEL716 bulk artifacts and summarize measured resource use."""
from ps1472_runtime import OUT, ROOT, WORK, checkpoint, ensure, load, pin, setup, write

NATIVE = {
    "native.json", "native.json.certificates.jsonl", "native.json.alltexts.jsonl",
    "root.json", "input.txt", "readers.txt", "launch.json", "child.json", "rss.json",
    "root_export", "root_export.cpp",
}
DIRECTORIES = ("archive", "build", "refill", "solver_inputs", "gate", "sources")


def keep(path):
    return (path.name in NATIVE or path.suffix in {".npz", ".details"}
            or path.parent.name in {"archive", "solver_inputs", "sources"})


def run():
    checkpoint("CLOSEOUT_START", status="HASHING_TASK_LOCAL_ARTIFACTS")
    files = []
    for name in DIRECTORIES:
        for path in (WORK / name).rglob("*"):
            if path.is_file() and keep(path):
                files.append(pin(path))
    files.sort(key=lambda row: row["path"])
    write(OUT / "BULK_MANIFEST.json", dict(
        artifacts=files, bytes=sum(row["bytes"] for row in files),
        reproduction=str((OUT / "REPRODUCE.md").relative_to(ROOT)),
        scope="Task-local archived pool arrays, full retained native witnesses, inputs, decisions, and worker resource receipts.",
    ))
    subprocesses = [load(path) for name in ("build", "refill", "gate")
                    for path in (WORK / name).rglob("child.json")]
    interrupted = []
    for label in ("1412_fi1", "1465_panel_fi0"):
        directory = WORK / "refill" / label
        if not (directory / "worker" / "child.json").exists():
            result = load(directory / "native.json")
            ensure(result["status"] == "BEAM_EXHAUSTED", "Initial replay lacks a verified terminal snapshot")
            interrupted.append(dict(label=label, status=result["status"], elapsed=result["elapsed_seconds"],
                                    rss_bytes=result["peak_rss_bytes"], launch=pin(directory / "worker/launch.json"),
                                    independently_reaped_by_original_controller=False))
    peak = max([row["peak_rss_bytes"] for row in subprocesses] + [row["rss_bytes"] for row in interrupted])
    checkpoint(
        "CLOSEOUT", status="COMPLETE", bulk_manifest=pin(OUT / "BULK_MANIFEST.json"),
        peak_rss_bytes=peak, audited_worker_receipts=len(subprocesses),
        worker_receipts_reaped=all(row["reaped"] for row in subprocesses),
        min_launch_free_bytes=min(row["free_bytes"] for row in subprocesses),
        initial_archive_controller_interruption=interrupted,
        synthetic_scope=True, eyes_fit=False,
    )


if __name__ == "__main__":
    setup()
    run()
