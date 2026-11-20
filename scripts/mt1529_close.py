"""Retain compact practice pools and audit all MISSTRACE29 children."""
from gzip import GzipFile
import json
from pathlib import Path
import shutil

from mt1529_common import OUT, WORK, checkpoint, pin, read, setup, write

SAVED = WORK / "retained"
OUTPUTS = WORK / "outputs"


def retained_write(path, value):
    with path.open("wb") as raw, GzipFile(filename="", mode="wb", fileobj=raw, mtime=0) as out:
        out.write(json.dumps(value, separators=(",", ":")).encode())


def close():
    SAVED.mkdir(exist_ok=True)
    timings = [read(path) for path in OUTPUTS.glob("*.timing.json")]
    accepted = [row for row in timings if row.get("reaped")]
    assert all(row["reaped"] for row in accepted)
    results = read(OUT / "LADDER_ROWS.json") if (OUT / "LADDER_ROWS.json").is_file() else {}
    retained = []
    for name, row in results.items():
        if row.get("first"):
            raw = read(OUTPUTS / f"{name}.json")
            record = raw["certificates"][0]
            assert row["first"]["text_sha256"] == record["text_sha256"]
            retained.append(dict(job=name, certificate=record))
    retained_write(SAVED / "oracle-pools.json.gz", retained)
    pairs = read(OUT / "PAIRS.json") if (OUT / "PAIRS.json").is_file() else {}
    comparison_pools = {}
    for label, score in pairs.items():
        for group, comparison in score.items():
            expected = {arm for arm, count in comparison["admitted_counts"].items() if count}
            if not expected:
                continue
            for arm in expected:
                original = OUTPUTS / f"{label}-{arm}.json"
                truncated = original.with_name(original.stem + "-eligible.json")
                raw = read(truncated if truncated.is_file() else original)
                assert len(raw["certificates"]) >= comparison["admitted_counts"][arm]
                comparison_pools[original.stem] = raw["certificates"][:comparison["admitted_counts"][arm]]
    if comparison_pools:
        retained_write(SAVED / "comparison-pools.json.gz", comparison_pools)
    for label in pairs:
        for group in ("union", "remedy"):
            path = OUTPUTS / f"{label}-{group}-pick.json"
            if path.is_file():
                shutil.copy2(path, SAVED / path.name)
    for folder in ("inputs", "answers"):
        for path in (WORK / folder).glob("dev-*"):
            if "-compare." not in path.name and ".root.txt" not in path.name:
                shutil.copy2(path, SAVED / path.name)
    if (WORK / "prior.json").exists():
        shutil.copy2(WORK / "prior.json", SAVED / "prior.json")

    large = [str(path.relative_to(WORK)) for path in WORK.rglob("*")
             if path.is_file() and path.stat().st_size > 1 << 30]
    cleanup = [WORK / name for name in ("inputs", "answers", "outputs", "assets", "tmp", "cache", "native", "sources", "schedule")]
    removed = 0
    for name in ("root_export", "roots.json", "dev_roots.json", "prior.json"):
        path = WORK / name
        if path.is_file():
            removed += path.stat().st_size
            path.unlink()
    for path in cleanup:
        if path.is_dir():
            removed += sum(file.stat().st_size for file in path.rglob("*") if file.is_file())
            shutil.rmtree(path)
    (WORK / "tmp").mkdir()
    kept = [pin(path) for path in sorted(SAVED.iterdir()) if path.is_file()]
    assert all(path.stat().st_size <= 1 << 30 for path in WORK.rglob("*") if path.is_file())
    write(OUT / "BULK_MANIFEST.json", dict(files=kept, bytes=sum(row["bytes"] for row in kept),
                                          oracle_certificates=len(retained),
                                          comparison_arms=len(comparison_pools)))
    checkpoint("CLOSEOUT", status="DONE", child_runs=len(accepted), all_reaped=True,
               child_awake_seconds=sum(row["awake_seconds"] for row in accepted),
               peak_rss_bytes=max((row["peak_rss_bytes"] for row in accepted), default=0),
               minimum_free_bytes=min((row["free_bytes_before"] for row in accepted), default=None),
               memory_watchdogs=sum(row["watchdog"] == "memory" for row in accepted),
               time_watchdogs=sum(row["watchdog"] == "time" for row in accepted),
               removed_bytes=removed, over_one_gib=large)


if __name__ == "__main__":
    setup()
    close()
