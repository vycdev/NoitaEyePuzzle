"""Pinned synthetic inputs and independent physical replay for step 1917."""

from collections import Counter
from datetime import datetime, timezone
import hashlib
import json
import os
from pathlib import Path
from random import Random
from shutil import disk_usage
from time import clock_gettime, CLOCK_UPTIME_RAW, process_time
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "results/clampdfs_1917_20261127"
WORK = ROOT / "generated/clampdfs_1917"
LENGTHS = (98, 102, 117, 101, 136, 123, 118, 119, 113)
PLANTS = ("FA-480", "FA-360", "FB-360")
BASE = ROOT / "results/resetsite_1916_20261127/rs1916_STAGE0.json"
LOCAL = ROOT / "generated/jointmenu_1896/inputs"
LANE3 = ROOT.parent / "NoitaEyePuzzle-lane3/generated/wide360_1909"
ARCHIVE = ROOT / "results/jointmenu_1896_20261127"
START = "2026-11-27T10:38:07+00:00"
LIMIT = 10_800


def awake():
    return clock_gettime(CLOCK_UPTIME_RAW)


def pin(path):
    data = path.read_bytes()
    recorded = path.relative_to(ROOT) if path.is_relative_to(ROOT) else path
    return dict(path=str(recorded), bytes=len(data), sha256=hashlib.sha256(data).hexdigest())


def read(path, expected=None):
    data = path.read_bytes()
    if expected:
        assert path == ROOT / expected["path"]
        assert (len(data), hashlib.sha256(data).hexdigest()) == (expected["bytes"], expected["sha256"]), path
    return json.loads(data)


def write(path, value):
    with path.with_suffix(".tmp").open("x") as stream:
        json.dump(value, stream, sort_keys=True, indent=2, allow_nan=False)
        stream.write("\n")
        stream.flush()
        os.fsync(stream.fileno())
    path.with_suffix(".tmp").replace(path)


def receipt(label):
    return OUT / f"cd1917_{label}.json"


def remaining():
    return read(receipt("START"))["awake_origin"] + LIMIT - awake()


def checkpoint(label, **fields):
    path = receipt(label)
    if path.exists():
        raise FileExistsError(path)
    value = dict(utc=datetime.now(timezone.utc).isoformat(timespec="milliseconds"),
                 awake_seconds=round(LIMIT - remaining(), 3), **fields)
    write(path, value)
    print(label, value.get("status"), value["awake_seconds"], flush=True)
    return value


def begin(label):
    if remaining() <= 120:
        raise TimeoutError(f"Awake time before {label}")
    checkpoint(f"{label}_START", status="RUNNING", free_bytes=disk_usage(ROOT).free)


def input_specs(name):
    return read(receipt("STAGE0"))["inputs"][name]


def load_field(name, field):
    spec = input_specs(name)[field]
    return read(ROOT / spec["path"], spec)


def support(row):
    return [i for i, source in enumerate(row) if i != source]


def encode(sites, reset, rows, plaintext):
    output = []
    for line in plaintext:
        deck = reset[:]
        emissions = []
        for letter in line:
            emissions.append(deck[sites[letter]])
            advanced = deck[1:] + deck[:1]
            deck = [advanced[source] for source in rows[letter]]
        output.append(emissions)
    return output


def audit(packet, key):
    """Replay by moving the physical glyphs, then trace origins independently."""
    n, a, sites = (packet[field] for field in ("n", "a", "sites"))
    reset, rows, words = (key[field] for field in ("q", "T", "plaintext"))
    assert sorted(reset) == list(range(n)) and len(set(sites)) == a
    assert len(rows) == a and all(sorted(row) == list(range(n)) for row in rows)
    assert not support(rows[0]) and all(len(support(row)) <= 4 for row in rows)
    assert all(rows[x] == row for x, row in packet.get("moves", []))
    assert all(reset[p] == g for p, g in packet.get("names", []))
    assert tuple(map(len, words)) == tuple(map(len, packet["ciphertext"]))
    assert encode(sites, reset, rows, words) == packet["ciphertext"]
    consulted = set()
    for line, glyphs, crib in zip(words, packet["ciphertext"], packet["crib"], strict=True):
        prefix = []
        for x, glyph, known in zip(line, glyphs, crib, strict=True):
            assert 0 <= x < a and (known is None or x == known)
            start = sites[x]
            for previous in reversed(prefix):
                start = (rows[previous][start] + 1) % n
            assert reset[start] == glyph
            consulted.add(start)
            prefix.append(x)
        deck = reset[:]
        for x, glyph in zip(line, glyphs, strict=True):
            site = deck.index(glyph)
            assert site in sites and sites.index(site) == x
            next_deck = [None] * n
            for destination, source in enumerate(rows[x]):
                next_deck[destination] = deck[(source + 1) % n]
            deck = next_deck
    return dict(forward=True, reverse=True, decoded=True, messages=len(words), lengths=list(map(len, words)),
                letters=sum(map(len, words)), replay_starting_slots=sorted(consulted))


def matched(source, control):
    assert source.keys() == control.keys()
    assert all(control[k] == v for k, v in source.items() if k != "ciphertext")
    changed = 0
    for old, new, crib in zip(source["ciphertext"], control["ciphertext"], source["crib"], strict=True):
        assert Counter(old) == Counter(new) and all(x != y for x, y in zip(new, new[1:]))
        assert all(x == y or known is None for x, y, known in zip(old, new, crib, strict=True))
        changed += sum(x != y for x, y in zip(old, new, strict=True))
    assert changed > 0
    return changed


def make_shuffle(packet):
    import cp1876_pilot as ties
    import cr1413_prepare
    import ctw1873_practice as geometry
    import fl1887_intake as ladder

    archive = read(ARCHIVE / "jm1896_INTAKE.json")
    detector = ROOT / archive["detector"]["path"]
    assert pin(detector) == archive["detector"]
    windows_path = LOCAL / "jm1896_FA.windows.json"
    assert pin(windows_path) == archive["decks"]["FA"]["windows"]
    with patch.object(geometry, "DETECTOR", detector), patch.object(
            cr1413_prepare, "matched_null", ladder.shuffle_with_fixed_messages):
        shuffled, evidence = ties.shuffle(packet, read(windows_path), ladder.seed("FA", "shuffle"))
    archived_shuffle = read(ARCHIVE / "jm1896_STAGE1.json")["packet"]
    target = WORK / "FA-480-shuffle.packet.json"
    write(target, shuffled)
    assert matched(packet, shuffled) == evidence["changed"]
    assert pin(target)["sha256"] == archived_shuffle["sha256"]
    return pin(target), evidence | dict(archived_byte_match=True, windows=pin(windows_path), detector=pin(detector))


def run():
    OUT.mkdir(exist_ok=True)
    WORK.mkdir(exist_ok=True)
    origin = awake() - (datetime.now(timezone.utc) - datetime.fromisoformat(START)).total_seconds()
    write(receipt("START"), dict(utc=START, awake_origin=origin, awake_limit=LIMIT,
                                 cpu_limit=5000, clock="macOS CLOCK_UPTIME_RAW"))
    begin("STAGE0")
    started = process_time()
    previous = read(BASE)
    assert previous["status"] == "PASS"
    specs = previous["inputs"]
    packets = {}
    for name in (*PLANTS, "FA-360-shuffle"):
        local = name == "FA-480"
        folder = LOCAL if local else LANE3 / "inputs"
        stem = f"jm1896_{name}-frozen"
        paths = dict(packet=folder / (stem + ".packet.json"), mask=folder / (stem + ".mask.json"))
        if name == "FA-360-shuffle":
            paths = dict(packet=folder / "jm1896_shuffle-360.packet.json",
                         mask=folder / "jm1896_FA-360-frozen.mask.json")
        else:
            evaluator = LOCAL if local else LANE3 / "evaluator"
            paths["truth"] = evaluator / f"jm1896_{name[:2]}.answer.json"
        packet = packets[name] = read(paths["packet"], specs[name]["packet"])
        codes = read(paths["mask"], specs[name]["mask"])["mask"]
        if "truth" in paths:
            assert pin(paths["truth"]) == specs[name]["truth"]
        assert tuple(map(len, packet["ciphertext"])) == tuple(map(len, packet["crib"])) == tuple(map(len, codes)) == LENGTHS
        counts = dict(original=sum(code == 1 for row in codes for code in row),
                      effective=sum(code in (1, 2) for row in codes for code in row))
        assert counts == previous["counts"][name]
        assert all((x is not None) == (code in (1, 2))
                   for line, row in zip(packet["crib"], codes, strict=True)
                   for x, code in zip(line, row, strict=True))
        assert packet["n"] == 83 and packet["a"] == 27 and packet["names"] == []
        assert packet["moves"] == [[0, list(range(83))]]
    assert matched(packets["FA-360"], packets["FA-360-shuffle"]) == previous["shuffled_glyphs"]

    planted = {name: audit(packets[name], read(ROOT / specs[name]["truth"]["path"], specs[name]["truth"]))
               for name in ("FA-480", "FA-360")}
    rng = Random(191700)
    n, a, sites = (packets["FA-480"][k] for k in ("n", "a", "sites"))
    reset = rng.sample(range(n), n)
    rows = [list(range(n)) for _ in range(a)]
    for row in rows[1:]:
        points = rng.sample(range(n), rng.choice((0, 2, 3, 4)))
        for dest, source in zip(points, points[1:] + points[:1], strict=True):
            row[dest] = source
    words = [[rng.randrange(a) for _ in range(length)] for length in LENGTHS]
    fresh = packets["FA-480"] | dict(crib=words, ciphertext=encode(sites, reset, rows, words))
    round_trip = audit(fresh, dict(q=reset, T=rows, plaintext=words))
    shuffle, details = make_shuffle(packets["FA-480"])
    specs["FA-480-shuffle"] = dict(packet=shuffle, mask=specs["FA-480"]["mask"], reset_source="FA-480")
    free = disk_usage(ROOT).free
    assert free > 1 << 30
    checkpoint("STAGE0", status="PASS", inputs=specs, previous_intake=pin(BASE),
               known_key_round_trip=round_trip | dict(seed=191700), planted_key_replays=planted,
               counts=previous["counts"] | {"FA-480-shuffle": previous["counts"]["FA-480"]},
               shuffle480=details, shuffle360_changed=previous["shuffled_glyphs"], free_bytes=free,
               cpu_seconds=round(process_time() - started, 6),
               ledger=dict(identical=0, predecessors={
                   "1333": "Exact lazy origin tracing used L1249 and an unknown reset.",
                   "1673": "W4 exact lazy origin search used unknown card names at 29 cards.",
                   "1300": "Names supplied at 83 cards under L1249; a width-2048 beam discarded the truth.",
                   "1345": "Lossless time-ordered carry, unknown names, L1249 at 29 cards.",
                   "1579/1812": "W4 sparse checks extend pre-existing SAT deck paths.",
                   "1910": "83-card W4 with proposed row menus.",
                   "1913/1916": "83-card clamped W4 via a SAT transport circuit.",
               }, sources=[pin(ROOT / name) for name in (
                   "notes/IDEAS.md", "data/research-map.json", "scripts/lz1333_search.cpp",
                   "scripts/od1673_search.cpp", "notes/BINDSETS_20261117.md", "notes/TCORACLE_20261111.md",
                   "notes/RESETFIRST_20261127.md", "notes/RESETSITE_20261127.md")] +
                   [pin(ROOT.parent / "NoitaEyePuzzle/notes/WIDENROW_20261127.md")]))


if __name__ == "__main__":
    run()
