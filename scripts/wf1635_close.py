"""Audit the retained practice replay files and remove owned temporary files."""
from collections import Counter

from cf1583_worker import prefix_packet
from fm1577_common import read, write
from gp1581_runtime import pin
from wf1635_panel import validate_replay
from wf1635_runtime import OUT, ROOT, WORK, begin, checkpoint, setup, verify


def close():
    begin("CLOSEOUT", reserve=0)
    result = read(OUT / "RESULT.json")
    inputs = read(OUT / "INPUTS.json")["cases"]
    runs = sorted((read(path) for path in OUT.glob("RUN_*.json")), key=lambda row: row["started_utc"])
    assert all(row["reaped"] and row["resources"]["disk_free_bytes"] >= 6*(1 << 30) for row in runs)
    assert all(row["peak_rss_bytes"] < 4*(1 << 30) or row["status"] == "MEMORY_CAP" for row in runs)
    assert all(left["utc"] <= right["started_utc"] for left, right in zip(runs, runs[1:]))
    keep = {WORK / ".gitignore"}

    def preserve(spec):
        path = verify(spec)
        assert path.is_relative_to(WORK), path
        keep.add(path)
        return path

    for row in inputs.values():
        for role in ("plant", "crop", "control", "answer"):
            preserve(row[role])
    witnesses, prefixes = {}, {}
    for path in OUT.glob("*_SEALED.json"):
        sealed = read(path)
        packet = read(verify(sealed["packet"]))
        if sealed["prefix_hint"] is not None:
            hint = preserve(sealed["prefix_hint"])
            if hint not in prefixes:
                prefixes[hint] = validate_replay(prefix_packet(packet), read(hint)["certificate"], sealed["width"])
        if sealed["selection"] is not None:
            key = read(preserve(sealed["selection"]))["certificate"]
            exact = validate_replay(packet, key, sealed["width"])
            witnesses[path.stem] = dict(exact_messages=exact, selection=sealed["selection"])
    discard = [path for path in WORK.rglob("*") if path.is_file() and path not in keep]
    before = sum(path.stat().st_size for path in WORK.rglob("*") if path.is_file())
    removed = sum(path.stat().st_size for path in discard)
    retained = [pin(path) for path in sorted(keep)]
    write(OUT / "RETENTION.json", dict(files=retained, bytes_before_cleanup=before,
                                      bytes_removed=removed, files_removed=len(discard),
                                      bytes_retained=sum(row["bytes"] for row in retained),
                                      purpose={
                                          "packets/*": "Exact 960-letter replay and optional recrop of planted inputs at 899",
                                          "answers/*": "Independent equivalence grading and creation of a new 899 mask",
                                          "outputs/*-prefix.json": "Replay of recovered prefix keys",
                                          "outputs/*-selected.json": "Independent replay of C1 selections",
                                          ".gitignore": "Exclude local test artifacts from Git",
                                      }))
    for path in discard:
        path.unlink()
    for path in sorted((path for path in WORK.rglob("*") if path.is_dir()),
                       key=lambda item: len(item.parts), reverse=True):
        if not any(path.iterdir()):
            path.rmdir()
    assert all(verify(item) in keep for item in retained)
    checkpoint("CLOSEOUT", status="PASS", verdict=result["status"], reaped_workers=len(runs),
               worker_cpu_seconds=round(sum(row["cpu_seconds"] for row in runs), 3),
               worker_awake_seconds=round(sum(row["seconds"] for row in runs), 3),
               peak_rss_bytes=max(row["peak_rss_bytes"] for row in runs),
               control_dispositions=dict(Counter(row["disposition"] for row in result["controls"].values())),
               replays=witnesses, reencrypted_messages=sum(row["exact_messages"] for row in witnesses.values()),
               prefix_certificates_replayed=len(prefixes),
               retention=pin(OUT / "RETENTION.json"))


if __name__ == "__main__":
    setup()
    close()
