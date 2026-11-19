"""Pinned frontier replays for synthetic FRONTSTRIDE practice."""
from hashlib import sha256
from pathlib import Path
import sys
import time

import ld1460_grade
import lf1458_run
import rv1454_common as guard
from ld1460_common import check_child
from lb1394_common import ROOT, awake, load, pin, verify_pin, write

WORK = ROOT / "generated/fs1467"
OUT = ROOT / "results/frontstride_1467_20261119"
HISTORY = ROOT / "results/layoutdec_1460_20261119"
ARCHIVE = ROOT / "generated/ld1460"
ADAPTER = ROOT / "generated/lf1458/correction/refill_layout"
ASSETS = ROOT / "generated/lf1458/assets"
START = OUT / "START.json"
FLOOR = ("en0_floor_gate", "fi0_floor_gate")
STRIDE = ("fi0_family_gate", "en0_family_gate")
LIMIT = 12600


def setup():
    guard.WORK, guard.OUT, guard.START, guard.LIMIT = WORK, OUT, START, LIMIT
    guard.setup()
    ld1460_grade.PACKETS = ARCHIVE / "packets"
    ld1460_grade.ANSWERS = ARCHIVE / "answers"
    ld1460_grade.ASSETS = ASSETS
    lf1458_run.PACKETS = ARCHIVE / "packets"
    lf1458_run.ASSETS = ASSETS


def historical_pins():
    archive = load(HISTORY / "STAGE0_PINS.json")
    names = {ADAPTER.name, "refill_layout.cpp", "S_en.bin", "S_fi.bin",
             "lm_en.bin", "lm_fi.bin", "GUARD_THRESHOLDS.json"}
    pins = [row for row in archive["files"] if Path(row["path"]).name in names
            and "/rs1455/" not in row["path"]]
    assert {Path(row["path"]).name for row in pins} == names
    pins += archive["C1"]
    protocol = load(HISTORY / "PROTOCOL.json")
    pins += [protocol["family"]]
    for label, case in protocol["cases"].items():
        if case["kind"] != "factorial":
            continue
        pins += [case["input"], case["answer"], case["runtime"]]
    for row in pins:
        verify_pin(row)
    return pins


def inputs(case, seconds, directory):
    history = load(HISTORY / "PROTOCOL.json")
    row = history["cases"][case]
    family = load(ROOT / history["family"]["path"])["29"]
    layout = next(item for item in family if row["layout"] == item["id"])
    assert layout["readers"][0] == 0 and 28 not in layout["readers"]
    packet, sites = lf1458_run.runtime(case, layout["readers"], seconds, directory)
    historical_native = ARCHIVE / "runs" / case / "fg"
    archived_first, archived_body = (historical_native / "input.txt").read_bytes().split(b"\n", 1)
    first, body = packet.read_bytes().split(b"\n", 1)
    assert first.split()[:3] == archived_first.split()[:3]
    assert first.split()[4:] == archived_first.split()[4:]
    assert body == archived_body and sites.read_bytes() == (historical_native / "readers.txt").read_bytes()
    return packet, sites, layout["readers"]


def launch(case, seconds, directory, binary=ADAPTER):
    packet, sites, readers = inputs(case, seconds, directory)
    native = directory / "native.json"
    child = guard.start_child([binary, packet, native, "--reader-layout", sites],
                              directory, seconds + 3)
    return child, readers


def summarize(case, seconds, child, readers, *, grade=True):
    directory = child[1]
    check_child(load(directory / "child.json"))
    native = directory / "native.json"
    metrics = load(native)
    assert metrics["root_consistent"] and metrics["root_complete"]
    row = {key: metrics[key] for key in ("status", "expanded", "elapsed_seconds", "root_seconds",
                                         "root_fixed", "beam_pruned", "first_certificate_seconds")}
    if "composition_table_hits" in metrics:
        row["composition_table_hits"] = metrics["composition_table_hits"]
    streams = [pin(path) for path in sorted(directory.glob("native.json*"))]
    receipt = dict(native=row, streams=streams, child=load(directory / "child.json"))
    if not grade:
        return receipt
    target = directory / "index.json"
    ld1460_grade.grade(case, "fg", native, readers, seconds, target)
    index = load(target)
    texts = {entry["text_sha256"] for entry in index["records"]}
    receipt.update(grade=index["summary"], index=pin(target),
                   certificate_text_set_sha256=sha256("\n".join(sorted(texts)).encode()).hexdigest())
    return receipt


def stage0():
    if not (OUT / "STAGE0_START.json").exists():
        guard.checkpoint("STAGE0_START")
    pins = historical_pins()
    source = HISTORY / "STAGE2.json"
    historical = load(source)["cases"][STRIDE[0]]["fg"]["native"]
    rate = historical["expanded"] / historical["elapsed_seconds"]
    write(OUT / "PINS.json", dict(files=pins, historical_rate_receipt=pin(source),
                                  baseline_nodes_per_second=rate))
    cases = {}
    en0 = WORK / "stage0" / FLOOR[0]
    en0_in_flight = (en0 / "launch.json").exists() and not (en0 / "child.json").exists()
    first_run = not (en0 / "launch.json").exists()
    if first_run:
        english, english_readers = launch(FLOOR[0], 1200, en0)
        finnish, stride_readers = launch(STRIDE[0], 120, WORK / "stage0_corrected" / STRIDE[0])
        guard.wait_children([english, finnish])
        cases[STRIDE[0]] = summarize(STRIDE[0], 120, finnish, stride_readers, grade=False)
        cases[FLOOR[0]] = summarize(FLOOR[0], 1200, english, english_readers)
    remaining = ((FLOOR[1], 1200, True),) if first_run else ((STRIDE[0], 120, False), (FLOOR[1], 1200, True))
    for case, seconds, grade in remaining:
        directory = WORK / "stage0_corrected" / case
        if (directory / "child.json").exists():
            expected, sites, readers = inputs(case, seconds, WORK / "stage0_input_parity" / case)
            assert (directory / "input.txt").read_bytes() == expected.read_bytes()
            assert (directory / "readers.txt").read_bytes() == sites.read_bytes()
            child = (None, directory)
        else:
            child, readers = launch(case, seconds, directory)
            guard.wait_children([child])
        cases[case] = summarize(case, seconds, child, readers, grade=grade)
        write(WORK / "stage0_corrected_progress.json", cases)
    while en0_in_flight and not (en0 / "child.json").exists():
        if guard.elapsed() >= 1450:
            raise TimeoutError("The en0 baseline child has no timing receipt")
        time.sleep(1)
    _, _, readers = inputs(FLOOR[0], 1200, WORK / "baseline_input_parity")
    if (en0 / "input.txt").read_bytes() != (WORK / "baseline_input_parity/input.txt").read_bytes():
        raise ValueError("The en0 baseline differs from the verified floor runtime")
    if (en0 / "readers.txt").read_bytes() != (WORK / "baseline_input_parity/readers.txt").read_bytes():
        raise ValueError("The en0 baseline readers differ from the archived layout")
    cases[FLOOR[0]] = summarize(FLOOR[0], 1200, (None, en0), readers)
    actual = cases[STRIDE[0]]["native"]
    actual_rate = actual["expanded"] / actual["elapsed_seconds"]
    delta = actual_rate / rate - 1.0
    grade_pass = all(cases[case]["grade"]["correct"] == 1027 and
                     cases[case]["grade"]["equivalent"] for case in FLOOR)
    rate_pass = abs(delta) <= .25 and actual["status"] == "CAPPED"
    guard.checkpoint("STAGE0", status="PASS" if grade_pass and rate_pass else "STOP", cases=cases,
                     floor_pass=grade_pass, rate_pass=rate_pass, actual_nodes_per_second=actual_rate,
                     historical_nodes_per_second=rate, fractional_rate_delta=delta)
    return grade_pass and rate_pass


if __name__ == "__main__":
    setup()
    if sys.argv[1:] != ["stage0"]:
        raise SystemExit("usage: fs1467_run.py stage0")
    if not stage0():
        raise SystemExit("Stage 0 baseline did not satisfy the frozen precheck")
