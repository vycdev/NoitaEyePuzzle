"""Pin step 1846's synthetic decks and audit their archived keys."""

from collections import Counter
from datetime import datetime, timezone
from hashlib import sha256
import json
import subprocess

from ft1578_runtime import ROOT, awake, environment, pin, read, utc, verify, write
from lw1780_layout import physical

WORK = ROOT / "generated/w4search_1846"
OUT = ROOT / "results/w4search_1846_20261126"
READER = "5abe84da8baecad047673c88c349cb37cb382535"
P1819 = ROOT / "results/release720_1819_20261126/INPUTS.json"
P1791 = ROOT / "results/sealw4na2_1791_20261125"
FREEZE = ROOT / "results/w4repair_1784_20261125/FREEZE.json"
SEALED840 = ROOT / "results/w4repair_1784_20261125/SEALED.json"
START_UTC = "2026-11-26T14:23:29+00:00"
HARD_SECONDS = 12600
REPLAY = dict(messages=9, letters=1027, forward=True, decoded=True, reverse=True)
MISSES = ("en600-floor", "en720-floor", "en720-nonadj")
FINNISH = "fi720-nonadj"
SHUFFLE = "shuffle720-floor"
CONTROL = "full-floor-en1"


def checkpoint(name, **row):
    elapsed = awake() - read(OUT / "START.json")["start_awake"]
    write(OUT / f"{name}.json", dict(
        utc=utc(), awake_seconds=round(elapsed, 3),
        remaining_awake_seconds=round(HARD_SECONDS - elapsed, 3), **row))
    print(name, row.get("status"), round(elapsed, 2), flush=True)


def begin(number, limit):
    start = read(OUT / "START.json")["start_awake"]
    path = OUT / f"STAGE{number}_START.json"
    old = read(path)
    end = old["deadline_awake"] if old else min(
        (awake() if number else start) + limit, start + HARD_SECONDS - 180)
    if awake() >= end:
        raise TimeoutError(f"Stage {number} exhausted its awake allowance")
    if not old:
        checkpoint(f"STAGE{number}_START", status="RUNNING", deadline_awake=end, cap_seconds=limit)
    return end


def load(spec):
    return read(ROOT / verify(spec)["path"])


def crib_info(packet):
    blob = json.dumps(packet["crib"], separators=(",", ":")).encode()
    counts = [sum(x is not None for x in row) for row in packet["crib"]]
    return dict(crib_sha256=sha256(blob).hexdigest(), known_by_message=counts, known=sum(counts))


def record_plant(packet_spec, answer_spec):
    packet, key = load(packet_spec), load(answer_spec)
    assert physical(packet, key, frozen_law=False) == REPLAY
    return dict(packet=packet_spec, answer=answer_spec, **crib_info(packet), replay=REPLAY)


def record_shuffle(packet_spec, parent_spec):
    packet, parent = load(packet_spec), load(parent_spec)
    assert {k: v for k, v in packet.items() if k != "ciphertext"} == {
        k: v for k, v in parent.items() if k != "ciphertext"}
    for shuffled, original, crib in zip(packet["ciphertext"], parent["ciphertext"], packet["crib"], strict=True):
        assert Counter(shuffled) == Counter(original)
        assert all(c is None or u == v for u, v, c in zip(shuffled, original, crib, strict=True))
    changed = sum(u != v for a, b in zip(packet["ciphertext"], parent["ciphertext"], strict=True)
                  for u, v in zip(a, b, strict=True))
    assert changed
    return dict(packet=packet_spec, parent=parent_spec, changed_ciphertext=changed, **crib_info(packet))


def sealed_panel(packet_manifest, answer_manifest, prefix):
    plants, shuffles = {}, {}
    for tag, spec in packet_manifest.items():
        if tag.endswith("-shuffle"):
            parent = tag.removesuffix("-shuffle") + "0"
            shuffles[tag] = record_shuffle(spec, packet_manifest[parent])
        else:
            plants[tag] = record_plant(spec, answer_manifest[tag])
            assert plants[tag]["known"] == prefix
    assert len(plants) == 4 and len(shuffles) == 2
    return dict(plants=plants, shuffles=shuffles)


def stage0():
    WORK.mkdir(exist_ok=True)
    OUT.mkdir(exist_ok=True)
    if not (OUT / "START.json").exists():
        # Backdate the monotonic origin to the first tool's recorded UTC second.
        offset = (datetime.now(timezone.utc) - datetime.fromisoformat(START_UTC)).total_seconds()
        write(OUT / "START.json", dict(utc=START_UTC, start_awake=awake() - offset,
                                       hard_awake_seconds=HARD_SECONDS,
                                       clock="Darwin CLOCK_UPTIME_RAW", lane=1, step=1846))
    environment(WORK / "tmp")
    end = begin(0, 25 * 60)
    frozen = read(FREEZE)
    snapshot = {row["path"]: row for row in [pin(FREEZE), *frozen["code"], *frozen["inherited_code"]]}
    assert len(snapshot) == 120
    for path, spec in snapshot.items():
        verify(spec)
        assert subprocess.check_output(["git", "show", f"{READER}:{path}"], cwd=ROOT) == (ROOT / path).read_bytes()

    archive = read(P1819)
    release = archive["cases"]
    case_rows = {}
    for tag, item in release.items():
        if tag.startswith("shuffle"):
            parent = release["en" + tag.removeprefix("shuffle")]["packet"]
            replay = record_shuffle(item["packet"], parent)
        else:
            replay = record_plant(item["packet"], item["answer"])
        assert item["supplied"] == replay["known"]
        case_rows[tag] = replay | {field: verify(item[field]) for field in ("guess", "root")}

    floor = read(P1791 / "FLOOR_SEALED.json")
    panel720 = sealed_panel(floor["packet_commitments"], floor["answer_commitments"], 720)
    panel840 = sealed_panel(read(SEALED840)["packet_commitments"],
                            read(P1791 / "PANEL840_REVEAL.json")["answers"], 840)
    case_rows[SHUFFLE] = panel720["shuffles"]["floor-en-shuffle"] | {
        field: case_rows["en720-floor"][field] for field in ("guess", "root")}
    control = panel720["plants"]["floor-en1"]
    proposal = read(P1791 / "DECISION_floor-en1.json")["selection"]["proposal"]
    case_rows[CONTROL] = control | {"guess": verify(proposal)}
    needed = {"deadline.dylib", "sh1723_footprint", "sound-root.dylib"}
    assets = {name: verify(spec) for spec in archive["reader_assets"]
              if (name := spec["path"].split("/")[-1]) in needed}
    assert assets.keys() == needed
    assert awake() < end
    checkpoint("STAGE0", status="PASSED", reader_commit=READER, reader_code_files=119,
               reader_freeze=pin(FREEZE), assets=assets, inputs=case_rows,
               panel720=panel720, panel840=panel840,
               plant_replays=13, messages_replayed=117,
               masks="Exact crib digest in addition to each archived packet digest.")


if __name__ == "__main__":
    stage0()
