"""Allowlisted synthetic inputs, provenance, and independent W4 replay."""
from collections import Counter
import subprocess

from ft1578_runtime import ROOT, awake, pin, read, utc, verify, write
from lw1780_layout import physical

OUT = ROOT / "results/cribambig_1843_20261126"
WORK = ROOT / "generated/cribambig_1843"
P1837 = ROOT / "results/prefixw4_1837_20261126"
P1791 = ROOT / "results/sealw4na2_1791_20261125"
READER = "5abe84da8baecad047673c88c349cb37cb382535"
READER_FREEZE = "results/w4repair_1784_20261125/FREEZE.json"
TAGS = ("en0", "en1", "fi0", "fi1")
ROUND_TRIP = dict(messages=9, letters=1027, forward=True, decoded=True, reverse=True)


def checkpoint(label, **fields):
    start = read(OUT / "START.json")
    elapsed = awake() - start["start_awake"]
    write(OUT / f"{label}.json", dict(utc=utc(), awake_seconds=round(elapsed, 3),
                                     remaining_awake_seconds=round(10800 - elapsed, 3), **fields))


def stage(number, seconds):
    start = read(OUT / "START.json")["start_awake"]
    path = OUT / f"STAGE{number}_START.json"
    if path.exists():
        deadline = read(path)["deadline_awake"]
    else:
        deadline = min(awake() + seconds, start + 10800 - 180)
        if number == 0:
            deadline = start + seconds
        checkpoint(f"STAGE{number}_START", status="RUNNING", deadline_awake=deadline)
    if awake() >= deadline:
        raise TimeoutError(f"Stage {number} awake limit reached")
    return deadline


def loads(spec):
    verify(spec)
    return read(ROOT / spec["path"])


def pinned_git(path):
    return subprocess.check_output(["git", "show", f"{READER}:{path}"], cwd=ROOT)


def certify(packet, key):
    result = physical(packet, key, frozen_law=False)
    assert result == ROUND_TRIP
    return result


def masked(deck, truth, cuts):
    return dict(deck, crib=[body[:cut] + [None] * (len(body) - cut)
                            for body, cut in zip(truth["plaintext"], cuts, strict=True)])


def stage0():
    deadline = stage(0, 1200)
    older = read(P1837 / "STAGE0.json")
    masks = read(P1837 / "STAGE1.json")["inputs"]
    floor = read(P1791 / "FLOOR_SEALED.json")
    grades = read(P1791 / "FLOOR_GRADE.json")["grades"]
    assert older["reader_commit"] == READER
    frozen = loads(older["reader_freeze"])
    assert (ROOT / READER_FREEZE).read_bytes() == pinned_git(READER_FREEZE)
    code = {spec["path"]: spec for spec in frozen["code"] + frozen["inherited_code"]}
    assert len(code) == 119
    for path, spec in code.items():
        verify(spec)
        assert (ROOT / path).read_bytes() == pinned_git(path), path

    plants, floor_plants, archived = {}, {}, {}
    for tag in TAGS:
        row = older["plants"][tag]
        deck, truth = loads(row["packet"]), loads(row["answer"])
        replay = certify(masked(deck, truth, [0] * 9), truth)
        plants[tag] = dict(deck=row["packet"], truth=row["answer"], replay=replay)
        for mask in ("P151", "P300", "P450", "P600", "P720", "P840", "C840"):
            spec = masks.get(f"{mask}-{tag}")
            if spec:
                packet = loads(spec)
                assert {k: v for k, v in packet.items() if k != "crib"} == deck
                certify(packet, truth)

        name = f"floor-{tag}"
        packet_spec, truth_spec = (floor[field][name] for field in
                                   ("packet_commitments", "answer_commitments"))
        packet, truth = loads(packet_spec), loads(truth_spec)
        assert sum(x is not None for row in packet["crib"] for x in row) == 720
        assert packet["sites"] == [3 * x for x in range(27)]
        floor_plants[tag] = dict(deck=packet_spec, truth=truth_spec,
                                 replay=certify(packet, truth))
        if grades[name]["status"] == "PASS":
            decision_path = P1791 / f"DECISION_{name}.json"
            decision = read(decision_path)
            assert decision["packet"] == packet_spec
            key = loads(decision["witness"])
            certify(packet, key)
            score = sum(x == y for a, b in zip(key["plaintext"], truth["plaintext"], strict=True)
                        for x, y in zip(a, b, strict=True))
            assert score == grades[name]["correct"]
            archived[tag] = dict(decision=pin(decision_path), key=decision["witness"], score=score)

    shuffle = loads(masks["P840-shuffle"])
    parent = loads(masks["P840-en0"])
    assert {k: v for k, v in shuffle.items() if k != "ciphertext"} == {
        k: v for k, v in parent.items() if k != "ciphertext"}
    changed = 0
    for shuffled, original, crib in zip(shuffle["ciphertext"], parent["ciphertext"], parent["crib"], strict=True):
        assert Counter(shuffled) == Counter(original)
        assert all(x == y for x, y, c in zip(shuffled, original, crib, strict=True) if c is not None)
        changed += sum(x != y for x, y in zip(shuffled, original, strict=True))
    assert changed == 181
    floor_shuffles = {}
    for name in ("floor-en-shuffle", "floor-fi-shuffle"):
        spec = floor["packet_commitments"][name]
        loads(spec)
        floor_shuffles[name] = spec
    assert awake() < deadline
    checkpoint("STAGE0", status="PASS", reader=READER, reader_freeze=pin(ROOT / READER_FREEZE),
               reader_code_pins=len(code), plants=plants, masks=masks, floor_plants=floor_plants,
               floor_archived_reads=archived, floor_shuffles=floor_shuffles,
               shuffle_changed=changed, compared=["notes/IDEAS.md", "data/research-map.json",
                       "notes/PREFIXW4_20261126.md", "notes/PREFIXGROW_20261126.md",
                       "notes/BINDSETS_20261117.md", "notes/K0COUNT_20261106.md",
                       "notes/TCREADERS_20261111.md", "notes/EYEPIN_20261117.md",
                       "notes/PHASEM1_20261108.md"],
               duplicate=False, messages_true_keys=72, characters_true_keys=8216,
               scope="Only named synthetic inputs and historical synthetic receipts.")


if __name__ == "__main__":
    stage0()
