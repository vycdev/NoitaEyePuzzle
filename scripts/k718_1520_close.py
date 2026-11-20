"""Index the step's retained practice output and audit the child limits."""
import k718_1520_run as experiment
from kn25_1493_watch import GIB, checkpoint
from sc1409_replay_io import pin, read, verify


def main():
    experiment.setup()
    work, out = experiment.WORK, experiment.OUT
    outputs = (work / "outputs", work / "fresh_run" / "outputs")
    timings = {str(path.relative_to(work)).removesuffix(".timing.json"): read(path)
               for output in outputs for path in sorted(output.glob("*.timing.json"))}
    launched = {tag: row for tag, row in timings.items() if row.get("launched_utc")}
    assert all(row["reaped"] and row["free_bytes_before"] >= 6 * GIB for row in launched.values())
    for row in launched.values():
        verify(row["log"])
        verify(row["rss_trace"])
    search = {tag: row for tag, row in launched.items()
              if tag.rsplit("/", 1)[-1].startswith(("pilot_", "dev_", "fresh_"))}
    assert all(row["budget_seconds"] == experiment.CAP for row in search.values())
    files = [pin(path) for output in outputs for path in sorted(output.rglob("*")) if path.is_file()]
    tiers = {}
    for stage in ("STAGE0", "STAGE1", "STAGE2", "STAGE3"):
        receipt = out / f"{stage}.json"
        tiers[stage] = read(receipt)["status"] if receipt.is_file() else "NOT_RUN"
    checkpoint("BULK_MANIFEST", status="INDEXED", files=files, total_bytes=sum(row["bytes"] for row in files))
    peak = max((row["peak_rss_bytes"] for row in search.values()), default=None)
    checkpoint("CLOSEOUT", status="COMPLETE", stages=tiers,
               children_launched=len(launched), children_reaped=len(launched),
               jobs_not_launched=sorted(set(timings) - set(launched)),
               min_free_launch_bytes=min((row["free_bytes_before"] for row in launched.values()), default=None),
               search_children=len(search), search_peak_rss_bytes=peak,
               search_watchdogs={tag: row["watchdog"] for tag, row in search.items()},
               original_freeze=experiment.previous.git_pin("67c0e5b66", experiment.BASE / "FREEZE.json"),
               synthetic_only=True)


if __name__ == "__main__":
    main()
