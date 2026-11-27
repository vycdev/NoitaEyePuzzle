"""Verify, freeze, and run the joint stall branch on synthetic practice decks."""

from collections import Counter
from dataclasses import dataclass
from pathlib import Path
from random import Random
import subprocess
import sys
from time import sleep

from cd1917_intake import ROOT, awake, matched, pin, read
from cd1917_run import wire
from dw1923_run import brute, encode_toy, toy, verified
from ls1925_run import expanded, extra_toy, setup
from rs1931_run import check_toy, collect, result_row
from js1932_run import BUILD, NAME, OUT, PARENT, WORK, begin, deadline_for, record

BINARY = WORK / "js1932-v1"
SOURCE = WORK / "js1932-v1.cpp"
VERSION = "js1932-v1"
DETECTOR = 4
RUNGS = (7, 10, 13, 20)
DECKS = (NAME, "FB-360")


@dataclass
class Job:
    child: subprocess.Popen
    folder: Path
    puzzle: Path
    cap: int
    log: object

    def collect(self, deadline):
        try:
            if self.child.wait(timeout=max(1, deadline - awake() + 3)):
                raise RuntimeError(f"Native solver error: {self.folder / 'native.log'}")
            return collect(self.folder, self.puzzle, self.cap)
        finally:
            self.close()

    def close(self):
        if self.child.poll() is None:
            self.child.kill()
        self.child.wait()
        self.log.close()


def launch(label, puzzle, cap, deadline, *, joint, mode="first"):
    if awake() >= deadline:
        raise TimeoutError(label)
    folder = WORK / label
    folder.mkdir()
    keys, stats, clauses = (folder / f for f in ("keys.jsonl", "stats.json", "nogoods.jsonl"))
    args = [str(BINARY), mode, str(puzzle), str(keys), str(stats), str(cap), "0", str(deadline),
            str(folder / "unused.json"), str(clauses), "-1", "0", "0", "0", str(joint)]
    log = (folder / "native.log").open("x")
    try:
        child = subprocess.Popen(args, stdout=log, stderr=log)
    except BaseException:
        log.close()
        raise
    return Job(child, folder, puzzle, cap, log)


def toy_joint(rng, i):
    n = 4
    a = 3 if i % 2 else 4
    sites = rng.sample(range(n), a)
    reset = rng.sample(range(n), n)
    identity = list(range(n))
    moves = [identity, *[rng.sample(range(n), n) for _ in range(a - 1)]]
    words = [[*range(1, a), *rng.choices(range(a), k=5)], rng.choices(range(a), k=10)]
    cipher = encode_toy(reset, moves, sites, words)
    if i % 4 == 0:
        cipher[-1][-1] = (cipher[-1][-1] + 1) % n
    packet = dict(n=n, a=a, sites=sites, moves=[[0, identity]], ciphertext=cipher, crib=words)
    return packet, reset, [(1, identity), *[(-1, []) for _ in range(a - 1)]]


def checks():
    deadline = deadline_for(2)
    replay_path = verified(read(PARENT / "FREEZE.json")["cases"][NAME]["ladder"]["2"]["wire"])
    local = read(WORK / "stage0_k2" / "seal.json")
    result = launch("off_k2", replay_path, 15, deadline, joint=0).collect(deadline)
    seal, _, _ = result
    timing = ("awake_seconds", "solver_cpu_seconds", "search_cpu_seconds", "build_cpu_seconds", "cpu_samples_10ms")
    counters = sorted(set(local["native"]) - set(timing))
    assert all(local["native"][k] == seal["native"][k] for k in counters)
    assert all(local[key]["sha256"] == seal[key]["sha256"] for key in ("witnesses", "nogoods"))
    replay = result_row(result, setup(NAME, 2), seed=0)
    assert replay["grade"]["status"] == "READ"

    rng = Random(193201)
    cases, totals = [], Counter()
    for i in range(96):
        generator = toy if i < 40 else extra_toy if i < 56 else toy_joint
        packet, reset, policy = generator(rng, i)
        path = WORK / f"toy_{i:02d}.txt"
        wire(path, packet, reset, policy)
        expected, tables = brute(packet, reset, policy)
        num_keys = len(set(expanded(expected, packet["n"])))
        runs = []
        for joint in (1, 2):
            label = f"toy_{i:02d}_mode{joint}"
            output = launch(label, path, 12, deadline, joint=joint, mode="all").collect(deadline)
            clauses = check_toy(packet, reset, policy, expected, output, "all")
            native = output[0]["native"]
            details = native["joint"]
            active = bool(details["rows"])
            if active:
                totals[f"active_{joint}"] += 1
                totals[f"arity_{len(details['rows'])}"] += 1
                totals["keyless_with_joint"] += num_keys == 0
                totals["ambiguous_with_joint"] += num_keys > 1
            totals["clauses_audited"] += clauses
            totals["solver_cpu_seconds"] += native["solver_cpu_seconds"]
            runs.append(dict(joint=joint, keys=native["keys"], status=native["status"],
                             report=details, clauses_checked=clauses))
        totals.update({"decks": 1, "runs": 2, "complete_keys": num_keys, "candidate_tables": tables,
                       "keyless": num_keys == 0, "ambiguous": num_keys > 1})
        cases.append(dict(index=i, input=pin(path), complete_keys=num_keys, candidate_tables=tables, runs=runs))
    assert totals["active_2"] >= 40
    assert all(totals[k] for k in ("keyless", "ambiguous", "keyless_with_joint",
                                   "ambiguous_with_joint", "arity_1", "arity_2", "arity_3"))
    record("STAGE2", status="PASS", deterministic_counters=counters, off_replay=replay, toys=dict(totals),
           toy_cases=cases)


def project_files():
    return [ROOT / f"scripts/js1932_{name}" for name in
            ("run.py", "trace.py", "diagnose.py", "domains.cpp", "joint.inc", "build.py", "panel.py")]


def freeze():
    assert deadline_for(2) and read(OUT / "STAGE2.json")["status"] == "PASS"
    old = read(PARENT / "FREEZE.json")
    cases = old["cases"]
    for case in cases.values():
        for rung in case["ladder"].values():
            verified(rung["wire"])
            verified(rung["shuffle"])
        verified(case["shuffle_packet"])
    record("FREEZE", version=VERSION, seed=0, restarts=0, detector_threshold=DETECTOR,
           detector_rule="Four failed branches on the same farthest watched static constraint. Rewind once to the root and select up to three free rows in reverse trace order.",
           candidate_order="Increasing combined moved positions, then deterministic trace pattern and set order.",
           trace_pattern_limit=100000, search_mode="first",
           source=pin(SOURCE), binary=pin(BINARY), parent_source=old["source"], parent_binary=old["binary"],
           scripts=[pin(path) for path in project_files()], tests=pin(OUT / "STAGE2.json"),
           diagnosis=pin(OUT / "STALL.json"), build_command=["python scripts/js1932_build.py",
               " ".join([*BUILD, str(SOURCE.relative_to(ROOT)), "-o", str(BINARY.relative_to(ROOT))])],
           compiler=subprocess.check_output(["clang++", "--version"], text=True).splitlines()[0],
           gate="At least 98% characters and exact physical replay of all nine messages with a legal key.",
           pilot=dict(deck=NAME, k=4, solver_cpu_cap=300), ladder_cpus_per_case=1200,
           ladder=list(RUNGS), shuffle="Same cap, at each deck's highest read produced by js1932-v1.",
           lift="Hold every other row at its supplied policy. Search the unchanged static prefix for every candidate tuple. The stall-path masks only prefilter the tuple universe.",
           cases=cases)


def frozen():
    spec = read(OUT / "FREEZE.json")
    pushed = read(OUT / "FREEZE_PUSHED.json")
    assert pushed["freeze"] == pin(OUT / "FREEZE.json")
    subprocess.run(["git", "merge-base", "--is-ancestor", pushed["commit"], "origin/main"], check=True)
    for item in (spec["source"], spec["binary"], spec["tests"], spec["diagnosis"], *spec["scripts"]):
        verified(item)
    return spec


def admission(freeze_data, name, k, control):
    case = freeze_data["cases"][name]
    source = case["ladder"][str(k)]
    config = setup(name, k)
    if control:
        packet = read(verified(case["shuffle_packet"]))
        assert matched(config[0], packet) == case["shuffle_changed"]
        config = (packet, *config[1:])
    path = verified(source["shuffle" if control else "wire"])
    return config, path, source


def outcome(job, config, deadline, name, k, rung, control):
    output = job.collect(deadline)
    row = result_row(output, config, seed=0, control=control)
    native = output[0]["native"]
    return dict(deck=name, k=k, rows_free=rung["mutable_rows_free"], control=control, cpu_cap=job.cap,
                joint=native["joint"], **{"solver_awake_seconds" if k == "awake_seconds" else k: v
                                         for k, v in row.items()})


def pilot():
    freeze_data = frozen()
    deadline = begin(3, 1200)
    case = freeze_data["pilot"]
    name, k, cap = (case[x] for x in ("deck", "k", "solver_cpu_cap"))
    config, path, rung = admission(freeze_data, name, k, False)
    job = launch("pilot_FA_k4", path, cap, deadline, joint=1)
    result = outcome(job, config, deadline, name, k, rung, False)
    record("STAGE3", status="PASS" if result["grade"]["status"] == "READ" else "CLOSED", result=result)


def ladder():
    freeze_data = frozen()
    assert read(OUT / "STAGE3.json")["status"] == "PASS"
    deadline = begin(4, 10_800)
    cap = freeze_data["ladder_cpus_per_case"]
    best = {NAME: 4, "FB-360": None}
    arms = {name: list(freeze_data["ladder"]) for name in DECKS}
    results, jobs = [], {}
    try:
        while jobs or any(remaining for remaining in arms.values()):
            for name in DECKS:
                if name in jobs or not arms[name]:
                    continue
                k = arms[name].pop(0)
                control = k == "shuffle"
                k = best[name] if control else k
                label = f"ladder_{name}_k{k}" + ("_shuffle" if control else "")
                config, path, rung = admission(freeze_data, name, k, control)
                job = launch(label, path, cap, deadline, joint=1)
                jobs[name] = job, config, k, rung, control, label
            finished = [name for name, (job, *_) in jobs.items()
                        if job.child.poll() is not None]
            if not finished:
                sleep(min(5, max(0, deadline - awake() + 3)))
                if awake() > deadline + 3:
                    raise TimeoutError("Ladder awake limit reached")
                continue
            for name in finished:
                job, config, k, rung, control, label = jobs.pop(name)
                row = outcome(job, config, deadline, name, k, rung, control)
                record(label, **row)
                results.append(row)
                if control:
                    continue
                if row["grade"]["status"] == "READ":
                    best[name] = k
                if row["native_status"] == "CAPPED":
                    arms[name].clear()
                if not arms[name] and best[name] is not None:
                    arms[name].append("shuffle")
    finally:
        for job, *_ in jobs.values():
            job.close()
    record("STAGE4", status="COMPLETE", highest_reading_k=best, results=results)


if __name__ == "__main__":
    {"checks": checks, "freeze": freeze, "pilot": pilot, "ladder": ladder}[sys.argv[1]]()
