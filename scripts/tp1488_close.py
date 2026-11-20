"""Audit the owned TYPEPROBE38 child receipts and publish compact bulk pins."""
from datetime import datetime
from pathlib import Path

from sc1409_replay_io import pin, read
from tp1488_run import OUT, START, WORK, check, setup, supervisor
from tp1488_types import move_type


def audit():
    pins = read(OUT / "PINS.json")
    for spec in [pins["release"], pins["root_source"], pins["root_binary"],
                 *pins["dependencies"], *pins["typed_copies"].values()]:
        check(spec)
    for tag, spec in read(OUT / "STAGE1_INPUTS.json")["cases"].items():
        for field in ("source", "packet", "root", "practice_source"):
            if field in spec:
                check(spec[field])
        stages = ("STAGE1", "ABSENT") if (OUT / "ABSENT.json").is_file() else ("STAGE1",)
        layouts = {}
        for stage in stages:
            runs = read(OUT / f"{stage}_{tag}_SEALED.json")["rows"]
            for arm, run in runs.items():
                raw = read(check(run["output"])) if run["output"] else {}
                if "policy" in raw:
                    policy = raw["policy"]
                    layouts[arm] = (policy["sparse_prefix"], policy["stock_suffix_links"])
                if arm != "B":
                    given = read(WORK / "inputs" / f"{tag}_{arm}_types.json")
                    for item in raw.get("certificates", ()):
                        rows = item["witness"]["T"]
                        assert all(move_type(rows[int(x)]) == choice for x, choice in given.items())
        assert len(set(layouts.values())) <= 1, (tag, layouts)

    jobs = sorted(path for path in (WORK / "jobs").iterdir() if path.is_dir())
    launches, records = [], []
    for path in jobs:
        launch, child = (read(path / f"{name}.json") for name in ("launch", "child"))
        assert child["reaped"] and all(child[key] == value for key, value in launch.items()), path
        assert child["free_bytes"] >= 6 << 30, path
        for name in ("log", "rss"):
            check(child[name], path / Path(child[name]["path"]).name)
        began = datetime.fromisoformat(launch["launched_utc"]).timestamp()
        launches.extend([(began, 1), (began + child["awake_seconds"], -1)])
        records.append(dict(job=path.name, elapsed=child["awake_seconds"],
                            cap=child["cap_seconds"], free_bytes=child["free_bytes"],
                            peak_bytes=child["peak_rss_bytes"], watchdog=child["watchdog"],
                            returncode=child["returncode"], reaped=child["reaped"]))
    active = peak = 0
    for _, delta in sorted(launches):
        active += delta
        peak = max(peak, active)
    assert active == 0 and peak <= 2
    files = [pin(path) for path in sorted(WORK.rglob("*"))
             if path.is_file() and path.name != ".gitignore"]
    supervisor.checkpoint("BULK_MANIFEST", status="VERIFIED", files=files,
                          reproduction="results/typeprobe38_1488_20261120/REPRODUCE.md")
    supervisor.checkpoint(
        "CLOSEOUT", status="VERIFIED", start=pin(START), jobs=records, worker_peak=peak,
        reaped=len(records), minimum_free_before_child=min(row["free_bytes"] for row in records),
        peak_rss_bytes=max(row["peak_bytes"] for row in records),
    )


if __name__ == "__main__":
    setup()
    audit()
