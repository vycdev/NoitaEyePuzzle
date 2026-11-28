"""Freeze, verify, and measure the deck landscape on synthetic Separator sheets."""

import argparse
from itertools import chain, pairwise, permutations
from math import ceil
from random import Random
from statistics import median
import subprocess
from time import process_time

from da2046_model import (Scorer, bank_options, brute_legal, cascade, distance, native,
                          neighbors, reference, shell, trace)
from ft1578_runtime import ROOT, awake, environment, pin, read, utc, verify, write
from sl2033_run import ORACLE_SEED, PILOT, TAG, sheet, toy_packet
from wb2008_model import encode

OUT = ROOT / "results/deckanneal_2046_20261128"
WORK = OUT / "generated"
BUILD = WORK / "da2046-v1.dylib"
COMPILE = ("clang++", "-std=c++20", "-O3", "-DNDEBUG", "-Wall", "-Wextra", "-Werror",
           "-dynamiclib", "scripts/da2046_v1.cpp", "-o", str(BUILD.relative_to(ROOT)))
BENCH_SEED = 20460022
LAND_SEED = 20460100
DISTANCES = (1, 2, 4, 8, 16, 32)
SHELL_SAMPLES = 50
RANDOM_SAMPLES = 200


def clock(reserve=120):
    start = read(OUT / "START.json")
    deadline = start["uptime_start"] + start["hard_awake_s"] - reserve
    if awake() >= deadline:
        raise TimeoutError("Step 2046 measured-awake deadline")
    return deadline


def checkpoint(name, **values):
    start = read(OUT / "START.json")
    row = dict(utc=utc(), awake_s=awake() - start["uptime_start"], **values)
    write(OUT / f"{name}.json", row)
    print(name, row.get("status", ""), round(row["awake_s"], 3), flush=True)
    return row


def oracle(dll):
    rng = Random(ORACLE_SEED)
    started = process_time()
    checks = []
    for i in range(24):
        clock()
        layout, move, readers, planted = toy_packet(i, rng)
        n = len(move)
        legal_banks = list(bank_options(move, readers, 1))
        banks = [[bank for sep, bank in legal_banks if sep == s] for s in range(n)]
        truth_legal = score_legal = decks = 0
        with Scorer(dll, layout.rows, move, readers=readers, max_word=layout.max_word) as sc:
            previous_base = None
            for deck in permutations(range(n)):
                expected = brute_legal(layout.rows, deck, move, layout.max_word, legal_banks)
                actual = sc.score(deck)
                literal = reference(layout.rows, deck, move, readers, layout.max_word, banks=banks)
                assert actual == literal[:2], (i, deck, actual, literal[:2])
                assert (actual[0] == 0) == expected, (i, deck, actual, expected)
                if decks % 16 == 0:
                    previous_base = sc.score(deck, 1)
                    assert previous_base == actual
                else:
                    assert sc.score(deck, 2) == actual, (i, deck, previous_base, actual)
                truth_legal += expected
                score_legal += actual[0] == 0
                decks += 1
            stats = sc.stats()
        assert (planted is None) or truth_legal > 0
        checks.append(dict(toy=i, cards=n, bank_site_pairs=len(legal_banks), decks=decks,
                           brute_legal=truth_legal, score_zero=score_legal, **stats))
    return dict(rows=checks, cpu_s=process_time() - started, seed=ORACLE_SEED,
                totals={key: sum(row[key] for row in checks) for key in
                        ("decks", "brute_legal", "score_zero", "evaluations", "incremental_evaluations")},
                brute_deck_bank_pairs=sum(row["decks"] * row["bank_site_pairs"] for row in checks))


def verify_zero(rows, deck, move, s, readers=27):
    value, separator, bank, paths = reference(rows, deck, move, readers)
    assert (value, separator) == (0, s)
    named = [p for p in bank if p != s] + [s]
    tokens = [[named.index(p) for p in path] for path in paths]
    assert encode(tokens, deck, move, named) == rows
    return bank, paths


def practice(dll):
    checks = {}
    for index, tag in enumerate(TAG):
        clock()
        started = process_time()
        packet, move, truth, answer, spec = sheet(tag, include_truth=True)
        rows, deck, s = packet["ciphertext"], answer["q"], answer["sites"][-1]
        assert encode(answer["plaintext"], deck, move, answer["sites"]) == rows
        rng = Random(BENCH_SEED + index)
        with Scorer(dll, rows, move) as sc:
            score, chosen = sc.score(deck)
            assert score == 0
            _, reads = verify_zero(rows, deck, move, chosen)
            planted_reads = trace(rows, deck, move, s)
            assert [[x == s for x in row] for row in planted_reads] == truth
            probes = []
            for base in (deck, rng.sample(deck, len(deck))):
                swaps = [rng.sample(range(len(deck)), 2) for _ in range(256)]
                decks = [base.copy() for _ in swaps]
                for changed, (a, b) in zip(decks, swaps, strict=True):
                    changed[a], changed[b] = changed[b], changed[a]
                sc.score(base, 1)
                begin = process_time()
                alternatives = [sc.score(d, 2) for d in decks]
                inc_cpu = process_time() - begin
                begin = process_time()
                cold = [sc.score(d) for d in decks]
                cold_cpu = process_time() - begin
                assert alternatives == cold
                # Independently recount full-size negative grades from both baselines.
                for d, observed in zip(decks[:2], alternatives[:2], strict=True):
                    assert reference(rows, d, move)[:2] == observed
                probes.append(dict(evaluations=len(decks), incremental_cpu_s=inc_cpu, cold_cpu_s=cold_cpu,
                                   incremental_per_cpu_s=len(decks) / inc_cpu, cold_per_cpu_s=len(decks) / cold_cpu))
        checks[tag] = dict(input=spec, score=score, separator=chosen, planted_separator=s,
                           planted_space_cascade=cascade(reads, planted_reads, chosen, s),
                           reencrypted_bodies=len(rows), reencrypted_glyphs=sum(map(len, rows)),
                           used_glyphs=len(set(chain.from_iterable(rows))), probes=probes,
                           cpu_s=process_time() - started)
        print(tag, score, [round(x["incremental_per_cpu_s"]) for x in probes], flush=True)
    return checks


def intake():
    clock()
    checkpoint("STAGE0_START", status="STARTED")
    begin = process_time()
    subprocess.run(COMPILE, cwd=ROOT, check=True)
    build = dict(command=COMPILE, binary=pin(BUILD),
                 compiler=subprocess.check_output(["clang++", "--version"], text=True).splitlines()[0])
    dll = native(BUILD)
    try:
        toys = oracle(dll)
        plants = practice(dll)
    except (AssertionError, ValueError, TimeoutError) as failure:
        checkpoint("STAGE0", status="FAIL", failure=repr(failure), build=build, cpu_s=process_time() - begin)
        raise
    checkpoint("STAGE0", status="PASS", build=build, oracle=toys, practice=plants,
               cpu_s=process_time() - begin,
               ledger=dict(status="No exact prior test", files=[pin(ROOT / n) for n in
                           ("notes/IDEAS.md", "data/research-map.json")],
                           nearest="2014 also annealed with a supplied move, but used an explicit separator coordinate and a detected-window/concentration guide. 2008 supplied early space flags in its move-supplied search and withheld the move in its blind search. 2017 supplied opening decisions. 2033 and 2043 searched schedules."),
               forced_replay=dict(branch_bits_per_body=0, reset="Same deck and clock zero on every body",
                                  rule="Read the unique site holding the observed glyph. Emit first, advance by one, and apply the supplied pull permutation only at the separator site.",
                                  forbidden="The unique p with (move[p] + 1) mod N = s cannot belong to the bank, including s.",
                                  ties="The same reset and equal glyph prefixes imply identical states and decisions inductively."))


def freeze():
    clock()
    stage = read(OUT / "STAGE0.json")
    assert stage["status"] == "PASS" and not (OUT / "FREEZE.json").exists()
    verify(stage["build"]["binary"])
    names = ("da2046_v1.cpp", "da2046_model.py", "da2046_run.py", "sl2033_run.py",
             "sl2033_model.py", "wb2008_model.py", "ft1578_runtime.py", "ra1941_model.py",
             "ws1993_cases.py", "cd1917_intake.py", "el1774_model.py")
    checkpoint("FREEZE", status="FROZEN", solver="da2046-v1", stage0=pin(OUT / "STAGE0.json"),
               nearest_prior=dict(step=2014, report=pin(ROOT / "notes/MOVEDECK_20261128.md"),
                                  difference="Separately mutated the separator site and used the step 2008 window/concentration guide. No exact graded bank score minimized over sites or distance-shell test."),
               build=stage["build"], files=[pin(ROOT / "scripts" / name) for name in names],
               score="Min over feasible separator sites of out-of-bank ordinary reads under an exact shared cyclic nonadjacent bank, plus one per adjacent space pair, each 21-letter window, and inconsistent opening decision. Equal-prefix decisions are identically tied. Leading and trailing spaces allowed. Lowest separator coordinate breaks score ties.",
               pilot=dict(sheets=PILOT, distances=DISTANCES, shell_samples=SHELL_SAMPLES,
                          random_samples=RANDOM_SAMPLES, rng_seed_base=LAND_SEED,
                          shells="At each step sample uniformly over transpositions merging two cycles of the relative permutation. This gives exact swap distance, with a declared shell sampling law.",
                          uniform="Uniform random permutations. The empirical fifth percentile is the 10th of 200 sorted scores.",
                          descent="Any single swap strictly decreasing S and exact transposition distance to the planted reset deck. Test a random order of all within-cycle swap pairs until a witness or exhaustion.",
                          cascade="Count physical body cells with different forced space decisions. Primary at the minimizing separator, secondary holding the planted separator fixed.",
                          gate="At least three of four satisfy strict median rise at d=1,2,4,8,16, d=16 median strictly below random fifth percentile, and at least 45/50 descending decks in every shell through d=16."))


def checked():
    config = read(OUT / "FREEZE.json")
    assert config["status"] == "FROZEN"
    for item in (*config["files"], config["build"]["binary"], config["stage0"]):
        verify(item)
    return config


def landscape_sheet(dll, tag, index, config):
    packet, move, _, answer, spec = sheet(tag, include_truth=True)
    assert spec == read(OUT / "STAGE0.json")["practice"][tag]["input"]
    assert tag == config["pilot"]["sheets"][index]
    rows, truth, s = packet["ciphertext"], answer["q"], answer["sites"][-1]
    planted = trace(rows, truth, move, s)
    rng = Random(LAND_SEED + index)
    bins, samples = [], {}
    start = process_time()
    with Scorer(dll, rows, move) as sc:
        for d in (*DISTANCES, None):
            clock()
            begin = process_time()
            batch = []
            count = RANDOM_SAMPLES if d is None else SHELL_SAMPLES
            for _ in range(count):
                clock()
                deck = rng.sample(truth, len(truth)) if d is None else shell(truth, d, rng)
                score, separator = sc.score(deck, 1)
                paths = trace(rows, deck, move, separator)
                fixed = trace(rows, deck, move, s) if separator != s else paths
                found = False
                tried = 0
                if score:
                    for a, b in neighbors(deck, truth, rng):
                        tried += 1
                        deck[a], deck[b] = deck[b], deck[a]
                        alternate, _ = sc.score(deck, 2)
                        deck[a], deck[b] = deck[b], deck[a]
                        if alternate < score:
                            found = True
                            break
                batch.append(dict(score=score, distance=distance(deck, truth), separator=separator,
                                  cascade=cascade(paths, planted, separator, s),
                                  fixed_site_cascade=cascade(fixed, planted, s, s),
                                  downhill=found, closer_evaluations=tried))
            scores = sorted(x["score"] for x in batch)
            label = "random" if d is None else str(d)
            samples[label] = batch
            row = dict(distance=d, samples=count, median_S=median(scores), range_S=[scores[0], scores[-1]],
                       fifth_percentile_S=scores[ceil(0.05 * count) - 1],
                       descending=sum(x["downhill"] for x in batch),
                       median_cascade=median(x["cascade"] for x in batch),
                       median_planted_site_cascade=median(x["fixed_site_cascade"] for x in batch),
                       median_distance=median(x["distance"] for x in batch),
                       planted_site_winners=sum(x["separator"] == s for x in batch),
                       closer_evaluations=sum(x["closer_evaluations"] for x in batch), cpu_s=process_time() - begin)
            bins.append(row)
            print(tag, label, row["median_S"], row["descending"], row["median_cascade"],
                  row["closer_evaluations"], round(row["cpu_s"], 3), flush=True)
        stats = sc.stats()
    sample_file = OUT / f"LANDSCAPE_{tag}.json"
    write(sample_file, dict(tag=tag, seed=LAND_SEED + index, samples=samples))
    rising = all(a["median_S"] < b["median_S"] for a, b in pairwise(bins[:5]))
    separation = bins[4]["median_S"] < bins[-1]["fifth_percentile_S"]
    downhill = all(row["descending"] >= 45 for row in bins[:5])
    return dict(tag=tag, bins=bins, strictly_rising=rising, random_tail_separation=separation,
                downhill_gate=downhill, passed=rising and separation and downhill,
                planted_separator=s, planted_spaces=sum(p == s for p in chain.from_iterable(planted)),
                samples_file=pin(sample_file), stats=stats, cpu_s=process_time() - start)


def landscape():
    clock()
    config = checked()
    begin = process_time()
    checkpoint("STAGE1_START", status="STARTED", freeze=pin(OUT / "FREEZE.json"))
    dll = native(BUILD)
    pilots = []
    for i, tag in enumerate(PILOT):
        pilots.append(landscape_sheet(dll, tag, i, config))
        checkpoint("LANDSCAPE_PROGRESS", status="STARTED", completed=[row["tag"] for row in pilots])
    (OUT / "LANDSCAPE_PROGRESS.json").unlink()
    count = sum(row["passed"] for row in pilots)
    checkpoint("LANDSCAPE", status="PASS" if count >= 3 else "FAIL", qualifying_sheets=count,
               pilot=pilots, cpu_s=process_time() - begin, eye_reads=0)
    if count < 3:
        for stage, gate in ((2, "P"), (3, "G"), (4, "reader")):
            checkpoint(f"STAGE{stage}", status="GATED", gate=gate, reason="Gate L2 failed",
                       plant_cases=0, control_cases=0, cpu_s=0)


if __name__ == "__main__":
    environment(WORK / "tmp")
    parser = argparse.ArgumentParser()
    parser.add_argument("stage", choices=("intake", "freeze", "landscape"))
    globals()[parser.parse_args().stage]()
