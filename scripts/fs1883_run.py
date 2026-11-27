"""Orchestrate the bounded step 1883 window-order control experiment."""

import csv
from datetime import datetime, timezone
from hashlib import sha256
from io import StringIO
import json
from pathlib import Path
import shutil
import sys
import time

from fs1883_geometry import LENGTHS, OUT, WORK, forks, scan, trim

CLOCK = OUT / "CLOCK.jsonl"
ATLAS = Path("results/overlap_1251_20261110/WINDOWS.json")
CONTRACT = ATLAS.with_name("REBUILT_CONTRACT.json")
REPAIRS = Path("results/editcells_1267_20261110/REPAIRED_CONTRACT.json")
GAP = Path("results/gapsupport_1861_20261126/gs1861_stage0.json")
TRIM = Path("results/commtrim_1761_20261125/STAGE3.json")
ADV = Path("results/advcycle_1854_20261126/STAGE0.json")
GLYPHS = Path("data/derived/trigrams.csv")


def read(path):
    return json.loads(Path(path).read_bytes())


def write(name, data):
    with (OUT / name).open("x") as f:
        f.write(json.dumps(data, indent=2, sort_keys=True) + "\n")


def pin(path, b=None):
    b = Path(path).read_bytes() if b is None else b
    return {"path": str(path), "bytes": len(b), "sha256": sha256(b).hexdigest()}


def digest(data):
    return sha256(json.dumps(data, separators=(",", ":")).encode()).hexdigest()


def clock():
    return time.clock_gettime(time.CLOCK_UPTIME_RAW)


def check(stage):
    events = [json.loads(line) for line in CLOCK.read_text().splitlines()]
    now = clock()
    free = shutil.disk_usage(".").free / 2**30
    if free < 6:
        raise RuntimeError("Disk below 6 GiB")
    elapsed = now - events[0]["uptime_anchor"]
    if elapsed >= 9000:
        raise TimeoutError("2.5 hour measured awake limit")
    limits = (900, 2400, 2700, 1800)
    starts = [r for r in events if r["event"] == f"stage{stage}_start"]
    anchor = starts[0]["uptime_anchor"] if starts else now
    if now - anchor >= limits[stage]:
        raise TimeoutError(f"Stage {stage} awake limit")
    return now, round(elapsed, 3), round(free, 3)


def event(stage, name, **fields):
    now, elapsed, free = check(stage)
    record = dict(event=f"stage{stage}_{name}", utc=datetime.now(timezone.utc).isoformat(),
                  uptime_anchor=now, awake_seconds=elapsed, free_gib=free, **fields)
    with CLOCK.open("a") as f:
        f.write(json.dumps(record) + "\n")
    print(json.dumps(record), flush=True)


def stage0():
    check(0)
    start_cpu = time.process_time()
    # The single raw-glyph access is for the explicitly requested historical
    # replay. Subsequent stages consume geometry or the partners/widths only.
    raw = GLYPHS.read_bytes()
    geometry = read(ADV)["geometry"]
    names = geometry["names"]
    by_message = {name: {} for name in names}
    for row in csv.DictReader(StringIO(raw.decode())):
        message, index, value = row["message"], int(row["index"]), int(row["value"])
        assert index not in by_message[message] and value == int(row["digits_base5"], 5)
        by_message[message][index] = value
    assert tuple(geometry["lengths"]) == LENGTHS
    all_rows = [[by_message[name][i] for i in range(length + 1)]
                for name, length in zip(names, LENGTHS, strict=True)]
    assert sum(map(len, by_message.values())) == sum(LENGTHS) + len(names)
    assert [row[0] for row in all_rows] == geometry["headers"]
    rows = [row[1:] for row in all_rows]
    atlas, gaps, prior_trim = read(ATLAS), read(GAP), read(TRIM)
    catalog = [atlas["windows"][i] for i in atlas["selections"]["S3"]]
    windows = [tuple(w[k] for k in "isjtn") for w in catalog]
    scanned = scan(rows)
    expected = sorted(windows)
    repaired = read(REPAIRS)["selections"]["S3"]["original_windows"]
    rebuilt = read(CONTRACT)["selections"]["S3"]["unproven_literal_windows"]
    groups = {}
    for entry in catalog:
        i, s, j, t, n = (entry[k] for k in "isjtn")
        groups.setdefault((i, j, t - s), []).append((s, entry["id"]))
    chains = [[i for _, i in sorted(members)] for members in groups.values() if len(members) > 1]
    gap_windows = [tuple(w[k] for k in "isjtn") for w in gaps["windows"]]
    checks = dict(body_digest=digest(rows) == geometry["body_sha256"],
                  opening_tree_pairs=[list(w) for w in forks(rows)] == geometry["opening_pairs"],
                  repaired_coordinates=catalog == repaired,
                  independent_isomorph_scan=scanned == expected,
                  archive_1761_maximal=sorted(map(tuple, prior_trim["maximal"])) == expected,
                  archive_1761_trimmed=sorted(trim(windows)) == sorted(map(tuple, prior_trim["trimmed"])),
                  step_1861_chains=chains == gaps["chains"], step_1861_windows=gap_windows == windows)
    write("STAGE0.json", dict(checks=checks, raw_glyph_reads=1, names=names, lengths=LENGTHS,
                             opening_tree=geometry["opening_tree"], opening_pairs=geometry["opening_pairs"],
                             chains=chains, windows_with_offsets=[dict(w, offset=w["t"] - w["s"]) for w in catalog],
                             trimmed_windows=trim(windows),
                             scan_missing=sorted(set(expected) - set(scanned)),
                             scan_extra=sorted(set(scanned) - set(expected)),
                             atlas_id_policy=rebuilt,
                             ledger=dict(duplicate=False,
                                         overlap="1246/1251/1267 test local copy closure, incompatibilities and repairs",
                                         skeleton="1026/1028/1034, 74 and FORCED_PLAINTEXT_SKELETON test earlier skeleton/blank-source views",
                                         adjacent="1761 trims for commutation, 1861 groups offsets, 1875/1877 use fixed windows to test public passages",
                                         new="Joint order, overlapping triangle additivity and exact gap counts against matched form and independently positioned quotation plants"),
                             pins=[pin(GLYPHS, raw)] + [pin(p) for p in (ATLAS, CONTRACT, REPAIRS, GAP, TRIM, ADV)]))
    write("CONTROL_FRAME.json", dict(opening_pairs=geometry["opening_pairs"], lengths=LENGTHS,
                                     null_partners_and_widths=[(i, j, n) for i, _, j, _, n in trim(windows)]))
    event(0, "checkpoint", checks=checks, cpu_seconds=round(time.process_time() - start_cpu, 3))


if __name__ == "__main__":
    if sys.argv[1:] == ["stage0"]:
        stage0()
    else:
        from fs1883_pilot import main
        main(sys.argv[1:])
