"""Run the synthetic Separator16 copy-window experiment."""
import argparse
from datetime import datetime, timezone
import subprocess
import sys
import time

from ft1578_runtime import ROOT, awake, environment, free_disk, pin, read, utc, verify, write

OUT = ROOT / "results/movewindow_1977_20261128"
WORK = OUT / "generated"
ARCHIVE = ROOT.parent / "NoitaEyePuzzle-lane2/results/spacefree_1965_20261127"
WINDOWJOIN = ROOT / "results/windowjoin_1969_20261128"
SOURCE = ROOT / "scripts/mw1977_sf1965_v1.cpp"
SF = WORK / "sf1965-v1"
PILOTS = ("EN1", "FI1")
START_UTC = "2026-11-28T01:09:09+00:00"
HARD = 12600


def initialize():
    if not (OUT / "START.json").exists():
        since = (datetime.now(timezone.utc) - datetime.fromisoformat(START_UTC)).total_seconds()
        write(OUT / "START.json", dict(start_utc=START_UTC, start_awake=awake() - since,
                                      hard_awake_seconds=HARD, free_bytes=free_disk(),
                                      clock="macOS CLOCK_UPTIME_RAW, backdated to first UTC reading during the awake run"))


def stamp():
    now = awake()
    return dict(utc=utc(), awake_clock=now,
                awake_seconds=round(now - read(OUT / "START.json")["start_awake"], 3))


def checkpoint(stage, **result):
    write(OUT / f"{stage}.json", stamp() | result)
    print(stage, result.get("status", ""), stamp()["awake_seconds"], flush=True)


def begin(stage, seconds=None):
    now = awake()
    start = read(OUT / "START.json")["start_awake"]
    previous = read(OUT / f"{stage}_START.json")
    if previous is not None:
        free_disk()
        if now >= previous["deadline_awake"]:
            raise TimeoutError(f"{stage} awake deadline")
        return previous["deadline_awake"]
    deadline = start + HARD - 180
    if seconds is not None:
        deadline = min(deadline, (start if stage == "STAGE0" else now) + seconds)
    if now >= deadline:
        raise TimeoutError(f"{stage} awake deadline")
    checkpoint(f"{stage}_START", deadline_awake=deadline, free_bytes=free_disk())
    return deadline


def hand_packet(ciphertext, pattern, move):
    n, letters = len(move), 27
    return dict(n=n, a=letters, width=16, ciphertext=ciphertext,
                crib=[prefix + [None] * (len(body) - len(prefix))
                      for body, prefix in zip(ciphertext, pattern, strict=True)],
                sites=[-1] * letters, q=[-1] * n, separator_row=move)


def pattern_truth(truth, prefixes):
    names = {26: 26}
    for row, pattern in zip(truth["plaintext"], prefixes, strict=True):
        for letter, token in zip(row, pattern):
            assert names.setdefault(letter, token) == token
    assert len(set(names.values())) == len(names)
    for letter, token in zip(sorted(set(range(27)) - names.keys()),
                             sorted(set(range(27)) - set(names.values())), strict=True):
        names[letter] = token
    return truth | {"plaintext": [[names[letter] for letter in row]
                                  for row in truth["plaintext"]]}


def run_hand(folder, case, answer, cap, end, original_wire=None):
    from mw1977_sf1965_run import grade
    from bc1958_run import command, wire, zero_ranks

    free_disk()
    folder.mkdir(parents=True, exist_ok=True)
    paths = {key: folder / name for key, name in (
        ("input", "input.json"), ("wire", "input.txt"), ("keys", "keys.jsonl"),
        ("receipt", "status.json"), ("progress", "progress.jsonl"), ("errors", "stderr.txt"),
    )}
    write(paths["input"], case)
    wire(paths["wire"], case, zero_ranks(case))
    if original_wire is not None:
        assert paths["wire"].read_bytes() == original_wire.read_bytes()
    with paths["errors"].open("w") as errors:
        subprocess.run(command(SF, paths, cap, end), stderr=errors, check=True,
                       timeout=max(1, end - awake() + 2))
    return grade(paths, case, answer, 12)


def intake():
    from bc1958_run import compile_native
    from jl1966_cases import pattern
    from wj1969_cases import physical
    from wj1969_windows import Detector, equalities

    end = begin("STAGE0", 1200)
    archive_source = ARCHIVE.parents[1] / "scripts/sf1965_v1.cpp"
    native_pin = next(row for row in read(ARCHIVE / "FREEZE.json")["files"]
                      if row["path"] == "scripts/sf1965_v1.cpp")
    verify(native_pin, SOURCE)
    assert SOURCE.read_bytes() == archive_source.read_bytes()
    compile_native(SOURCE, SF)
    archived = ARCHIVE / "generated/K12/EN1"
    original = run_hand(WORK / "intake/original-EN1", read(archived / "input.json"),
                        None, 1200, end, original_wire=archived / "input.txt")
    expected = "ef520137292afb7e5ee8d75acb647b4567082affce4ee778ca183327f44ebaae"
    assert original["solver"]["nodes"] == 56 and original["pins"]["keys"]["sha256"] == expected, original
    assert original["all_nine_reencrypted"]
    detector = Detector(WORK)
    copied = read(WINDOWJOIN / "PILOT_CIPHERTEXT.json")
    patterns = read(WINDOWJOIN / "PILOT_PATTERNS.json")
    detection = read(WINDOWJOIN / "STAGE1.json")["cases"]
    freeze = read(WINDOWJOIN / "FREEZE.json")
    prior = read(ROOT / freeze["frame"]["path"])["framing"]
    receipts, packets = {}, {}
    for tag in PILOTS:
        cipher = copied[tag]["ciphertext"]
        windows = copied[tag]["planted_windows"]
        truth_path = WINDOWJOIN / f"generated/pilot-evaluator/{tag}-answer.json"
        if truth_path.exists():
            truth = read(truth_path)
        else:
            from jc1962_cases import PARENT_INPUTS
            from wj1969_windows import project

            truth = read(PARENT_INPUTS / f"{tag}-answer.json")
            truth["plaintext"] = project(truth["plaintext"], windows)
        assert physical(truth, prior) == cipher
        assert len(windows) == 18 and len(set(equalities(windows))) == 365
        found_windows = detector(cipher)
        assert found_windows == list(map(tuple, detection[tag]["detected"]))
        prefixes = patterns[tag]["12"]
        assert pattern([row[:12] for row in truth["plaintext"]], 26)[0] == prefixes
        case = hand_packet(cipher, prefixes, truth["separator_row"])
        result = run_hand(WORK / f"intake/copied-{tag}", case, pattern_truth(truth, prefixes), 1200, end)
        receipts[tag] = result
        assert result["read"] and result["all_nine_reencrypted"], result
        write(WORK / f"{tag}-answer.json", truth)
        packets[tag] = dict(ciphertext=cipher, windows=windows, detected=found_windows,
                            pattern=prefixes, space_masks=[[x == 26 for x in body]
                                                           for body in truth["plaintext"]])
    path = WORK / "pilots.json"
    write(path, packets)
    checkpoint("STAGE0", status="PASS", archive=original, copied=receipts, packet=pin(path),
               source=pin(SOURCE), executable=pin(SF))


def build():
    from mw1977_model import Replay
    from mw1977_toys import exercise

    end = begin("STAGE1", 3600)
    source, binary = ROOT / "scripts/mw1977_replay.cpp", WORK / "mw1977-v1.dylib"
    subprocess.run(["clang++", "-std=c++17", "-O3", "-dynamiclib", str(source),
                    "-o", str(binary)], check=True, timeout=90)
    result = exercise(Replay(binary), binary, end, lambda row: write(WORK / "toys-progress.json", row))
    checkpoint("STAGE1", status="PASS", **result, native_source=pin(source), native_replay=pin(binary))


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("stage", choices=["intake", "build"])
    args = parser.parse_args()
    environment(WORK / "tmp")
    initialize()
    {"intake": intake, "build": build}[args.stage]()
