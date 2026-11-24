"""Record resources and verify locally retained puzzle packets and replay keys."""
import json
import sys

from nj1606_common import mask, protected_positions, replay, shuffle
from nj1606_prepare import cuts_for

from ld1719_packets import generate
from ld1719_run import receipt
from ld1719_runtime import RUNS, TMP, WORK, at, checkpoint, free_disk, pin, read, setup

LIMIT = 1 << 30


def bytes_unique(paths):
    sizes = {}
    for path in paths:
        stat = path.stat()
        sizes[stat.st_dev, stat.st_ino] = stat.st_size
    return sum(sizes.values())


def selected_paths(cases):
    protected = set()
    for case in cases.values():
        selection = case.get("selection", {})
        for field in ("proposal", "original_proposal"):
            if field in selection:
                path = at(selection[field])
                protected.update((path, path.with_suffix(".npz")))
    return protected


def retention():
    filenames = [path for path in WORK.rglob("*") if path.is_file()]
    size_before = bytes_unique(filenames)
    removed = []
    opened = read(receipt("STAGE1")) or {}
    sealed = read(receipt("SEALED_DECISIONS")) or {}
    protected = selected_paths(opened.get("cases", {}) | sealed.get("cases", {}))
    if size_before > LIMIT:
        candidates = [
            path for path in filenames if path not in protected
            and ((path.parent == RUNS and ".start-" in path.name)
                 or (path.parent == RUNS and ".native" in path.name)
                 or (path.parent == TMP and path.suffix in (".txt", ".json") and
                     not path.name.endswith(".timing.json")))
        ]
        for path in sorted(candidates, key=lambda p: p.stat().st_size, reverse=True):
            removed.append(pin(path))
            path.unlink()
            if bytes_unique(p for p in filenames if p.exists()) <= LIMIT:
                break
    size_after = bytes_unique(path for path in filenames if path.exists())
    retained = dict(opened_source=opened.get("source_commitment"),
                    opened_answers=[entry["answer"] for entry in opened.get("cases", {}).values() if "answer" in entry],
                    selected_proposals=[pin(path) for path in sorted(protected) if path.exists()],
                    selected_keys=[pin(path) for path in sorted(RUNS.glob("*selected-key.json"))])
    sealed_intake = read(receipt("SEALED_INPUTS"))
    if sealed_intake:
        retained["sealed_intake"] = pin(receipt("SEALED_INPUTS"))
    return checkpoint("RETENTION", status="RECORDED", before_bytes=size_before, after_bytes=size_after,
                      removed=removed, retained=retained, target_bytes=LIMIT,
                      reproducibility="Source receipts and answer draw seeds regenerate plants. "
                                      "Run scripts/ld1719_close.py replay-opened to check opened replays. "
                                      "The sealed solver consumes only packets, root domains and frozen assets.")


def resources():
    timings = [read(path) for path in sorted(TMP.glob("*.timing.json"))]
    assert all(row["reaped"] for row in timings)
    assert all(row["free_bytes_before"] >= 6 << 30 for row in timings)
    summary = {}
    for row in timings:
        label = row["label"]
        if label.startswith("preflight"):
            phase = "preflight"
        elif label.startswith("sealed") or "export-ld1719_sealed" in label:
            phase = "sealed"
        else:
            phase = "opened"
        values = summary.setdefault(phase, dict(children=0, cpu_seconds=0.0, max_rss_bytes=0, watchdogs={}))
        values["children"] += 1
        values["cpu_seconds"] += row["cpu_seconds"]
        values["max_rss_bytes"] = max(values["max_rss_bytes"], row["peak_rss_bytes"])
        if row["watchdog"]:
            name = row["watchdog"]
            values["watchdogs"][name] = values["watchdogs"].get(name, 0) + 1
    for values in summary.values():
        values["cpu_seconds"] = round(values["cpu_seconds"], 3)
    return checkpoint("RESOURCES", status="REAPED", worker_count=1, children=len(timings), stages=summary,
                      cpu_seconds=round(sum(row["cpu_seconds"] for row in timings), 3),
                      peak_rss_bytes=max((r["peak_rss_bytes"] for r in timings), default=0),
                      peak_sampled_threads=max((r["peak_sampled_threads"] for r in timings), default=0),
                      final_free_bytes=free_disk())


def replay_opened():
    stage = read(receipt("STAGE1"))
    sources = read(at(stage["source_commitment"]))["works"]
    cases = stage["cases"]
    checked = {}
    for tag, case in cases.items():
        if "input" not in case:
            continue
        _, label, rung = tag.split("-")
        full, truth, answer = generate("opened", label, sources[label])
        assert answer == case["answer"]
        data = read(at(case["input"]["packet"]))
        assert json.dumps(mask(full, cuts_for(int(rung))), sort_keys=True) == json.dumps(data, sort_keys=True)
        replay(data, truth, "L1249")
        check = checked[tag] = {"regeneration_exact": True}
        if "key" in case.get("grade", {}):
            check["selected_replay"] = replay(data, read(at(case["grade"]["key"])), "L1249")
        null = stage["shuffles"].get(tag + "-shuffle")
        if null:
            expected, _ = shuffle(data, cuts_for(int(rung)), protected_positions(),
                                  null["input"]["shuffle"]["seed"])
            assert expected == read(at(null["input"]["packet"]))
            check["shuffle_regeneration_exact"] = True
    return checkpoint("OPENED_REPLAY", status="PASS", cases=checked)


if __name__ == "__main__":
    setup()
    if sys.argv[1:] == ["replay-opened"]:
        replay_opened()
    elif sys.argv[1:] == ["close"]:
        resources()
        retention()
    else:
        raise ValueError(sys.argv[1:])
