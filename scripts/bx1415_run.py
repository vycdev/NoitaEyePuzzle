"""Rebuild and run the bounded BANKEXACT synthetic Noita puzzle study."""

import ast
from collections import Counter
from contextlib import contextmanager
import ctypes
from functools import lru_cache
import hashlib
import os
from pathlib import Path
import shutil
import signal
import subprocess
import sys

from lb1394_common import awake, load, pin, utc, verify_pin, write

ROOT = Path(__file__).resolve().parents[1]
WORK = ROOT / "generated/bx1415"
RESULTS = ROOT / "results/bankexact_1415_20261118"
GATE = Path("results/freshgate716c_1412_20261118")
OPEN = ROOT / "results/openrow38_1410_20261118"
BANKS = ROOT / "results/bankbuild_1406_20261118"
BASE = ROOT / "scripts/fg1386_refill.cpp"
START = RESULTS / "START.json"
STOCK = WORK / "stock"
VARIANT = WORK / "bankexact"
PREFIX_RECORDS = 5000
PREFIX_NODES = 5500
BUILD_FLAGS = ("-O3", "-std=c++17", "-Wno-deprecated-declarations")
PLANTS = ("EN_a", "EN_c", "Q25_EN", "Q25_FI")
HARD = 14400
DISK_MIN = 6 << 30
CLOSEOUT_RESERVE = 180
FLOOR = -2.46
MARGIN = .00533242767891994
MIN_CORRECT = 1007
MIN_DEPTH_GAIN = 4
ROW_EXTRA_CAP = 16384


def require(condition, reason):
    if not condition:
        raise ValueError(reason)


def extract(filename, names, namespace):
    path = ROOT / "scripts" / filename
    definitions = [node for node in ast.parse(path.read_text()).body
                   if isinstance(node, ast.FunctionDef) and node.name in names]
    require({node.name for node in definitions} == set(names), str(path))
    exec(compile(ast.Module(body=definitions, type_ignores=[]), str(path), "exec"), namespace)


extract("tq1283_common.py", {"readers", "inverse", "defect", "legal", "encrypt",
                             "decrypt", "certificate"}, globals())
extract("ln1350_run.py", {"prefix"}, globals())
extract("lb1370_run.py", {"bankread"}, globals())
extract("op1410_portfolio.py", {"flag_row"}, globals())


def configure():
    for directory in ("tmp", "cache", "assets", "inputs", "outputs"):
        (WORK / directory).mkdir(parents=True, exist_ok=True)
    for name in ("TMPDIR", "TMP", "TEMP"):
        os.environ[name] = str(WORK / "tmp")
    os.environ.update(XDG_CACHE_HOME=str(WORK / "cache"),
                      CLANG_MODULE_CACHE_PATH=str(WORK / "cache/clang"),
                      PYTHONDONTWRITEBYTECODE="1")
    for name in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS",
                 "VECLIB_MAXIMUM_THREADS", "NUMEXPR_NUM_THREADS", "BLIS_NUM_THREADS"):
        os.environ[name] = "1"
    ctypes.CDLL(None).pthread_set_qos_class_self_np(9, 0)


def elapsed():
    return awake() - load(START)["start_awake"]


def checkpoint(name, **fields):
    row = dict(utc=utc(), awake_seconds=elapsed(), free_bytes=shutil.disk_usage(WORK).free,
               **fields)
    write(RESULTS / f"{name}.json", row)
    print(name, round(row["awake_seconds"], 2), flush=True)
    return row


def deadline():
    return load(START)["start_awake"] + HARD


@contextmanager
def child_run(tag, command, cap):
    started = awake()
    free = shutil.disk_usage(WORK).free
    require(free >= DISK_MIN, f"{tag}: free disk below 6 GiB ({free})")
    require(started + cap < deadline(), f"{tag}: insufficient remaining awake time")
    timing = dict(free_bytes_before=free, launched_utc=utc(), awake_at_launch=elapsed(),
                  watchdog_seconds=cap, command=list(map(str, command)))
    launch = WORK / "outputs" / f"{tag}.launch.json"
    write(launch, timing)
    with (WORK / "tmp" / f"{tag}.log").open("w") as log:
        child = subprocess.Popen(timing["command"], cwd=ROOT, stdout=log,
                                 stderr=subprocess.STDOUT, start_new_session=True)

        def wait():
            try:
                child.wait(timeout=max(.001, started + cap - awake()))
            except subprocess.TimeoutExpired:
                timing["watchdog_capped"] = True
                kill()
                child.wait()
            timing.update(pid=child.pid, reaped=True, returncode=child.returncode,
                          awake_seconds=awake() - started)
            write(launch, timing)
            require(timing["returncode"] == 0,
                    f"{tag}: child exited {timing['returncode']}; see generated log")
            return timing

        def kill():
            try:
                os.killpg(child.pid, signal.SIGKILL)
            except ProcessLookupError:
                pass

        try:
            yield wait
        finally:
            if child.poll() is None:
                kill()
            if not timing.get("reaped"):
                child.wait()
                timing.update(pid=child.pid, reaped=True, returncode=child.returncode,
                              awake_seconds=awake() - started)
                write(launch, timing)


def timed(tag, command, cap):
    with child_run(tag, command, cap) as wait:
        return wait()


def verified(spec, actual=None):
    return ROOT / verify_pin(spec, actual)["path"]


def committed(spec):
    path = verified(spec)
    blob = subprocess.check_output(["git", "show", f"HEAD:{spec['path']}"], cwd=ROOT,
                                   timeout=15)
    require(hashlib.sha256(blob).hexdigest() == spec["sha256"], f"uncommitted source: {path}")
    return path


def build(label, source, binary):
    return timed(label, ["clang++", *BUILD_FLAGS, "-I", ROOT / "scripts", source, "-o", binary], 120)


def out(tag, suffix=""):
    return WORK / "outputs" / f"{tag}.json{suffix}"


def native(tag, binary, source, cap, flags=()):
    target = out(tag)
    timing = timed(tag, [binary, source, target, *flags], cap + 15)
    report = load(target)
    return timing, report


def prefix_trial(tag, binary, packet):
    timing, native_report = native(tag, binary, packet, 600)
    with out(tag, ".expansions.jsonl").open("rb") as stream:
        records = [stream.readline() for _ in range(PREFIX_RECORDS)]
    require(all(row.endswith(b"\n") for row in records), f"{tag}: incomplete prefix")
    require(native_report["status"] == "NODE_LIMIT" and native_report["expanded"] == PREFIX_NODES,
            f"{tag}: fixed node limit was not reached")
    return records, dict(binary=pin(binary), input=pin(packet), output=pin(out(tag)),
                         prefix_sha256=hashlib.sha256(b"".join(records)).hexdigest(),
                         nodes=native_report["nodes"], timing=timing)


def compare(left, right):
    for i, (old, new) in enumerate(zip(left, right, strict=True), 1):
        require(old == new, f"branch record {i} differs")


def revealed_prefix(pinned_source):
    target = WORK / "inputs/prefix.txt"
    lines = pinned_source.read_text().splitlines()
    header = lines[0].split()
    header[3:5] = "600", "0"
    lines[0] = " ".join(header)
    lines[-6] = str(WORK / "assets/lm_en.bin")
    lines[-3] = str(WORK / "assets/S_en.bin")
    require(lines[-1] == f"- {PREFIX_NODES} frequent", "historical prefix run settings")
    target.write_text("\n".join(lines) + "\n")
    return target


@lru_cache
def inputs():
    design = load(OPEN / "DESIGN_FREEZE.json")
    flags = load(OPEN / "STAGE2.json")["cases"]
    outlook = {row["case"]: row for row in load(BANKS / "OUTLOOK_INPUTS.json")["cases"]}
    en_c, = [row["answer_seal"] for row in load(
        ROOT / "results/bank2_1358_20261117/FRESH_HANDOFF.json")["cases"] if row["tag"] == "EN_c"]
    answers = {"EN_a": pin(ROOT / "generated/sl1403/opened_EN_a.json"), "EN_c": en_c,
               **{tag: outlook[tag]["answer"] for tag in ("Q25_EN", "Q25_FI")}}
    cases = {}
    null = load(OPEN / "QUARTER_NULL_BUILD.json")
    for tag in (*PLANTS, "Q25_null"):
        if tag == "Q25_null":
            bridge = null["build"]["variants"]["bridge"]
            packet, frozen_flags = null["packet"], null["flags"]
        else:
            panel = design["panel"][tag]
            bridge = load(verified(panel["build"]))["variants"]["bridge"]
            require(bridge["bank"] == panel["bridge"], f"{tag}: bank pin mismatch")
            packet, frozen_flags = panel["packet"], flags[tag]["flags"]
        eligibles = bridge["eligible_additions"]
        require(flag_row(eligibles) == frozen_flags, f"{tag}: frozen flag mismatch")
        expected = [] if tag == "EN_a" else [14]
        require(frozen_flags == expected, f"{tag}: unexpected flag")
        cases[tag] = dict(packet=packet, bank=bridge["bank"], flags=frozen_flags,
                          flagged_eligible=[eligibles[j] for j in expected], answer=answers.get(tag))
    return cases


def answer_for(tag, packet):
    spec = inputs()[tag]["answer"]
    if spec is None:
        return None
    answer = load(verified(spec))
    key = answer.get("key") or {name: answer[name] for name in ("q", "T")}
    text = answer["plaintext"]
    require(certificate(packet, key, text), f"{tag}: revealed plant fails pull and push replay")
    return dict(key=key, plaintext=text)


def round_trips():
    cases = {}
    for tag, item in inputs().items():
        packet = load(verified(item["packet"]))
        bank = bankread(verified(item["bank"]))
        require((packet["n"], packet["a"], packet["readers"]) == (29, 27, readers(29, 27)),
                f"{tag}: framing differs from L1249")
        known = [sum(x is not None for x in line) for line in packet["crib"]]
        require(sum(known) == (385 if tag in ("EN_a", "EN_c") else 253),
                f"{tag}: wrong revealed character count")
        info = dict(rows=sum(map(len, bank)), known_characters=sum(known))
        answer = answer_for(tag, packet)
        if answer:
            missing = [j for j, row in enumerate(answer["key"]["T"]) if tuple(row) not in bank[j]]
            require(all(j in item["flags"] for j in missing), f"{tag}: planted move excluded")
            info.update(roundtrip_messages=len(packet["ciphertext"]),
                        roundtrip_characters=sum(map(len, packet["ciphertext"])),
                        bank_missing=missing)
        else:
            parent = load(verified(inputs()["Q25_EN"]["packet"]))
            require(parent["crib"] == packet["crib"], "matched null crib differs")
            for size, a, b in zip(known, parent["ciphertext"], packet["ciphertext"], strict=True):
                require(a[:size] == b[:size] and Counter(a[size:]) == Counter(b[size:]),
                        "matched null framing or suffix multiset differs")
            info["matched_prefix_and_suffix_multiset"] = True
        cases[tag] = dict(**info, **item)
    return cases


def stage0():
    checkpoint("STAGE0_START")
    historic = load(ROOT / GATE / "STAGE0.json")
    fast = load(verified(historic["fast_build"]))
    source_spec = next(row for row in historic["verified"] if ROOT / row["path"] == BASE)
    committed(source_spec)
    committed(next(row for row in historic["verified"] if row["path"] == "scripts/mc1383_eval.h"))
    patch = committed(fast["patch"])
    for header in fast["headers"]:
        committed(header)
    source = WORK / "stock.cpp"
    timed("patch_stock", ["patch", "-s", "-o", source, BASE, "-i", patch], 20)
    verify_pin(fast["source"], source)
    build("build_stock", source, STOCK)
    binary_pin = historic["selected_asset"]
    pinned_copy = ROOT.with_name("NoitaEyePuzzle-lane3") / binary_pin["path"]
    pinned_ref = WORK / "pinned_reference"
    shutil.copy2(verified(binary_pin, pinned_copy), pinned_ref)
    verify_pin(binary_pin, pinned_ref)
    table_pins = []
    for spec in historic["active_assets"][1:]:
        filename = Path(spec["path"]).name
        origin = verified(spec, ROOT / "generated/rb1388" / filename)
        target = WORK / "assets" / filename
        shutil.copy2(origin, target)
        table_pins.append(verify_pin(spec, target))
    historical_packet = historic["benchmark"]["packet"]
    # This archived prefix input is revealed 1389_en0 practice, outside the sealed intake.
    historical_source = verified(historical_packet,
                                 ROOT.with_name("NoitaEyePuzzle-lane3") / historical_packet["path"])
    packet = revealed_prefix(historical_source)
    cases = round_trips()
    old, ref = prefix_trial("stage0_reference", pinned_ref, packet)
    new, rebuilt = prefix_trial("stage0_rebuilt", STOCK, packet)
    compare(old, new)
    require(ref["prefix_sha256"] == historic["benchmark"]["runs"]["1393"]["prefix_sha256"],
            "pinned rerun differs from the archived 5,000 records")
    checkpoint("STAGE0", status="PASS", revealed_case="1389_en0", records=PREFIX_RECORDS,
               original_binary=binary_pin, original_prefix_input=historical_packet,
               binary_byte_match=ref["binary"]["sha256"] == rebuilt["binary"]["sha256"],
               reference=ref, rebuilt=rebuilt, tables=table_pins, cases=cases,
               rebuilt_source=pin(source))


if __name__ == "__main__":
    configure()
    stage = sys.argv[1]
    try:
        {"STAGE0": stage0}[stage]()
    except Exception as error:
        checkpoint(stage, status="FAIL", reason=str(error))
        raise
