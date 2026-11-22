"""Paths, independent replay and one-child limits for SUPPORTFIRST29."""
from datetime import datetime, timezone
from hashlib import sha256
import os

from fm1577_common import LENGTHS, ROOT, awake, read, replay, utc, write
import wt1586_runtime as watchdog

WORK = ROOT / "generated/sp1595"
OUT = ROOT / "results/supportfirst_1595_20261122"
SOURCE = ROOT.parent / "NoitaEyePuzzle"
BUDGET = 12_600
CLOSEOUT = 300


def setup():
    watchdog.WORK = WORK
    watchdog.setup()
    os.environ["MallocSpaceEfficient"] = "1"


def digest(path):
    data = path.read_bytes()
    return dict(bytes=len(data), sha256=sha256(data).hexdigest())


def pin(source, expected):
    actual = digest(source)
    assert actual == {key: expected[key] for key in actual}, (source, actual, expected)
    return actual | {"path": str(source.relative_to(ROOT.parent))}


def physical(packet, certificate, width):
    assert list(map(len, packet["ciphertext"])) == list(LENGTHS)
    assert certificate["plaintext"] == packet["crib"]
    assert replay(packet, certificate, f"W{width}") == 9
    q, rows = certificate["q"], certificate["T"]
    n = len(q)
    for letters, glyphs in zip(packet["crib"], packet["ciphertext"], strict=True):
        positions = [q.index(glyph) for glyph in range(n)]
        for letter in letters:
            push = [0] * n
            for dest, source in enumerate(rows[letter]):
                push[(source + 1) % n] = dest
            positions = [push[position] for position in positions]
        deck = [0] * n
        for glyph, position in enumerate(positions):
            deck[position] = glyph
        for letter, glyph in zip(reversed(letters), reversed(glyphs), strict=True):
            previous = [0] * n
            for dest, source in enumerate(rows[letter]):
                previous[(source + 1) % n] = deck[dest]
            assert previous[packet["sites"][letter]] == glyph
            deck = previous
        assert deck == q
    return dict(messages=9, letters=sum(LENGTHS), forward=True, decoded=True, backward=True)


def checkpoint(name, **fields):
    started = read(OUT / "START.json")["start_awake"]
    spent = awake() - started
    data = dict(utc=utc(), awake_seconds=spent, remaining_seconds=BUDGET-spent, **fields)
    write(OUT / f"{name}.json", data)
    print(name, round(spent, 3), fields.get("status", ""), flush=True)
    if spent >= BUDGET:
        raise TimeoutError(name)
    return data


def stage0(first=None):
    if first is None:
        first, start = datetime.now(timezone.utc), awake()
    else:
        start = awake() - (datetime.now(timezone.utc) - first).total_seconds()
    write(OUT / "START.json", dict(start_utc=first.isoformat(), start_awake=start,
                                  clock="CLOCK_UPTIME_RAW", hard_limit_seconds=BUDGET,
                                  resources=watchdog.resources()))
    checkpoint("STAGE0_START", status="STARTED")
    fm = ROOT / "results/freemove29_1577_20261122"
    kp = ROOT / "results/keypart33_1592_20261122"
    fm_index = {row["local"]["path"]: row["local"] for row in read(fm / "STAGE0.json")["pins"]
                if "local" in row}
    kp_run = read(kp / "RUN_33-K1-plant.json")
    kp_index = read(kp / "STAGE0.json")["inputs"]
    scale = ROOT / "results/w4scale2_1584_20261122/STAGE1.json"
    scale_index = {Path(row["path"]).name: row
                   for row in read(scale)["plants"]["W4-33-EN"]["files"]}
    assert kp_index["plant"] == kp_run["input"]
    inputs = {}
    for tag, file in dict(pilot="W4-en-full", pilot_null="W4-en-null", main_a="W8-en-full",
                          main_a_null="W8-en-null", main_c="W8-fi-full",
                          main_c_null="W8-fi-null").items():
        filename = f"generated/fm1577/inputs/{file}.json"
        inputs[tag] = pin(SOURCE / filename, fm_index[filename])
    for tag, role in (("main_b", "plant"), ("main_b_null", "shuffle")):
        filename = Path(kp_index[role]["path"]).name
        assert kp_index[role]["sha256"] == scale_index[filename]["sha256"]
        inputs[tag] = pin(ROOT / scale_index[filename]["path"], kp_index[role])
    c33 = ROOT / kp_run["output"]["path"]
    fp33 = pin(c33, kp_run["output"])
    ref29 = read(fm / "RUN_W4-en-full.json")["certificate"]
    c29 = ROOT / ref29["path"]
    fp29 = pin(c29, ref29)
    checkpoint("STAGE0", status="PASS", inputs=inputs, replays={
        "33 English K1 ceiling": dict(certificate=fp33, **physical(
            read(ROOT.parent / inputs["main_b"]["path"]), read(c33)["certificate"], 4)),
        "29 English 1577 W4": dict(certificate=fp29, **physical(
            read(ROOT.parent / inputs["pilot"]["path"]), read(c29), 4)),
    })


if __name__ == "__main__":
    setup()
    if (OUT / "START.json").exists():
        raise FileExistsError(OUT / "START.json")
    try:
        stage0()
    except Exception as error:
        checkpoint("STAGE0", status="STAGE0-FAIL", error=repr(error))
        raise
