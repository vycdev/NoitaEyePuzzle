"""Reproduce the frozen K18 practice read and time the K12 supplied-site search."""

from argparse import ArgumentParser
from datetime import datetime, timezone
import json
import os
from random import Random
import shutil
import subprocess
from time import sleep

from bc1958_run import command, load_case, wire, zero_ranks
from cc1976_run import check_witness, explicit_clues, frozen_prior
from ft1578_runtime import ROOT, awake, environment, free_disk, interruptible, pin, read
from ft1578_runtime import utc, verify, write
from sf1965_run import agreement


ARCHIVE = ROOT / "results/spaces12_1992_20261128"
OUT = ROOT / "results/siteround_1994_20261128"
WORK = OUT / "generated"
ARCHIVED_BINARY = WORK / "cc1992-v1"
PILOT_BINARY = WORK / "cc1992-v1-site-trace"
PATCH = ROOT / "scripts/sr1994_frontier.patch"
SEEDS = {"EN1": 199401, "FI1": 199402}
NATIVE_ORBIT_LIMIT = 8192
HARD = 3 * 3600
RESERVE = 120
TRUE_CAP = 600
WRONG_CAP = 120
ROUND_CAP = 2400


def clock():
    now = awake()
    return dict(utc=utc(), awake=now, elapsed_awake=now - read(OUT / "START.json")["awake"],
                free_bytes=shutil.disk_usage(ROOT).free)


def begin(stage, intake=False):
    stamp = clock()
    deadline = read(OUT / "START.json")["awake"] + (1200 if intake else HARD - RESERVE)
    if stamp["awake"] >= deadline:
        raise TimeoutError(f"{stage} awake deadline")
    free_disk()
    write(OUT / f"{stage}_START.json", stamp | {"deadline_awake": deadline})
    return deadline


def checkpoint(stage, status, **fields):
    write(OUT / f"{stage}.json", dict(status=status, checkpoint=clock(), **fields))
    print(f"{utc()} {stage} {status}", flush=True)


def paths_for(group, tag):
    folder = WORK / group / tag
    folder.mkdir(parents=True, exist_ok=True)
    return {role: folder / name for role, name in (
        ("input", "input.json"), ("wire", "input.txt"), ("keys", "keys.jsonl"),
        ("receipt", "status.json"), ("progress", "progress.jsonl"), ("errors", "stderr.txt"),
    )}


def local_copy(spec, destination):
    source = ROOT / verify(spec)["path"]
    shutil.copyfile(source, destination)
    return verify(spec, destination)


def launch(binary, paths, cap, end, key_limit=0, root_only=False):
    env = os.environ.copy()
    env.pop("SS1992_PAIR_TABLE", None)
    args = command(binary, paths, cap, end)
    args[-1] = str(key_limit)
    if root_only:
        args.append("root")
    with paths["errors"].open("w") as errors:
        return subprocess.Popen(args, cwd=ROOT, env=env, stderr=errors)


def stop_child(child):
    if child.poll() is None:
        child.terminate()
        try:
            child.wait(timeout=5)
        except subprocess.TimeoutExpired:
            child.kill()
            child.wait()


def execute(binary, paths, cap, end, **options):
    child = launch(binary, paths, cap, end, **options)
    try:
        if child.wait(timeout=max(1, end - awake())):
            raise RuntimeError(paths["errors"].read_text())
    finally:
        stop_child(child)
    return read(paths["receipt"])


def intake(started_utc):
    started = datetime.fromisoformat(started_utc)
    elapsed = max(0, (datetime.now(timezone.utc) - started).total_seconds())
    if (OUT / "START.json").exists():
        raise FileExistsError("The step start is already recorded")
    write(OUT / "START.json", dict(utc=started.isoformat(), recorded_utc=utc(),
          awake=awake() - elapsed, hard_awake_seconds=HARD, free_bytes=free_disk(),
          synthetic_only=True, search_workers=2, k=12, spaces_only=True, move_supplied=True,
          true_site_cpu_cap=TRUE_CAP, wrong_site_cpu_cap=WRONG_CAP, wrong_sites_per_deck=6,
          wrong_site_seeds=SEEDS, round_robin_cpu_cap=ROUND_CAP,
          stage1_gate="At least one true-site first witness is exact after one global letter "
          "renaming fixing space and independently re-encrypts all nine messages. Its first "
          "witness CPU time T must satisfy 2 * (step 1992 unresolved sites) * T <= 2400."))
    end = begin("STAGE0", intake=True)
    try:
        binary = local_copy(read(ARCHIVE / "FREEZE.json")["executable"], ARCHIVED_BINARY)
        ARCHIVED_BINARY.chmod(0o755)
        prior = read(ARCHIVE / "ORACLE.json")["archives"]["K18-EN1"]
        paths = paths_for("intake", "K18-EN1")
        inputs = {role: local_copy(prior["paths"][role], paths[role]) for role in ("input", "wire")}
        solver = execute(ARCHIVED_BINARY, paths, 1200, end)
        witness = verify(prior["witness_pin"], paths["keys"])
        assert solver["exhausted"] and solver["mechanical_keys"] == 1
        assert solver["nodes"] == prior["solver"]["nodes"]
        key = read(paths["keys"])
        check_witness(read(paths["input"]), key, set())
        assert len(key["plaintext"]) == 9 and sum(map(len, key["plaintext"])) == 1027
        checkpoint("STAGE0", "PASS", binary=binary, inputs=inputs, witness=witness,
                   messages_reencrypted=9, characters=1027, solver=pin(paths["receipt"]),
                   cpu_seconds=solver["cpu_seconds"], nodes=solver["nodes"])
    except Exception as error:
        checkpoint("STAGE0", "FAIL", error=f"{type(error).__name__}: {error}")
        raise


def with_site(case, site):
    assert case["sites"][-1] == -1
    return case | {"sites": case["sites"][:-1] + [site]}


def save_case(paths, case):
    write(paths["input"], case)
    wire(paths["wire"], case, zero_ranks(case))


def build_trace(end):
    folder = WORK / "build"
    folder.mkdir(exist_ok=True)
    source = ROOT / "scripts/ss1992_v1.cpp"
    header = ROOT / "scripts/ss1992_paths.hpp"
    old = {item["path"]: item for item in read(ARCHIVE / "FREEZE.json")["files"]}
    compiled = folder / "trace.cpp"
    local_copy(old[str(source.relative_to(ROOT))], compiled)
    local_copy(old[str(header.relative_to(ROOT))], folder / header.name)
    with PATCH.open("rb") as stream:
        subprocess.run(["patch", "-s", str(compiled)], stdin=stream, cwd=folder,
                       check=True, timeout=min(30, end - awake()))
    compiler = subprocess.check_output(["clang++", "--version"], text=True).splitlines()[0]
    args = ["clang++", "-std=c++20", "-O3", "-Wall", "-Wextra", "-Werror"]
    subprocess.run([*args, str(compiled), "-o", str(PILOT_BINARY)],
                   check=True, timeout=min(90, end - awake()))
    return dict(compiler=compiler, flags=args[1:], base=pin(source), header=pin(header),
                patch=pin(PATCH), source=pin(compiled), binary=pin(PILOT_BINARY))


def trace_oracle(end):
    build = build_trace(end)
    intake_result = read(OUT / "STAGE0.json")
    paths = paths_for("oracle", "K18-EN1")
    for role in ("input", "wire"):
        local_copy(intake_result["inputs"][role], paths[role])
    status = execute(PILOT_BINARY, paths, 120, end)
    assert status["exhausted"] and status["nodes"] == intake_result["nodes"]
    witness = verify(intake_result["witness"], paths["keys"])
    check_witness(read(paths["input"]), read(paths["keys"]), set())

    oracle_spec = read(ARCHIVE / "FREEZE.json")["toy_oracle"]
    archive = read(ROOT / verify(oracle_spec)["path"])
    current = paths_for("oracle", "toy")
    split = paths_for("oracle", "toy-forced")
    toy_checks = truncated = 0
    split_checks = []
    for record in archive["cases"]:
        local_copy(record["wire"], current["wire"])
        code = execute(PILOT_BINARY, current, 120, end)
        assert code["exhausted"] and code["mechanical_keys"] == record["keys"]
        assert int(code["labelled_keys"]) == record["labelled_keys"]
        assert code["distinct_text_orbits_counted"] == min(record["replay_classes"], NATIVE_ORBIT_LIMIT)
        assert code["exact_text_count"] == (record["replay_classes"] <= NATIVE_ORBIT_LIMIT)
        verify(record["witnesses"], current["keys"])
        toy_checks += 1
        truncated += not code["exact_text_count"]
        if record["role"] != "plant" or record["mode"] != "space" or record["k"] != 5:
            continue
        if record["trial"] >= 8:
            continue
        case = read((ROOT / record["wire"]["path"]).with_name("input.json"))
        expected = {site: [] for site in range(case["n"])}
        for line in current["keys"].read_bytes().splitlines():
            expected[json.loads(line)["sites"][-1]].append(line)
        for site, wanted in expected.items():
            candidate = with_site(case, site)
            save_case(split, candidate)
            verdict = execute(PILOT_BINARY, split, 120, end)
            found = split["keys"].read_bytes().splitlines()
            assert verdict["exhausted"] and sorted(found) == sorted(wanted)
            trajectories = set()
            for line in found:
                check_witness(candidate, json.loads(line), trajectories)
        split_checks.append(dict(trial=record["trial"], sites=case["n"], keys=record["keys"]))
    checkpoint("TRACE_ORACLE", "PASS", build=build, K18_witness=witness, K18_nodes=status["nodes"],
               archive=oracle_spec, byte_identical_archived_toy_streams=toy_checks,
               native_orbit_truncations=truncated, supplied_site_checks=split_checks)


def freeze_pilot(end):
    archive_spec = read(ARCHIVE / "FREEZE.json")["stage2_inputs"]
    old_status = read(ARCHIVE / "STAGE2.json")["cases"]
    plan = dict(decks={}, cases=[], ordering="Unchanged ascending reset values from cc1992-v1",
                binary=read(OUT / "TRACE_ORACLE.json")["build"]["binary"])
    prior = frozen_prior()
    for label, seed in SEEDS.items():
        root = paths_for("roots", label)
        parent = {role: local_copy(archive_spec[label][role], root[role])
                  for role in ("input", "wire")}
        case = read(root["input"])
        assert case["sites"] == [-1] * case["a"] and case["q"] == [-1] * case["n"]
        assert sorted(case["separator_row"]) == list(range(case["n"]))
        assert all(all(x in (-2, case["a"] - 1) for x in line[:12])
                   and all(x is None for x in line[12:]) for line in case["crib"])
        old = old_status[label]["solver"]
        status = execute(PILOT_BINARY, root, 120, end, root_only=True)
        assert status["status"] == "ROOT_ONLY" and status["nodes"] == 1
        assert status["root"] == old["root"]
        candidates = status["root_space_site_values"]
        unresolved_count = old["unresolved_space_sites"]
        assert len(candidates) == old["root_candidate_space_sites"] and unresolved_count > 0
        unresolved = candidates[-unresolved_count:]
        practice, answer = load_case(prior, label, "plant")
        assert practice["ciphertext"] == case["ciphertext"]
        true_site = answer["sites"][-1]
        assert true_site in unresolved
        wrong_sites = Random(seed).sample([site for site in unresolved if site != true_site], 6)
        plan["decks"][label] = dict(archived_inputs=parent, root=pin(root["receipt"]),
                                    root_candidates=candidates, archived_unresolved_sites=unresolved,
                                    true_site=true_site, wrong_sites=wrong_sites, seed=seed,
                                    max_gate_cpu_seconds=ROUND_CAP / (2 * unresolved_count))
        for index, site in enumerate([true_site, *wrong_sites]):
            tag = f"{label}-{'true' if not index else f'wrong-{index:02d}'}"
            paths = paths_for("pilot", tag)
            save_case(paths, with_site(case, site))
            plan["cases"].append(dict(tag=tag, deck=label, site=site, wrong=bool(index),
                                      cap=WRONG_CAP if index else TRUE_CAP,
                                      key_limit=0 if index else 1,
                                      inputs={role: pin(paths[role]) for role in ("input", "wire")}))
    checkpoint("PILOT_PLAN", "FROZEN", **plan)


def prepare_pilot():
    assert read(OUT / "STAGE0.json")["status"] == "PASS"
    assert not (OUT / "PILOT_PLAN.json").exists()
    end = begin("TRACE_ORACLE")
    trace_oracle(end)
    freeze_pilot(end)


def compact_solver(status, wrong):
    common = ("status", "cap_reason", "exhausted", "cpu_seconds", "awake_seconds",
              "tree_cells", "nodes", "conflicts", "crib_cells", "profile_cpu",
              "first_key_cpu_seconds", "decision_counts", "max_depth", "mechanical_keys")
    result = {name: status[name] for name in common}
    if not wrong:
        for name in ("root", "tightest_reset"):
            snapshot = status[name]
            result[name] = {key: snapshot[key] for key in ("search_node", "reset_sizes_by_glyph")} \
                if snapshot else None
        result.update({name: status[name] for name in ("cap_path", "cap_phase", "cap_reset_domain_sizes")})
    return result


def grade(pins, deck):
    case = read(ROOT / verify(pins["inputs"]["input"])["path"])
    paths = paths_for("pilot", pins["tag"])
    status = read(paths["receipt"])
    correctness = None
    if status["mechanical_keys"]:
        with paths["keys"].open() as stream:
            key = json.loads(stream.readline())
        check_witness(case, key, set())
        if not pins["wrong"]:
            _, answer = load_case(frozen_prior(), pins["deck"], "plant")
            correctness = agreement(explicit_clues(case), key, answer)[0]
    else:
        assert paths["keys"].stat().st_size == 0
    exact = correctness == 1027
    t = status["first_key_cpu_seconds"] if exact else None
    return dict(site=pins["site"], deck=pins["deck"], wrong=pins["wrong"],
                solver=compact_solver(status, pins["wrong"]),
                correct_after_renaming=correctness, read=exact,
                independently_reencrypted_messages=9 if status["mechanical_keys"] else 0,
                projected_2x_site_cpu_seconds=(2 * len(deck["archived_unresolved_sites"]) * t
                                               if t is not None else None),
                gate_pass=t is not None and t <= deck["max_gate_cpu_seconds"])


def pilot():
    assert not (OUT / "STAGE1.json").exists()
    end = begin("STAGE1")
    plan = read(OUT / "PILOT_PLAN.json")
    verify(plan["binary"], PILOT_BINARY)
    pending = sorted(plan["cases"], key=lambda row: (row["wrong"], row["tag"]))
    running, results, sealed = {}, {}, {}
    try:
        while pending or running:
            while pending and len(running) < 2 and awake() < end:
                row = pending.pop(0)
                paths = paths_for("pilot", row["tag"])
                for role, spec in row["inputs"].items():
                    verify(spec, paths[role])
                child = launch(PILOT_BINARY, paths, row["cap"], end, key_limit=row["key_limit"])
                running[child] = row, paths
            if not running:
                break
            for child, (row, paths) in list(running.items()):
                code = child.poll()
                if code is None:
                    if awake() >= end + 5:
                        raise TimeoutError(f"Owned reader exceeded deadline: {row['tag']}")
                    continue
                del running[child]
                tag = row["tag"]
                if code:
                    raise RuntimeError(f"{tag}: {paths['errors'].read_text()}")
                sealed[tag] = {role: pin(paths[role]) for role in ("keys", "receipt", "progress")}
                write(WORK / "STAGE1_PARTIAL.json", sealed)
                result = results[tag] = grade(row, plan["decks"][row["deck"]])
                solver = result["solver"]
                print(f"{tag} site {row['site']}: {solver['status']}, "
                      f"{solver['nodes']} nodes, {solver['cpu_seconds']:.6f} CPU s", flush=True)
            if running:
                sleep(1)
    finally:
        for child in running:
            stop_child(child)
    checkpoint("STAGE1_SEALED", "SEALED", outputs=sealed, unstarted=[r["tag"] for r in pending])
    complete = len(results) == len(plan["cases"]) and all(
        row["solver"]["cap_reason"] != "AWAKE" for row in results.values())
    passed = any(row["gate_pass"] for row in results.values())
    checkpoint("STAGE1", ("PASS" if passed else "FAIL") if complete else "INCOMPLETE",
               plan=pin(OUT / "PILOT_PLAN.json"), results=results,
               true_site_reads=sum(row["read"] for row in results.values()),
               wrong_site_keys=sum(row["solver"]["mechanical_keys"]
                                   for row in results.values() if row["wrong"]),
               cpu_seconds=sum(row["solver"]["cpu_seconds"] for row in results.values()))


if __name__ == "__main__":
    parser = ArgumentParser()
    parser.add_argument("stage", choices=["intake", "prepare-pilot", "pilot"])
    parser.add_argument("--started-utc")
    args = parser.parse_args()
    interruptible()
    environment(WORK / "tmp")
    if args.stage == "intake":
        if not args.started_utc:
            parser.error("intake requires --started-utc")
        intake(args.started_utc)
    elif args.stage == "prepare-pilot":
        prepare_pilot()
    else:
        pilot()
