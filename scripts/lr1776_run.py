"""Freeze, fit and grade the opened one-worker 83-card practice panels."""
from collections import Counter
from math import factorial
import subprocess
import sys

from ft1578_runtime import ROOT, awake, environment, free_disk, interruptible, pin, read, verify, write
from lr1776_data import FRAME, N, PLANTS, PREVIOUS, canonical, draw, physical, rotate_key, shuffled, source_practice
from lr1776_fit import (BEST_SECONDS, CLOCK_SUM_LIMIT, LEVELS, RUNNER_SECONDS, SCALE, cuts, evidence,
                        finite_checks, infer, score)
from lr1776_width import OUT, WORK, Worker, configure, python_readers

SHAPES = ("prefix", "whole")
MAIN_READ = ("en-l1249", "fi-w4", "fi-w4-shuffle")
OPTIONAL = ("fi-l1249", "en-w4")
OPTIONAL_RESERVE = 16 * 210 + 1800 + 120
NULLS = {tag + "-shuffle": tag for tag, (_, _, layout) in PLANTS.items() if layout == "no-adjacent"}
SOURCE_FILES = tuple(ROOT / "scripts" / f"lr1776_{name}.py"
                     for name in ("controls", "data", "fit", "run", "width"))


def freeze(run):
    from importlib.metadata import version

    run.begin("STAGE1")
    control = read(OUT / "STAGE0.json")
    specs = read(WORK / "books.json")
    deps = [FRAME, *PREVIOUS, run.SCHEDULE, run.REPAIR, run.GUARD_SOURCE,
            *(ROOT / "scripts" / name for name in
              ("nj1775_model.py", "el1774_model.py", "cz1759_packets.py", "cz1760_packets.py",
               "wt1713_worker.py", "w83_1758_run.py", "w83_1758_runtime.py", "w83_1758_worker.py",
               "w83_1758_build.py", "w83_1758_sat.py", "w83_1758_common.py", "w83_1758_rank.cpp",
               "sw1763_panel.py", "ss1686_moves.py", "wt1694_solver.py", "ms1705_moves.py"))]
    frozen = run.checkpoint(
        "PROTOCOL", status="FROZEN_BEFORE_BENCHMARK_DRAWS",
        stage0=pin(OUT / "STAGE0.json"),
        supplied_layout_control=control["status"] == "PASS",
        public_sources=specs, dependencies=list(map(pin, deps)), code=list(map(pin, SOURCE_FILES)),
        versions={package: version(package) for package in ("numpy", "scipy", "ortools", "python-sat")},
        plants=PLANTS, nulls=NULLS,
        draw_rule="Each specified prose seed is drawn once. Take the first of at most 64 independent "
                  "reset/move/reader tuples with zero adjacent doubles in the nine ciphertext messages. "
                  "No individual rows or sites are redrawn to avoid doubles. Seeds derive from SHA-256 "
                  "LAYOUTREAD_1776 labels. Practice opening tree and copy windows are inherited from 1761.",
        shuffle_rule="Keep ciphertext fixed and permute the supplied plaintext positions independently "
                     "within each of all nine messages using the declared seeded shuffle. Apply cuts afterward.",
        cuts={str(level): {shape: cuts(level, shape) for shape in SHAPES} for level in LEVELS},
        weights=dict(equation="r_b-r_a = t-u mod 83 for a<b at equal glyphs and clocks t,u",
                     deduplication="One observation per (glyph, letter, reset-anchored clock). "
                                   "Use each unordered distinct-letter observation pair for a glyph.",
                     integer=f"round({SCALE}*exp(-4*(t+u)/83)) when t+u <= {CLOCK_SUM_LIMIT}; zero otherwise.",
                     contradictions="Offsets 0, 1 and 82 contribute unavoidable violations."),
        fit=dict(model="CP-SAT with r_0=0, 27 injective cyclic non-adjacent readers, "
                       "and maximum clock-weighted satisfied modular equations. Tolerant maximum agreement "
                       "is primary. A hard violation ceiling is supported for fixed checks.",
                 silent_sites="With at least two unscored letters, omit them during fitting and complete "
                              "the bank greedily. Any set of at most 26 readers forbids at most 78 sites. "
                              "Anchor the least-index scored letter and rotate the completed layout to r_0=0.",
                 first_cap_seconds=BEST_SECONDS, second_cap_seconds=RUNNER_SECONDS, workers=1,
                 runner="Exclude the first vector and optimize again. If two letters have no score terms, "
                        "swapping them gives a constructive tie for every possible optimum."),
        success="Per shape and each tested level, at least 3/4 selected layouts match all 27 sites up to "
                "rotation. Every null must have no incumbent or a certified upper margin strictly below "
                "the smallest certified lower margin of the four plants. A feasible but unproved null "
                "margin cannot pass by being unknown. This is descriptive separation. "
                "Grade both floor controls on the same unrestricted non-adjacent fit.",
        stage3=dict(power_stop="Stop if >=2/4 of the 1027-letter non-adjacent layouts fail exact recovery.",
                    code_reference="914cb3be0", main=MAIN_READ, optional=OPTIONAL, width=4,
                    model="Use the same support<=4 and universal no-double 1763 solver model for both laws. "
                          "It contains the L1249 cycle shapes. Natural-zero generating keys can still fall "
                          "outside the universal guard; never condition or replace draws on that account.",
                    schedules="All 16 proposals up to 210 awake/CPU seconds each; maximize replay, "
                              "minimize loss, then first index. Exact search up to 1200 CPU s "
                              "(A to 88%), ranked continuation up to 1800 combined CPU s.",
                    footprint_bytes=5 << 30, disk_floor_bytes=6 << 30, workers=1,
                    optional_free_seconds=OPTIONAL_RESERVE,
                    tally="A certificate must reproduce all nine physical messages and the full supplied "
                          "text. Check equivalence against the original generating witness and report "
                          "the count of residual differences plus L1249 shape membership."),
        file_scope="Repository-local outputs in this step's new paths only. No Eye inputs or answer "
                   "fixtures. The only cross-clone reads are exact archive pins listed in Stage 0.",
        finite_oracles=finite_checks())
    paths = [*SOURCE_FILES, OUT / "PROTOCOL.json", OUT / "START.json",
             OUT / "STAGE0_START.json", OUT / "STAGE0.json", OUT / "STAGE1_START.json"]
    revision = run.publish("Freeze the 83-card known-text reader layout benchmark", paths)
    assert run.git("show", f"{revision}:{(OUT / 'PROTOCOL.json').relative_to(ROOT)}") == (
        OUT / "PROTOCOL.json").read_bytes()
    return run.checkpoint("STAGE1", status="PUSHED_BEFORE_BENCHMARK_DRAWS", commit=revision,
                          protocol=pin(OUT / "PROTOCOL.json"), sources=list(frozen["public_sources"]))


def draw_panel(run, settings):
    frozen = read(OUT / "STAGE1.json")
    verify(frozen["protocol"])
    for spec in (*settings["code"], *settings["dependencies"]):
        verify(spec)
    subprocess.run(["git", "merge-base", "--is-ancestor", frozen["commit"], "origin/main"],
                   cwd=ROOT, check=True)
    run.begin("DRAWS")
    practice = source_practice(settings["public_sources"])
    draw_receipts = {}
    for tag, (book, law, layout) in PLANTS.items():
        packet, key, info = draw(practice, settings["public_sources"][book], law, layout, tag)
        commit_input(tag, packet, key)
        draw_receipts[tag] = info | intake(tag)
    for tag, parent in NULLS.items():
        source = read(WORK / "inputs" / f"{parent}.infer.json")
        packet = shuffled(source, tag)
        commit_input(tag, packet)
        changes = [sum(x != y for x, y in zip(a, b, strict=True))
                   for a, b in zip(source["crib"], packet["crib"], strict=True)]
        draw_receipts[tag] = dict(parent=parent, changed_letters=changes, **intake(tag))
    run.checkpoint("DRAWS", status="OPENED_PRACTICE_PREPARED", cases=draw_receipts)


def commit_input(tag, packet, key=None):
    write(WORK / "inputs" / f"{tag}.infer.json",
          {k: packet[k] for k in ("ciphertext", "crib")})
    if key is not None:
        write(WORK / "solve" / f"{tag}.truth.json", key | {"sites": packet["sites"]})


def intake(tag):
    result = dict(input=pin(WORK / "inputs" / f"{tag}.infer.json"))
    answer = WORK / "solve" / f"{tag}.truth.json"
    if answer.exists():
        result["evaluator"] = pin(answer)
    return result


def closest(got, true, selected=None):
    if got is None:
        return dict(wrong=None, rotation=None, wrong_letters=None)
    letters = list(range(27)) if selected is None else selected
    if not letters:
        return dict(wrong=0, rotation=0, wrong_letters=[])
    differences = Counter((got[x] - true[x]) % N for x in letters)
    rotation = min(differences, key=lambda shift: (-differences[shift], shift))
    wrong = [x for x in letters if (got[x] - true[x]) % N != rotation]
    return dict(wrong=len(wrong), rotation=rotation, wrong_letters=wrong)


def drift(packet, key):
    from itertools import combinations
    from lr1776_fit import clock_weight

    hits = {}
    readers = key["sites"]
    for text, glyphs in zip(packet["crib"], packet["ciphertext"], strict=True):
        deck = list(range(N))
        for clock, (letter, glyph) in enumerate(zip(text, glyphs, strict=True)):
            pure = (readers[letter] + clock) % N
            real = deck[readers[letter]]
            assert glyph == key["q"][real]
            hits.setdefault(glyph, {}).setdefault((letter, clock), real == pure)
            deck = [deck[(r + 1) % N] for r in key["T"][letter]]
    bins = {}
    for items in hits.values():
        for ((a, t), pure_a), ((b, u), pure_b) in combinations(sorted(items.items()), 2):
            if a == b:
                continue
            clock = max(t, u)
            band = "0-17" if clock < 18 else "18-40" if clock <= 40 else "41-82" if clock < 83 else "83+"
            row = bins.setdefault(band, Counter())
            offset = t - u
            agrees = (readers[b] - readers[a]) % N == offset % N
            assert agrees or not (pure_a and pure_b)
            row["pairs"] += 1
            row["wrap_pairs"] += max(readers[a] + t, readers[b] + u) >= N
            row["agreement"] += agrees
            row["violated_weight"] += 0 if agrees else clock_weight(t, u)
            row["weight"] += clock_weight(t, u)
            row["both_pure"] += pure_a and pure_b
    return bins


def grade_fit(packet, truth, row):
    votes, impossible, _ = evidence(packet, row["cuts"])
    planted_score = score(votes, truth)
    got = row["selected_sites"]
    selected_score = score(votes, got) if got is not None else None
    assert row["vote_weight"] == impossible + sum(sum(menu.values()) for menu in votes.values())
    return dict(
        full_layout=closest(got, truth),
        known_sites_only=closest(got, truth, row["supplied_letters_seen"]),
        scored_sites_only=closest(got, truth, sorted(set(range(27)) - set(row["unscored_letters"]))),
        planted_score=planted_score,
        planted_violation=row["vote_weight"] - planted_score,
        selected_minus_planted_score=None if selected_score is None else selected_score - planted_score,
    )


def inference(run, settings):
    from el1774_model import universal_no_double

    run.begin("STAGE2")
    benchmark = read(OUT / "DRAWS.json")["cases"]
    measured = {}
    for tag, record in benchmark.items():
        packet = read(ROOT / verify(record["input"])["path"])
        cache = {}
        measured[tag] = {}
        for level in LEVELS:
            fitted = {}
            for shape in SHAPES:
                if run.remaining() <= run.runtime.RESERVE:
                    raise TimeoutError("Stage 2 reached the awake closeout reserve")
                exposed = tuple(settings["cuts"][str(level)][shape])
                if exposed not in cache:
                    cache[exposed] = infer(packet, exposed)
                fitted[shape] = cache[exposed]
            measured[tag][str(level)] = fitted
        run.checkpoint(f"FIT_{tag}", status="FITTED", case=tag, rows=measured[tag],
                       calls=len(cache), cpu_seconds=sum(r["cpu_seconds"] for r in cache.values()))
    run.checkpoint("STAGE2_FITS", status="CHECKPOINTED_BEFORE_LAYOUT_COMPARISON",
                   fits=[pin(OUT / f"FIT_{tag}.json") for tag in measured])
    grading = {}
    for tag, levels in measured.items():
        record = benchmark[tag]
        evaluator = record.get("evaluator")
        if evaluator is None:
            continue
        key = read(ROOT / verify(evaluator)["path"])
        packet = read(ROOT / record["input"]["path"])
        full = levels["1027"]["prefix"]["supplied_letters_seen"]
        unseen = sorted(set(range(27)) - set(full))
        ambiguity = None
        if len(unseen) >= 2:
            first, second = unseen[:2]
            swapped = key["sites"].copy()
            swapped[first], swapped[second] = swapped[second], swapped[first]
            assert canonical(swapped) != canonical(key["sites"])
            proof = physical(packet | {"sites": swapped}, key, record["law"])
            ambiguity = dict(swapped=[first, second], replay=proof,
                             ciphertext_equivalent_layouts_at_least=factorial(len(unseen)))
        grading[tag] = dict(
            unseen_full=unseen, unused_site_ambiguity=ambiguity, drift=drift(packet, key),
            raw_rows_outside_1763_guard=[x for x, row in enumerate(key["T"])
                                         if not universal_no_double(row, x, key["sites"])],
            levels={level: {shape: grade_fit(packet, key["sites"], row)
                            for shape, row in shapes.items()} for level, shapes in levels.items()},
        )
    table = {}
    nonadj = [tag for tag, (_, _, layout) in PLANTS.items() if layout == "no-adjacent"]
    floor = [tag for tag in PLANTS if tag not in nonadj]
    for level in LEVELS:
        label = str(level)
        table[label] = {}
        for shape in SHAPES:
            plant_margins = {tag: measured[tag][label][shape]["margin_lower"] for tag in nonadj}
            null_margins = {tag: measured[tag][label][shape]["margin_upper"] for tag in NULLS}
            smallest = None if None in plant_margins.values() else min(plant_margins.values())
            def exact(tag):
                return grading[tag]["levels"][label][shape]["full_layout"]["wrong"] == 0
            n_exact = sum(exact(tag) for tag in nonadj)
            nulls_ok = all(not measured[tag][label][shape]["selected_sites"] or
                           (smallest is not None and margin is not None and margin < smallest)
                           for tag, margin in null_margins.items())
            table[label][shape] = dict(
                exact_nonadjacent=n_exact, exact_floor=sum(exact(tag) for tag in floor),
                unique_optima=sum(rows[label][shape]["unique"] is True for rows in measured.values()),
                optimum_proved=sum(rows[label][shape]["best"]["status"] == "OPTIMAL"
                                   or rows[label][shape]["best"].get("score") is not None
                                   and rows[label][shape]["best"]["score"] == rows[label][shape]["best"]["upper"]
                                   for rows in measured.values()),
                fits=sum(rows[label][shape]["selected_sites"] is not None for rows in measured.values()),
                cpu_seconds=sum(rows[label][shape]["cpu_seconds"] for rows in measured.values()),
                plant_margin_lowers=plant_margins, null_margin_uppers=null_margins,
                null_threshold=smallest, nulls_ok=nulls_ok, passed=n_exact >= 3 and nulls_ok)
    proceed = table["1027"]["prefix"]["exact_nonadjacent"] >= 3
    return run.checkpoint("STAGE2", status="POWER_PASS" if proceed else "POWER_STOP",
                          table=table, grades=grading, proceed=proceed,
                          cpu_seconds=sum(read(OUT / f"FIT_{tag}.json")["cpu_seconds"] for tag in measured))


def read_case(run, tag):
    from el1774_model import universal_no_double

    run.begin(f"READ_{tag}")
    shuffle = tag in NULLS
    row = read(OUT / f"FIT_{tag}.json")["rows"]["1027"]["prefix"]
    readers = row["selected_sites"]
    assert readers is not None
    source = read(WORK / "inputs" / f"{tag}.infer.json")
    packet = source | dict(n=83, a=27, sites=readers, names=[], moves=[[0, list(range(N))]], lm="-",
                           source_model="-")
    packet_path, root = run.files(tag)
    write(packet_path, packet)
    root_timing = Worker(f"{tag}-root", ("root", 4, packet_path, root), 110).wait()
    trials = []
    selection = dict(completed=0, cpu_seconds=0)
    if root_timing["status"] != "FINISHED":
        verdict = root_timing["status"]
    elif read(root)["status"] == "UNSAT":
        verdict = "PROVED_KEYLESS"
    else:
        outcomes = {}
        for index in range(16):
            if run.remaining() <= run.runtime.RESERVE:
                break
            outcomes[index] = run.launch_start(tag, 4, index).wait()
            print(tag, index, outcomes[index]["status"], outcomes[index]["cpu_seconds"], flush=True)
        with python_readers():
            selection = run.select_proposals(tag, outcomes)
            if selection["status"] == "SELECTED" and run.remaining() > run.runtime.RESERVE:
                trials.append(run.run_engine(tag, 4, "exact", run.EXACT_CAP))
                if trials[-1]["status"] not in {"CERTIFIED", "PROVED_KEYLESS"} and (
                    run.remaining() > run.runtime.RESERVE
                ):
                    cap = min(run.SEARCH_CAP, max(1, run.SEARCH_CAP - trials[0]["worker"]["cpu_seconds"]))
                    trials.append(run.run_engine(tag, 4, "ranked", cap))
        verdict = trials[-1]["status"] if trials else selection["status"]
    last = trials[-1] if trials else {}
    record = run.checkpoint(
        f"READ_{tag}", status=verdict, packet=pin(packet_path), root_worker=root_timing,
        completed_starts=selection["completed"], proposal_hits=selection.get("best", {}).get("hits"),
        proposal_cpu=selection["cpu_seconds"], search_cpu=sum(row["worker"]["cpu_seconds"] for row in trials),
        witness=last.get("witness"), roundtrip=last.get("roundtrip"))
    if verdict != "CERTIFIED":
        return record

    key = read(ROOT / verify(record["witness"])["path"])
    assert physical(packet, key, "W4") == record["roundtrip"]
    assert all(universal_no_double(row, x, readers) for x, row in enumerate(key["T"]))
    if shuffle:
        return record | {"matches_shuffled_crib": key["plaintext"] == source["crib"]}
    truth = read(WORK / "solve" / f"{tag}.truth.json")
    rotated = rotate_key(truth, truth["sites"][0])
    # The original key remains a witness with its own rotation class.
    physical(packet | {"sites": canonical(truth["sites"])}, rotated, PLANTS[tag][1])
    residuals = [[m, t, a, b] for m, (before, after) in enumerate(
        zip(truth["plaintext"], key["plaintext"], strict=True))
                 for t, (a, b) in enumerate(zip(before, after, strict=True)) if a != b]
    return run.checkpoint(f"GRADE_{tag}", status="CERTIFIED", read=pin(OUT / f"READ_{tag}.json"),
                          correct=1027 - len(residuals), certified_equivalent_residuals=residuals,
                          exact_reencryption=True, like_L1249=all(
                              (len(moved := [i for i, x in enumerate(row) if i != x]) in (0, 3, 4)
                               and (len(moved) != 4 or all(row[row[i]] == i for i in moved)))
                              for row in key["T"]))


def stage3(run, fit, settings):
    run.begin("STAGE3")
    if not fit["proceed"] or not settings["supplied_layout_control"]:
        return run.checkpoint("STAGE3", status="SKIPPED", read_cases={},
                              reason="Whole-text layout power stop" if not fit["proceed"] else (
                                  "Supplied-layout pipeline control failed"), worker_cpu_seconds=0)
    results = {}
    for tag in MAIN_READ + OPTIONAL:
        if tag in OPTIONAL and run.remaining() < OPTIONAL_RESERVE + run.runtime.RESERVE:
            results[tag] = dict(status="INSUFFICIENT_AWAKE_BUDGET_FOR_OPTIONAL_CASE")
            continue
        if run.remaining() <= run.runtime.RESERVE:
            results[tag] = dict(status="STAGE_TIME_LIMIT")
            continue
        results[tag] = read_case(run, tag)
    return run.checkpoint("STAGE3", status="READ_COMPLETE", read_cases=results)


def main():
    environment(WORK / "tmp")
    interruptible()
    run, _ = configure()
    run.Worker = Worker
    action, = sys.argv[1:]
    if action == "freeze":
        freeze(run)
    elif action == "benchmark":
        settings = read(OUT / "PROTOCOL.json")
        if not (OUT / "DRAWS.json").exists():
            draw_panel(run, settings)
        fit = read(OUT / "STAGE2.json") or inference(run, settings)
        stage3(run, fit, settings)
    else:
        raise ValueError(action)


if __name__ == "__main__":
    main()
