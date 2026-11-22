"""Check the public W4 practice inputs without opening evaluator files."""

import argparse
import shutil
import subprocess

from fm1577_common import GIB, LENGTHS, ROOT, awake, read, utc, write
from gp1581_grade import key_replay, toy
from gp1581_runtime import pin, resources, same_bytes
import gp1581_runtime


OUT = ROOT / "results/w4gate960_1599_20261122"
WORK = ROOT / "generated/sg1599"
LANE3 = ROOT.with_name("NoitaEyePuzzle-lane3")
PACKETS = LANE3 / "generated/gp1581/packets"
PACK_RECEIPTS = LANE3 / "results/w4gatepack_1581_20261122"
STEER_RECEIPTS = ROOT / "results/steerfour29_1593_20261122"
ORDER = [
    f"W4-29-{root}-floor{suffix}"
    for root in ("EN0", "FI0", "EN1", "FI1")
    for suffix in ("", "-shuffle")
]


def checkpoint(stage, **fields):
    now = awake()
    end = read(OUT / "START.json")["deadline_awake"]
    payload = dict(utc=utc(), clock_awake=now, elapsed_awake_s=round(14400 + now - end, 3),
                   remaining_awake_s=round(end - now, 3), **fields)
    write(OUT / f"{stage}.json", payload)
    return payload


def begin(stage):
    gp1581_runtime.WORK = WORK
    gp1581_runtime.setup()
    receipt = checkpoint(f"{stage}_START", resources=resources())
    assert receipt["remaining_awake_s"] > 0
    return receipt["clock_awake"] + receipt["remaining_awake_s"]


def verify(spec):
    path = ROOT / spec["path"]
    assert pin(path) == spec, spec["path"]
    return path


def stage0():
    deadline = begin("STAGE0")
    steer = read(STEER_RECEIPTS / "STAGE1.json")
    assert steer["remedy"] == "R-restart"
    steer_plan = steer["plan"]
    verify(steer_plan)

    reference = read(ROOT / "results/w4gatepack_1581_20261122/STAGE2.json")
    local_plan = reference["frozen_plan"]
    verify(local_plan)
    pack_plan = pin(PACK_RECEIPTS / "PLAN.md")
    assert same_bytes(pack_plan, local_plan)
    grader = reference["grader"]
    verify(grader)

    sealed_pick = read(STEER_RECEIPTS / "SEAL_dev-en-960-steer-en.json")
    packet = read(verify(sealed_pick["packet"]))
    key = read(verify(sealed_pick["pick"]))
    proof = key_replay(dict(packet, reader_condition="floor"), key["plaintext"], key)
    assert proof["exact"] and proof["exact_messages"] == 9
    assert all(letter == key["plaintext"][m][t] for m, body in enumerate(packet["crib"])
               for t, letter in enumerate(body) if letter is not None and letter >= 0)

    published = read(PACK_RECEIPTS / "STAGE1.json")
    pins = {}
    for cell in ORDER:
        path = PACKETS / f"{cell}.json"
        expected = published["packets"][cell]
        assert expected["path"] == str(path.relative_to(LANE3))
        actual = pin(path)
        assert same_bytes(actual, expected), cell
        payload = read(path)
        assert payload["id"] == cell and payload["n"] == 29
        assert payload["reader_condition"] == "floor" and payload["copy_ties"] == []
        assert payload["known_letter_masks"] == published["masks"]
        pins[cell] = actual

    # The CLI's stage wrapper iterates family-F and open development packets.
    # Run its unchanged toy function with the same oracle and assertions.
    checks = toy(deadline)
    assert checks == reference["toy"]
    assert awake() < deadline
    checkpoint("STAGE0", status="PASS", plans={"1593": steer_plan, "1581": pack_plan},
               packets=pins, grader=grader, toy=checks,
               toy_invocation="gp1581_grade.toy in scoped preflight instead of full cohort Stage 2 wrapper",
               retained_replay=dict(packet=sealed_pick["packet"], key=sealed_pick["pick"], **proof))


def stage1():
    deadline = begin("STAGE1")
    preflight = read(OUT / "STAGE0.json")
    assert preflight["status"] == "PASS"
    historical = read(ROOT / "results/cribsteer29_1590_20261122/MASK_960.json")["cuts"]
    rows = {}
    for cell in ORDER:
        assert awake() < deadline
        assert shutil.disk_usage(WORK).free >= 6 * GIB
        source = verify(preflight["packets"][cell])
        path = WORK / source.name
        shutil.copyfile(source, path)
        local_pin = pin(path)
        assert same_bytes(local_pin, preflight["packets"][cell]), cell
        packet = read(path)
        assert tuple(map(len, packet["ciphertext"])) == LENGTHS
        base = packet["known_letter_masks"]["899"]
        cuts = [cut + (length - cut) // 2 for cut, length in zip(base, LENGTHS, strict=True)]
        assert sum(base) == 899 and sum(cuts) == 960 and cuts == historical
        assert packet["sites"] == [29 * letter // 27 for letter in range(27)]
        assert {"crib", "plaintext", "q", "T"}.isdisjoint(packet)
        rows[cell] = dict(packet=local_pin, language=cell.split("-")[2][:2].lower(),
                          cuts_899=base, cuts_960=cuts, known_letters=960, crib_values_present=False)
    for root, null in zip(ORDER[::2], ORDER[1::2], strict=True):
        assert rows[root]["cuts_960"] == rows[null]["cuts_960"]
        assert rows[root]["language"] == rows[null]["language"]
    checkpoint("STAGE1", status="BLOCKED", order=ORDER, cells=rows,
               reason="All eight packet copies contain only prefix lengths. The 960 letter values are absent.")


def verify_published(path):
    in_head = subprocess.check_output(["git", "show", f"origin/main:{path.relative_to(ROOT)}"], cwd=ROOT)
    assert in_head == path.read_bytes(), path


def stage2():
    begin("STAGE2")
    plan = OUT / "PLAN.md"
    verify_published(plan)
    stage1_receipt = read(OUT / "STAGE1.json")
    assert stage1_receipt["status"] == "BLOCKED"
    assert all(not row["crib_values_present"] for row in stage1_receipt["cells"].values())
    checkpoint("STAGE2", status="INCOMPLETE", launched=0, missing=ORDER,
               reason=stage1_receipt["reason"])
    checkpoint("STAGE3_START", status="SEALING")
    write(OUT / "SEAL.json", dict(plan_sha256=read(OUT / "STAGE0.json")["plans"]["1581"]["sha256"],
                                 addendum_sha256=pin(plan)["sha256"], known=960,
                                 outputs=dict.fromkeys(ORDER), statuses=dict.fromkeys(ORDER, "SKIPPED")))


def stage3():
    seal = OUT / "SEAL.json"
    verify_published(seal)
    recorded = read(seal)
    assert recorded["outputs"] == dict.fromkeys(ORDER)
    assert recorded["statuses"] == dict.fromkeys(ORDER, "SKIPPED")
    checkpoint("STAGE3", status="INCOMPLETE", missing=ORDER, grades_written=0,
               seal=pin(seal), answers_opened=False,
               reason="Every solver run was skipped before launch. There is no output to grade.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", type=int, choices=range(4))
    action = parser.parse_args().stage
    try:
        (stage0, stage1, stage2, stage3)[action]()
    except Exception as error:
        if action == 0:
            checkpoint("STAGE0", status="STAGE0-FAIL", error=repr(error))
        raise
