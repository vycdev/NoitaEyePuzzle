"""Run and replay the synthetic Separator16 support-only searches."""

import argparse
from collections import deque
from datetime import datetime
from hashlib import sha256
import json
from random import Random
import subprocess
import time

from ft1578_runtime import ROOT, awake, environment, free_disk, pin, read, utc, verify, write

OUT = ROOT / "results/movesupport_1981_20261128"
WORK = OUT / "generated"
SOURCE = ROOT / "scripts/su1981_v1.cpp"
BINARY = WORK / "su1981-v1"
CC = ROOT / "results/cribcontent_1976_20261128"
SF = ROOT / "results/spacefree_1965_20261127"
MA = ROOT / "results/moveanneal_1979_20261128"
SH = ROOT / "results/sitehit_1950_20261127"
COMPILE = ("clang++", "-std=c++20", "-O3", "-Wall", "-Wextra", "-Werror")
CASE_CPU, CONTROL_CPU = 1200, 120
K = 24


def clock():
    now = awake()
    start = read(OUT / "START.json")
    return dict(utc=utc(), awake_clock=now, free_bytes=free_disk(),
                elapsed_awake=round(now - start["start_awake"], 3) if start else None)


def start_run(start_utc):
    if not (OUT / "START.json").exists():
        now = clock()
        origin = now["awake_clock"] - (time.time() - datetime.fromisoformat(start_utc).timestamp())
        write(OUT / "START.json", dict(utc=start_utc, start_awake=origin, recorded=now,
                                      hard_awake_seconds=10800, workers=2,
                                      initial_free_gib_from_df=104))


def begin(stage, allowance):
    path = OUT / f"{stage}_START.json"
    row = read(path)
    if row is None:
        now = clock()
        start = read(OUT / "START.json")
        origin = start["start_awake"] if stage == "STAGE0" else now["awake_clock"]
        row = now | dict(deadline_awake=min(origin + allowance, start["start_awake"] + 10800))
        write(path, row)
    free_disk()
    if awake() >= row["deadline_awake"]:
        raise TimeoutError(f"{stage} reached its awake deadline")
    return row["deadline_awake"]


def checkpoint(stage, **fields):
    now = clock()
    write(OUT / f"{stage}.json", dict(**fields, checkpoint=now))
    print(f"{stage} {fields['status']} at {now['elapsed_awake']:.3f} awake seconds", flush=True)


def native(args, end, **kwargs):
    free_disk()
    if awake() >= end:
        raise TimeoutError("Native child launch after awake deadline")
    return subprocess.run([str(arg) for arg in args], cwd=ROOT, timeout=end-awake(), check=True, **kwargs)


def build(source, executable, end):
    native([*COMPILE, source, "-o", executable], end)


def case_paths(folder):
    folder.mkdir(parents=True, exist_ok=True)
    return {key: folder / name for key, name in (
        ("input", "input.json"), ("wire", "input.txt"), ("keys", "keys.jsonl"),
        ("receipt", "status.json"), ("progress", "progress.jsonl"), ("errors", "stderr.txt"),
    )}


def command(executable, paths, cpu_cap, end, key_limit):
    return [str(x) for x in (executable, *(paths[k] for k in ("wire", "keys", "receipt", "progress")),
                             cpu_cap, end, key_limit)]


def baseline():
    from cc1976_run import check_witness, explicit_clues
    from sf1965_run import agreement

    end = begin("STAGE0", 900)
    rows = {}
    archived = read(MA / "STAGE0.json")["cases"]
    answer_pin = read(SH / "STAGE0.json")["plants"]["EN1"]["answer"]
    answer = read(ROOT / verify(answer_pin)["path"])
    for folder, k, name in ((CC, 24, "cc1976-v1"), (SF, 12, "sf1965-v1")):
        expected = read(folder / f"K{k}.json")["cases"]["EN1"]
        paths = case_paths(WORK / "intake" / name)
        for field in ("input", "wire"):
            paths[field] = ROOT / verify(expected["pins"][field])["path"]
        binary_pin = read(folder / "FREEZE.json")["executable"]
        binary = ROOT / binary_pin["path"]
        if binary.exists():
            verify(binary_pin)
        else:
            binary = WORK / name
            build(ROOT / "scripts" / (name.replace("-", "_") + ".cpp"), binary, end)
        with paths["errors"].open("w") as errors:
            native(command(binary, paths, 1200, end, 0), end, stderr=errors)
        status = read(paths["receipt"])
        assert status["exhausted"] and status["mechanical_keys"] == 1
        assert status["nodes"] == archived[name]["nodes"]
        verify(expected["pins"]["keys"], paths["keys"])
        verify(archived[name]["witness"], paths["keys"])
        case, witness = read(paths["input"]), json.loads(paths["keys"].read_text())
        check_witness(case, witness, set())
        correct, _, residuals, _ = agreement(explicit_clues(case), witness, answer)
        assert correct == 1027 and not residuals
        rows[name] = dict(k=k, nodes=status["nodes"], cpu_seconds=status["cpu_seconds"],
                          correct=correct, reencrypted_messages=9,
                          binary=pin(binary), wire=pin(paths["wire"]), witness=pin(paths["keys"]))
    checkpoint("STAGE0", status="PASS", cases=rows)


def move_support(pull):
    return [p for p, src in enumerate(pull) if p != src]


def support_packet(ciphertext, plaintext, n, a, support, k, mode):
    from cc1976_run import make_crib
    from jl1966_cases import pattern

    if mode == "pattern":
        prefixes, names = pattern([line[:k] for line in plaintext], a - 1)
        crib = [prefix + [None] * (len(line) - len(prefix))
                for prefix, line in zip(prefixes, ciphertext, strict=True)]
        remaining = iter(sorted(set(range(a)) - set(names.values())))
        truth_map = {x: names[x] if x in names else next(remaining) for x in range(a)}
    elif mode == "spaces":
        crib = make_crib(plaintext, k, a, "space", "su1981")
        truth_map = dict(enumerate(range(a)))
    else:
        raise ValueError(f"Unknown crib mode {mode}")
    return (dict(n=n, a=a, width=len(support), ciphertext=ciphertext, crib=crib,
                 sites=[-1] * a, q=[-1] * n, separator_row=[-1] * n, support=support),
            dict(plaintext=[[truth_map[x] for x in line] for line in plaintext]))


def prepare(folder, packet):
    from bc1958_run import wire, zero_ranks

    paths = case_paths(folder)
    write(paths["input"], packet)
    wire(paths["wire"], packet, zero_ranks(packet))
    lines = paths["wire"].read_text().splitlines(keepends=True)
    support = packet["support"]
    lines.insert(4, " ".join(map(str, [len(support), *support])) + "\n")
    paths["wire"].write_text("".join(lines))
    return paths


def independently_replay(packet, key):
    from cc1976_run import check_witness

    assert move_support(key["separator_row"]) == packet["support"]
    check_witness(packet, key, set())


def grade(paths, truth):
    from cc1976_run import explicit_clues
    from sf1965_run import agreement

    packet = read(paths["input"])
    status = read(paths["receipt"])
    best, count = None, 0
    with paths["keys"].open() as stream:
        for line in stream:
            key = json.loads(line)
            count += 1
            independently_replay(packet, key)
            if truth is not None:
                correct, _, _, mapping = agreement(explicit_clues(packet), key, truth)
                if best is None or correct > best["correct"]:
                    best = dict(correct=correct, key_number=count, renaming=mapping,
                                reencrypted_messages=len(packet["ciphertext"]))
    assert count == status["mechanical_keys"] == status["saved_witnesses"]
    return dict(solver=status, independently_replayed_keys=count, best=best,
                pins={name: pin(path) for name, path in paths.items()})


def control_support(n, support, label, kind):
    seed = int.from_bytes(sha256(f"su1981/{label}/{kind}".encode()).digest(), "big")
    rng = Random(seed)
    if kind == "W4":
        return sorted(rng.sample(range(n), len(support)))
    outside = sorted(set(range(n)) - set(support))
    return sorted(set(support) - set(rng.sample(support, 4)) | set(rng.sample(outside, 4)))


def development():
    from bc1958_run import load_case

    prior = read(SH / "STAGE0.json")
    for label, kind in (("EN1", "plant"), ("FI1", "plant"),
                        ("EN1", "swapped"), ("EN1", "W4")):
        case, answer = load_case(prior, label, "W4" if kind == "W4" else "plant")
        support = move_support(answer["separator_row"])
        if kind != "plant":
            support = control_support(case["n"], support, label, kind)
        for mode in ("pattern", "spaces"):
            packet, truth = support_packet(case["ciphertext"], answer["plaintext"],
                                          case["n"], case["a"], support, K, mode)
            tag = f"{label}-{kind}-{mode}"
            yield tag, packet, truth if kind == "plant" else None


def freeze():
    check = read(OUT / "TOYS.json")
    assert check["status"] == "PASS"
    assert not (OUT / "FREEZE.json").exists()
    begin("STAGE1", 3600)
    inputs = {}
    for tag, packet, truth in development():
        paths = prepare(WORK / "K24" / tag, packet)
        control = truth is None
        inputs[tag] = dict(pins={key: pin(paths[key]) for key in ("input", "wire")},
                           control=control, cpu_cap=CONTROL_CPU if control else CASE_CPU)
    plans = read(SH / "STAGE0.json")["plants"]
    synthetic = [plans[label][key] if key == "answer" else plans[label]["packets"][key]
                 for label, key in (("EN1", "answer"), ("EN1", "plant"), ("EN1", "W4"),
                                    ("FI1", "answer"), ("FI1", "plant"))]
    dependencies = [pin(ROOT / f"scripts/{module}.py") for module in (
        "cc1976_run", "sf1965_run", "bc1958_run", "bi1954_run",
        "jl1966_cases", "ra1941_practice", "ft1578_runtime")]
    write(OUT / "FREEZE.json", dict(
        solver="su1981-v1", base="sf1965-v1 via step 1971's exact arrow-learning branch",
        source=pin(SOURCE), runner=pin(__file__), binary=pin(BINARY), compile=list(COMPILE),
        toy_source=pin(ROOT / "scripts/su1981_toys.py"), validation=pin(OUT / "TOYS.json"),
        prior_receipt=pin(SH / "STAGE0.json"), synthetic_inputs=synthetic, dependencies=dependencies,
        k=K, inputs=inputs, visit_order=list(inputs), worker_limit=2, stage_awake_cap=3600,
        key_limit=1, hard_awake_cap=10800, eye_input=False,
        coordinates="Unrotated support only. The reset, space reader and ordinary readers are free.",
        selection="The first exact mechanical witness in deterministic search order. Seal all native outputs before grading.",
        gate="At least one plant, on either crib, gives 1027/1027 after one global renaming fixing space and the crib classes, and re-encrypts all nine messages under a legal key. Both control supports must stay keyless for handoff. A capped control is unresolved.",
        control_supports="EN1 removes four true positions and inserts four sampled outside. EN1-W4 uses a uniform 16-position sample. Both use each crib and independent 120 CPU-second caps. SHA-256 of su1981/EN1/<kind> seeds the draws.",
        timing="Each primary case gets 1200 process CPU seconds subject to the shared awake limit. Plants run first.",
        next_stage="Only after the gate passes, design and freeze a crib-only support ranker before generating or grading new plants."))


def run_stage_one():
    from bc1958_run import pushed_commit

    end = begin("STAGE1", 3600)
    frozen = read(OUT / "FREEZE.json")
    freeze_commit = pushed_commit(OUT / "FREEZE.json")
    for key in ("source", "runner", "binary", "toy_source", "validation", "prior_receipt"):
        verify(frozen[key])
    for spec in frozen["dependencies"] + frozen["synthetic_inputs"]:
        verify(spec)
    available = {}
    for tag in frozen["visit_order"]:
        spec = frozen["inputs"][tag]
        paths = case_paths(WORK / "K24" / tag)
        for name in ("input", "wire"):
            verify(spec["pins"][name], paths[name])
        available[tag] = paths

    pending, active, outcomes = deque(available), {}, {}
    try:
        while pending or active:
            while pending and len(active) < 2 and awake() < end:
                free_disk()
                tag = pending.popleft()
                paths = available[tag]
                with paths["errors"].open("w") as errors:
                    process = subprocess.Popen(command(BINARY, paths, frozen["inputs"][tag]["cpu_cap"],
                                                       end, frozen["key_limit"]),
                                               cwd=ROOT, stderr=errors)
                active[process] = tag
                print(f"{utc()} launched {tag}", flush=True)
            if not active:
                break
            for process, tag in list(active.items()):
                code = process.poll()
                if code is None:
                    if awake() > end + 2:
                        process.kill()
                        process.wait()
                        outcomes[tag] = dict(status="AWAKE_TIMEOUT")
                    else:
                        continue
                elif code != 0:
                    outcomes[tag] = dict(status="ERROR", return_code=code,
                                         stderr=available[tag]["errors"].read_text())
                else:
                    outcomes[tag] = dict(status="SEALED", pins={
                        name: pin(available[tag][name]) for name in ("receipt", "keys", "progress")})
                del active[process]
                print(f"{utc()} sealed {tag}: {outcomes[tag]['status']}", flush=True)
            if active:
                time.sleep(0.75)
    finally:
        for process in active:
            process.kill()
            process.wait()

    for tag in pending:
        outcomes[tag] = dict(status="NOT_LAUNCHED_AWAKE_LIMIT")
    checkpoint("STAGE1_SEAL", status="SEALED", freeze_commit=freeze_commit, cases=outcomes)
    rows = {}
    for tag, _, truth in development():
        seal = outcomes[tag]
        if seal["status"] != "SEALED":
            rows[tag] = seal
            continue
        for name, spec in seal["pins"].items():
            verify(spec, available[tag][name])
        rows[tag] = grade(available[tag], truth)
    reads = [tag for tag, row in rows.items() if (row.get("best") or {}).get("correct") == 1027]
    controls = [row for tag, row in rows.items() if frozen["inputs"][tag]["control"]]
    control_pass = all(row.get("independently_replayed_keys") == 0 for row in controls)
    incomplete = any("solver" not in row or row["solver"]["cap_reason"] == "AWAKE"
                     for row in rows.values())
    status = "PASS" if reads and control_pass and not incomplete else (
        "INCOMPLETE_AWAKE_OR_ERROR" if incomplete else "FAIL")
    checkpoint("STAGE1", status=status, freeze_commit=freeze_commit,
               cases=rows, reads=reads, controls_stayed_keyless=control_pass)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(__doc__)
    parser.add_argument("stage", choices=("intake", "stage1-start", "freeze", "run"))
    parser.add_argument("--start")
    args = parser.parse_args()
    environment(WORK / "cache")
    if args.stage == "intake":
        start_run(args.start)
        baseline()
    elif args.stage == "stage1-start":
        print(begin("STAGE1", 3600))
    elif args.stage == "freeze":
        freeze()
    else:
        run_stage_one()
