"""Audit and pin retained SEEDVARY29 witnesses, trajectories and launch records."""
from sc1409_replay_io import pin, read, verify
from sv1541_support import OUT, ROOT, WORK, checkpoint, configure


def close():
    output = WORK / "outputs"
    launches = {path.name.removesuffix(".launch.json") for path in output.glob("*.launch.json")}
    timings = {path.name.removesuffix(".timing.json"): read(path)
               for path in output.glob("*.timing.json")}
    assert launches == timings.keys() and launches
    assert all(row["reaped"] and row["max_threads"] <= 1 for row in timings.values())
    events = []
    for row in timings.values():
        events.append((row["launch_awake"], 1))
        events.append((row["launch_awake"] + row["awake_seconds"], -1))
    active = peak = 0
    for _, delta in sorted(events):
        active += delta
        peak = max(peak, active)
    assert not active and peak <= 2
    certificates = replayed_messages = 0
    for path in sorted(output.glob("*.sealed.json")):
        for row in read(path):
            if row["raw"]:
                verify(row["raw"])
            for key in ("trace", "phase_receipt"):
                if key in row:
                    verify(row[key])
            certificates += row["certificates"]
            replayed_messages += row["exact_messages_replayed"]
    retained = [pin(path.relative_to(ROOT)) for path in sorted(output.iterdir()) if path.is_file()]
    total = sum(item["bytes"] for item in retained)
    checkpoint("CLOSEOUT", status="REAPED_AND_PINNED", children=len(timings),
               concurrent_children=peak, max_threads_per_child=max(row["max_threads"] for row in timings.values()),
               peak_rss_bytes=max(row["peak_rss_bytes"] for row in timings.values()),
               min_launch_free_bytes=min(row["free_bytes_before"] for row in timings.values()),
               watchdog_counts={name: sum(row["watchdog"] == name for row in timings.values())
                                for name in ("time", "memory", "threads", "controller_exit")},
               in_budget_certificates=certificates, replayed_messages=replayed_messages,
               output_bytes=total, retained=retained)


if __name__ == "__main__":
    configure()
    close()
