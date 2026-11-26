"""Clock and public geometry for the Noita frame-indicator screen."""

from collections import Counter
from datetime import datetime, timezone
from functools import cache
from hashlib import sha256
import json
from pathlib import Path
import re
from resource import RUSAGE_CHILDREN, getrusage
from shutil import disk_usage
import subprocess
import time

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "results/frameind_1860_20261126"
WORK = OUT / "generated"
START_UTC = "2026-11-26T17:11:20+00:00"
AWAKE_LIMIT = 9000
BASE = "e33f88a8f2439eb2c165954199e15c8ccc76098e"
NAMES = ("E1", "W1", "E2", "W2", "E3", "W3", "E4", "W4", "E5")
OFFSETS = (12, -25, 5, 10, 40, 9, 12, 10, 3, 3, 1, 1, 1, 1, -2, -2, -2, -1)
EXPECTED_EDGES = ((0, 2), *((1, 2),) * 4, (4, 6), (4, 7), (4, 8),
                  *((6, 7),) * 2, *((6, 8),) * 4, *((7, 8),) * 4)
SOURCE1854 = "results/advcycle_1854_20261126/STAGE0.json"
LEDS = ("notes/IDEAS.md", "data/research-map.json")
LEDGER_QUERY = (r"FRAMESUM|HEADERIN|COUNTFIELD|ADVCYCLE|FIRSTORDER|ROWLAYOUT|"
                r"IM7-P2|IM27-(?:RI3|WRH|DAG|HSH)|"
                r"(?:frame glyph|per-message indicator|message[- ]key|first glyph|c0).{0,85}"
                r"(?:rank adjacency|Mantel|opening tree|tree order|window offset|first recurrence|"
                r"fixed echo|fixed body|start rotation)")
RELATED = {
    "notes/FRAMESUM_20261126.md": "First-stage checksum, endpoint lookup and two fixed message-index layouts.",
    "notes/FRAMESUM2_20261126.md": "Closed endpoint lookups including body positions 1 and 2; no close of common positions 3–30 or of constrained first recurrence.",
    "notes/HEADERIN_20261126.md": "Encrypted opening glyph and shared-prefix survival, not a raw indicator association.",
    "notes/COUNTFIELD_20261126.md": "Length, padding, opening words/numbers and length congruence tests.",
    "notes/COUNTFIELD2_20261126.md": "Per-class successor to COUNTFIELD, no frame-to-tree pairwise statistic.",
    "notes/ADVCYCLE_20261126.md": "Same-deck offset-cycle closures and mixed-window graphs, with no frame predictor.",
    "notes/BRANCH_RETURN_20261031.md": "Branch-specific key-table switching checked with same-clock returns, without frame labels.",
    "notes/MARATHON27_OPENING_TREE_20261030.md": "Protected-null trie and key-branch hypotheses over synthetic indicators, not associations of the observed frame values with fork depths.",
    "notes/MARATHON7_FINGERPRINT_20261029.md": "P2 already tested c0 == c1_body[OPEN[i]+1] at a message-dependent post-fork position; exclude that rule.",
    "notes/FIRST_SYMBOL_FRAMING_20261104.md": "Framing-aware reset/first-move practice screen, without these three conditional tests.",
    "notes/EYE_FRAMING_REDTEAM_20261103.md": "Framing and null red-team, without a test of these exact three associations.",
}


def git(*args):
    return subprocess.check_output(["git", "-c", "pack.threads=1", *args], cwd=ROOT, timeout=45)


def read(path):
    return json.loads((ROOT / path).read_bytes())


def receipt(name):
    return read(OUT / f"fi1860_{name}.json")


def digest(raw):
    return sha256(raw).hexdigest()


def pin(path):
    path = ROOT / path
    raw = path.read_bytes()
    return dict(path=str(path.relative_to(ROOT)), bytes=len(raw), sha256=digest(raw))


def save(name, value):
    dest = OUT / f"fi1860_{name}.json"
    if dest.exists():
        raise FileExistsError(dest)
    temporary = WORK / f"fi1860_{name}.tmp"
    temporary.write_text(json.dumps(value, indent=2, ensure_ascii=False, sort_keys=True, allow_nan=False) + "\n")
    temporary.replace(dest)


@cache
def start():
    return receipt("start")["awake_anchor"]


def tick():
    elapsed = time.clock_gettime(time.CLOCK_UPTIME_RAW) - start()
    if not 0 <= elapsed < AWAKE_LIMIT:
        raise TimeoutError(f"Step 1860 awake limit at {elapsed:.3f} seconds")
    return elapsed


def utc():
    return datetime.now(timezone.utc).isoformat(timespec="milliseconds")


def cpu():
    children = getrusage(RUSAGE_CHILDREN)
    return time.process_time() + children.ru_utime + children.ru_stime


def checkpoint(event, **details):
    row = dict(event=event, utc=utc(), awake_seconds=round(tick(), 3), **details)
    with (OUT / "fi1860_clock.jsonl").open("a") as stream:
        stream.write(json.dumps(row) + "\n")
    print(row, flush=True)


def geometry():
    from en1840_measure import CORPUS, CSV, REPAIRS, SKELETON, WINDOWS, rebuild, s3_windows
    from vd1852_stat import opening_geometry

    packet, names, headers, directions = rebuild()
    assert [("E" if name.startswith("east") else "W") + name[-1] for name in names] == list(NAMES)
    assert headers == [50, 80, 36, 76, 63, 34, 27, 77, 33]
    pairs, tree = opening_geometry(packet)
    windows = s3_windows()
    archive = read(SOURCE1854)["geometry"]
    assert [depth for depth, _ in tree] == [2, 5, 9, 20, 24]
    assert pairs == archive["opening_pairs"] and tree == archive["opening_tree"]
    assert archive["headers"] == headers and archive["lengths"] == list(map(len, packet))
    assert len(pairs) == 36 and directions == 3108 and sum(map(len, packet)) == 1027
    assert tuple((w["i"], w["j"]) for w in windows) == EXPECTED_EDGES
    windows = [dict(w, delta=w["t"] - w["s"]) for w in windows]
    assert tuple(w["delta"] for w in windows) == OFFSETS
    for window, old in zip(windows, archive["windows"], strict=True):
        assert all(old[key] == value for key, value in window.items())
        i, j, s, t, n = (window[k] for k in "ijstn")
        first, second = packet[i][s:s+n], packet[j][t:t+n]
        direct = set(zip(first, second, strict=True))
        assert len(first) == n and len(direct) == len(set(first)) == len(set(second))
    pairs_and_offsets = {}
    for w in windows:
        pairs_and_offsets.setdefault((w["i"], w["j"]), Counter())[w["delta"]] += 1
    ceiling = sum(max(counts.values()) for counts in pairs_and_offsets.values())
    out = dict(names=NAMES, frames=headers, first_body_glyph=66, lengths=list(map(len, packet)),
               opening_pairs=pairs, opening_tree=tree, windows=windows,
               window_pair_conflict_ceiling=ceiling,
               inputs=[CSV, CORPUS, REPAIRS, SKELETON, WINDOWS, SOURCE1854])
    return out, packet


def stage0():
    began = cpu()
    free = disk_usage(ROOT).free
    assert free >= 6 * 2**30, "Disk stop below 6 GiB"
    WORK.mkdir(parents=True, exist_ok=True)
    now = datetime.now(timezone.utc)
    anchor = time.clock_gettime(time.CLOCK_UPTIME_RAW) - (now - datetime.fromisoformat(START_UTC)).total_seconds()
    save("start", dict(utc=START_UTC, measured_anchor_utc=now.isoformat(), awake_anchor=anchor,
                       clock="macOS CLOCK_UPTIME_RAW, backdated to the whole-second first UTC check",
                       free_bytes=free, hard_awake_seconds=AWAKE_LIMIT))
    checkpoint("stage0_start", free_bytes=free)
    rebuilt, _ = geometry()
    ledgers = {}
    for path in LEDS:
        historical = git("show", f"{BASE}:{path}")
        matches = [i for i, line in enumerate(historical.decode().splitlines(), 1)
                   if re.search(LEDGER_QUERY, line, re.I)]
        ledgers[path] = dict(sha256=digest(historical), matching_lines=matches)
    save("stage0", dict(geometry=rebuilt, pins=[pin(p) for p in rebuilt["inputs"]],
                        ledger_base=BASE, ledger=ledgers, ledger_query=LEDGER_QUERY, related=RELATED,
                        relation_drops=["R3 fixed body positions 1 and 2 (FRAMESUM2).",
                                        "R3 message-dependent post-fork position OPEN[i]+1 (Marathon 7 P2), "
                                        "outside the fixed-body-offset and first-recurrence menu."],
                        surviving_families=["R1", "R2", "R3"], eye_scored=False))
    checkpoint("stage0_complete", frames=9, opening_pairs=36, windows=18,
               directions=3108, cpu_seconds=round(cpu() - began, 4))


if __name__ == "__main__":
    stage0()
