"""Lane 3 adapter for the frozen builder, dual-beam decoder, and GUARD38 grader."""
from functools import lru_cache
import hashlib
import math
import os
from pathlib import Path
import shutil
import subprocess
import sys
import time

from gd1404_clock import GEN, OUT, ROOT, load, pin, verify, write
import gd1404_guard as guard

WORK = GEN / "long_job"
RECEIPTS = WORK / "receipts"
ASSETS = WORK / "assets"
OUTPUT_SEAL = OUT / "JOB_SEALED_OUTPUTS.json"
DEFAULT_ORIGIN = ROOT.parent / "NoitaEyePuzzle-lane2"
CAP = 1200
DISK_FLOOR = 6 * 1024**3
CASES = ("en0", "en1", "fi0", "fi1", "null_en0")


def match(spec, path):
    actual = pin(path)
    assert (actual["sha256"], actual["bytes"]) == (spec["sha256"], spec["bytes"]), path
    return path


def origin_commit(path):
    relative = path.relative_to(ROOT)
    blob = subprocess.check_output(["git", "show", f"origin/main:{relative}"], cwd=ROOT, timeout=30)
    assert hashlib.sha256(blob).hexdigest() == pin(path)["sha256"], path
    return subprocess.check_output(["git", "log", "-1", "--format=%H", "origin/main", "--", relative],
                                   cwd=ROOT, timeout=30, text=True).strip()


def settings(require_origin=True):
    path = OUT / "SEALED_INPUTS.json"
    commit = origin_commit(path) if require_origin else None
    seal = load(path)
    assert seal["status"] == "SEALED"
    freeze = load(verify(seal["generation_freeze"]))
    assert freeze["pick"].startswith("Exact 1403 R0") and freeze["beam_wall_caps"] == CAP
    for spec in freeze["static_runtime"]:
        verify(spec)
    rule = load(verify(freeze["selection"]))
    assert rule["status"] == "FROZEN" and rule["rule"] == "worst_message"
    cutoffs = load(verify(freeze["thresholds"]))["cutoffs"][rule["rule"]]
    assert tuple(row["case"] for row in seal["rows"]) == CASES
    for row in seal["rows"]:
        packet = load(verify(row["packet"]))
        assert set(packet) == set(seal["solver_packet_fields"])
        assert packet["n"] == 29 and packet["a"] == 27
        assert packet["language"] == row["language"]
        assert list(map(len, packet["ciphertext"])) == freeze["framing"]["lengths"]
        assert [sum(x is not None for x in line) for line in packet["crib"]] == (
            freeze["framing"]["known_prefixes"])
    return seal, freeze, cutoffs, commit


def asset_path(spec):
    original = Path(spec["path"])
    if original.parent.name == "bf1396":
        return ASSETS / "refill_wider"
    return ASSETS / original.name


def init(origin, freeze):
    assert shutil.disk_usage(ROOT).free >= DISK_FLOOR
    for path in (RECEIPTS, ASSETS, *(WORK / name for name in ("inputs", "outputs", "banks", "cache", "tmp"))):
        path.mkdir(parents=True, exist_ok=True)
    for spec in freeze["static_runtime_assets"]:
        target = asset_path(spec)
        if not target.exists():
            source = match(spec, origin / spec["path"])
            shutil.copy2(source, target)
        match(spec, target)
        if target.name in ("search", "banks_tool", "refill", "refill_wider"):
            assert os.access(target, os.X_OK), target


def configure(receipts, assets, cap):
    import bp1400_run as port
    import bp1400_build as builder

    work = receipts.parent
    port.R = builder.R = receipts
    port.G = builder.G = work
    port.HARD_CAP = cap
    port.BIN = {"original": assets / "refill", "wider": assets / "refill_wider"}
    # The frozen parent dispatcher invokes the same file for a pool worker.
    # Redirect that subprocess entry point and all runtime paths to this adapter.
    builder.__file__ = __file__
    for key, directory in (("TMPDIR", "tmp"), ("TMP", "tmp"), ("TEMP", "tmp"),
                           ("XDG_CACHE_HOME", "cache"), ("CLANG_MODULE_CACHE_PATH", "cache")):
        os.environ[key] = str(work / directory)
    return port, builder


@lru_cache(maxsize=4)
def local_model(language, order):
    stem = {4: "lm", 5: "S"}[order]
    return guard.np.memmap(ASSETS / f"{stem}_{language}.bin", mode="r", dtype="<f8")


def run_case(port, builder, p, tag, seeds, cutoffs):
    source, domains = builder.build_bank(tag, p, seeds, ASSETS, port.BIN["original"])
    runs = port.run_pair(tag, source, domains, CAP)
    parsed, pool, counts = port.union(runs, source, CAP)
    assert all(parsed[k] == p[k] for k in ("n", "a", "readers", "ciphertext", "crib"))
    entries = list(pool.values())
    witnesses = [w for w, _ in entries]
    texts = port.matrix(witnesses, parsed)
    five = guard.np.array([w["S_unknown_mean"] for w in witnesses])
    four = port.scores(texts, parsed, 4)
    ix = port.applyrule("R0", texts, five, four)
    selected = None
    quality = None
    if ix is not None:
        known = [[x is not None for x in line] for line in p["crib"]]
        quality = guard.features(texts[ix], known, p["language"], ("worst_message",))
        assert math.isclose(quality["four_gram"], four[ix], rel_tol=0, abs_tol=1e-12)
        if guard.allows("worst_message", cutoffs, quality, p["language"], known):
            witness, beam_origins = entries[ix]
            assert port.certificate(p, witness, witness["plaintext"])
            assert port.physical(witness["plaintext"], witness, p["n"]) == p["ciphertext"]
            target = WORK / "outputs" / f"{tag}_decision.json"
            write(target, dict(witness=witness, beam_origins=beam_origins))
            selected = pin(target)
    endpoint = all(run["native_snapshot"] is not None or
                   (run["watchdog_capped"] and run["stream"] is not None) for run in runs)
    bank = port.packet_assets(source)[1]
    return dict(case=tag, endpoint_complete=endpoint, runs=runs, certificates=counts,
                unique_keys=len(entries), source=pin(source), domains=pin(domains),
                final_bank=pin(bank), expanded_bank=pin(WORK / "banks" / f"{tag}_d2_deg.bank"),
                selected=selected, selected_text_sha256=port.sha(port.flat(entries[ix][0]))
                if selected else None, r0_returned=ix is not None, quality=quality)


def run(origin):
    assert not OUTPUT_SEAL.exists()
    assert not (RECEIPTS / "START.json").exists(), "Preserve and review any interrupted job directory"
    seal, freeze, cutoffs, input_commit = settings()
    init(origin, freeze)
    budget = freeze["long_job_awake_plan"]
    hard = budget["hard_seconds"] - budget["reserve_for_grade_and_closeout"]
    start = time.clock_gettime(time.CLOCK_UPTIME_RAW)
    write(RECEIPTS / "START.json", dict(start_awake=start, launch_floor_bytes=DISK_FLOOR,
                                      hard_awake_seconds=hard, input_commit=input_commit))
    port, builder = configure(RECEIPTS, ASSETS, hard)
    guard.table = local_model
    results = []
    for row in seal["rows"]:
        tag = row["case"]
        port.clock("case " + tag, launch=True)
        packet = load(verify(row["packet"]))
        began = time.clock_gettime(time.CLOCK_UPTIME_RAW)
        result = run_case(port, builder, packet, tag, freeze["pool_seeds"][tag], cutoffs)
        result["awake_seconds"] = time.clock_gettime(time.CLOCK_UPTIME_RAW) - began
        write(RECEIPTS / f"CASE_{tag}.json", result)
        results.append(result)
    write(OUTPUT_SEAL, dict(status="SEALED", input_commit=input_commit, cases=results,
                            awake_seconds=time.clock_gettime(time.CLOCK_UPTIME_RAW) - start))


def grade(origin):
    output_commit = origin_commit(OUTPUT_SEAL)
    input_seal, _, _, input_commit = settings()
    output = load(OUTPUT_SEAL)
    assert output["status"] == "SEALED" and output["input_commit"] == input_commit
    assert tuple(row["case"] for row in output["cases"]) == CASES
    port, _ = configure(RECEIPTS, ASSETS, 61200)
    assert not (OUT / "JOB_GRADE.json").exists()
    grades = []
    for sealed, solved in zip(input_seal["rows"], output["cases"], strict=True):
        tag = sealed["case"]
        if sealed["answer_seal"] is None:
            grades.append(dict(case=tag, clean=solved["endpoint_complete"] and solved["selected"] is None))
            continue
        packet = load(verify(sealed["packet"]))
        info = sealed["answer_seal"]
        truth = load(match(info, origin / info["path"]))
        key, text = truth["key"], truth["plaintext"]
        assert port.certificate(packet, key, text)
        assert port.physical(text, key, packet["n"]) == packet["ciphertext"]
        retained = {}
        for field in ("expanded_bank", "final_bank"):
            bank = port.bankread(verify(solved[field]))
            kept = [tuple(row) in allowed for row, allowed in zip(key["T"], bank, strict=True)]
            retained[field] = dict(count=sum(kept), missing=[i for i, ok in enumerate(kept) if not ok])
        certified = False
        correct = 0
        if solved["selected"]:
            decision = load(verify(solved["selected"]))["witness"]
            alternate = decision["plaintext"]
            assert port.sha(port.flat(decision)) == solved["selected_text_sha256"]
            certified = (port.certificate(packet, decision, alternate) and
                         port.physical(alternate, decision, packet["n"]) == packet["ciphertext"])
            correct = sum(x == y for a, b in zip(alternate, text, strict=True)
                          for x, y in zip(a, b, strict=True))
        grades.append(dict(case=tag, returned=bool(solved["selected"]), correct=correct,
                           equivalent=certified, passed=correct >= 1007 and certified,
                           exact=correct == 1027 and certified, planted_rows=retained))
    passes = sum(row["passed"] for row in grades[:-1])
    write(OUT / "JOB_GRADE.json", dict(status="PASS" if passes >= 3 and grades[-1]["clean"] else "FAIL",
                                       output_commit=output_commit, plant_passes=passes, cases=grades))


def preflight(origin):
    seal, freeze, cutoffs, _ = settings(require_origin=False)
    for spec in freeze["static_runtime_assets"]:
        match(spec, origin / spec["path"])
    port, builder = configure(RECEIPTS, ASSETS, freeze["long_job_awake_plan"]["hard_seconds"])
    assert tuple(builder.POOL_CAPS) == tuple(freeze["pool_awake_caps"])
    assert port.WIDTH == freeze["beam_widths"]
    assert port.MARGIN == .00533242767891994 and port.FLOOR == -2.46
    assert set(cutoffs) == {"en", "fi"}
    # Exercise the frozen input-only prefix adapter without starting a worker.
    for row in seal["rows"]:
        packet = load(verify(row["packet"]))
        states, edges, observations = builder.prefix(packet)
        assert states - 1 == len(edges) and len(observations) == 385
    print("PASS: five sealed packets, source and binary pins, and frozen prefix adapter.")


if __name__ == "__main__":
    mode, *args = sys.argv[1:]
    if mode == "pool":  # Internal subprocess entry point for frozen pool_all.
        tag, index, seed, assets, receipts, cap = args
        _, builder = configure(Path(receipts), Path(assets), int(cap))
        builder.pool_worker(tag, int(index), int(seed), Path(assets))
    else:
        origin = Path(args[0]) if args else DEFAULT_ORIGIN
        {"preflight": preflight, "run": run, "grade": grade}[mode](origin)
