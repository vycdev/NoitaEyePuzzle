"""Stage 0 correctness and the frozen pilot for step 2033."""

import argparse
from datetime import datetime, timezone
from itertools import chain, combinations, pairwise
from math import prod
from random import Random
from statistics import median
import subprocess
import sys
from time import process_time

from ft1578_runtime import ROOT, awake, environment, pin, read, utc, verify, write

OUT = ROOT / "results/schedland_2033_20261128"
WORK = OUT / "generated"
PRICE = ROOT.with_name("NoitaEyePuzzle-lane3") / "results/schedprice_2027_20261128"
TAG = tuple(f"price-{lang}{i}" for lang in ("en", "fi") for i in range(1, 5))
PILOT = ("price-en1", "price-en2", "price-fi1", "price-fi2")
HOLD = tuple(tag for tag in TAG if tag not in PILOT)
DISTANCES = (1, 2, 4, 8, 16, 32, 64, 128)
SAMPLES = 50
ORACLE_SEED = 20330011
BENCH_SEED = 20330022
LAND_SEED = 20330100
WRONG_SEED = 20330200
BUILD = WORK / "sl2033_v1.dylib"
COMPILE = ("clang++", "-std=c++20", "-O3", "-DNDEBUG", "-Wall", "-Wextra", "-Werror",
           "-dynamiclib", "scripts/sl2033_v1.cpp", "-o", str(BUILD.relative_to(ROOT)))
MIN_RATE = 200

from sl2033_model import Layout, Scorer, brute_schedules, grade_reference, native, wrong_moves
from wb2008_model import encode, replay


def clock(stage0=False, closeout=False):
    start = read(OUT / "START.json")
    cap = start["stage0_awake_s"] if stage0 else start["hard_awake_s"] - (0 if closeout else 180)
    limit = start["uptime_start"] + cap
    if awake() >= limit:
        raise TimeoutError(f"{'stage 0' if stage0 else 'research'} awake deadline")
    return limit


def checkpoint(name, **fields):
    start = read(OUT / "START.json")
    row = dict(utc=utc(), awake_s=round(awake() - start["uptime_start"], 6), **fields)
    write(OUT / f"{name}.json", row)
    print(name, fields.get("status", ""), row["awake_s"], flush=True)
    return row


def stamp():
    now = datetime.now(timezone.utc)
    return now.isoformat(timespec="milliseconds").replace("+00:00", "Z")


def start():
    if (OUT / "START.json").exists():
        raise FileExistsError("step has already started")
    up = awake()
    write(OUT / "START.json", dict(utc=stamp(), uptime_start=up, awake_clock="CLOCK_UPTIME_RAW",
                                   hard_awake_s=10800, stage0_awake_s=2400, workers=1))


def tools():
    before = process_time()
    subprocess.run(COMPILE, cwd=ROOT, check=True)
    version = subprocess.check_output(["clang++", "--version"], text=True).splitlines()[0]
    return native(BUILD), dict(command=list(COMPILE), binary=pin(BUILD), compiler=version,
                               python=sys.version, controller_cpu_s=process_time() - before)


def witness_audit(sc, bits):
    assert sc.value == 0 and sc.bits == bits
    deck, sites, sep = sc.witness()
    assert len(set(sites)) == sc.readers and sorted(deck) == list(range(sc.cards))
    checked = replay(sc.layout.rows, deck, sc.move, sep, sc.layout.unpack(bits), sc.readers)
    assert checked is not None
    traced, _ = checked
    assert {sep, *chain.from_iterable(traced)} <= set(sites)
    named_sites = [p for p in sites if p != sep] + [sep]
    assert encode([[named_sites.index(p) for p in body] for body in traced],
                  deck, sc.move, named_sites) == sc.layout.rows
    return deck, sites, sep


def toy_packet(index, rng):
    cards = 5 + index % 3
    readers = 3 if cards == 7 and index % 2 else 2
    while True:
        move = rng.sample(range(cards), cards)
        if move == list(range(cards)):
            continue
        banks = [(set(occupied), sep) for occupied in combinations(range(cards), readers)
                 if all((p + 1) % cards not in occupied for p in occupied)
                 for sep in occupied if (sep - 1) % cards not in [move[p] for p in occupied]]
        if banks:
            break
    occupied, sep = rng.choice(banks)
    bank = sorted(occupied - {sep}) + [sep]
    deck = rng.sample(range(cards), cards)
    separator = readers - 1
    prefix = [rng.randrange(readers)]
    if index % 2 == 0:
        prefix += [rng.randrange(separator) if prefix[0] == separator else rng.randrange(readers)]
    max_word = 2 + index % 4 if index % 3 == 0 else 20
    plain = []
    for length in (5 + index % 3, 5 + (index + 1) % 3):
        row = prefix.copy()
        while len(row) < length:
            run = next((j for j, c in enumerate(reversed(row)) if c == separator), len(row))
            choices = (range(separator) if run == 0 else [separator] if run >= max_word
                       else range(readers))
            row.append(rng.choice(choices))
        plain.append(row)
    cipher = encode(plain, deck, move, bank)
    control = index % 3 == 2
    if control:
        row = cipher[-1]
        row[-1] = rng.choice([g for g in range(cards) if g not in row[-2:]])
    layout = Layout(cipher, max_word)
    truth = None if control else layout.pack([[c == separator for c in row] for row in plain])
    return layout, move, readers, truth


def independent_grammar(layout, bits):
    for flags in layout.unpack(bits):
        if any(a and b for a, b in pairwise(flags)):
            return False
        if any(not any(flags[t:t + layout.max_word + 1])
               for t in range(len(flags) - layout.max_word)):
            return False
    return True


def oracle(dll, limit):
    rng = Random(ORACLE_SEED)
    started = process_time()
    results = []
    for i in range(24):
        clock(stage0=True)
        grid, move, readers, truth = toy_packet(i, rng)
        expected, keys = brute_schedules(grid, move, readers)
        if truth is not None:
            assert truth in expected
        grammar = []
        for bits in range(1 << grid.size):
            permitted = independent_grammar(grid, bits)
            assert permitted == grid.legal(bits)
            if permitted:
                grammar.append(bits)
        grid.uniform(rng)
        assert len(grammar) == prod(grid._counts[j][-1][0] for j in grid.roots)
        observed = {}
        flips = swaps = shifts = 0
        with Scorer(dll, grid, move, readers, limit) as sc:
            for bits in grammar:
                value = sc.load(bits)
                assert value == grade_reference(grid, bits, move, bits in expected), (i, bits, value)
                observed[bits] = value
                if value == 0:
                    witness_audit(sc, bits)
            assert {b for b, score in observed.items() if score == 0} == expected
            for _ in range(6):
                for kind in ("flip", "shift", "swap"):
                    bits = rng.choice(grammar)
                    proposal = grid.proposal(bits, rng, kind)
                    if proposal is None:
                        continue
                    moves, changed = proposal
                    sc.load(bits)
                    assert sc.flip(moves) == observed[changed]
                    assert sc.flip(moves) == observed[bits]
                    if kind == "flip":
                        flips += 2
                    elif kind == "shift":
                        shifts += 2
                    else:
                        swaps += 2
        results.append(dict(toy=i, cards=len(move), readers=readers, control=truth is None,
                            candidates=len(grammar), enumerated_keys=keys, valid=len(expected),
                            flips=flips, shifts=shifts, swaps=swaps))
    totals = {k: sum(row[k] for row in results)
              for k in ("candidates", "enumerated_keys", "valid", "flips", "shifts", "swaps")}
    assert all(totals[k] > 0 for k in ("flips", "shifts", "swaps"))
    return dict(seed=ORACLE_SEED, cpu_s=process_time() - started, totals=totals, rows=results)


def sheet(tag, include_truth):
    assert tag in TAG
    rec = read(PRICE / "STAGE3.json")
    assert rec["status"] == "PASS"
    row, = [row for row in rec["rows"] if row["label"] == tag]
    path = PRICE / "generated/sheets" / f"{tag}.json"
    spec = verify(row["sheet"], path)
    data = read(path)
    packet = data["packet"]
    answer = data["answer"]
    flags = None
    if include_truth:
        flags = [[c == 26 for c in body] for body in answer["plaintext"]]
    return packet, answer["separator_row"], flags, answer if include_truth else None, spec


def benchmark(dll, grid, move, readers, limit, seed):
    rng = Random(seed)
    evaluation_cpu = total_cpu = 0.0
    proposals = {}
    total = checks = 0
    with Scorer(dll, grid, move, readers, limit) as sc, Scorer(dll, grid, move, readers, limit) as compare:
        for _ in range(2):
            baseline = grid.uniform(rng)
            assert grid.legal(baseline)
            base_score = sc.load(baseline)
            before = process_time()
            for i in range(720):
                kind = ("flip", "shift", "swap")[i % 3]
                edit, changed = next_proposal(grid, baseline, rng, kind)
                measured = process_time()
                step_score = sc.flip(edit)
                assert sc.flip(edit) == base_score
                evaluation_cpu += process_time() - measured
                proposals[kind] = proposals.get(kind, 0) + 2
                total += 2
                if i % 40 == 0:
                    assert compare.load(changed) == step_score
                    checks += 1
            total_cpu += process_time() - before
        bits = grid.uniform(rng)
        sc.load(bits)
        for i in range(60):
            edit, bits = next_proposal(grid, bits, rng, ("flip", "shift", "swap")[i % 3])
            assert sc.flip(edit) == compare.load(bits)
            checks += 1
    return dict(evaluations=total, measured_cpu_s=evaluation_cpu, batch_cpu_s=total_cpu,
                evaluations_per_cpu_s=total / evaluation_cpu, by_kind=proposals,
                batch_evaluations_per_cpu_s=total / total_cpu, full_rebuild_crosschecks=checks)


def next_proposal(grid, bits, rng, kind):
    for _ in range(10000):
        result = grid.proposal(bits, rng, kind)
        if result is not None:
            return result
    raise ValueError(f"no sampled legal {kind}")


def intake():
    limit = clock(stage0=True)
    started = process_time()
    dll, build = tools()
    tests = oracle(dll, limit)
    ties = read(PRICE / "TIES.json")
    windows = ties["trim_windows"]
    edges = {((a, i + k), (b, j + k)) for a, i, b, j, width in windows for k in range(width)}
    assert len(windows) == 18 and sorted(edges) == sorted(tuple(map(tuple, e)) for e in ties["trim_edges"])
    practice = {}
    for i, tag in enumerate(TAG):
        clock(stage0=True)
        source, move, flags, answer, spec = sheet(tag, include_truth=True)
        cipher = source["ciphertext"]
        assert len(cipher) == 9 and sum(map(len, cipher)) == 1027 and len(move) == 83
        assert sum(i != p for i, p in enumerate(move)) == 16
        assert source["planted"] == ties["original_windows"]
        assert all(g != h for row in cipher for g, h in pairwise(row))
        assert all(answer["plaintext"][a][t] == answer["plaintext"][b][u]
                   for (a, t), (b, u) in edges)
        grid = Layout(cipher)
        truth = grid.pack(flags)
        assert grid.legal(truth)
        known = replay(cipher, answer["q"], move, answer["sites"][-1], flags, 27)
        assert known and encode(answer["plaintext"], answer["q"], move, answer["sites"]) == cipher
        assert known[0] == [[answer["sites"][c] for c in row] for row in answer["plaintext"]]
        with Scorer(dll, grid, move, 27, limit) as sc:
            begin = process_time()
            value = sc.load(truth)
            fit, _, _ = witness_audit(sc, truth) if value == 0 else (None, None, None)
            cost = process_time() - begin
            counts = sc.stats()
        perf = benchmark(dll, grid, move, 27, limit, BENCH_SEED + i)
        practice[tag] = dict(input=spec, truth_V=value, zero_witness=fit is not None,
                             literal_deck_equal=fit == answer["q"], truth_cpu_s=cost,
                             decisions=grid.size, planted_space_decisions=truth.bit_count(),
                             performance=perf, **counts)
        print(tag, value, round(perf["evaluations_per_cpu_s"]), flush=True)
    passed = all(r["truth_V"] == 0 and r["zero_witness"]
                 and r["performance"]["batch_evaluations_per_cpu_s"] >= MIN_RATE
                 for r in practice.values())
    checkpoint("STAGE0", status="PASS" if passed else "FAIL", build=build, oracle=tests,
               practice=practice, cpu_s=process_time() - started, benchmark_seed=BENCH_SEED,
               intake_pins={k: pin(PRICE / k) for k in ("TIES.json", "STAGE3.json")},
               ledger="No exact repeat in notes/IDEAS.md. Step 1979 varied the move, "
                      "1283–1384 varied W4 actions and other key parts, and 2021/2022 "
                      "searched schedule trees. 2031 did supplied-move schedule SAT.")


def freeze():
    clock()
    stage0 = read(OUT / "STAGE0.json")
    assert stage0["status"] == "PASS" and not (OUT / "FREEZE.json").exists()
    verify(stage0["build"]["binary"])
    checkpoint(
        "FREEZE", status="FROZEN", solver="sl2033-v1",
        files=[pin(ROOT / "scripts" / name) for name in
               ("sl2033_v1.cpp", "sl2033_model.py", "sl2033_run.py", "wb2008_model.py",
                "ft1578_runtime.py")],
        stage0=pin(OUT / "STAGE0.json"), build=stage0["build"],
        input={tag: row["input"] for tag, row in stage0["practice"].items()},
        scope="Full nine resets/bodies, native equal ciphertext prefixes tied, no adjacent spaces, "
              "at most 20 letters in a word. Leading and trailing spaces allowed. No named letters, "
              "copy-window ties or corpus in the score.",
        score="For each separator coordinate, compute two losses over all space anchors: "
              "the loss from choosing one best glyph per slot, and the loss from choosing one "
              "best slot per glyph after subtracting ordinary reads at the separator or its "
              "no-double forbidden site. Grade is twice their sum. An otherwise zero grade "
              "requires exactly fitting the whole deck and a common legal bank, or costs one. "
              "V is the minimum across separator coordinates.",
        pilot=dict(tags=PILOT, distances=DISTANCES, samples_per_bin=SAMPLES, seed=LAND_SEED,
                   random="Exact uniform over grammar-legal assignments, using integer prefix-forest "
                          "counts. Measure decrease in Hamming distance from the same truth.",
                   shells="Independent increasing legal Hamming flip walks from the planting. "
                          "Each step flips one new decision with a fair addition/removal choice "
                          "when both exist. Resample walks blocked before the target.",
                   descent="Any legal flip, adjacent shift, or arbitrary one-space/one-letter swap "
                           "that strictly lowers both V and Hamming distance. Exhaust all closer "
                           "flips and swaps when no witness is found. Distance counts prefix "
                           "classes once. Median is the usual mean of the two central values.",
                   wrong_sheets=("price-en1", "price-fi1"), wrong_seed=WRONG_SEED,
                   wrong="For each named sheet evaluate one independent width-16 derangement "
                         "on random support, and rotate the images of four active arrows of "
                         "the true move, retaining width 16 and 12 true active arrows.",
                   gate="At least 3 of 4 sheets pass all three checks. Median V strictly "
                        "increases at d=1,2,4,8,16,32. Random median strictly above the d=32 "
                        "median. At least 25/50 descending samples in each of d=1,2,4,8,16."),
        g1=dict(tags=HOLD, condition="L pass", cpu_s_case=1200, success="3/4 legal reads "
                 "at >=98% with exact nine-body re-encryption, and no V=0 on any matched control",
                controls=["W4", "counts/zero-doubles/opening tree shuffle", "12/16 correct wrong move"]),
        stage3=dict(condition="G1 pass", fresh_cases=4, cpu_s_case=1200,
                    success="3/4 sealed fresh reads at >=98% and exact replay",
                    move_portfolio="For the first EN and FI: truth plus seven wrong moves"))


def checked_freeze():
    frozen = read(OUT / "FREEZE.json")
    assert frozen["status"] == "FROZEN"
    for spec in (*frozen["files"], frozen["stage0"], frozen["build"]["binary"]):
        verify(spec)
    return frozen


def pilot_sheet(dll, tag, seed, limit, frozen):
    source, move, flags, _, spec = sheet(tag, include_truth=True)
    assert spec == frozen["input"][tag]
    grid = Layout(source["ciphertext"])
    truth = grid.pack(flags)
    rng = Random(seed)
    rows = []
    with Scorer(dll, grid, move, 27, limit) as sc:
        assert sc.load(truth) == 0
        for distance in (*DISTANCES, None):
            scores, descents, changed, densities = [], [], [], []
            evals = restarts = 0
            t = process_time()
            for _ in range(SAMPLES):
                if awake() >= limit:
                    raise TimeoutError("pilot awake deadline")
                if distance is None:
                    bits = grid.uniform(rng)
                else:
                    bits, retries = grid.shell(truth, distance, rng)
                    restarts += retries
                d = (bits ^ truth).bit_count()
                assert grid.legal(bits) and (distance is None or distance == d)
                score = sc.load(bits)
                scores.append(score)
                changed.append(d)
                densities.append(bits.bit_count())
                found = False
                if score:
                    for edit in grid.closer(bits, truth, rng):
                        alternate = sc.flip(edit)
                        evals += 1
                        if alternate < score:
                            found = True
                            break
                        assert sc.flip(edit) == score
                        evals += 1
                descents.append(found)
            row = dict(distance=distance, samples=SAMPLES, median_V=median(scores), range_V=[min(scores), max(scores)],
                       descending=sum(descents), distance_median=median(changed),
                       median_space_decisions=median(densities), neighbor_evaluations=evals,
                       shell_restarts=restarts, cpu_s=process_time() - t)
            rows.append(row)
            print(tag, distance, row["median_V"], row["descending"], round(row["cpu_s"], 3), flush=True)
        stats = sc.stats()
    ordered = all(a["median_V"] < b["median_V"] for a, b in pairwise(rows[:6]))
    random_high = rows[-1]["median_V"] > rows[5]["median_V"]
    descents = all(row["descending"] * 2 >= row["samples"] for row in rows[:5])
    return dict(tag=tag, seed=seed, rows=rows, stats=stats, truth_space_decisions=truth.bit_count(),
                strictly_rising=ordered, random_above=random_high, descent_gate=descents,
                l_pass=ordered and random_high and descents, cpu_s=sum(row["cpu_s"] for row in rows))


def landscape():
    limit = clock()
    frozen = checked_freeze()
    assert not (OUT / "LANDSCAPE.json").exists()
    checkpoint("STAGE1_START", status="STARTED", freeze=pin(OUT / "FREEZE.json"))
    start_cpu = process_time()
    dll = native(BUILD)
    stages = []
    for i, tag in enumerate(PILOT):
        clock()
        stages.append(pilot_sheet(dll, tag, LAND_SEED + i, limit, frozen))
        checkpoint("LANDSCAPE_PROGRESS", status="STARTED", completed=stages)
    wrong = {}
    for i, tag in enumerate(("price-en1", "price-fi1")):
        clock()
        source, move, flags, _, spec = sheet(tag, include_truth=True)
        assert spec == frozen["input"][tag]
        grid = Layout(source["ciphertext"])
        truth = grid.pack(flags)
        wrong[tag] = {}
        for label, alt in zip(("random", "12_of_16"), wrong_moves(move, WRONG_SEED + i), strict=True):
            with Scorer(dll, grid, alt, 27, limit) as sc:
                begin = process_time()
                val = sc.load(truth)
                wrong[tag][label] = dict(V=val, active_arrows=[[j, k] for j, k in enumerate(alt) if j != k],
                                         true_active_arrows=sum(j != k and alt[j] == k for j, k in enumerate(move)),
                                         cpu_s=process_time() - begin, **sc.stats())
    count = sum(x["l_pass"] for x in stages)
    status = "PASS" if count >= 3 else "FAIL"
    checkpoint("LANDSCAPE", status=status, pilot=stages, wrong_moves=wrong, qualifying_sheets=count,
               cpu_s=process_time() - start_cpu, eye_reads=0, freeze=pin(OUT / "FREEZE.json"))
    (OUT / "LANDSCAPE_PROGRESS.json").unlink()
    if status == "FAIL":
        checkpoint("STAGE2", status="GATED", reason="Gate L failed", cases_run=0, controls_run=0, cpu_s=0)
        checkpoint("STAGE3", status="GATED", reason="G1 did not run", fresh_cases_run=0,
                   portfolio_cases_run=0, cpu_s=0)


if __name__ == "__main__":
    environment(WORK / "tmp")
    parser = argparse.ArgumentParser()
    parser.add_argument("stage", choices=("start", "intake", "freeze", "landscape"))
    action = parser.parse_args().stage
    globals()[action]()
