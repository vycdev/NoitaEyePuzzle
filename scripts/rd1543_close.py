"""Audit child resources and pin the retained Noita practice puzzle receipts."""
from sc1409_replay_io import pin, read, verify
from rd1543_watch import GIB, ROOT, WORK, checkpoint, configure


def close():
    output = WORK / "outputs"
    launches = {p.name.removesuffix(".launch.json") for p in output.glob("*.launch.json")}
    timings = [read(p) for p in output.glob("*.timing.json")]
    assert launches == {p.name.removesuffix(".timing.json") for p in output.glob("*.timing.json")}
    assert timings and all(row["reaped"] and row["max_threads"] <= 1 for row in timings)
    events = [(row["launch_awake"] + offset, delta) for row in timings
              for offset, delta in ((0, 1), (row["awake_seconds"], -1))]
    active = peak = 0
    for _, delta in sorted(events):
        active += delta
        peak = max(peak, active)
    assert not active and peak <= 2
    assert all(row["free_bytes_before"] >= 6 * GIB for row in timings)
    certificates = replayed_messages = 0
    for path in sorted(output.glob("*.sealed.json")):
        for row in read(path):
            for key in ("raw", "phase_receipt", "trace"):
                if row.get(key):
                    verify(row[key])
            certificates += row["certificates"]
            replayed_messages += row["exact_messages_replayed"]
    local_files = [path for path in WORK.rglob("*") if path.is_file() and not path.is_symlink()]
    assert all(path.stat().st_size < GIB for path in local_files)
    retained = [pin(path.relative_to(ROOT)) for path in sorted(output.iterdir()) if path.is_file()]
    checkpoint("CLOSEOUT", status="REAPED_AND_PINNED", children=len(timings), concurrent_children=peak,
               max_threads_per_child=max(row["max_threads"] for row in timings),
               peak_rss_bytes=max(row["peak_rss_bytes"] for row in timings),
               min_launch_free_bytes=min(row["free_bytes_before"] for row in timings),
               watchdog_counts={name: sum(row["watchdog"] == name for row in timings)
                                for name in ("time", "memory", "threads", "controller_exit")},
               in_budget_certificates=certificates, replayed_messages=replayed_messages,
               local_bytes=sum(path.stat().st_size for path in local_files), retained=retained)


if __name__ == "__main__":
    configure()
    close()
