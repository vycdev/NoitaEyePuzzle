"""Pin and replay the read-only synthetic step 1849 inputs."""
from collections import Counter
import importlib.metadata
from pathlib import Path
import re
import subprocess

from ft1578_runtime import ROOT, awake, environment, free_disk, pin, read, utc, verify, write

OUT = ROOT / "results/retrefute_1849_20261126"
WORK = ROOT / "generated/retrefute_1849"
LANE3 = ROOT.parent / "NoitaEyePuzzle-lane3"
STATE = LANE3 / "generated/statecont_1838"
CUBES = LANE3 / "results/cubes_1839_20261126"
RECENT = ROOT / "results/freesite8_1822_20261126"
ORACLE = ROOT / "results/freesite9_1830_20261126"
FREEZE = "c97c7f58c8373ddcaeb4f0fc37cfcad976255fa9"
FREEZE_PATH = ROOT / "results/freesite7_1817_20261126/PANEL_FREEZE.json"
CUTS_720 = (67, 70, 82, 69, 98, 87, 83, 84, 80)
CLOSEOUT = 180


def ready():
    environment(WORK / "tmp")
    return read(OUT / "START.json")


def checkpoint(name, **fields):
    start = read(OUT / "START.json")
    elapsed = awake() - start["start_awake"]
    row = dict(utc=utc(), awake_seconds=round(elapsed, 6),
               remaining_awake_seconds=round(start["hard_awake_seconds"] - elapsed, 6), **fields)
    write(OUT / f"{name}.json", row)
    return row


def begin(stage):
    start = ready()
    stop = start["start_awake"] + start["hard_awake_seconds"] - CLOSEOUT
    if awake() >= stop:
        raise TimeoutError(f"Stage {stage} reached the awake-time limit")
    checkpoint(f"STAGE{stage}_START", status="RUNNING", free_bytes=free_disk(), deadline_awake=stop)
    return stop


def git(*args):
    return subprocess.check_output(["git", *args], cwd=ROOT, timeout=45)


def checked(spec, path=None):
    return read(ROOT / verify(spec, path)["path"])


def supplied(packet):
    return sum(x is not None for row in packet["crib"] for x in row)


def rotate(key, anchor_site, n):
    return key | {
        "sites": [(site - anchor_site) % n for site in key["sites"]],
        "T": [[(row[(slot + anchor_site) % n] - anchor_site) % n for slot in range(n)]
              for row in key["T"]],
        "q": [key["q"][(slot + anchor_site) % n] for slot in range(n)],
    }


def stage0():
    stop = begin(0)
    import pysolvers
    from fs1795_reader import certify

    assert git("rev-parse", "c97c7f58c").decode().strip() == FREEZE
    git("merge-base", "--is-ancestor", FREEZE, "HEAD")
    freeze = read(FREEZE_PATH)
    assert git("show", f"{FREEZE}:{FREEZE_PATH.relative_to(ROOT)}") == FREEZE_PATH.read_bytes()
    pinned = [verify(spec) for spec in [freeze["rule"], *freeze["code"], *freeze["dependencies"]]]
    for spec in pinned:
        assert git("show", f'{FREEZE}:{spec["path"]}') == (ROOT / spec["path"]).read_bytes()

    old_pins = read(CUBES / "STAGE0.json")
    stock = read(CUBES / "PROTOCOL.json")
    branch_report = read(CUBES / "STAGE1.json")
    for name in ("STAGE0", "PROTOCOL", "STAGE1"):
        rel = f"results/cubes_1839_20261126/{name}.json"
        assert git("show", f"HEAD:{rel}") == (CUBES / f"{name}.json").read_bytes()
    assert old_pins["revision"] == stock["reader"] == FREEZE
    split = stock["split_letter"]
    order = stock["control_order"]
    assert split == 4 and set(order) == set(stock["sites"]) == set(range(2, 82)) and len(order) == 80
    assert {(row["split_letter"], row["site"]) for row in branch_report["branches"]} == {
        (split, s) for s in order}
    assert Counter(row["status"] for row in branch_report["branches"]) == {"SAT": 1, "CAPPED": 79}

    case = verify(old_pins["inputs"]["sealed-en0"], STATE / "inputs/sealed-en0.json")
    witness = verify(old_pins["known_key"], STATE / "archive/sealed-en0.witness.json")
    bridge = verify(old_pins["assets"]["deadline.dylib"], STATE / "assets/deadline.dylib")
    native = verify(old_pins["native"], Path(pysolvers.__file__))
    control = checked(case)["packet"]
    assert supplied(control) == 840
    known_key = checked(witness)
    replay = certify(control, known_key)
    assert replay == dict(messages=9, letters=1027, forward=True, reverse=True)
    assert known_key["sites"][split] == branch_report["reference_site"]
    assert known_key["sites"][26] == 0

    recent = read(RECENT / "STAGE3.json")["cases"]
    oracle = read(ORACLE / "STAGE1.json")["cases"]
    panel = {}
    for tag in ("fresh-en0", "fresh-en1", "fresh-fi0", "fresh-fi1"):
        source = verify(recent[tag]["decision"]["input"])
        packet = checked(source)["packet"]
        assert supplied(packet) == 720
        entry = dict(input=source)
        if tag in oracle:
            entry["oracle_input"] = verify(oracle[tag]["trials"]["0"]["input"])
            oracle_data = checked(entry["oracle_input"])
            assert oracle_data["packet"] == packet
        else:
            entry["reference_witness"] = verify(recent[tag]["decision"]["witness"])
        panel[tag] = entry

    novelty = re.compile(r"\b(?:1458|1580|1585|1799)\b|return.transport|"
                        r"touched.position|return.{0,16}refut|refut.{0,16}return", re.I)
    ledger = {}
    for name in ("notes/IDEAS.md", "data/research-map.json", "notes/EYE_FACTS.md"):
        path = ROOT / name
        lines = path.read_text().splitlines()
        ledger[name] = dict(pin=pin(path), matching_lines=[
            i for i, line in enumerate(lines, 1)
            if novelty.search(line) or name == "notes/EYE_FACTS.md" and line.startswith("61. ")])
    assert awake() < stop
    return checkpoint(
        "STAGE0", status="PASS", reader=FREEZE, freeze=pin(FREEZE_PATH), frozen_files=pinned,
        native=native, python_sat=importlib.metadata.version("python-sat"),
        deadline_bridge=bridge, disk_free_bytes=free_disk(),
        case=case, witness=witness, replay=replay, split_letter=split, site_order=order,
        true_site=known_key["sites"][split], panel720=panel,
        parent_receipts=[pin(CUBES / f"{name}.json") for name in ("STAGE0", "PROTOCOL", "STAGE1")],
        ledger=ledger, novelty=(
            "Unlike the structured 29-card layout screens and step 1799's return prior, "
            "this test uses timed same-glyph transport and a shared per-letter support cover "
            "to prove partial site assignments impossible on 83 cards.")
    )


if __name__ == "__main__":
    row = stage0()
    print(row["status"], row["awake_seconds"], row["replay"], row["true_site"])
