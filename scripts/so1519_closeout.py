"""Verify frozen inputs and summarize the task's owned child receipts."""
from so1519_base import OUT, WORK, checkpoint, headroom, pin, read, setup, verify


def main():
    setup()
    headroom(60)
    freeze = read(OUT / "FREEZE.json")
    pins = [freeze[name] for name in ("prior_freeze", "engine", "exporter", "guard", "installed_backend")]
    pins.extend(freeze["scorer"])
    pins.extend(freeze["task_code"])
    pins.extend(freeze["backend"][name] for name in ("module", "public_source"))
    for spec in pins:
        verify(spec)
    receipts = sorted(path for dirname, pattern in (
        ("native", "build_jobs/*/child.json"),
        ("native_initial_attempt", "build_jobs/*/child.json"),
        ("qualification", "*/child.json"),
        ("inputs", "*/root_child/child.json"),
        ("runs", "*/*/child/child.json"),
    ) for path in (WORK / dirname).glob(pattern))
    records = [read(path) for path in receipts]
    assert records and all(row["reaped"] for row in records)
    launches = sorted(path for dirname, pattern in (
        ("native", "build_jobs/*/launch.json"),
        ("native_initial_attempt", "build_jobs/*/launch.json"),
        ("qualification", "*/launch.json"),
        ("inputs", "*/root_child/launch.json"),
        ("runs", "*/*/child/launch.json"),
    ) for path in (WORK / dirname).glob(pattern))
    assert [path.parent for path in receipts] == [path.parent for path in launches]
    assert all(row["free_bytes_before"] >= 6 * (1 << 30) for row in records)
    for path, row in zip(receipts, records, strict=True):
        verify(row["log"], path.with_name("log"))
    stages = [path for path in OUT.glob("STAGE*.json") if path.is_file()]
    search_paths = sorted((WORK / "runs").glob("*/*/run.json"))
    for path in search_paths:
        data = read(path)
        if data["output"]:
            verify(data["output"])
    intake_paths = sorted((WORK / "inputs").glob("*/intake.json"))
    for path in intake_paths:
        data = read(path)
        for spec in [data["packet"], data["original"], data["root"], data["archived_root"], *data["scorer_assets"]]:
            verify(spec)
    attempt = [(path, row) for path, row in zip(receipts, records, strict=True)
               if row["watchdog"] or row["returncode"]]
    return checkpoint("CLOSEOUT", status="PASS", pins_verified=len(pins), all_reaped=True,
                      start=pin(OUT / "START.json"), stages=[pin(path) for path in sorted(stages)],
                      children=len(records), searches=len(search_paths),
                      total_child_awake_seconds=round(sum(row["awake_seconds"] for row in records), 3),
                      minimum_launch_free_bytes=min(row["free_bytes_before"] for row in records),
                      maximum_peak_rss_bytes=max(row["peak_rss_bytes"] for row in records),
                      nonzero_or_watchdog=[dict(log=pin(path.with_name("log")), watchdog=row["watchdog"],
                                                returncode=row["returncode"]) for path, row in attempt], inputs=[pin(path) for path in intake_paths])


if __name__ == "__main__":
    main()
