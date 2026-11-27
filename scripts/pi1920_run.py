"""Run and record the clamped W4 position-set experiment."""

from collections import Counter
from datetime import datetime, timezone
import json
import os
from pathlib import Path
from random import Random
from resource import RUSAGE_CHILDREN, getrusage
from shutil import disk_usage
import subprocess
import sys
from time import process_time, sleep

from cd1917_intake import audit, awake, encode, pin, read, support, write
from cd1917_run import brute, canonical, catalogue, wire

ROOT = Path(__file__).resolve().parents[1]
WORK = ROOT / "generated/posinfer_1920"
OUT = ROOT / "results/posinfer_1920_20261127"
PREVIOUS = ROOT / "results/clampdfs_1917_20261127"
INNER = ROOT / "generated/clampdfs_1917/cd1917_search"
OUTER = WORK / "pi1920_search"
START = "2026-11-27T11:23:15+00:00"
AWAKE_LIMIT = 12_600
CPU_LIMIT = 6_000
RANDOM = {"FA-480": 191701, "FA-360": 191702}
HOT = {7, 12, 18, 26}

os.environ["TMPDIR"] = str(WORK / "tmp")
os.environ["PYTHONPYCACHEPREFIX"] = str(WORK / "tmp")


def receipt(name):
    return OUT / f"pi1920_{name}.json"


def deadline():
    return read(receipt("START"))["awake_origin"] + AWAKE_LIMIT


def record(name, **fields):
    value = dict(utc=datetime.now(timezone.utc).isoformat(timespec="milliseconds"),
                 awake_seconds=round(awake() - deadline() + AWAKE_LIMIT, 3), **fields)
    path = receipt(name)
    assert not path.exists(), path
    write(path, value)
    print(name, value.get("status"), value["awake_seconds"], flush=True)
    return value


def begin(stage):
    assert deadline() - awake() > 60, f"Awake budget before {stage}"
    record(f"{stage}_START", status="RUNNING")


def previous():
    return read(PREVIOUS / "cd1917_STAGE0.json")


def load(name, field):
    spec = previous()["inputs"][name][field]
    return read(ROOT / spec["path"], spec)


def cpu():
    children = getrusage(RUSAGE_CHILDREN)
    return process_time() + children.ru_utime + children.ru_stime


def policy_free(packet):
    return [(-1, []) for _ in range(packet["a"])]


def paths(label, packet, reset, policy):
    folder = WORK / label
    folder.mkdir(exist_ok=True)
    data, keys, decision = (folder / name for name in ("puzzle.txt", "keys.jsonl", "search.json"))
    assert not keys.exists() and not decision.exists()
    wire(data, packet, reset, policy)
    return data, keys, decision


def inner_command(files, cap, end):
    data, keys, decision = files
    return [str(INNER), "first", str(data), str(keys), str(decision), str(cap), "0",
            str(end), str(data.with_name("pilot.json"))]


def run_process(command, log, timeout):
    with log.open("x") as stream:
        subprocess.run(command, cwd=ROOT, check=True, stdout=stream, stderr=stream, timeout=timeout)


def witnesses(path):
    return [json.loads(line) for line in path.read_text().splitlines()]


def intake():
    WORK.mkdir(exist_ok=True)
    (WORK / "tmp").mkdir(exist_ok=True)
    OUT.mkdir(exist_ok=True)
    start = awake() - (datetime.now(timezone.utc) - datetime.fromisoformat(START)).total_seconds()
    write(receipt("START"), dict(utc=START, awake_origin=start, awake_limit=AWAKE_LIMIT,
                                 cpu_limit=CPU_LIMIT, clock="CLOCK_UPTIME_RAW"))
    begin("STAGE0")
    started = cpu()
    freeze = read(PREVIOUS / "cd1917_FREEZE.json")
    assert freeze["engine_version"] == "cd1917-v1"
    assert all(pin(ROOT / spec["path"]) == spec for spec in (*freeze["sources"], freeze["binary"]))
    assert pin(PREVIOUS / "cd1917_STAGE0.json") == freeze["intake"]
    inputs = previous()["inputs"]
    assert all(pin(ROOT / spec["path"]) == spec for roles in inputs.values()
               for role, spec in roles.items() if role in {"packet", "mask", "truth"})
    packet, truth = load("FA-480", "packet"), load("FA-480", "truth")
    reset = truth["q"]
    evidence = {}
    for label, deck, policy, expected in (
            ("intake-P", reset, [(0, support(row)) for row in truth["T"]], "KEY"),
            ("intake-random", Random(RANDOM["FA-480"]).sample(range(packet["n"]), packet["n"]),
             policy_free(packet), "KEYLESS")):
        files = paths(label, packet, deck, policy)
        run_process(inner_command(files, 1, deadline() - 30), files[0].with_name("native.log"), 10)
        result = read(files[2])
        record(label + "_DECISION", status=result["status"], engine=result,
               input=pin(files[0]), witness=pin(files[1]))
        assert result["status"] == expected and result["solver_cpu_seconds"] < 1
        assert result["awake_seconds"] < 1
        if expected == "KEY":
            key, = witnesses(files[1])
            assert key["plaintext"] == truth["plaintext"] and key["q"] == truth["q"]
            assert list(map(support, key["T"])) == list(map(support, truth["T"]))
            result["verification"] = audit(packet, key)
        evidence[label] = result
    free = disk_usage(ROOT).free
    assert free > 1 << 30
    record("STAGE0", status="PASS", frozen_sources=freeze["sources"], frozen_binary=freeze["binary"],
           free_bytes=free, inputs=inputs, replays=evidence, cpu_seconds=cpu() - started)


def diagnostic():
    begin("STAGE1")
    started, ended = cpu(), min(awake() + 900, deadline() - 60)
    packet, truth = load("FA-480", "packet"), load("FA-480", "truth")
    freq = Counter(x for line in packet["crib"] for x in line if x is not None)
    # Row 0 is already fixed in every arm. Counts refer to additional rows.
    rank = sorted(range(1, packet["a"]), key=lambda x: (-freq[x], x))
    orders = {
        "frequency": rank,
        "hot-free": [x for x in rank if x not in HOT],
        "hot-given": sorted(rank, key=lambda x: x not in HOT),
    }
    cases = [(f"diagnostic-{k}-{name}", sorted(order[:k]))
             for k in (20, 13, 6) for name, order in orders.items()]
    results = []
    active = []
    try:
        while cases or active:
            while cases and len(active) < 2 and awake() < ended - 1:
                label, supplied = cases.pop(0)
                policy = policy_free(packet)
                for x in supplied:
                    policy[x] = (0, support(truth["T"][x]))
                files = paths(label, packet, truth["q"], policy)
                cmd = inner_command(files, 120, ended)
                with files[0].with_name("native.log").open("x") as log:
                    child = subprocess.Popen(cmd, cwd=ROOT, stdout=log, stderr=log)
                active.append((child, label, supplied, files))
            for item in active[:]:
                child, label, supplied, files = item
                outcome = child.poll()
                if outcome is None:
                    continue
                active.remove(item)
                assert outcome == 0, label
                result = read(files[2])
                decision = record(label + "_DECISION", status=result["status"],
                                  engine=result, supplied_rows=supplied, witness=pin(files[1]))
                for key in witnesses(files[1]):
                    audit(packet, key)
                results.append(dict(case=label, rows=supplied, status=decision["status"],
                                    cpu_seconds=result["solver_cpu_seconds"], nodes=result["nodes"],
                                    anchored=result["max_static_routes_matched"], reads=result["max_reads"]))
            if awake() >= ended + 2 or (not active and awake() >= ended - 1):
                break
            if active:
                sleep(0.2)
    finally:
        interrupted = [label for _, label, _, _ in active]
        for child, _, _, _ in active:
            if child.poll() is None:
                child.terminate()
            child.wait(timeout=5)
    record("STAGE1", status="COMPLETE" if not (cases or interrupted) else "TIME_LIMIT",
           cap_cpu_seconds=120, awake_cap_seconds=900, cpu_seconds=cpu() - started,
           cases=sorted(results, key=lambda c: c["case"]), interrupted=interrupted,
           unstarted=[label for label, _ in cases], supplied_frequency=dict(freq))


SOURCES = [ROOT / f"scripts/pi1920_{name}" for name in ("adapt.py", "search.cpp", "run.py")]
BUILD = ["clang++", "-std=c++20", "-O3", "-Wall", "-Wextra", "-Werror", "-I",
         "generated/posinfer_1920", "scripts/pi1920_search.cpp", "-o", "generated/posinfer_1920/pi1920_search"]


def build():
    subprocess.run([sys.executable, str(SOURCES[0])], cwd=ROOT, check=True, timeout=30)
    subprocess.run(BUILD, cwd=ROOT, check=True, timeout=60)


def outer_command(files, cap, *, pilot=0, mode="first", supports=None):
    data, keys, decision = files
    return [str(OUTER), mode, str(data), str(keys), str(decision), str(cap), str(pilot),
            str(deadline() - 45), str(data.with_name("pilot.json")), str(supports or "-")]


def outer(label, packet, reset, policy, cap, *, pilot=0, every=False):
    files = paths(label, packet, reset, policy)
    command = outer_command(files, cap, pilot=pilot, mode="all" if every else "first")
    run_process(command, files[0].with_name("native.log"), max(5, deadline() - awake() - 30))
    return files, read(files[2])


def toy_suite():
    rng = Random(192003)
    results = []
    for index in range(36):
        n, a = 6 + index % 7, 3
        reset, sites = rng.sample(range(n), n), rng.sample(range(n), a)
        identity = tuple(range(n))
        legal = list(catalogue(n))
        rows = [identity, rng.choice(legal), rng.choice(legal)]
        words = [[rng.randrange(a) for _ in range(4 + index % 5)] for _ in range(2)]
        if index % 4 == 0:
            words[1][:2] = words[0][:2]
        delayed = index == 0
        if delayed:
            sites, reset = [0, 2, 4], list(range(n))
            rows = [identity, (0, 4, 2, 3, 1, 5), identity]
            words = [[1, 0, 0]]
            plain = encode(sites, reset, [identity] * a, words)[0]
            moved = encode(sites, reset, rows, words)[0]
            assert moved[:2] == plain[:2] and moved[2] != plain[2]
        ciphertext = encode(sites, reset, rows, words)
        crib = [[x if rng.random() < 0.72 else None for x in line] for line in words]
        if delayed:
            crib[0][1] = None
        if index % 9 == 8:
            crib[0][0] = words[0][0]
            ciphertext[0][0] = (ciphertext[0][0] + 1) % n
        if index % 11 == 10:
            crib[0][-1] = words[0][-1]
            ciphertext[0][-1] = (ciphertext[0][-1] + 1) % n
        packet = dict(n=n, a=a, sites=sites, crib=crib, ciphertext=ciphertext,
                      moves=[[0, list(identity)]])
        free_pair = n <= 8 and index % 3 == 0 and not delayed
        policy = [(-1, []), (-1, []), (-1, []) if free_pair else (1, list(rows[2]))]
        menus = [[identity], legal, legal if free_pair else [rows[2]]]
        want = brute(packet, reset, menus)
        label = f"toy-{index:02}"
        files, result = outer(label, packet, reset, policy, 20, every=True)
        returned = witnesses(files[1])
        got = {canonical(key["T"], key["plaintext"]) for key in returned}
        assert result["status"] == ("ENUMERATED" if want else "KEYLESS"), (index, result)
        assert got == want and len(got) == len(returned) == result["keys"], (
            index, len(got), len(want), want - got, got - want)
        for key in returned:
            audit(packet, key)
        results.append(dict(id=index, cards=n, delayed_effect=delayed,
                            unknown=sum(x is None for line in crib for x in line),
                            legal_tuples=len(menus[1]) * len(menus[2]), **result))
    assert sum(r["status"] == "KEYLESS" for r in results) >= 4
    assert any(r["unknown"] and r["keys"] for r in results)
    assert any(r["inner_keyless"] and not r["inference_keyless"] for r in results)
    return results


def injected_checks():
    packet, truth = load("FA-480", "packet"), load("FA-480", "truth")
    reset = truth["q"]
    supports = list(map(support, truth["T"]))
    policy = [(0, row) for row in supports]
    files, found = outer("injected-true", packet, reset, policy, 3)
    assert found["status"] == "KEY"
    record("injected_true_DECISION", status=found["status"], engine=found,
           witness=pin(files[1]))
    key, = witnesses(files[1])
    original = WORK / "intake-P/keys.jsonl"
    assert key == witnesses(original)[0]
    verification = audit(packet, key)

    # Freeze a single legal wrong set, identified by a short route.
    # The empty set changes just one row's support and admits an identity permutation.
    wrong_row = 26
    assert supports[wrong_row]
    wrong = policy.copy()
    wrong[wrong_row] = (0, [])
    negative_files, negative = outer("injected-wrong", packet, reset, wrong, 3)
    record("injected_wrong_DECISION", status=negative["status"], engine=negative,
           witness=pin(negative_files[1]), changed_row=wrong_row, supplied_set=[])
    assert negative["status"] == "KEYLESS"
    return dict(positive=found | {"verification": verification, "matches_frozen_P_witness": True},
                negative=negative | {"row": wrong_row, "wrong_set": []})


def diagnostic_grade():
    packet, truth = load("FA-480", "packet"), load("FA-480", "truth")
    results = []
    for case in read(receipt("STAGE1"))["cases"]:
        records = witnesses(WORK / case["case"] / "keys.jsonl")
        correct = None
        if records:
            key, = records
            audit(packet, key)
            correct = sum(x == y for guess, expect in zip(key["plaintext"], truth["plaintext"], strict=True)
                          for x, y in zip(guess, expect, strict=True))
        results.append(case | {"correct": correct})
    return results


def checks():
    started = cpu()
    build()
    toys = toy_suite()
    injected = injected_checks()
    record("STAGE2", status="PASS", toys=toys, injected=injected, diagnostics=diagnostic_grade(),
           cpu_seconds=cpu() - started, binary=pin(OUTER),
           instrumented_inner=pin(WORK / "pi1920_inner.inc"))


def freeze():
    assert read(receipt("STAGE2"))["status"] == "PASS"
    record("FREEZE", status="FROZEN", version="pi1920-v1", workers=1,
           source=list(map(pin, SOURCES)), build=BUILD, binary=pin(OUTER),
           inner_source=pin(ROOT / "scripts/cd1917_search.cpp"),
           instrumented_inner=pin(WORK / "pi1920_inner.inc"), checks=pin(receipt("STAGE2")),
           intake=pin(receipt("STAGE0")), diagnostic=pin(receipt("STAGE1")),
           model="Clamped starting permutation and supplied readers. Read, advance by one, then apply each letter's shared permutation with support at most four. Row 0 fixed to identity.",
           routes="At most six known row applications from reset or an earlier known read of the same card. Also adjacent known unequal glyphs forbid a pull, and a pair of unequal cards within a known window at the same normalized slot requires a touch.",
           candidates="All supports of size 0, 2, 3 or 4 admitting a derangement in the tightened arc domains, all unary touch clauses and all projected route layers. Tighten iteratively by forced source/destination and W4 support. All branching rows ordered by candidate count, then supplied letter frequency and row index. Supports ordered by descending sum of touch-position weights, ties by width then slot order.",
           inner="Digest-pinned cd1917-v1 search and row semantics. The generated adapter adds node stopping, trace row hints and receipt access. Each partial call has 4096 arc trials, each initial leaf call 16384; capped prefixes descend and capped leaves are retried with doubling budgets. Exhaustive inner refutation is required to drop assumptions from a core, proposed by the trace then by dropping the latest remaining assignment. Short route contradictions use their decided rows as a core.",
           pilot="FA-480 plant from the same process at 60 CPU s. Project exhaustion at the first non-singleton support row from closed subtrees per CPU second, using one as denominator if none closed. Stop above 12000 projected CPU s. This projects coverage, without predicting the time to the first key.",
           case_cpu_seconds=1200, plant480_pilot_cpu_seconds=60,
           total_cpu_seconds=CPU_LIMIT, total_awake_seconds=AWAKE_LIMIT, random_seeds=RANDOM,
           gate="First legal native witness sealed before evaluation. Plant needs at least 1007/1027 letters and exact replay of all nine under its legal key, certifying every residual. Stage 3 runs both controls even on a cap. Stage 4 opens only on the FA-480 plant read and a proved-keyless random reset. The shuffle with the same clamped deck uses the identical search and case cap. A found control key is reported and checked for readable text. 360 cases share settings and caps, without pilot.",
           cap="Caps stay unresolved. The remaining global CPU/awake budget overrides per-case windows.",
           inputs=previous()["inputs"], tracked="Fewest supplied letters with three reads out of four remains unestablished unless a rung has four eligible planted cases and three reads. Starting-deck supplied feasibility only.")


def prove_push():
    head = subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=ROOT, text=True).strip()
    upstream = subprocess.check_output(["git", "rev-parse", "origin/main"], cwd=ROOT, text=True).strip()
    subprocess.run(["git", "merge-base", "--is-ancestor", head, upstream], cwd=ROOT, check=True)
    expected = read(receipt("FREEZE"))
    for spec in [*expected["source"], expected["inner_source"], expected["binary"],
                 expected["instrumented_inner"], expected["intake"], expected["diagnostic"], expected["checks"]]:
        assert pin(ROOT / spec["path"]) == spec
    for path in [*SOURCES, receipt("FREEZE")]:
        subprocess.run(["git", "diff", "--exit-code", head, "--", str(path)], cwd=ROOT, check=True)
    record("FREEZE_PUSHED", status="CONFIRMED", commit=head, origin_main=upstream)


def score(deck, packet, files, control):
    returned = witnesses(files[1])
    if not returned:
        return {}
    key, = returned
    verified = audit(packet, key)
    proof = dict(verification=verified, sparse_arcs=[
        [[p, move[p]] for p in support(move)] for move in key["T"]],
        starting_slots_consulted=read(files[2])["starting_slots_consulted"])
    if control:
        return {"status": "CONTROL_KEY", **proof}
    truth = load(deck, "truth")
    differences = [[body, i] for body, (guess, expect) in enumerate(
        zip(key["plaintext"], truth["plaintext"], strict=True))
        for i, pair in enumerate(zip(guess, expect, strict=True)) if pair[0] != pair[1]]
    correct = verified["letters"] - len(differences)
    return dict(status="READ" if correct >= 1007 else "LEGAL_KEY_BELOW_THRESHOLD",
                correct=correct, certified_equivalent_differences=differences, **proof)


def decide(label, deck, control, cap, pilot, used):
    begin(label)
    packet = load(f"{deck}-shuffle" if control == "shuffle" else deck, "packet")
    if control == "random":
        reset = Random(RANDOM[deck]).sample(range(packet["n"]), packet["n"])
    else:
        reset = load(deck, "truth")["q"]
    available = CPU_LIMIT - used() - 8
    budget = min(cap, available)
    if budget <= 0:
        return record(label + "_DECISION", status="GLOBAL_CPU_LIMIT", deck=deck, control=control)
    files, engine = outer(label, packet, reset, policy_free(packet), budget, pilot=pilot)
    snapshot_path = files[0].with_name("pilot.json")
    if pilot:
        record(label + "_PILOT", status="PROJECTED" if snapshot_path.exists() else "ENDED_BEFORE_PILOT",
               projection=read(snapshot_path) if snapshot_path.exists() else None)
    record(label + "_DECISION", status=engine["status"], deck=deck, control=control,
           engine=engine, input=pin(files[0]), witness=pin(files[1]), cap_cpu_seconds=budget)
    grade = score(deck, packet, files, control)
    result = grade.pop("status", engine["status"])
    return record(label + "_GRADE", status=result, deck=deck, control=control or None,
                  solver_cpu_seconds=engine["solver_cpu_seconds"], **grade)


def survival_audit(deck):
    decision = receipt(f"plant_{deck}_DECISION")
    assert decision.is_file() and receipt(f"plant_{deck}_GRADE").is_file()
    original = read(decision)
    data = ROOT / original["input"]["path"]
    assert pin(data) == original["input"]
    folder = WORK / f"audit_{deck}"
    folder.mkdir()
    keys, summary, support_path = (folder / x for x in ("survival.json", "prep.json", "supports.txt"))
    truth = load(deck, "truth")
    supports = list(map(support, truth["T"]))
    support_path.write_text("".join(" ".join(map(str, [len(row), *row])) + "\n" for row in supports))
    files = data, keys, summary
    run_process(outer_command(files, 30, mode="audit", supports=support_path), folder / "native.log", 100)
    model = read(summary)
    rows = read(keys)["rows"]
    assert model["candidate_counts"] == original["engine"]["candidate_counts"]
    assert model["stop_reason"] == "finished"
    return dict(deck=deck, rows=rows, checked=len(rows), survived=sum(r["survived"] for r in rows),
                cpu_seconds=model["solver_cpu_seconds"], decision=pin(decision))


def ladder():
    assert read(receipt("FREEZE_PUSHED"))["status"] == "CONFIRMED"
    frozen = read(receipt("FREEZE"))
    for spec in [*frozen["source"], frozen["inner_source"], frozen["binary"], frozen["instrumented_inner"]]:
        assert pin(ROOT / spec["path"]) == spec
    initial_cpu = sum(read(receipt(stage))["cpu_seconds"] for stage in ("STAGE0", "STAGE1", "STAGE2"))

    def used():
        return initial_cpu + cpu()

    begin("STAGE3")
    seed_deck = "FA-480"
    stage3 = [decide(f"plant_{seed_deck}", seed_deck, "", 1260, 60, used)]
    for control in ("random", "shuffle"):
        stage3.append(decide(f"{control}_{seed_deck}", seed_deck, control, 1200, 0, used))
    passes = stage3[0]["status"] == "READ" and stage3[1]["status"] == "KEYLESS"
    record("STAGE3", status="GATE_PASS" if passes else "GATE_CLOSED", cases=stage3, total_cpu_seconds=used())
    plant_names = [seed_deck]
    begin("STAGE4")
    stage4 = []
    if passes:
        for deck, control in [("FA-360", ""), ("FB-360", ""), ("FA-360", "shuffle"), ("FA-360", "random")]:
            label = f"{control or 'plant'}_{deck}"
            case = decide(label, deck, control, 1200, 0, used)
            stage4.append(case)
            if not control and case["status"] != "GLOBAL_CPU_LIMIT":
                plant_names.append(deck)
    record("STAGE4", status="OPENED" if passes else "GATE_CLOSED", cases=stage4,
           planned=["FA-360", "FB-360", "FA-360 shuffle", "FA-360 random deck"], total_cpu_seconds=used())
    begin("STAGE5")
    audits = [survival_audit(deck) for deck in plant_names]
    sound = all(run["checked"] == run["survived"] for run in audits)
    record("STAGE5", status="PASS" if sound else "SOUNDNESS_BUG", audits=audits,
           scope="All executed planted decks. Shuffled glyphs and wrong decks have no corresponding planted key.",
           total_cpu_seconds=used())
    record("TRACKED", status="UNESTABLISHED", owner_gate_credit=0,
           metric="Fewest known letters with 3 of 4 solved plants under a supplied starting deck.",
           opened_controls_and_plants=stage3 + stage4, total_cpu_seconds=used())


if __name__ == "__main__":
    for action in sys.argv[1:]:
        globals()[action]()
