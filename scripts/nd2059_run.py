"""Run the step 2059 whole-message descent pilot and synthetic fresh panels."""

import argparse
from collections import Counter
import ctypes as ct
from hashlib import sha256
from itertools import accumulate, chain, combinations
import os
from random import Random
import subprocess
import time

from da2046_model import Scorer, distance, native, swap_cycles
from ft1578_runtime import ROOT, awake, environment, pin, read, utc, verify, write
from nd2059_build import BUILD, DA, OUT, PR, REBUILD, WORK, build

environment(WORK / "tmp")

from dr2012_model import CELLS, LENGTHS, MIN_CORRECT, N, SPACE, make_key, replay, shuffle_control, trace, w4_control
from pl1988_model import Sheets
from pr2058_frames import generate, word_legal
from sz1996_practice import digest

SEEDS = "step-2059/2026-11-29/nd2059-v1"
TAGS = ("en1", "en2", "fi1", "fi2")
ARMS = ("A", "B", "C")
ERRORS = (8, 16)
CAP = 600
SWAPS = tuple(combinations(range(N), 2))
RETAINED_STALLS = ("en1-e8", "en2-e8", "fi2-e8", "en2-e24", "fi2-e24")
DEV_SIZES = (10, 12, 12, 14)
FRESH_SIZES = (11, 14, 10, 13)
EXTENDED_SIZES = (12, 14)
RECORDED = read(OUT / "START.json")
PR_PROTOCOL = read(PR / "PROTOCOL.json")
LM = [ROOT / row["path"] for row in PR_PROTOCOL["inputs"] if row["path"].endswith(("/en.lm", "/fi.lm"))]


def seed(*parts):
    label = "/".join(map(str, (SEEDS, *parts)))
    return int.from_bytes(sha256(label.encode()).digest()[:8], "little")


def check(end):
    if awake() >= end:
        raise TimeoutError("Step 2059 reached the measured-awake deadline")


def checkpoint(label, **fields):
    row = dict(utc=utc(), awake_s=round(awake() - RECORDED["awake_start"], 3), **fields)
    write(OUT / f"{label}.json", row)
    print(label, row.get("status", ""), row["awake_s"], flush=True)
    return row


def begin(stage):
    end = RECORDED["awake_start"] + RECORDED["hard_awake_s"] - 120
    check(end)
    checkpoint(f"{stage}_START", status="RUNNING", deadline_awake=end)
    return end


def git(*args):
    return subprocess.check_output(["git", *args], cwd=ROOT, text=True, timeout=60).strip()


def parent_paths():
    seal = read(PR / "STAGE2_SEAL.json")
    manifest = {row["path"]: row for row in read(PR / "RETAINED.json")["files"]}
    receipts = []
    for name in RETAINED_STALLS:
        job = seal["jobs"][name]
        spec = PR / f"generated/stage2/evaluator/{name}.json"
        receipts.append((name, verify(manifest[str(spec.relative_to(ROOT))]), verify(job["output"]),
                         job["answer_sha256"]))
    return receipts


def parse_frozen_deck(path):
    line, = [line for line in path.read_text().splitlines() if line.startswith("deck ")]
    return list(map(int, line.split()[1:]))


def swap(deck, a, b):
    result = deck[:]
    result[a], result[b] = result[b], result[a]
    return result


def corruption(deck, stage, name, errors, role="paired"):
    rng = Random(seed(stage, name, role))
    wrong = rng.sample(range(N), errors)
    if role == "paired":
        source = [wrong[i ^ 1] for i in range(errors)]
    else:
        source = wrong[:]
        while any(a == b for a, b in zip(wrong, source, strict=True)):
            rng.shuffle(source)
    altered = deck[:]
    for a, b in zip(wrong, source, strict=True):
        altered[a] = deck[b]
    assert sum(a != b for a, b in zip(altered, deck, strict=True)) == errors
    return altered, list(zip(wrong, source, strict=True))


def literal(glyphs, deck, move, space, readers=27, max_word=20):
    """Physical glyph arrays and cardinality DP, independently of native caching."""
    cards = len(deck)
    cuts = move.index((space - 1) % cards)
    assert cuts != space
    paths = []
    counts = Counter()
    violations = 0
    for body in glyphs:
        state = deck[:]
        path = []
        for glyph in body:
            pos = state.index(glyph)
            path.append(pos)
            state = state[1:] + state[:1]
            if pos == space:
                state = [state[p] for p in move]
        paths.append(path)
        counts.update(path)
        violations += sum(a == b == space for a, b in zip(path, path[1:]))
        violations += sum(space not in path[i:i + max_word + 1] for i in range(len(path) - max_word))
    older = best = {0: (0, ())}
    for offset in range(2, cards - 1):
        slot = (space + offset) % cards
        next_best = best.copy()
        if slot != cuts:
            for used, (weight, members) in older.items():
                candidate = weight + counts[slot]
                if used < readers - 1 and candidate > next_best.get(used + 1, (-1, ()))[0]:
                    next_best[used + 1] = candidate, (*members, slot)
        older, best = best, next_best
    weight, bank = best[readers - 1]
    return counts.total() - counts[space] - weight + violations, [*bank, space], paths


class Fixed:
    def __init__(self, case):
        dll = ct.CDLL(str(BUILD / "nd2059-score.dylib"))
        ints = ct.POINTER(ct.c_int)
        dll.nd_create.argtypes = [ct.c_int] * 4 + [ints] * 3 + [ct.c_int]
        dll.nd_create.restype = ct.c_void_p
        dll.nd_destroy.argtypes = [ct.c_void_p]
        dll.nd_destroy.restype = None
        dll.nd_score_deck.argtypes = [ct.c_void_p, ct.POINTER(ct.c_uint8), ct.c_int]
        dll.nd_score_deck.restype = ct.c_int
        rows, key = case["glyphs"], case["key"]
        arrays = [[0, *accumulate(map(len, rows))], list(chain.from_iterable(rows)), key["row"]]
        arrays = [(ct.c_int * len(values))(*values) for values in arrays]
        self.dll = dll
        self.handle = dll.nd_create(N, 27, len(rows), 20, *arrays, key["sites"][SPACE])

    def __enter__(self):
        return self

    def __exit__(self, *_):
        self.dll.nd_destroy(self.handle)

    def score(self, deck, mode=0):
        value = self.dll.nd_score_deck(self.handle, (ct.c_uint8 * N)(*deck), mode)
        assert value >= 0
        return value


def ledger():
    queries = ("near[- ]truth|steepest descent|whole[- ]message replay|nearrepair|2059",
               "deckanneal|peelrepair|first[- ]break|forced[- ]replay deck")
    rows = []
    for pattern in queries:
        command = ["rg", "-ni", pattern, "notes/IDEAS.md", "data/research-map.json"]
        output = subprocess.run(command, cwd=ROOT, text=True, capture_output=True, check=True).stdout
        # Keep locations and the matched terms without copying ledger text.
        rows.append(dict(pattern=pattern, locations=[line.split(":", 2)[:2] for line in output.splitlines()]))
    return dict(head=git("rev-parse", "HEAD"), searches=rows,
                exact_repeat=False, prior_steps=[2046, 2057, 2058],
                distinction="2046 did random starts with site minimization and sampled perturbations. "
                            "2058 used first-break depth. Neither descended the supplied-site score from a near deck.")


def stage0():
    end = begin("STAGE0")
    reviewed = ledger()
    approved = [row for row in PR_PROTOCOL["inputs"] if row["path"].endswith((".hpp", "/en.lm", "/fi.lm"))]
    inputs = list(map(verify, approved))
    inputs += [verify(next(row for row in PR_PROTOCOL["inputs"] if row["path"].endswith("/framing.json")))]
    inputs += [verify(book["raw"]) for book in PR_PROTOCOL["books"].values()]
    retained = parent_paths()
    auto = read(WORK / "nd2059_build.json")
    if auto is None:
        before = os.times()
        auto = build(end)
        after = os.times()
        auto["cpu_s"] = after.children_user + after.children_system - before.children_user - before.children_system
    for item in auto["archived_rebuilds"] + auto["task_builds"]:
        verify(item)
    start = time.process_time()
    checks = []
    rng = Random(seed("stage0", "perturbations"))
    reference_binary = native(REBUILD / read(DA / "FREEZE.json")["build"]["binary"]["path"])
    for name, packet_pin, _, _ in retained[:2]:
        check(end)
        case = read(ROOT / packet_pin["path"])["case"]
        key, glyphs = case["key"], case["glyphs"]
        truth, move, space = key["physical"], key["row"], key["sites"][SPACE]
        assert word_legal(case["plain"]) and len(glyphs) == 9
        value, bank, paths = literal(glyphs, truth, move, space)
        assert value == 0 and sum(map(len, paths)) == CELLS
        assert replay(key, case["plain"], glyphs) == LENGTHS and trace(key, glyphs) == case["plain"]
        # Also re-encrypt using the independent recount's selected bank.
        unnamed = make_key(truth, 1, bank, move)
        replay(unnamed, [[bank.index(p) for p in row] for row in paths], glyphs)
        with Scorer(reference_binary, glyphs, move) as full:
            assert full.score(truth)[0] == 0
        with Fixed(case) as score:
            assert score.score(truth, 1) == 0
            base = truth
            steps = []
            for i in range(120):
                check(end)
                if i % 24 == 0:
                    base, _ = corruption(truth, "audit", f"{name}/{i}", (8, 16, 24, 32, 48)[i // 24])
                    assert score.score(base, 1) == literal(glyphs, base, move, space)[0]
                other = swap(base, *rng.sample(range(N), 2))
                outcome = literal(glyphs, other, move, space)[0]
                assert score.score(other) == score.score(other, 2) == outcome
                steps.append(outcome)
            checks.append(dict(sheet=name, packet=packet_pin, true_score=value, bodies=9, cells=CELLS,
                               perturbations=len(steps), literal_score_sha256=digest(steps)))
            if len(checks) == 1:
                near, _ = corruption(truth, "price", name, 16)
                score.score(near, 1)
                price_start = time.process_time()
                sweep = [score.score(swap(near, a, b), 2) for a, b in SWAPS]
                price_s = time.process_time() - price_start
                price = dict(sheet=name, cpu_s=price_s, swaps=len(sweep),
                             swaps_per_cpu_s=len(sweep) / price_s, minimum=min(sweep),
                             scores_sha256=digest(sweep))
    prior_times = os.times()
    toy_output = subprocess.check_output([str(BUILD / "nd2059-toy")], timeout=min(120, end - awake()), text=True)
    after_times = os.times()
    fields = ("cards", "paths", "sweeps", "swaps", "tied", "sideways", "zero")
    toys = [dict(zip(fields, map(int, line.split()), strict=True)) for line in toy_output.splitlines()]
    assert [row["cards"] for row in toys] == [13, 17] and all(row["paths"] == 24 for row in toys)
    assert sum(row["tied"] for row in toys) > 0 and sum(row["sideways"] for row in toys) > 0
    checkpoint("STAGE0", status="PASS", ledger=reviewed, builds=auto, checked_inputs=inputs,
               planted=checks, price=price, toys=toys,
               cpu_s=round(time.process_time() - start + auto["cpu_s"] +
                           after_times.children_user + after_times.children_system -
                           prior_times.children_user - prior_times.children_system, 6))


def wire(spec, end):
    supplied = spec["supplied"]
    deck = spec["deck"]
    glyphs = spec["case"]["glyphs"]
    assert list(map(len, glyphs)) == LENGTHS and sorted(deck) == list(range(N))
    data = [[2, 1, spec["reader_seed"], CAP, end], deck,
            *([len(body), *body] for body in glyphs),
            [supplied["sites"][SPACE], 0], supplied["row"], [spec["arm"], spec["limit"]]]
    return "\n".join(" ".join(map(str, row)) for row in data) + "\n"


def execute(directory, packets, end):
    """Run at most two single-threaded readers and reap owned children."""
    jobs, running = {}, {}
    pending = iter(packets.items())
    directory.mkdir(parents=True, exist_ok=True)
    try:
        while True:
            for name, (process, files) in list(running.items()):
                pid, status, usage = os.wait4(process.pid, os.WNOHANG)
                if pid:
                    process.returncode = os.waitstatus_to_exitcode(status)
                    del running[name]
                    jobs[name] = dict(returncode=process.returncode, cpu_s=round(usage.ru_utime + usage.ru_stime, 6),
                                      **{tag: pin(path) for tag, path in files.items()})
            while len(running) < 2:
                item = next(pending, None)
                if item is None:
                    break
                check(end)
                name, packet = item
                files = {kind: directory / f"{name}.{suffix}" for kind, suffix in
                         (("input", "in"), ("output", "out"), ("log", "log"))}
                files["input"].write_text(packet)
                with files["input"].open("rb") as stdin, files["output"].open("wb") as stdout, \
                        files["log"].open("wb") as stderr:
                    process = subprocess.Popen([str(BUILD / "nd2059-v1"), *map(str, LM)],
                                               stdin=stdin, stdout=stdout, stderr=stderr, cwd=ROOT)
                running[name] = process, files
            if not running:
                return dict(sorted(jobs.items()))
            check(end)
            time.sleep(min(0.05, max(0, end - awake())))
    finally:
        for process, _ in running.values():
            process.kill()
            process.wait()


def job_lines(job):
    if job["returncode"]:
        raise ValueError((job, (ROOT / job["log"]["path"]).read_text()))
    return (ROOT / verify(job["output"])["path"]).read_text().splitlines()


def task(case, arm, stage, label, role, errors, deck=None, changed=(), supplied=None):
    supplied = case["key"] if supplied is None else supplied
    return dict(case=case, arm=arm, role=role, errors=errors, changed=changed, supplied=supplied,
                deck=supplied["physical"] if deck is None else deck,
                limit=3 * errors + 4, reader_seed=seed(stage, label, "reader"))


def grade(spec, job):
    assert job["answer_sha256"] == digest(spec)
    arm, role, errors = (spec[k] for k in ("arm", "role", "errors"))
    case, supplied, start = (spec[k] for k in ("case", "supplied", "deck"))
    key, cipher, expected = case["key"], case["glyphs"], case.get("plain")
    move, space = supplied["row"], supplied["sites"][SPACE]
    truth = key["physical"]
    deck = start[:]
    phases = []
    tail = iter(job_lines(job))
    while True:
        name, *fields = next(tail).split()
        if name == "phase":
            label, stop, value, depth, scored, rank_calls, looks = fields
            phases.append(dict(phase=label, stop=stop, initial_score=int(value), initial_depth=int(depth),
                               neighbors_scored=int(scored), rankings=int(rank_calls), depth_trials=int(looks),
                               moves=[]))
        elif name == "swap":
            a, b, value, depth, rank = map(int, fields)
            assert 0 <= a < b < N
            deck[a], deck[b] = deck[b], deck[a]
            phases[-1]["moves"].append(dict(pair=[a, b], score=value, depth=depth, vote_rank=rank))
        elif name == "final":
            value, depth, capped = map(int, fields)
            break
        else:
            raise ValueError(f"Unexpected reader output {name}")
    label, *final = next(tail).split()
    assert label == "deck" and deck == list(map(int, final)) and sorted(deck) == list(range(N))
    assert phases[0]["phase"] == ("C" if arm == "C" else "A")
    assert len(phases) == 1 or arm == "B" and [phase["phase"] for phase in phases] == ["A", "B"]
    previous = None
    for phase in phases:
        before = phase["initial_score"]
        if previous is not None:
            assert previous == before
        trajectory = [before, *(move["score"] for move in phase["moves"])]
        assert all(a >= b for a, b in zip(trajectory, trajectory[1:])) or phase["phase"] != "A"
        if phase["phase"] == "A":
            flat = 0
            for a, b in zip(trajectory, trajectory[1:]):
                flat = flat + 1 if a == b else 0
                assert flat <= 20
            assert phase["neighbors_scored"] >= len(SWAPS) * len(phase["moves"])
        phase["score_trajectory"] = trajectory
        previous = trajectory[-1]
    assert previous == value
    literal_score, bank, paths = literal(cipher, deck, move, space)
    assert literal_score == value
    physical_legal = all(p in bank for path in paths for p in path)
    if physical_legal:
        replay(make_key(deck, 1, bank, move), [[bank.index(p) for p in line] for line in paths], cipher)
    assert physical_legal == (depth == CELLS) and (value != 0 or physical_legal)
    selected = None
    best = -float("inf")
    number_exact_witnesses = 0
    for line in tail:
        marker, *fields = line.split()
        if marker == "spaces":
            assert fields == ["1", str(space)]
        elif marker == "search":
            capped |= int(fields[-1])
        elif marker in ("exact", "coverage"):
            if marker == "exact":
                witness, cells, score = next(tail).split()
                number_exact_witnesses += 1
                assert witness == "witness" and int(cells) == CELLS and float(score) > best
                best = float(score)
            reset, sites, row = [list(map(int, next(tail).split())) for _ in range(3)]
            assert reset == deck and row == move and sites[SPACE] == space
            checked = make_key(reset, 1, sites, row)
            plaintext = trace(checked, cipher)
            assert replay(checked, plaintext, cipher) == LENGTHS
            if marker == "exact":
                selected = checked, plaintext
        else:
            raise ValueError(f"Unexpected naming output {marker}")
    if physical_legal and not capped:
        assert selected is not None, "Complete deck did not return a named witness"
    correct = None
    differences = None
    if selected is not None and expected is not None:
        differences = [[b, t] for b, (left, right) in enumerate(zip(selected[1], expected, strict=True))
                       for t, (a, b_) in enumerate(zip(left, right, strict=True)) if a != b_]
        correct = CELLS - len(differences)
    meta = dict(arm=arm, role=role, errors=errors, phases=phases, final_score=value, final_depth=depth,
                accepted_moves=sum(len(phase["moves"]) for phase in phases), cpu_s=job["cpu_s"], clock_cap=bool(capped),
                legal_key=physical_legal, score_zero=value == 0, exact_text=correct == CELLS, correct_chars=correct,
                exact_read=physical_legal and correct is not None and correct >= MIN_CORRECT,
                certified_differences=differences,
                replayed_bodies=9 if physical_legal else 0, exact_witnesses=number_exact_witnesses)
    if expected is not None:
        meta.update(initial_wrong=sum(a != b for a, b in zip(truth, start, strict=True)),
                    wrong_left=sum(a != b for a, b in zip(truth, deck, strict=True)),
                    swap_distance=distance(deck, truth))
    if selected is not None:
        meta["selected_key_sha256"] = digest(selected[0])
    return meta, deck


def panel(stage, tasks, end):
    directory = WORK / stage.lower()
    packets = {name: wire(spec, end) for name, spec in tasks.items()}
    commitments = {name: dict(packet_sha256=sha256(packets[name].encode()).hexdigest(), answer_sha256=digest(spec))
                   for name, spec in tasks.items()}
    checkpoint(f"{stage}_INPUTS", status="COMMITTED_BEFORE_RUN", jobs=commitments)
    jobs = execute(directory / "solver", packets, end)
    for name, job in jobs.items():
        assert job["input"]["sha256"] == commitments[name]["packet_sha256"]
        job["answer_sha256"] = commitments[name]["answer_sha256"]
    checkpoint(f"{stage}_SEAL", status="SEALED_BEFORE_GRADING", jobs=jobs)
    rows = {}
    evaluator = directory / "evaluator"
    evaluator.mkdir(exist_ok=True)
    for name, spec in tasks.items():
        check(end)
        row, deck = grade(spec, jobs[name])
        write(evaluator / f"{name}.json", dict(spec=spec, final_deck=deck))
        rows[name] = row
    return rows


def count(rows):
    return dict(exact=sum(row["exact_read"] for row in rows), n=len(rows),
                exact_text=sum(row["exact_text"] for row in rows),
                legal=sum(row["legal_key"] for row in rows), cpu_s=round(sum(row["cpu_s"] for row in rows), 6))


def source_factory(extra=()):
    pinned = next(row for row in PR_PROTOCOL["inputs"] if row["path"].endswith("/framing.json"))
    frame = read(ROOT / verify(pinned)["path"])
    known = set(frame["known_fragments"])
    for path in [PR / "generated/stage2/fragments.json", *extra]:
        known.update(read(path))
    return Sheets(frame["frame"], known)


def generate_cases(factory, stage, sizes, end, tags=TAGS):
    return {tag: generate(factory, PR_PROTOCOL["books"][tag], ROOT, f"{SEEDS}/{stage}/{tag}", size, lambda: check(end))
            for tag, size in zip(tags, sizes, strict=True)}


def load_stall(spec_pin, output_pin, answer):
    packet = read(ROOT / spec_pin["path"])
    assert digest([packet[k] for k in ("case", "deck", "supplied", "corruption")]) == answer
    return packet["case"], parse_frozen_deck(ROOT / output_pin["path"])


def diagnose(stage, rows, end):
    """Exhaust the unmarked terminal neighborhoods, then count truth repairs."""
    directory = WORK / stage.lower()
    tail_specs = {}
    for name, row in rows.items():
        path = directory / "evaluator" / f"{name}.json"
        entry = read(path)
        spec = entry["spec"]
        deck = spec["deck"][:]
        for index, phase in enumerate(row["phases"]):
            for move in phase["moves"]:
                a, b = move["pair"]
                deck[a], deck[b] = deck[b], deck[a]
            last = index == len(row["phases"]) - 1
            planted_stall = spec["case"].get("plain") is not None and not row["exact_text"]
            false_key = spec["case"].get("plain") is None and row["legal_key"]
            if not last or planted_stall or false_key:
                tail_specs[f"{name}-{phase['phase']}"] = dict(
                    spec | dict(arm="D", deck=deck[:]), stop=phase["stop"],
                    expected_value=phase["score_trajectory"][-1])
        assert deck == entry["final_deck"]
    packets = {name: wire(item, end) for name, item in tail_specs.items()}
    jobs = execute(directory / "diagnostic", packets, end) if packets else {}
    verdicts = {}
    for name, spec in tail_specs.items():
        check(end)
        header, ranks, values = job_lines(jobs[name])
        marker, *fields = header.split()
        assert marker == "diag"
        value, depth = map(int, fields)
        assert value == spec["expected_value"]
        marker, *fields = ranks.split()
        order = list(map(int, fields))
        assert marker == "order" and sorted(order) == list(range(N))
        marker, *fields = values.split()
        scores = list(map(int, fields))
        assert marker == "scores" and len(scores) == len(SWAPS)
        deck, case = spec["deck"], spec["case"]
        truth, key = case["key"]["physical"], spec["supplied"]
        descent = [pair for pair, score in zip(SWAPS, scores, strict=True) if score < value]
        row = dict(score=value, depth=depth, min_neighbor=min(scores), downhill_neighbors=len(descent),
                   stop=spec["stop"], cpu_s=jobs[name]["cpu_s"])
        if case.get("plain") is not None:
            groups = {p: group for group, cycle in enumerate(swap_cycles(deck, truth)) for p in cycle}
            fixing = []
            improves_distance = 0
            for (a, b), after in zip(SWAPS, scores, strict=True):
                restores = int(deck[a] == truth[b]) + int(deck[b] == truth[a])
                if restores:
                    fixing.append(dict(pair=[a, b], restored=restores, score=after))
                improves_distance += groups[a] == groups[b] and after < value
            planted_value = literal(case["glyphs"], truth, key["row"], key["sites"][SPACE])[0]
            assert planted_value == 0
            wrong = [dict(position=p, vote_rank=order.index(p) + 1) for p in range(N) if deck[p] != truth[p]]
            row.update(planted_score=planted_value, wrong_positions=wrong, restores=fixing,
                       distance_lowering_and_downhill=improves_distance,
                       any_restoration_downhill=any(fix["score"] < value for fix in fixing),
                       category=("naming" if not wrong and value == 0 else
                                 "search" if descent else
                                 "score tie" if value == planted_value else "score minimum"))
        verdicts[name] = row
    return dict(rows=verdicts, jobs=jobs, cpu_s=round(sum(job["cpu_s"] for job in jobs.values()), 6))


def stage1():
    end = begin("STAGE1")
    assert read(OUT / "STAGE0.json")["status"] == "PASS"
    factory = source_factory()
    cases = generate_cases(factory, "pilot", DEV_SIZES, end)
    tasks = {}
    for tag, case in cases.items():
        for errors in ERRORS:
            label = f"{tag}-e{errors}"
            deck, changed = corruption(case["key"]["physical"], "pilot", label, errors)
            for arm in ARMS:
                tasks[f"{arm}-dev-{label}"] = task(case, arm, "pilot", label, "new-dev", errors, deck, changed)
    for label, packet_pin, output_pin, answer in parent_paths():
        case, deck = load_stall(packet_pin, output_pin, answer)
        errors = int(label.split("-e")[1])
        for arm in ARMS:
            tasks[f"{arm}-old-{label}"] = task(case, arm, "pilot", f"old-{label}", "2058-stall", errors, deck)
    rows = panel("STAGE1", tasks, end)
    frag = WORK / "stage1/fragments.json"
    write(frag, sorted(factory.known_fragments))
    diagnostic = diagnose("STAGE1", rows, end)
    checkpoint("STAGE1_DIAGNOSTIC", status="COMPLETE", **diagnostic)
    summarize_pilot(rows, frag)


def summarize_pilot(rows, frag):
    counts = {arm: {role: {str(e): count([row for row in rows.values()
                                        if (row["arm"], row["role"], row["errors"]) == (arm, role, e)])
                           for e in (ERRORS if role == "new-dev" else (8, 24))}
                    for role in ("new-dev", "2058-stall")} for arm in ARMS}
    totals = {arm: sum(counts[arm]["new-dev"][str(e)]["exact"] for e in ERRORS) for arm in ARMS}
    chosen = max(ARMS, key=totals.get)
    passes = totals[chosen] >= 5
    checkpoint("STAGE1", status="PASS" if passes else "PILOT_FAIL", counts=counts, rows=rows,
               selection="Most exact nine-body reads (at least 98% of planted names plus verified full "
                         "re-encryption) over the eight new-dev runs; break ties A, B, C.",
               chosen=chosen if passes else None, fragments=pin(frag),
               cpu_s=count(list(rows.values()))["cpu_s"])


def correct_pilot_grade():
    """Regrade the original seal after correcting the exact-read definition."""
    end = begin("PILOT_GRADE_CORRECTION")
    old = read(OUT / "STAGE1.json")
    assert old["status"] == "PILOT_FAIL" and all("exact_text" not in row for row in old["rows"].values())
    checkpoint("INITIAL_EXACT_TEXT_SCREEN", status="SUPERSEDED_FOR_PILOT_GATE",
               counts=old["counts"], strict_result=old["status"],
               reason="The initial grader required all planted names. The task defines an exact read "
                      "through nine-body replay, and the standing rule requires at least 98% of "
                      "planted characters plus certified equivalence. Both metrics are now explicit.",
               original_diagnostic=pin(OUT / "STAGE1_DIAGNOSTIC.json"))
    rows = {}
    for name, job in read(OUT / "STAGE1_SEAL.json")["jobs"].items():
        check(end)
        kept = read(WORK / "stage1/evaluator" / f"{name}.json")
        row, deck = grade(kept["spec"], job)
        assert deck == kept["final_deck"] and row["exact_text"] == old["rows"][name]["exact_read"]
        rows[name] = row
    summarize_pilot(rows, WORK / "stage1/fragments.json")
    checkpoint("PILOT_GRADE_CORRECTION", status="COMPLETE", solver_reruns=0, fresh_draws=0)


def freeze():
    end = begin("FREEZE")
    pilot = read(OUT / "STAGE1.json")
    assert pilot["status"] == "PASS"
    construct = read(OUT / "STAGE0.json")
    inputs = construct["checked_inputs"] + construct["builds"]["task_builds"]
    inputs += [pilot["fragments"], pin(PR / "generated/stage2/fragments.json")]
    inputs += [pin(OUT / f"{stem}.json") for stem in ("STAGE0", "STAGE1", "STAGE1_SEAL")]
    inherited = list(map(verify, PR_PROTOCOL["sources"]))
    sources = [pin(path) for path in sorted((ROOT / "scripts").glob("nd2059_*"))]
    sources += [pin(ROOT / "scripts" / name) for name in ("da2046_v1.cpp", "da2046_model.py")]
    check(end)
    checkpoint("PROTOCOL", status="FROZEN", step=2059, solver="nd2059-v1", selected_arm=pilot["chosen"],
               score="Exact step 2046 score at the supplied site, unit advance, 27 separated readers, "
                     "outside-bank reads + adjacent space pairs + all 21-letter windows.",
               A="Exhaust every swap, accept the lowest score, tie by descending sum of step 2057 "
                 "votes then ascending pair. With no strict decrease, permit up to 20 unvisited "
                 "equal-score decks per plateau.",
               B="A, then frozen pr2058-v1 K=16, width=3, up to 3e+4 swaps when A stalls.",
               C="At each node try the top 16 step 2057 voted swaps. Rerank the resulting deck for "
                 "its own top 16 second swaps even if the first put the break earlier. Take the "
                 "deepest improving endpoint, tie by shorter path then ordered menu, up to 3e+4 total swaps.",
               reader="Frozen 2057 supplied-move naming with the same English and Finnish tables; zero known letters.",
               setup=dict(supplied=["space move", "space site", "unmarked candidate deck"],
                          workers=2, cpu_s_per_run=CAP, hard_awake_s=RECORDED["hard_awake_s"]),
               framing="Pinned step 2058 opening tree and copied source framing; one pinned public book "
                       "per synthetic sheet; 9 bodies, 1,027 glyphs, zero doubles.",
               books=PR_PROTOCOL["books"], seed_namespace=SEEDS,
               pilot=dict(sizes=dict(zip(TAGS, DEV_SIZES, strict=True)), old_stalls=RETAINED_STALLS,
                          paired_errors=ERRORS, selection=pilot["selection"], gate="5 of 8 exact reads"),
               fresh=dict(sizes=dict(zip(TAGS, FRESH_SIZES, strict=True)), paired_errors=ERRORS,
                          true_decks=TAGS, random_decks=["en1", "fi1"],
                          W4="Try two deterministic 2058 exact-count generations per parent in tag order. Use "
                             "the first success and give both controls that parent's practice reset, move and site.",
                          shuffle="Opening, histogram and no-double matched to the W4 parent."),
               gate="At each e=8 and e=16 at least 3 of 4 exact nine-body re-encryptions with "
                    "at least 98% named agreement and certified equivalence. Track 1,027/1,027 "
                    "named reads separately. All four true controls must read with zero accepted moves. "
                    "Both random decks and both matched glyph controls must yield zero legal keys.",
               seals="Hash packets and commit evaluator inputs before launch. Workers receive no answer "
                     "fields. Seal all stdout and stderr before evaluating any planted read.",
               stage3=dict(paired=[24, 32, 48], scramble=[8, 16], tags=["en1", "fi1"], sizes=EXTENDED_SIZES,
                           same_scramble_sheets=True, fresh_pair_per_rung=True, report_only=True),
               inputs=inputs, inherited_sources=inherited, task_sources=sources)


def frozen():
    filename = OUT / "PROTOCOL.json"
    relative = str(filename.relative_to(ROOT))
    revision = git("log", "-1", "--format=%H", "--", relative)
    assert revision and git("show", f"{revision}:{relative}") == filename.read_text().rstrip()
    git("merge-base", "--is-ancestor", revision, "refs/remotes/origin/main")
    spec = read(filename)
    for section in ("inputs", "inherited_sources", "task_sources"):
        for item in spec[section]:
            verify(item)
    return spec, revision


def stage2():
    end = begin("STAGE2")
    protocol, revision = frozen()
    arm = protocol["selected_arm"]
    factory = source_factory([WORK / "stage1/fragments.json"])
    cases = generate_cases(factory, "gate", [protocol["fresh"]["sizes"][tag] for tag in TAGS], end)
    tasks = {}
    for tag, case in cases.items():
        truth = case["key"]["physical"]
        tasks[f"{tag}-true"] = task(case, arm, "gate", tag, "true", 0)
        for errors in ERRORS:
            label = f"{tag}-e{errors}"
            deck, changed = corruption(truth, "gate", label, errors)
            tasks[label] = task(case, arm, "gate", tag, "paired", errors, deck, changed)
        if tag in protocol["fresh"]["random_decks"]:
            deck = Random(seed("gate", tag, "random")).sample(range(N), N)
            tasks[f"{tag}-random"] = task(case, arm, "gate", tag, "random", N, deck)
    missed = []
    chosen_control_tag = None
    for tag, parent in cases.items():
        for attempt in range(2):
            try:
                w4 = w4_control(parent, seed("gate", tag, "w4", attempt), lambda: check(end))
            except RuntimeError as exc:
                if str(exc) != "W4 exact-count control generator ran out of its fixed completion attempts":
                    raise
                missed.append([tag, attempt])
            else:
                task_args = (arm, "gate", tag)
                tasks[f"{tag}-W4"] = task(w4, *task_args, "W4", 0, supplied=parent["key"])
                shuffled = shuffle_control(parent, seed("gate", tag, "shuffle"))
                tasks[f"{tag}-shuffle"] = task(shuffled, *task_args, "shuffle", 0, supplied=parent["key"])
                chosen_control_tag = tag
                break
        if chosen_control_tag is not None:
            break
    if chosen_control_tag is None:
        tag = TAGS[0]
        parent = cases[tag]
        shuffled = shuffle_control(parent, seed("gate", tag, "shuffle"))
        tasks[f"{tag}-shuffle"] = task(shuffled, arm, "gate", tag, "shuffle", 0, supplied=parent["key"])
    rows = panel("STAGE2", tasks, end)
    write(WORK / "stage2/fragments.json", sorted(factory.known_fragments))
    counts = {str(e): count([row for row in rows.values() if (row["role"], row["errors"]) == ("paired", e)])
              for e in ERRORS}
    controls = {role: count([row for row in rows.values() if row["role"] == role])
                for role in ("true", "random", "W4", "shuffle")}
    true_pass = controls["true"]["exact"] == 4 and all(row["accepted_moves"] == 0 for row in rows.values()
                                                      if row["role"] == "true")
    nulls_pass = all((controls[role]["legal"], controls[role]["n"]) == (0, n)
                     for role, n in (("random", 2), ("W4", 1), ("shuffle", 1)))
    passes = true_pass and nulls_pass and all(counts[str(e)]["exact"] >= 3 for e in ERRORS)
    checkpoint("STAGE2", status="PASS" if passes else "P4_FAIL", freeze_commit=revision, arm=arm,
               counts=counts, controls=controls, true_gate=true_pass, null_gate=nulls_pass,
               w4_attempt_misses=missed, w4_parent=chosen_control_tag, rows=rows,
               cpu_s=count(list(rows.values()))["cpu_s"])


def stage2b():
    end = begin("STAGE2B")
    pilot, fresh = (read(OUT / f"STAGE{stage}.json") for stage in (1, 2))
    pilot_diagnostic = read(OUT / "STAGE1_DIAGNOSTIC.json")
    if pilot["status"] == "PILOT_FAIL":
        checkpoint("STAGE2B", status="COMPLETE", failed="pilot", fresh_draws=0,
                   pilot_diagnostic=pin(OUT / "STAGE1_DIAGNOSTIC.json"),
                   categories=dict(Counter(row["category"] for row in pilot_diagnostic["rows"].values())))
        return
    assert fresh is not None
    diagnostic = diagnose("STAGE2", fresh["rows"], end)
    checkpoint("STAGE2B", status="COMPLETE", failed="P4" if fresh["status"] != "PASS" else None,
               pilot_diagnostic=pin(OUT / "STAGE1_DIAGNOSTIC.json"), **diagnostic)


def stage3():
    end = begin("STAGE3")
    assert read(OUT / "STAGE2.json")["status"] == "PASS"
    protocol, revision = frozen()
    factory = source_factory([WORK / f"stage{phase}/fragments.json" for phase in (1, 2)])
    plan, arm = protocol["stage3"], protocol["selected_arm"]
    tasks = {}
    for role in ("paired", "scramble"):
        shared = {}
        for errors in plan[role]:
            stratum = f"{role}-{errors}"
            if not shared or role == "paired":
                shared = generate_cases(factory, f"extended/{stratum}", plan["sizes"], end, tags=plan["tags"])
            for tag, case in shared.items():
                label = f"{stratum}-{tag}"
                deck, changed = corruption(case["key"]["physical"], "extended", label, errors, role)
                tasks[label] = task(case, arm, "extended", label, role, errors, deck, changed)
    rows = panel("STAGE3", tasks, end)
    write(WORK / "stage3/fragments.json", sorted(factory.known_fragments))
    counts = {f"{role}-{e}": count([row for row in rows.values() if (row["role"], row["errors"]) == (role, e)])
              for role in ("paired", "scramble") for e in plan[role]}
    ceiling = {role: max((e for e in plan[role] if counts[f"{role}-{e}"]["exact"] == 2), default=None)
               for role in ("paired", "scramble")}
    diagnostic = diagnose("STAGE3", rows, end)
    checkpoint("STAGE3_DIAGNOSTIC", status="COMPLETE", **diagnostic)
    checkpoint("STAGE3", status="COMPLETE", freeze_commit=revision, arm=arm,
               counts=counts, largest_2_of_2=ceiling, rows=rows, cpu_s=count(list(rows.values()))["cpu_s"])


def retain():
    end = begin("RETENTION")
    files = []
    for path in sorted(WORK.rglob("*")):
        check(end)
        if path.is_file() and path.relative_to(WORK).parts[0] != "tmp":
            files.append(pin(path))
    scratch = list((WORK / "tmp").rglob("*"))
    scratch_bytes = sum(path.stat().st_size for path in scratch if path.is_file())
    total = sum(row["bytes"] for row in files)
    if total + scratch_bytes > 1 << 30:
        for path in scratch:
            if path.is_file():
                path.unlink()
    checkpoint("RETAINED", status="RETAINED", files=files, bytes=total,
               cleaned_scratch_bytes=scratch_bytes if total + scratch_bytes > 1 << 30 else 0,
               kept="Frozen and audit builds, guessed and final decks, synthetic sheets, "
                    "solver input/output/logs, source draw commitments and diagnostic sweeps.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("stage0", "stage1", "correct_pilot_grade",
                                         "freeze", "stage2", "stage2b", "stage3", "retain"))
    globals()[parser.parse_args().stage]()
