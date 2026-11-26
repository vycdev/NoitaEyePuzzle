"""Clock and published-geometry replay for the Noita phrase comparison."""

from datetime import datetime, timezone
from hashlib import sha256
import json
from pathlib import Path
import re
import shutil
import time

OUT = Path("results/phrasescan_1877_20261127")
WORK = Path("generated/phrasescan_1877")
PRIOR = Path("results/treescan_1875_20261126")
TIES = Path("results/postfork_1874_20261126/EYE_TIES.json")
GIB = 1024 ** 3
AWAKE = time.CLOCK_UPTIME_RAW
LIMITS = {0: 1200, 1: 3600, 2: 2400}


def read(path):
    return json.loads(Path(path).read_bytes())


def write(path, data):
    with Path(path).open("x") as stream:
        json.dump(data, stream, ensure_ascii=False, indent=2, sort_keys=True)
        stream.write("\n")


def pin(path):
    raw = Path(path).read_bytes()
    return dict(path=str(path), bytes=len(raw), sha256=sha256(raw).hexdigest())


def canonical(data):
    return json.dumps(data, ensure_ascii=False, separators=(",", ":")).encode()


def event(name, stage=None, **details):
    now = time.clock_gettime(AWAKE)
    start = read(OUT / "START.json")["uptime"]
    record = dict(event=name, utc=datetime.now(timezone.utc).isoformat(), uptime=now,
                  awake_seconds=round(now - start, 3), **details)
    if stage is not None:
        record["stage"] = stage
    with (OUT / "CLOCK.jsonl").open("a") as stream:
        print(json.dumps(record, sort_keys=True), file=stream)
    print(json.dumps(record, sort_keys=True), flush=True)
    return record


def check(stage=None):
    now = time.clock_gettime(AWAKE)
    if now - read(OUT / "START.json")["uptime"] >= 10800:
        raise TimeoutError("Three-hour awake limit")
    if shutil.disk_usage(".").free < 6 * GIB:
        raise RuntimeError("Free disk below 6 GiB")
    if stage is not None:
        started = read(OUT / f"STAGE{stage}_START.json")["uptime"]
        if now - started >= LIMITS[stage]:
            raise TimeoutError(f"Stage {stage} exceeded its awake limit")


def stage_start(stage):
    check()
    record = event("start", stage, free_disk_bytes=shutil.disk_usage(".").free)
    write(OUT / f"STAGE{stage}_START.json", record)
    check(stage)


def stage0():
    from en1840_measure import rebuild, s3_windows
    from ts1875_tree import branches, forks, glyph_windows, postfork_ties, tree, trim

    # Conservative UTC and awake anchors from the first terminal check.
    OUT.mkdir(parents=True, exist_ok=True)
    WORK.mkdir(parents=True, exist_ok=True)
    write(OUT / "START.json", dict(utc="2026-11-26T22:31:11Z",
                                  uptime=1255183.005, clock="CLOCK_UPTIME_RAW",
                                  limits_awake_seconds=LIMITS, total_awake_seconds=10800))
    stage_start(0)
    bodies, names, frames, physical = rebuild()
    pairs = forks(bodies)
    published = s3_windows()
    windows = [tuple(row[k] for k in "isjtn") for row in published]
    assert glyph_windows(bodies, pairs, windows) == windows
    ties = postfork_ties(bodies, pairs)
    listed = [(names.index(a), names.index(b), p)
              for row in read(TIES)["pairs"] for (a, p), (b, q) in [row["cells"]] if p == q]
    assert listed == ties
    digest = sha256(canonical(bodies)).hexdigest()
    old = read(PRIOR / "ts1875_stage0.json")["geometry"]
    comparisons = dict(pairs=pairs, windows=windows, trimmed_windows=trim(windows), ties=ties,
                       splits=sorted(branches(tree(pairs, 9))), names=names,
                       lengths=list(map(len, bodies)), body_sha256=digest)
    for key, value in comparisons.items():
        assert canonical(value) == canonical(old[key]), key
    earlier_trim = read("results/commtrim_1761_20261125/STAGE3.json")
    assert sorted(trim(windows)) == sorted(map(tuple, earlier_trim["trimmed"]))
    assert physical == 3108 and len(frames) == 9
    query = (r"window[- ]first|phrase[- ]first|continuous passage|word.starts?|"
             r"(?<!\d)(1478|1761|1875|1877)(?!\d)|copy.operator.source.screen|repeatmatch")
    ledger = {}
    for path in ("notes/IDEAS.md", "data/research-map.json", "notes/REPEATMATCH_20261119.md",
                 "notes/COPY_OPERATOR_SOURCE_SCREEN.md", "notes/TREESCAN_20261126.md"):
        ledger[path] = dict(pin=pin(path), lines=[
            i for i, line in enumerate(Path(path).read_text().splitlines(), 1)
            if re.search(query, line, re.I)])
    write(OUT / "STAGE0.json", dict(
        geometry=comparisons, window_ids=[row["id"] for row in published],
        canonical_receipt_sha256={key: sha256(canonical(value)).hexdigest()
                                  for key, value in comparisons.items()},
        ledger=ledger, duplicate=False, eye_comparisons=0,
        overlap={
            "1478": "Line/sentence refrains, substring spacing, and two-window pair tests.",
            "COPY_OPERATOR": "Stationary homophony with a contextual repeat symbol per body.",
            "1875": "Tree-first selection of editorial units, plus anchored whole-unit qualification.",
            "1877": "One word-start passage per message, fixed lengths, and joined literal copy windows."
        }))
    check(0)
    event("checkpoint", 0, window_count=len(windows), forks=len(pairs), ties=len(ties))


if __name__ == "__main__":
    stage0()
