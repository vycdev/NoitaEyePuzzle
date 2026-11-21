"""Preserve certified practice outputs and remove this step's solver scratch."""
import gzip
import json
import shutil

from mc1533_common import GIB, OUT, ROOT, WORK, checkpoint, pin, read, setup, verify, write


def close():
    assert (OUT / "STAGE2.json").is_file()
    retained = WORK / "retained"
    if (OUT / "CLOSEOUT.json").exists():
        return read(OUT / "CLOSEOUT.json")
    timings = [read(path) for path in (WORK / "outputs").glob("*.timing.json")]
    reaped = [row for row in timings if row.get("reaped")]
    assert len(reaped) == len(timings) and reaped
    ladder = read(OUT / "LADDER.json")
    entries = [row["arms"]["eager"] for row in ladder.values()]
    if (OUT / "CUBES.json").is_file():
        entries.extend(read(OUT / "CUBES.json").values())
    expected = {stats["certificate_archive"]["path"]: stats for stats in entries
                if "certificate_archive" in stats}
    kept, certificates = [], 0
    for path in sorted(retained.glob("*.json.gz")):
        item = verify(expected[str(path.relative_to(ROOT))]["certificate_archive"])
        count = len(json.loads(gzip.decompress(path.read_bytes())))
        assert count == expected[item["path"]]["certificates"]
        certificates += count
        kept.append(dict(item, certificates=count))
    assert len(kept) == len(expected)

    removed = 0
    large = []
    for name in ("answers", "assets", "cache", "inputs", "outputs", "tmp", "archive.json", "roots.json"):
        path = WORK / name
        files = path.rglob("*") if path.is_dir() else (path,)
        for file in files:
            if file.is_file() and not file.is_symlink():
                size = file.stat().st_size
                removed += size
                if size > GIB:
                    large.append(str(file.relative_to(WORK)))
        if path.is_dir():
            shutil.rmtree(path)
        elif path.exists():
            path.unlink()
    (WORK / "tmp").mkdir()
    write(OUT / "BULK_MANIFEST.json", dict(files=kept, certificates=certificates,
                                          bytes=sum(entry["bytes"] for entry in kept)))
    if retained.exists():
        assert sum(path.stat().st_size for path in retained.iterdir()) < GIB
    return checkpoint(
        "CLOSEOUT", status="DONE", timed_children=len(reaped), all_reaped=True,
        child_awake_seconds=round(sum(row["awake_seconds"] for row in reaped), 3),
        peak_rss_bytes=max(row["peak_rss_bytes"] for row in reaped),
        minimum_free_bytes=min(row["free_bytes_before"] for row in reaped),
        time_watchdogs=sum(row["watchdog"] == "time" for row in reaped),
        memory_watchdogs=sum(row["watchdog"] == "memory" for row in reaped),
        removed_bytes=removed, removed_over_one_gib=large, retained_certificates=certificates,
        retained_files=len(kept),
    )


if __name__ == "__main__":
    setup()
    close()
