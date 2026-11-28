"""Stage, freeze and audit two-armed Separator16 practice-puzzle runs."""
from collections import Counter
from importlib.metadata import version
import json
import signal
import subprocess
import sys

from bi1954_run import compile_native
from cd1917_intake import encode
from fm1577_common import decrypt
from ft1578_runtime import ROOT, awake, environment, interruptible, pin, read, utc, verify, write
from jl1966_cases import pattern, rotate, score
from ra1941_practice import wire
from sr1980_guesses import DEPTHS, SEED, SUPPORT, masks, schedule_set
from sr1980_model import LOOKAHEAD, ORDINARY, WARM_CPU
from sr1980_toys import admissible, validate
import mf1956_run as guard

OUT = ROOT / "results/spacerefute_1980_20261128"
WORK = OUT / "generated"
JOIN = ROOT / "results/joinlow_1966_20261128"
PARENT = "results/movefree_1956_20261127"
LANE1 = ROOT.with_name("NoitaEyePuzzle")
TAGS = ("EN1", "FI1")
KINDS = ("plant", "W4", "shuffle")
LAUNCHER = WORK / "sr1980_limit"
CEILING = WORK / "cc1976-v1"
BUDGET = 120


def clock():
    start = read(OUT / "START.json")
    return dict(utc=utc(), awake_seconds=round(awake() - start["start_awake"], 3))


def mark(label, **data):
    receipt = dict(**clock(), **data)
    write(OUT / f"{label}.json", receipt)
    print(label, receipt.get("status"), receipt["awake_seconds"], flush=True)
    return receipt


def stage(label):
    end = read(OUT / "START.json")["start_awake"] + 10800 - 150
    if awake() >= end:
        raise TimeoutError(f"Awake budget exhausted before {label}")
    guard.free_disk()
    mark(f"{label}_START", status="RUNNING", stage_deadline_awake=end)
    return end


def launch(argv, log, deadline, cap):
    if awake() >= deadline:
        raise TimeoutError("Awake budget exhausted at worker dispatch")
    with log.open("wb") as stream:
        child = subprocess.Popen(argv, cwd=ROOT, stdout=stream, stderr=subprocess.STDOUT)
    return dict(process=child, utc=utc(), start=awake(), peak=0, threads=0, stdout=log, cpu_outer=cap)


def join_job(path, cap):
    return [str(LAUNCHER), str(5 << 30), str(cap), sys.executable, "-B",
            str(ROOT / "scripts/sr1980_worker.py"), str(path)]


def prepare(folder, body, clues, arm, cap, end, move=None, pattern_mode=False):
    folder.mkdir(parents=True, exist_ok=True)
    case = dict(body)
    path = folder / "input.json"
    if arm == "withheld":
        if pattern_mode:
            case["pattern"] = clues
        else:
            # The numeric zero is a rotation gauge, shared by all withheld packets.
            case = dict(body, prefixes=clues, spaces_only=True, space_site=0)
        argv = join_job(path, cap)
    else:
        count = body["reader_count"]
        case = dict(n=body["n"], width=body["width"], a=count, ciphertext=body["ciphertext"],
                    separator_row=move,
                    crib=[pre + [None] * (len(row) - len(pre))
                          for row, pre in zip(body["ciphertext"], clues, strict=True)])
        wire_path = folder / "input.txt"
        wire(wire_path, case, [[0] * count] * (count + 1)**2)
        argv = [str(CEILING), str(wire_path), str(folder / "keys.jsonl"), str(folder / "status.json"),
                str(folder / "progress.jsonl"), str(cap), repr(end), "1"]
    write(path, case)
    return path, argv


def validate_key(body, clues, key, *, binary=True, expected_move=None):
    sites, q, move, plain = (key[name] for name in ("sites", "q", "separator_row", "plaintext"))
    n, count = body["n"], body["reader_count"]
    assert len(sites) == len(set(sites)) == count and all(0 <= p < n for p in sites)
    assert sorted(q) == sorted(move) == list(range(n))
    assert sum(d != s for d, s in enumerate(move)) == body["width"]
    if expected_move is not None:
        assert move == expected_move
    if binary:
        assert admissible(plain, clues, count - 1)
    else:
        assert all(row[:len(pre)] == pre for row, pre in zip(plain, clues, strict=True))
    moves = [list(range(n))] * (count - 1) + [move]
    assert encode(sites, q, moves, plain) == body["ciphertext"]
    assert decrypt(body["ciphertext"], q, moves, sites) == plain
    return len(plain)


def compiled():
    subprocess.run(["clang", "-O2", str(ROOT / "scripts/jl1966_limit.c"), "-o", str(LAUNCHER)],
                   check=True, timeout=60)
    source = ROOT / "scripts/cc1976_v1.cpp"
    legacy_freeze = read(ROOT / "results/cribcontent_1976_20261128/FREEZE.json")
    verify(next(spec for spec in legacy_freeze["files"] if spec["path"].endswith(source.name)), source)
    compile_native(source, CEILING)


def practice():
    source = read(JOIN / "PRACTICE_PACKETS.json")
    parent = read(ROOT / PARENT / "STAGE0.json")
    values = {}
    for tag in TAGS:
        expected = parent["plants"][tag]["answer"]
        answer_file = LANE1 / expected["path"]
        verify(expected, answer_file)
        answer = read(answer_file)
        assert answer is not None, answer_file
        entries = {kind: source["bodies"][f"{tag}/{kind}"] for kind in KINDS}
        body, plain = entries["plant"], answer["plaintext"]
        space = body["reader_count"] - 1
        assert pattern([line[:36] for line in plain], space)[0] == source["patterns"][f"36/{tag}/plant"]
        validate_key(body, [line[:36] for line in plain], answer, binary=False)
        values[tag] = dict(bodies=entries, answer=answer, answer_pin=pin(answer_file),
                           pattern=source["patterns"][f"36/{tag}/plant"])
    return values


def clues_from_masks(bits, k, space):
    return [[space if mask & (1 << j) else ORDINARY for j in range(k)] for mask in bits]


def batch(jobs, end):
    guard.launch = launch
    return guard.run_batch([(tag, argv, path.with_name("worker.log"), cap)
                            for tag, (path, argv, cap) in jobs.items()], end)


def disposition(path, process, arm):
    native = arm == "supplied"
    status = read(path.with_name("status.json")) or {}
    key_file = path.with_name("keys.jsonl" if native else "witness.json")
    if native and key_file.is_file():
        with key_file.open() as stream:
            first = stream.readline()
        key = json.loads(first) if first else None
    else:
        key = read(key_file)
    result = process.get("watchdog")
    if not result:
        code = process["returncode"]
        if code in (-signal.SIGPROF, -signal.SIGXCPU) or (
            code == -signal.SIGKILL and process["process_cpu_seconds"] >= process["preexec_cpu_ceiling"]
        ):
            result = "CAPPED"
        elif code:
            result = "ERROR"
        elif status.get("status") == "KEYLESS" and (not native or status["exhausted"]):
            result = "KEYLESS"
        elif status.get("status") in {"KEY", "KEY_LIMIT", "EXHAUSTED_WITH_KEYS"} and key:
            result = "KEY"
        elif status.get("status") == "CAPPED":
            result = "CAPPED"
        else:
            result = "ERROR"
    assert result != "KEYLESS" or key is None
    if native:
        status = {key: status[key] for key in (
            "status", "cap_reason", "cpu_seconds", "exhausted", "nodes", "mechanical_keys",
            "profile_cpu", "unresolved_space_sites", "glyph_passes", "first_key_cpu_seconds"
        ) if key in status}
    return dict(status=result, process=process, input=pin(path), progress=status,
                witness=pin(key_file) if key else None), key


def stage0():
    end = stage("STAGE0")
    toys = validate()
    assert Counter(min(2, row["exact_canonical_keys"]) for row in toys) == {0: 8, 1: 8, 2: 8}
    mark("TOYS", status="PASS", cases=toys)
    compiled()
    pilots = practice()
    jobs, true_clues = {}, {}
    for tag, pilot in pilots.items():
        body = pilot["bodies"]["plant"]
        space = body["reader_count"] - 1
        for k in (12, 9):
            name = f"{tag}-true-K{k}"
            opening = clues_from_masks(masks(pilot["answer"]["plaintext"], space, k), k, space)
            anchored = rotate(pilot["answer"], pilot["answer"]["sites"][-1], name_order=range(space))
            assert anchored["sites"][-1] == 0 and validate_key(body, opening, anchored) == 9
            true_clues[name] = opening
        for name, opening, cap, use_pattern in (
            (f"{tag}-pattern36", pilot["pattern"], 240, True),
            (f"{tag}-true-K12", true_clues[f"{tag}-true-K12"], BUDGET, False),
            (f"{tag}-true-K9", true_clues[f"{tag}-true-K9"], BUDGET, False),
        ):
            jobs[name] = (*prepare(WORK / "intake" / name, body, opening, "withheld", cap, end,
                                   pattern_mode=use_pattern), cap)
    processes = batch(jobs, end)
    rows = {}
    for name, (path, _, _) in jobs.items():
        tag = name.split("-")[0]
        pilot = pilots[tag]
        body = pilot["bodies"]["plant"]
        row, key = disposition(path, processes[name], "withheld")
        if name.endswith("pattern36"):
            assert row["status"] == "KEY", (name, row)
            validate_key(body, pilot["pattern"], key, binary=False)
            write(path.with_name("graded-witness.json"), [key])
            grade = dict(input=pin(path), witnesses=pin(path.with_name("graded-witness.json")),
                         witness_count=1)
            score(grade, tag, LANE1 / PARENT / "generated")
            assert grade["read"] and grade["correct_characters"] == grade["total_characters"] == 1027
            row["exact_read"] = dict(correct=grade["correct_characters"], total=grade["total_characters"],
                                     beyond_crib_correct=grade["beyond_crib_correct_characters"],
                                     messages_reencrypted=9)
        else:
            assert row["status"] in {"KEY", "CAPPED"}, (name, row)
            row["planted_key_replay"] = 9
            if key:
                validate_key(body, true_clues[name], key)
        rows[name] = row
    mark("STAGE0", status="PASS", toys=24, cases=rows,
         practice_packet=pin(JOIN / "PRACTICE_PACKETS.json"),
         practice_answers={tag: p["answer_pin"] for tag, p in pilots.items()},
         binaries=[pin(LAUNCHER), pin(CEILING)])


ARMS = ("withheld", "supplied")
OUTCOMES = {"KEY", "KEYLESS", "CAPPED"}


def stage1():
    assert read(OUT / "STAGE0.json")["status"] == "PASS"
    end = stage("STAGE1")
    pilots = practice()
    schedules = [schedule_set(tag, pilots[tag], k, end) for k in DEPTHS for tag in TAGS]
    mark("GUESS_SETS", status="FROZEN", cases=schedules)
    source_names = (
        "sr1980_run.py", "sr1980_worker.py", "sr1980_model.py", "sr1980_toys.py",
        "sr1980_guesses.py", "cc1976_v1.cpp", "os1967_filter.py", "jl1966_model.py",
        "jl1966_cases.py", "jl1966_limit.c", "sh1723_limit.c",
        "mf1956_model.py", "jc1962_model.py", "cm1959_model.py", "mf1956_run.py",
        "ft1578_runtime.py", "ra1941_practice.py",
    )
    mark(
        "FREEZE", status="FROZEN",
        inputs=[pin(JOIN / "PRACTICE_PACKETS.json"), pin(ROOT / PARENT / "STAGE0.json"),
                pin(OUT / "GUESS_SETS.json"),
                *[pilot["answer_pin"] for pilot in pilots.values()]],
        sources=[pin(ROOT / "scripts" / name) for name in source_names],
        binaries=[pin(LAUNCHER), pin(CEILING)],
        environment=dict(python=sys.version, python_sat=version("python-sat"), backend="cadical195",
                         compiler=subprocess.check_output(["clang++", "--version"], text=True,
                                                          timeout=20).splitlines()[0],
                         repo_head=subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=ROOT,
                                                           text=True, timeout=20).strip()),
        filter=dict(step=1967, word_lengths=[1, 12], support=SUPPORT, random_seed=SEED,
                    near="5 each at one and two moves of distinct shared tree cells, when available",
                    random="10 uniform without replacement outside the complete near pool",
                    true="Always add planted masks; legacy EN1 begins with a space outside the word prior."),
        controls=dict(decks=["W4", "shuffle"], schedules="All 21 unchanged guesses on each matched body",
                      supplied_move="The matching Separator16 pilot move in both controls."),
        solver=dict(withheld="jc1980-v1, space-zero rotation gauge; no key supplied",
                    supplied="cc1976-v1, original pilot move; all ranks zero; stop at first legal key",
                    reader_geometry=dict(withheld="Distinct sites, as in jc1966-v2",
                                         supplied="Distinct and cyclically nonadjacent sites, as in cc1976-v1"),
                    cpu_seconds=BUDGET, workers=2, incremental_lookahead=LOOKAHEAD, warm_cpu=WARM_CPU),
        order=dict(depths=DEPTHS, within_depth=["plant", "W4 and shuffle"]),
        stage2_pass=("At both depths and on each deck, at least 10/20 wrong plant guesses "
                     "proved keyless with move withheld; no true guess refuted; all paired controls "
                     "proved keyless in both arms."),
        stage2_stop=("If fewer than 10 of the 40 K12 wrong moves-withheld guesses are proved keyless, "
                     "close K9 after recording the completed K12 arms and controls."),
        stage3="Only after a pass. Four new plants, two per language, frozen cap and candidate plan.")
    mark("STAGE1", status="PASS", guess_counts=[dict(tag=p["tag"], depth=p["depth"],
         near=10, random=10, true=1, true_admitted=p["true_admitted"]) for p in schedules])


def verify_freeze():
    frozen = read(OUT / "FREEZE.json")
    for group in ("sources", "inputs", "binaries"):
        for spec in frozen[group]:
            verify(spec)
    return frozen


def summarize(rows):
    outcomes = Counter(row["status"] for row in rows)
    times = sorted(row["process"]["process_cpu_seconds"] for row in rows
                   if row["status"] == "KEYLESS")
    cpu = sum(row["process"].get("process_cpu_seconds", 0) for row in rows)
    metrics, horizon, stats = Counter(), Counter(), Counter()
    for row in rows:
        progress = row["progress"]
        metrics.update(progress.get("profile", progress.get("profile_cpu", {})))
        if "active_horizon" in progress.get("shape", {}):
            horizon[progress["shape"]["active_horizon"]] += 1
        stats.update(progress.get("solver", {}))
    for key in ("rejected_relaxations", "lazy_cuts"):
        if key in metrics:
            stats[key] = metrics.pop(key)
    return dict(cases=len(rows), outcomes=dict(outcomes), cpu_seconds=round(cpu, 6),
                median_proof_cpu_seconds=(times[(len(times) - 1)//2] + times[len(times)//2])/2
                if times else None, p90_proof_cpu_seconds=times[(9*len(times)+9)//10-1]
                if times else None, cpu_seconds_per_proof_with_caps=cpu / len(times) if times else None,
                proofs_per_cpu_hour=len(times)*3600 / cpu if cpu else None,
                sampled_cpu_split={key: round(value, 6) for key, value in metrics.items()},
                remaining_cpu_seconds=round(cpu - sum(metrics.values()), 6),
                last_horizons=dict(horizon), solver_counts=dict(stats))


def blocks(jobs, end, label, grade):
    rows = {}
    keys = list(jobs)
    for block in range(0, len(keys), 8):
        if awake() >= end:
            break
        selected = keys[block:block + 8]
        specs = {key: jobs[key] for key in selected}
        observed = {}
        pending = {}
        for key, job in specs.items():
            path = job[0].with_name("case-receipt.json")
            cached = read(path)
            if cached is not None:
                verify(cached["input"], job[0])
                observed[key] = cached
            else:
                pending[key] = job
        completed = batch(pending, end) if pending else {}
        for key in selected:
            if key not in observed:
                row = grade(key, pending[key][0], completed[key])
                write(pending[key][0].with_name("case-receipt.json"), row)
                observed[key] = row
            rows[key] = observed[key]
        mark(label, status="IN_PROGRESS", planned=len(jobs), finished=len(rows), cases=rows)
    complete = len(rows) == len(jobs) and all(row["status"] in OUTCOMES for row in rows.values())
    mark(label, status="COMPLETE" if complete else "INCOMPLETE",
         planned=len(jobs), finished=len(rows), cases=rows)
    return rows, complete


def run_depth(k, stage_name, pilots, plans, end, kinds):
    jobs, descriptions = {}, {}
    for i in range(21):
        for kind in kinds:
            for arm in ARMS:
                for tag, pilot in pilots.items():
                    plan = plans[tag]["guesses"][i]
                    body = pilot["bodies"][kind]
                    move = pilot["answer"]["separator_row"] if arm == "supplied" else None
                    clues = clues_from_masks(plan["masks"], k, body["reader_count"] - 1)
                    name = "/".join((tag, kind, plan["id"], arm))
                    jobs[name] = (*prepare(WORK / stage_name / f"K{k}" / name,
                                           body, clues, arm, BUDGET, end, move), BUDGET)
                    descriptions[name] = (tag, kind, plan, body, clues, arm, move)

    def grade(name, path, process):
        tag, kind, plan, body, clues, arm, move = descriptions[name]
        row, key = disposition(path, process, arm)
        row.update(tag=tag, kind=kind, arm=arm, guess_group=plan["group"], guess=plan["id"])
        if key is not None:
            row["messages_reencrypted"] = validate_key(body, clues, key, expected_move=move)
        if kind == "plant" and plan["group"] == "true" and row["status"] == "KEYLESS":
            mark("FATAL_TRUE", status="REFUTED", group=stage_name, depth=k, case=row)
            raise AssertionError(("Refuted a planted true schedule", name))
        return row

    label = f"{stage_name}_K{k}_{'PLANTS' if kinds == ('plant',) else 'CONTROLS'}"
    rows, complete = blocks(jobs, end, label, grade)
    groups = {tag: {arm: {kind: {group: summarize([
        row for row in rows.values() if (row["tag"], row["arm"], row["kind"]) == (tag, arm, kind)
        and (row["guess_group"] != "true" if group == "wrong" else row["guess_group"] == group)
    ]) for group in ("near", "random", "wrong", "true")} for kind in kinds}
        for arm in ARMS} for tag in pilots}
    mark(f"{label}_SUMMARY", status="COMPLETE" if complete else "INCOMPLETE", groups=groups)
    return rows, complete


def stage2():
    end = stage("STAGE2")
    freeze = verify_freeze()
    pilots = practice()
    plans = read(OUT / "GUESS_SETS.json")["cases"]
    decisions = []
    for k in DEPTHS:
        mark(f"STAGE2_K{k}_START", status="RUNNING")
        depth_plans = {item["tag"]: item for item in plans if item["depth"] == k}
        plants, primary_complete = run_depth(k, "STAGE2", pilots, depth_plans, end, ("plant",))
        counts = Counter(row["tag"] for row in plants.values() if row["arm"] == "withheld"
                         and row["guess_group"] != "true" and row["status"] == "KEYLESS")
        under_quarter = k == 12 and primary_complete and sum(counts.values()) < 10
        controls, controls_complete = run_depth(k, "STAGE2", pilots, depth_plans, end, KINDS[1:])
        passed = (primary_complete and controls_complete and all(counts[tag] >= 10 for tag in TAGS)
                  and all(row["status"] == "KEYLESS" for row in controls.values()))
        decisions.append(dict(depth=k, pass_at_depth=passed,
                              withheld_wrong_refutations={tag: counts[tag] for tag in TAGS},
                              plants_complete=primary_complete, controls_complete=controls_complete,
                              under_quarter=under_quarter))
        mark(f"STAGE2_K{k}", status="PASS" if passed else "FAIL", **decisions[-1])
        if under_quarter or awake() >= end:
            break
    passed = len(decisions) == len(DEPTHS) and all(row["pass_at_depth"] for row in decisions)
    mark("STAGE2", status="PASS" if passed else "FAIL", depths=decisions,
         k9_closed_early_stop=any(row["under_quarter"] for row in decisions),
         stage3_authorized=passed, freeze_utc=freeze["utc"])


if __name__ == "__main__":
    environment(WORK / "tmp")
    interruptible()
    actions = {"intake": stage0, "guesses": stage1, "pilot": stage2}
    actions[sys.argv[1] if len(sys.argv) > 1 else "intake"]()
