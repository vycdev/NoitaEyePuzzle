"""Pinned W4 synthetic trials with the starting order withheld."""

from collections import Counter, deque
from dataclasses import dataclass
from datetime import datetime, timezone
import json
from itertools import permutations
from math import comb
from pathlib import Path
import os
from random import Random
import shutil
import subprocess
import sys
from time import sleep

from cd1917_intake import ROOT, audit, awake, pin, read, support, write
from cd1917_run import wire
from dw1923_run import brute, encode_toy, projected_key, score, toy, verified

WORK = ROOT / "generated/learnfree_1925"
OUT = ROOT / "results/learnfree_1925_20261127"
HISTORY = ROOT / "results/deckwithheld_1923_20261127"
LANE2 = ROOT.with_name("NoitaEyePuzzle-lane2")
OLD_FREEZE = HISTORY / "dw1923_FREEZE.json"
SOURCE = WORK / "ls1925_search.cpp"
BINARY = WORK / "ls1925_search"
PATCH = ROOT / "scripts/ls1925_search.patch"
BUILD = ("clang++", "-std=c++20", "-O3", "-Wall", "-Wextra", "-Werror")
START = datetime(2026, 11, 27, 12, 38, 29, tzinfo=timezone.utc)
LIMIT = 10_800
PILOT = (1, 2, 4, 7, 10, 13)
BASELINE = (0, 1, 2, 4, 7)
os.environ.update(TMPDIR=str(WORK / "tmp"), PYTHONPYCACHEPREFIX=str(WORK / "tmp/pycache"))


def receipt(label):
    return OUT / f"ls1925_{label}.json"


def checkpoint(label, **data):
    path = receipt(label)
    assert not path.exists(), path
    stamp = datetime.now(timezone.utc).isoformat(timespec="milliseconds")
    elapsed = round(awake() - read(receipt("START"))["awake_origin"], 3)
    write(path, dict(utc=stamp, awake_seconds=elapsed, **data))
    print(label, data.get("status"), elapsed, flush=True)


def begin(stage, allowance):
    now = awake()
    start = read(receipt("START"))["awake_origin"]
    deadline = min((start if stage == 0 else now) + allowance, start + LIMIT - 120)
    if now >= deadline:
        raise TimeoutError(f"Stage {stage} has no awake time left")
    checkpoint(f"STAGE{stage}_START", status="RUNNING", awake_deadline=deadline,
               available_awake_seconds=round(deadline - now, 3))
    return deadline


def localize(spec):
    source = verified(spec)
    destination = WORK / "inputs" / source.name
    if not destination.exists():
        shutil.copyfile(source, destination)
    verified(spec, destination)
    return pin(destination)


def material(case, field="packet"):
    path = WORK / "inputs" / f"dw1923_{case}_{field}.json"
    return read(path)


def order(case):
    frozen = read(OLD_FREEZE)["cases"][case + "_20"]["rows"]
    packet = material(case)
    counts = Counter(x for line in packet["crib"] for x in line if x is not None)
    assert frozen == sorted(range(1, packet["a"]), key=lambda x: (-counts[x], x))[:20]
    return frozen


def setup(case, k, *, all_sets=False, wrong=None):
    parent = "FA-360" if case == "FA-480-shuffle" else case
    truth = material("FA-480" if case == "FA-480-shuffle" else case, "truth")
    packet = material(case)
    selected = set(range(packet["a"])) if all_sets else set(
        order(parent if parent.endswith("-360") else "FA-360")[:20-k])
    policy = [(-1, []) for _ in range(packet["a"])]
    for row in selected:
        policy[row] = (0, support(truth["T"][row]))
    if wrong is not None:
        row, moved = wrong
        assert row in selected and moved != policy[row][1]
        policy[row] = (0, moved)
    return packet, truth, [-1] * packet["n"], policy


def prepare_wire(label, packet, reset, policy, expected=None):
    folder = WORK / label
    folder.mkdir(exist_ok=True)
    puzzle = folder / "puzzle.txt"
    if not puzzle.exists():
        wire(puzzle, packet, reset, policy)
    if expected:
        verified(expected, puzzle)
    return puzzle


@dataclass
class NativeRun:
    child: subprocess.Popen
    directory: Path
    puzzle: Path
    cap: int

    def collect(self):
        keys = self.directory / "keys.jsonl"
        extra = self.directory / "learning.jsonl"
        result = dict(native=read(self.directory / "search.json"), wire=pin(self.puzzle),
                      witnesses=pin(keys), cpu_cap_seconds=self.cap)
        if extra.exists():
            result["nogoods"] = pin(extra)
        write(self.directory / "seal.json", result)
        found = [json.loads(line) for line in keys.read_text().splitlines()]
        assert len(found) == result["native"]["keys"]
        return result, found, extra


def launch(label, engine, puzzle, cap, deadline, mode="first", scan_row=None):
    folder = WORK / label
    folder.mkdir(exist_ok=True)
    keys, stats, extra = (folder / name for name in ("keys.jsonl", "search.json", "learning.jsonl"))
    assert not keys.exists() and not stats.exists()
    if awake() >= deadline:
        raise TimeoutError(label)
    argv = [str(engine), mode, str(puzzle), str(keys), str(stats), str(cap), "0",
            repr(deadline), str(folder / "pilot.json")]
    if engine == BINARY:
        argv += [str(extra), str(scan_row if scan_row is not None else -1)]
    with (folder / "native.log").open("x") as log:
        child = subprocess.Popen(argv, cwd=ROOT, stdout=log, stderr=log)
    return NativeRun(child, folder, puzzle, cap)


def run(label, engine, puzzle, cap, deadline, mode="first", scan_row=None):
    job = launch(label, engine, puzzle, cap, deadline, mode, scan_row)
    try:
        status = job.child.wait(timeout=max(1, deadline - awake() + 3))
        if status:
            raise subprocess.CalledProcessError(status, job.child.args)
    finally:
        if job.child.poll() is None:
            job.child.kill()
            job.child.wait()
    return job.collect()


def grade_trial(setup_data, output, control=False):
    packet, truth, reset, policy = setup_data
    seal, found, extra = output
    audit_result = (audit_nogoods(extra, seal["native"], truth if not control else None)
                    if extra.exists() else None)
    grade = score(packet, truth, seal, found, reset, policy, control=control)
    free_rows = [i for i, (mode, _) in enumerate(policy) if mode == -1 and i]
    if found and not control:
        wrong_sets = [i for i in free_rows if support(found[0]["T"][i]) != support(truth["T"][i])]
        grade.update(correct_free_moved_sets=len(free_rows) - len(wrong_sets),
                     free_moved_set_mismatches=wrong_sets)
    result = dict(grade=grade, seal=seal, nogood_audit=audit_result, free_rows=free_rows)
    if control:
        result["control_pass"] = grade["status"] in ("KEYLESS", "CAPPED")
    return result


def trial(label, engine, cap, deadline, setup_data, *, expected=None, control=False):
    packet, _, reset, policy = setup_data
    puzzle = prepare_wire(label, packet, reset, policy, expected)
    return grade_trial(setup_data, run(label, engine, puzzle, cap, deadline), control)


def intake():
    initial = datetime.now(timezone.utc)
    if not receipt("START").exists():
        write(receipt("START"), dict(utc=START.isoformat(), first_record_utc=initial.isoformat(),
                                     awake_origin=awake() - (initial - START).total_seconds(),
                                     hard_awake_limit_seconds=LIMIT))
    deadline = (read(receipt("STAGE0_START"))["awake_deadline"]
                if receipt("STAGE0_START").exists() else begin(0, 1_200))
    freeze = read(OLD_FREEZE)
    assert freeze["version"] == "dw1923-v1"
    paths = [verified(freeze[field]) for field in ("binary", "source", "driver", "patch", "intake", "checks")]
    paths += [verified(spec) for spec in freeze["inherited_sources"]]
    paths += [verified(item["wire"]) for item in freeze["cases"].values()]
    intake_specs = read(HISTORY / "dw1923_STAGE0.json")["inputs"]
    (WORK / "inputs").mkdir(exist_ok=True)
    pins = {}
    for case, fields in freeze["local_input_materials"].items():
        pins[case] = {field: localize(spec) for field, spec in fields.items()}
        parent = read(ROOT / "results/clampdfs_1917_20261127/cd1917_STAGE0.json")["inputs"][case]
        for field, spec in fields.items():
            assert parent[field]["sha256"] == spec["sha256"] == intake_specs[case][field]["sha256"]
    lane2_shuffle = LANE2 / "generated/clampdfs_1917/FA-480-shuffle.packet.json"
    verified(freeze["local_input_materials"]["FA-480-shuffle"]["packet"], lane2_shuffle)
    for case in ("FA-480", "FA-360", "FB-360"):
        mask = material(case, "mask")["mask"]
        assert sum(code == 1 for line in mask for code in line) == int(case[-3:])
        assert all((x is not None) == (code != 0)
                   for word, marks in zip(material(case)["crib"], mask, strict=True)
                   for x, code in zip(word, marks, strict=True))
        assert audit(material(case), material(case, "truth"))["messages"] == 9
    orders = {case: list(reversed(order(case))) for case in ("FA-360", "FB-360")}
    checkpoint("INTAKE_PINS", status="PASS", parent_freeze=pin(OLD_FREEZE),
               verified_historical_files=[str(path.relative_to(ROOT)) for path in paths],
               inputs=pins, withheld_first=orders, lane2_shuffle=pin(lane2_shuffle),
               lane2_resetfirst_directory_present=(LANE2 / "generated/resetfirst_1913").is_dir())
    engine = paths[0]
    results = {}
    for case, k in [("FA-360", 0), ("FB-360", 0), *(("FA-360", k) for k in BASELINE[1:])]:
        label = f"base_{case}_k{k}"
        key = f"{case}_20"
        expected = freeze["cases"][key]["wire"] if k == 0 else None
        results[label] = trial(label, engine, 120, deadline, setup(case, k), expected=expected)
        if k == 0:
            old = read(HISTORY / f"dw1923_{key}_DECISION.json")["witnesses"]
            assert old["sha256"] == results[label]["seal"]["witnesses"]["sha256"]
            assert results[label]["grade"]["correct_letters"] == (1021 if case == "FA-360" else 1027)
            assert results[label]["grade"]["messages_replayed"] == 9
        checkpoint(label, status=results[label]["grade"]["status"], **results[label])
    checkpoint("STAGE0", status="COMPLETE", runs=results)


def audit_nogoods(path, native, truth=None, *, toy_keys=None):
    """Check every retained clause after sealing against eligible reference keys."""
    def row_literals(rows):
        literals = set()
        for x, move in enumerate(rows):
            moved = tuple(support(move))
            actual = tuple(move[p] for p in moved)
            rank = list(permutations(moved)).index(actual)
            literals.update(((x, moved, -1), (x, moved, rank)))
        return literals

    refs = [row_literals(truth["T"])] if truth else []
    if toy_keys is not None:
        refs = [row_literals(rows) for rows in {key[1] for key in toy_keys}]
    seen, support_count, move_count, mixed = set(), 0, 0, 0
    with path.open() as stream:
        for line in stream:
            raw = json.loads(line)
            clause = tuple((x, tuple(moved), rank) for x, moved, rank in raw)
            assert 0 < len(clause) <= 12
            assert clause == tuple(sorted(set(clause))) and clause not in seen
            for x, moved, rank in clause:
                assert 0 < x < 83 and tuple(sorted(set(moved))) == moved
                assert len(moved) in (0, 2, 3, 4) and all(0 <= p < 83 for p in moved)
                if rank >= 0:
                    permutation = list(permutations(moved))[rank]
                    assert all(p != q for p, q in zip(moved, permutation, strict=True))
                else:
                    assert rank == -1
            seen.add(clause)
            active = set(clause)
            assert all(not active <= ref for ref in refs), clause
            has_support = any(rank == -1 for _, _, rank in clause)
            has_move = any(rank >= 0 for _, _, rank in clause)
            support_count += has_support
            move_count += has_move
            mixed += has_support and has_move
    assert len(seen) == native["learned_nogoods"]
    return dict(clauses_checked=len(seen), admissible_reference_row_tables=len(refs),
                violated_by_reference=0 if refs else None,
                clauses_with_support=support_count, clauses_with_move=move_count, mixed_clauses=mixed)


def expanded(keys, n):
    for reset, moves, text in keys:
        holes = [p for p, glyph in enumerate(reset) if glyph < 0]
        unused = set(range(n)) - set(reset)
        for fill in permutations(sorted(unused)):
            full = list(reset)
            for p, glyph in zip(holes, fill, strict=True):
                full[p] = glyph
            yield tuple(full), moves, text


def extra_toy(rng, index):
    n = 4
    a = 3
    reset, sites = rng.sample(range(n), n), rng.sample(range(n), a)
    identity = list(range(n))
    moves = [identity, *[list(rng.choice(list(permutations(range(n))))) for _ in range(2)]]
    words = [[rng.randrange(a) for _ in range(rng.randint(2, 7))] for _ in range(3)]
    cribs = [[x if rng.random() < 0.65 else None for x in word] for word in words]
    cipher = encode_toy(reset, moves, sites, words)
    if index % 4 == 0:
        cipher[1][0] = (cipher[1][0] + 1) % n
    packet = dict(n=n, a=a, sites=sites, moves=[[0, identity]], ciphertext=cipher, crib=cribs)
    return packet, [-1] * n, [(1, identity), (-1, []), (-1, [])]


def checks(suffix=""):
    deadline = read(receipt("STAGE1_START"))["awake_deadline"]
    results = []
    rng = Random(192501)
    for i in range(80):
        packet, reset, policy = toy(rng, i) if i < 48 else extra_toy(rng, i)
        expected, tuples = brute(packet, reset, policy)
        label = f"toy_{i:02d}{suffix}"
        puzzle = prepare_wire(label, packet, reset, policy)
        seal, witnesses, extra = run(label, BINARY, puzzle, 10, deadline, "all")
        native = seal["native"]
        assert native["status"] == ("ENUMERATED" if expected else "KEYLESS"), label
        found = set()
        for witness in witnesses:
            replay = audit(packet, witness)
            bound = set(replay["replay_starting_slots"]) | {p for p, g in enumerate(reset) if g >= 0}
            assert {p for p, g in enumerate(witness["q_partial"]) if g >= 0} == bound
            assert all(g == witness["q"][p] for p, g in enumerate(witness["q_partial"]) if g >= 0)
            found.add(projected_key(witness["q_partial"], witness["T"], witness["plaintext"]))
        assert found == expected and len(witnesses) == len(found), label
        all_found = set(expanded(found, packet["n"]))
        assert all_found == set(expanded(expected, packet["n"])), label
        clauses = audit_nogoods(extra, native, toy_keys=expected)
        results.append(dict(case=i, candidate_tables=tuples, keys=len(all_found),
                            projected_keys=len(found), clauses=clauses, wire=seal["wire"],
                            witness_hash=seal["witnesses"]["sha256"]))
    totals = dict(toy_count=len(results), brute_candidate_tables=sum(row["candidate_tables"] for row in results),
                  keyless=sum(not row["keys"] for row in results),
                  ambiguous=sum(row["keys"] > 1 for row in results),
                  complete_keys=sum(row["keys"] for row in results),
                  clauses=sum(row["clauses"]["clauses_checked"] for row in results))
    assert totals["keyless"] and totals["ambiguous"]
    checkpoint("TOYS" + suffix, status="PASS", totals=totals, seed=192501, cases=results)


def replay(suffix=""):
    deadline = read(receipt("STAGE1_START"))["awake_deadline"]
    old = read(OLD_FREEZE)
    cases = [("FA-480", True), ("FA-360", True), ("FB-360", True), ("FA-360", False), ("FB-360", False)]
    results = {}
    for case, all_sets in cases:
        prior = f"{case}_{'all' if all_sets else '20'}"
        label = f"replay_{prior}{suffix}"
        result = trial(label, BINARY, 120, deadline, setup(case, 0, all_sets=all_sets),
                       expected=old["cases"][prior]["wire"])
        past = read(HISTORY / f"dw1923_{prior}_DECISION.json")["witnesses"]["sha256"]
        result["witness_byte_match"] = result["seal"]["witnesses"]["sha256"] == past
        results[prior] = result
        print(label, result["grade"]["status"], result["grade"]["correct_letters"], flush=True)
    checkpoint("REPLAYS" + suffix, status=("PASS" if all(r["grade"]["status"] == "READ"
                                                          for r in results.values()) else "INCOMPLETE"),
               runs=results)


def ambiguity_setup():
    case = "FA-360"
    x = order(case)[-1]
    packet, truth, reset, policy = setup(case, 0, all_sets=True)
    policy[x] = (-1, [])
    return x, (packet, truth, reset, policy)


def panel():
    specs = {}
    for k in PILOT:
        specs[f"pilot_FA-360_k{k}"] = ("FA-360", k, 120, False, None)
    # If the only gain is above the original ladder, compare those rungs directly.
    for k in (10, 13):
        specs[f"extra_base_FA-360_k{k}"] = ("FA-360", k, 120, False, None)
    for k in (*PILOT, 14):
        for case in ("FA-360", "FB-360"):
            specs[f"main_{case}_k{k}"] = (case, k, 1200, False, None)
    for k in PILOT:
        specs[f"shuffle_FA-480_k{k}"] = ("FA-480-shuffle", k, 1200, True, None)
        wrong = read(OLD_FREEZE)["cases"]["wrong_support"]["wrong_support"]
        specs[f"wrong_FA-360_k{k}"] = ("FA-360", k, 1200, True, (wrong["row"], wrong["support"]))
    for case in ("FA-360", "FA-480"):
        specs[f"stretch_{case}_k20"] = (case, 20, 1200, False, None)
    return specs


def compile_source(deadline):
    old = verified(read(OLD_FREEZE)["source"])
    if SOURCE.exists():
        SOURCE.unlink()
    with PATCH.open("rb") as delta:
        subprocess.run(["patch", "-s", "-o", str(SOURCE), str(old)], stdin=delta, cwd=ROOT,
                       check=True, timeout=min(60, deadline - awake()))
    subprocess.run([*BUILD, str(SOURCE.relative_to(ROOT)), "-o", str(BINARY.relative_to(ROOT))],
                   cwd=ROOT, check=True,
                   timeout=min(60, deadline - awake()))


def freeze_panel(suffix=""):
    deadline = read(receipt("STAGE1_START"))["awake_deadline"]
    assert awake() < deadline
    tests = [receipt("TOYS" + suffix), receipt("REPLAYS" + suffix)]
    assert all(read(path)["status"] == "PASS" for path in tests)
    specs = {}
    for label, (case, k, cap, control, wrong) in panel().items():
        packet, _, reset, policy = setup(case, k, wrong=wrong)
        puzzle = prepare_wire(label, packet, reset, policy)
        specs[label] = dict(case=case, k=k, free_mutable_rows=7+k, budget_cpu_seconds=cap,
                            control=control, wrong=wrong, wire=pin(puzzle),
                            supplied_rows=[x for x, (mode, _) in enumerate(policy) if x and mode == 0])
    row, (packet, _, reset, policy) = ambiguity_setup()
    puzzle = prepare_wire("ambiguity_FA-360_k1", packet, reset, policy)
    checkpoint("FREEZE", status="FROZEN", version="ls1925-v1", source=pin(SOURCE), patch=pin(PATCH),
               binary=pin(BINARY), controller=pin(ROOT / "scripts/ls1925_run.py"),
               parent=pin(OLD_FREEZE), intake=pin(receipt("INTAKE_PINS")), tests=[pin(path) for path in tests],
               compiler=subprocess.check_output(["clang++", "--version"], text=True).splitlines()[0],
               build=[*BUILD, str(SOURCE.relative_to(ROOT)), "-o", str(BINARY.relative_to(ROOT))],
               frozen_cases=specs,
               ambiguity=dict(wire=pin(puzzle), row=row, budget_cpu_seconds=1200,
                              scope="All other mutable moved sets supplied; their internal moves are free."),
               rule="First legal witness sealed before grading. Read requires >=98% and a legal exact replay of all nine messages.",
               gate="At least one FA-360 learning pilot read at the same rung where dw1923-v1 reaches its 120 CPU-second cap.",
               main="Highest reading pilot rung and next pilot rung (k=14 after 13), both packets, plus two controls at the highest rung. Run k=20 only if k=13 reads on both packets. Under the 50-minute awake clock, launch the main cases before any stretch.",
               learning=dict(clause_limit=65_536, max_literals=12, literal_types=["exact moved set", "exact row move"],
                             row_order="smallest relaxed support count at a live watched frontier, then most touch constraints and watched cells"),
               clock="CLOCK_UPTIME_RAW total/stage deadlines, process CPU per solver cap")


def verified_freeze():
    data = read(receipt("FREEZE"))
    assert data["version"] == "ls1925-v1"
    for key in ("source", "patch", "binary", "controller", "parent", "intake"):
        verified(data[key])
    assert all(verified(path) for path in data["tests"])
    return data


def frozen_inputs(label, freeze):
    data = freeze["frozen_cases"][label]
    configuration = setup(data["case"], data["k"], wrong=tuple(data["wrong"]) if data["wrong"] else None)
    return data, configuration


def frozen_trial(label, freeze, deadline, engine=BINARY):
    data, configuration = frozen_inputs(label, freeze)
    result = trial(label, engine, data["budget_cpu_seconds"], deadline, configuration,
                   expected=data["wire"], control=data["control"])
    checkpoint(label, status=result["grade"]["status"], **result)
    return result


def ambiguity(freeze, deadline):
    spec = freeze["ambiguity"]
    row, (packet, truth, reset, policy) = ambiguity_setup()
    assert row == spec["row"]
    label = "ambiguity_FA-360_k1"
    puzzle = prepare_wire(label, packet, reset, policy, spec["wire"])
    seal, candidates, extra = run(label, BINARY, puzzle, spec["budget_cpu_seconds"],
                                  deadline, mode="supports", scan_row=row)
    native = seal["native"]
    expected = sum(comb(packet["n"], width) for width in (0, 2, 3, 4))
    assert native["status"] in ("SCANNED", "CAPPED")
    if native["status"] == "SCANNED":
        assert native["scan_sets"] == expected
        assert native["scan_filtered"] + native["scan_refuted"] + native["scan_consistent"] == expected
    assert native["scan_consistent"] == len(candidates)
    seen = set()
    for key in candidates:
        replay = audit(packet, key)
        assert replay["messages"] == 9 and replay["letters"] == 1027
        assert all(mode != 0 or support(key["T"][x]) == value for x, (mode, value) in enumerate(policy))
        moved = tuple(support(key["T"][row]))
        assert moved not in seen
        seen.add(moved)
    if native["status"] == "SCANNED":
        assert tuple(support(truth["T"][row])) in seen
    clause_audit = audit_nogoods(extra, native, truth)
    result = dict(row=row, total_sets=expected, tested_sets=native["scan_sets"],
                  filtered=native["scan_filtered"], refuted=native["scan_refuted"],
                  consistent=native["scan_consistent"], cpu_seconds=native["solver_cpu_seconds"],
                  consistent_examples=[list(item) for item in sorted(seen)[:20]],
                  planted_set=support(truth["T"][row]), nogood_audit=clause_audit, seal=seal)
    checkpoint("AMBIGUITY", status=native["status"], **result)
    return result | {"status": native["status"]}


def pilot():
    deadline = begin(2, 2400)
    freeze = verified_freeze()
    receipt_sha = freeze_commit()
    checkpoint("FREEZE_PUSHED", status="ON_ORIGIN", commit=receipt_sha)
    baseline = read(receipt("STAGE0"))["runs"]
    outputs = {}
    for k in PILOT:
        label = f"pilot_FA-360_k{k}"
        outputs[k] = frozen_trial(label, freeze, deadline)
    consistent = ambiguity(freeze, deadline)
    reads = [k for k, outcome in outputs.items() if outcome["grade"]["status"] == "READ"]
    capped = [k for k in reads if
              baseline.get(f"base_FA-360_k{k}", {}).get("grade", {}).get("status") == "CAPPED"]
    extra_baseline = {}
    if not capped:
        for k in sorted(set(reads) & {10, 13}):
            label = f"extra_base_FA-360_k{k}"
            extra_baseline[k] = frozen_trial(label, freeze, deadline, verified(read(OLD_FREEZE)["binary"]))
            if extra_baseline[k]["grade"]["status"] == "CAPPED":
                capped.append(k)
    checkpoint("STAGE2", status="OPEN" if capped else "CLOSED", ladder=outputs,
               matched_old_caps=capped, extra_baseline=extra_baseline, ambiguity=consistent,
               highest_reading_k=max(reads, default=None))


def freeze_commit():
    path = str(receipt("FREEZE").relative_to(ROOT))
    commit = subprocess.check_output(["git", "log", "-1", "--format=%H", "--", path], text=True).strip()
    assert commit
    subprocess.run(["git", "merge-base", "--is-ancestor", commit, "origin/main"], check=True)
    return commit


def schedule(labels, freeze, deadline):
    waiting = deque(labels)
    active = {}
    results = {}
    try:
        while waiting or active:
            while waiting and len(active) < 2:
                label = waiting.popleft()
                if awake() >= deadline:
                    results[label] = {"grade": {"status": "AWAKE_UNSTARTED"}}
                    continue
                data, configuration = frozen_inputs(label, freeze)
                packet, _, reset, policy = configuration
                puzzle = prepare_wire(label, packet, reset, policy, data["wire"])
                job = launch(label, BINARY, puzzle, data["budget_cpu_seconds"], deadline)
                active[label] = job, configuration, data["control"]
            for label, (job, configuration, control) in list(active.items()):
                code = job.child.poll()
                if code is None:
                    continue
                del active[label]
                if code:
                    raise subprocess.CalledProcessError(code, job.child.args)
                results[label] = grade_trial(configuration, job.collect(), control)
                checkpoint(label, status=results[label]["grade"]["status"], **results[label])
            if active:
                if awake() > deadline + 3:
                    raise TimeoutError("A native solver did not honor its awake deadline")
                sleep(0.5)
    finally:
        for job, _, _ in active.values():
            if job.child.poll() is None:
                job.child.kill()
                job.child.wait()
    return results


def main_panel():
    stage2 = read(receipt("STAGE2"))
    assert stage2["status"] == "OPEN"
    deadline = begin(3, 3000)
    freeze = verified_freeze()
    k = stage2["highest_reading_k"]
    next_k = (*PILOT, 14)[PILOT.index(k) + 1]
    labels = [f"main_{case}_k{j}" for j in (k, next_k) for case in ("FA-360", "FB-360")]
    labels += [f"shuffle_FA-480_k{k}", f"wrong_FA-360_k{k}"]
    results = schedule(labels, freeze, deadline)
    stretch = all(results.get(f"main_{case}_k13", {}).get("grade", {}).get("status") == "READ"
                  for case in ("FA-360", "FB-360"))
    if stretch:
        results.update(schedule([f"stretch_{case}_k20" for case in ("FA-360", "FA-480")], freeze, deadline))
    blocked = [label for label, result in results.items()
               if result["grade"]["status"] == "AWAKE_UNSTARTED"
               or result["seal"]["native"].get("cap_cause") == "AWAKE"]
    checkpoint("STAGE3", status="AWAKE_LIMIT" if blocked else "COMPLETE", results=results,
               highest_k=k, next_k=next_k, stretch_authorized=stretch, awake_limited=blocked)


if __name__ == "__main__":
    commands = dict(intake=intake, toys=checks, replay=replay, freeze=freeze_panel,
                    build=lambda: compile_source(read(receipt("STAGE1_START"))["awake_deadline"]),
                    pilot=pilot, main=main_panel)
    commands[sys.argv[1]](*sys.argv[2:])
