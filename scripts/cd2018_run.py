"""Run step 2018 practice readers with an awake deadline and sealed grades."""

import argparse
from collections import Counter
from hashlib import sha256
from itertools import pairwise
from pathlib import Path
from random import Random
import subprocess
import sys
import time

from ft1578_runtime import ROOT, awake, environment, free_disk, pin, read, utc, verify, write

sys.dont_write_bytecode = True

OUT = ROOT / "results/cribdeck_2018_20261128"
WORK = OUT / "generated"
environment(WORK / "tmp")

from cd2018_relations import audit_toys, fragments, opening_pattern, placements
from dr2012_model import CELLS, MIN_CORRECT, N, SPACE, legal, make_key, replay, support, trace
from cz1759_model import prefix_lengths
from sz1996_practice import digest

PRIOR = ROOT / "results/deckready_2012_20261128"
CPP = ROOT / "scripts/cd2018_v1.cpp"
BUILD = ["clang++", "-O3", "-std=c++20", "-Wall", "-Wextra", "-Werror"]
EXE = WORK / "cd2018-v1"
DEV = ("en1", "en2", "fi1", "fi2", "dev-en11", "dev-fi21")
RUNGS = (36, 30, 24, 18)
SAMPLES = 48
SIZE_RANGE = [2, 35]
CAPS = {0: 1500, 1: 3000, 2: 3600, 3: 4200}
SEED_ROOT = "2026-11-28/noita-eye-practice/step-2018/cribdeck/v1"


def seed(label):
    return int.from_bytes(sha256(f"{SEED_ROOT}/{label}".encode()).digest()[:8], "big")


def checkpoint(name, **row):
    start = read(OUT / "START.json")
    record = dict(utc=utc(), awake_s=round(awake() - start["start_awake"], 3), **row)
    write(OUT / f"{name}.json", record)
    print(name, record.get("status"), record["awake_s"], flush=True)
    return record


def stage_clock(number):
    free_disk()
    anchor = read(OUT / "START.json")
    now = awake()
    hard = anchor["start_awake"] + anchor["limit_awake_s"]
    end = min(now + CAPS[number], hard - 180)
    if end <= now:
        raise TimeoutError("No research time before closeout")
    checkpoint(f"STAGE{number}_START", status="RUNNING", max_awake_s=end - now,
               stop_awake_clock=end)
    return end


def frozen_model_args():
    old = read(PRIOR / "FREEZE.json")
    return [str(ROOT / old["models"][lan]["path"]) for lan in ("en", "fi")]


def archived(stage, tag):
    summary = read(PRIOR / f"STAGE{stage}.json")["rows"]
    item = summary[tag]["answer"]
    case = read(ROOT / verify(item)["path"])
    sealed = read(PRIOR / f"STAGE{stage}_SEAL.json")["cases"][tag]
    assert digest(case) == sealed["answer_sha256"]
    return case, item


def canonical(key):
    advance, space = key["advance"], key["sites"][SPACE]
    reset = [key["physical"][(p + space) * advance % N] for p in range(N)]
    readers = [(p - space) % N for p in key["sites"]]
    pull = [(key["row"][(p + space) % N] - space) % N for p in range(N)]
    return make_key(reset, 1, readers, pull)


def same_characters(text, truth, rename=False):
    if rename:
        import numpy as np
        from scipy.optimize import linear_sum_assignment

        count = np.zeros((SPACE, SPACE), dtype=np.int32)
        for a, b in zip(sum(text, []), sum(truth, []), strict=True):
            if a != SPACE and b != SPACE:
                count[a, b] += 1
        ix, iy = linear_sum_assignment(count, maximize=True)
        names = dict(zip(map(int, ix), map(int, iy), strict=True)) | {SPACE: SPACE}
        text = [[names[a] for a in body] for body in text]
    else:
        names = dict(enumerate(range(SPACE + 1)))
    diff = [[i, j, a, b] for i, (x, y) in enumerate(zip(text, truth, strict=True))
            for j, (a, b) in enumerate(zip(x, y, strict=True)) if a != b]
    return CELLS - len(diff), diff, names


def unpack(path, advance):
    """Decode the co2012-compatible witness record."""
    lines = path.read_text().splitlines()
    _, _, *spaces = lines[0].split()
    stat = dict(prelude_spaces=list(map(int, spaces)))
    exact, best = [], None
    i = 1
    while i < len(lines):
        kind, *fields = lines[i].split()
        if kind == "search":
            cpu, n1, n2, n3, epochs, ne, cap = fields
            stat.update(cpu_s=float(cpu), proposals=int(n1), evaluations=int(n2),
                        accepted=int(n3), epochs=int(epochs), exact_evaluations=int(ne),
                        awake_cap=cap == "1")
            i += 1
            continue
        if kind == "widths":
            stat["coverage_by_size"] = {size: value for size, value in
                                        enumerate(map(int, fields), 2) if value >= 0}
            i += 1
            continue
        event = None
        if kind == "exact":
            when, language, width = fields
            event = dict(cpu_s=float(when), language=int(language), size=int(width))
            i += 1
            kind, *fields = lines[i].split()
            assert kind == "witness"
        else:
            assert kind == "coverage"
        count, score = fields
        reset, sites, row = [list(map(int, line.split())) for line in lines[i + 1:i + 4]]
        candidate = dict(key=make_key(reset, advance, sites, row), coverage=int(count),
                         model_bits=float(score))
        if event is None:
            best = candidate
        else:
            exact.append(candidate | event)
        i += 4
    return stat, exact, best


def grade(case, output, crib=None, fixed=None, rename=False, require_size=False, selected=None):
    advance = case["key"]["advance"] if crib is None else 1
    stat, exact, best = unpack(output, advance)
    plant = case["role"] == "plant"
    if plant:
        true_size = support(case["key"])
        replay(case["key"], case["plain"], case["glyphs"])
        stat.update(read=False, correct=None, true_size=true_size)
    stat.update(role=case["role"], saved_legal_keys=len(exact),
                best_conditional_coverage=best["coverage"] if best else 0)
    if best:
        assert legal(best["key"])
        if fixed is not None:
            assert all(best["key"]["physical"][p] == g for p, g in fixed.items())
    previous = (-1, -float("inf"))
    for row in exact:
        assert row["cpu_s"] >= previous[0] and row["model_bits"] > previous[1]
        previous = (row["cpu_s"], row["model_bits"])
        key = row["key"]
        assert row["coverage"] == CELLS and support(key) == row["size"]
        if crib is None:
            assert key["physical"] == case["key"]["physical"]
        else:
            assert key["sites"][SPACE] == 0
            assert all(key["physical"][p] == g for p, g in fixed.items())
        text = trace(key, case["glyphs"])
        replay(key, text, case["glyphs"])
        if crib is not None:
            assert opening_pattern(text, len(crib[0])) == crib
        stat.setdefault("cpu_to_first_legal", row["cpu_s"])
        if plant:
            correct, differences, names = same_characters(text, case["plain"], rename)
            recoded = make_key(key["physical"] if advance == 1 else
                               [key["physical"][i * advance % N] for i in range(N)],
                               advance, [key["sites"][next(a for a, b in names.items() if b == v)]
                                         for v in range(SPACE + 1)], key["row"])
            renamed = [[names[a] for a in body] for body in text]
            replay(recoded, renamed, case["glyphs"])
            passed = correct >= MIN_CORRECT and (not require_size or row["size"] == true_size)
            if passed:
                stat.setdefault("cpu_to_read", row["cpu_s"])
            stat.update(read=passed, correct=correct, recovered_size=row["size"],
                        certified_differences=differences, selected_cpu_s=row["cpu_s"],
                        replayed_bodies=9)
    if exact and selected:
        write(selected, dict(key=key, plaintext=text))
        stat["selected"] = pin(selected)
    return stat


def relations(glyphs, crib, *, marked=None, samples=0, tag=""):
    parts, equations = fragments(glyphs, crib, N)
    result = placements(parts, N, SPACE + 1, marked, samples, seed(f"layout/{tag}"))
    if result is None:
        return None, None, [], dict(prelude_equations=equations, satisfiable=False)
    fixed, unique, layouts = result
    stats = dict(satisfiable=True, prelude_equations=equations, fixed_positions=len(fixed),
                 fixed_fragments=len(unique), fragments=len(parts),
                 fragment_card_sizes=[sum(kind == 0 for kind, _, _ in part) for part in parts],
                 fragment_reader_sizes=[sum(kind == 1 for kind, _, _ in part) for part in parts])
    return parts, fixed, layouts, stats


def stage0():
    cutoff = read(OUT / "STAGE0_START.json")["limit_s"] + read(OUT / "START.json")["start_awake"]
    baseline, source = archived(2, "fi1")
    archived_correct = read(PRIOR / "STAGE2.json")["rows"]["fi1"]["correct_chars"]
    baseline_result = grade(baseline, WORK / "co2012-fi1.out", require_size=True,
                            selected=WORK / "co2012-fi1-selected.json")
    assert baseline_result["read"] and baseline_result["correct"] == archived_correct
    cases = {}
    for tag in DEV:
        if awake() >= cutoff:
            raise TimeoutError("Stage 0 awake cap")
        case, spec = archived(2, tag)
        original = canonical(case["key"])
        replay(original, case["plain"], case["glyphs"])
        stats = {}
        for cells in RUNGS:
            crib = opening_pattern(case["plain"], cells)
            parts, fixed, _, result = relations(case["glyphs"], crib)
            assert result["satisfiable"]
            names = {SPACE: SPACE}
            for row in case["plain"]:
                for token in row[:cells]:
                    if token not in names:
                        names[token] = len(names) - 1
            named_sites = {label: original["sites"][token] for token, label in names.items()}
            for part in parts:
                assert len({((original["physical"].index(g) if kind == 0 else named_sites[g]) - offset) % N
                            for kind, g, offset in part}) == 1
            assert all(original["physical"][p] == g for p, g in fixed.items())
            stats[cells] = result | dict(oracle_fixed=fixed)
        cases[tag] = dict(answer_pin=spec, relations=stats,
                          first_space_zero_based=[row.index(SPACE) for row in case["plain"]])
    toys = audit_toys()
    assert awake() < cutoff
    old = read(PRIOR / "FREEZE.json")
    checkpoint("STAGE0", status="PASS", toys=toys, sheets=cases,
               prior_executable=verify(old["executable"]),
               prior_models={k: verify(v) for k, v in old["models"].items()},
               baseline=dict(tag="fi1", archived_correct=archived_correct, input=pin(WORK / "co2012-fi1.in"),
                             output=pin(WORK / "co2012-fi1.out"), source=source, result=baseline_result),
               overlap="No exact repeat found in the ledger or map. The earlier SAT join uses the full crib and fixed move size.")


def wire(glyphs, crib, fixed, parts, layouts, budget, end, tag, key=None):
    group = [parts_index for parts_index in [-1] * N]
    for i, part in enumerate(parts):
        for kind, name, _ in part:
            if kind == 0:
                group[name] = i
    values = [f"{-1 if key else 0} 1 {seed(f'worker/{tag}')} {budget} {end}"]
    values.extend(" ".join(map(str, [len(row), *row])) for row in glyphs)
    values.append(str(len(crib[0])))
    values.extend(" ".join(map(str, row)) for row in crib)
    values.append(" ".join(str(fixed.get(p, -1)) for p in range(N)))
    values.append(f"{max(1, len(parts))} {len(layouts)}")
    values.append(" ".join(map(str, group)))
    values.extend(" ".join(str(cards.get(p, -1)) for p in range(N)) for cards, _ in layouts)
    if key:
        values.extend(" ".join(map(str, key[k])) for k in ("physical", "sites", "row"))
    return "\n".join(values) + "\n"


def native_audit(cases, end):
    checks = {}
    for tag, case in cases.items():
        key = canonical(case["key"])
        rows = []
        for cells in (36, 24):
            crib = opening_pattern(case["plain"], cells)
            parts, fixed, _, _ = relations(case["glyphs"], crib)
            cmd = [str(EXE), *frozen_model_args()]
            good_input = wire(case["glyphs"], crib, fixed, parts, [], 1, end, tag, key)
            good = subprocess.check_output(cmd, input=good_input, text=True)
            assert good.strip() == f"check {CELLS} 0"
            bad_crib = [row[:] for row in crib]
            i = next(i for i, a in enumerate(bad_crib[0][:-1]) if a == SPACE)
            j = next(j for j in range(i + 1, cells) if bad_crib[0][j] != SPACE)
            bad_crib[0][j] = next(a for a in range(SPACE) if a != bad_crib[0][j])
            bad_input = wire(case["glyphs"], bad_crib, fixed, parts, [], 1, end, tag, key)
            bad = subprocess.check_output(cmd, input=bad_input, text=True)
            checked, count, errors = bad.split()
            assert checked == "check" and int(count) == CELLS and int(errors) > 0
            rows.append(dict(cells=cells, covered=CELLS, correct_crib_errors=0,
                             altered_crib_errors=int(errors)))
        checks[tag] = rows
    return checks


def prefix_shuffle(parent, cells):
    rng = Random(seed("pilot/shuffle"))
    glyphs = []
    for body in parent["glyphs"]:
        head, tail = body[:cells], body[cells:]
        for _ in range(10000):
            rng.shuffle(tail)
            row = head + tail
            if row != body and all(a != b for a, b in pairwise(row)):
                break
        else:
            raise RuntimeError("Matched suffix shuffle ran out of attempts")
        assert Counter(row) == Counter(body)
        glyphs.append(row)
    assert prefix_lengths(glyphs) == prefix_lengths(parent["glyphs"])
    return dict(role="shuffle", key=parent["key"], glyphs=glyphs)


def supervise(tasks, cutoff):
    waiting = iter(tasks)
    running, complete = {}, set()
    try:
        while True:
            finished = []
            for label, child in running.items():
                code = child.poll()
                if code is None:
                    continue
                if code:
                    error = tasks[label][2].read_text()
                    raise RuntimeError(f"{label}: worker exited {code}: {error[-2000:]}")
                finished.append(label)
                complete.add(label)
                print(f"{label} finished", flush=True)
            for label in finished:
                del running[label]
            now = awake()
            if now >= cutoff + 1:
                break
            while len(running) < 2 and now < cutoff:
                label = next(waiting, None)
                if label is None:
                    break
                incoming, output, progress = tasks[label]
                with incoming.open() as ins, output.open("w") as outs, progress.open("w") as logs:
                    running[label] = subprocess.Popen([str(EXE), *frozen_model_args()],
                                                      cwd=incoming.parent, stdin=ins,
                                                      stdout=outs, stderr=logs)
            if not running:
                break
            time.sleep(1)
    finally:
        for child in running.values():
            if child.poll() is None:
                child.terminate()
                try:
                    child.wait(timeout=3)
                except subprocess.TimeoutExpired:
                    child.kill()
                    child.wait()
    return complete


def run_panel(name, cases, cribs, overrides, cells, budget, cutoff, oracle=False):
    work = WORK / name.lower()
    solver, evaluator = work / "solver", work / "evaluator"
    solver.mkdir(parents=True, exist_ok=True)
    tasks, inputs, meta, known = {}, {}, {}, {}
    for index, (tag, case) in enumerate(cases.items()):
        crib = cribs[tag]
        fixed = overrides.get(tag, {})
        parts, _, layouts, stats = relations(case["glyphs"], crib, marked=fixed, samples=SAMPLES,
                                             tag=f"{name}/{tag}")
        meta[tag] = dict(prelude=stats, sampled_layouts=len(layouts), supplied_slots=len(fixed))
        known[tag] = fixed
        stem = solver / f"packet-{index:02d}"
        incoming, output, progress = (stem.with_suffix("." + ext) for ext in ("in", "out", "log"))
        incoming.write_text(wire(case["glyphs"], crib, fixed, parts or [], layouts, budget, cutoff,
                                 f"{name}/{tag}"))
        tasks[tag] = incoming, output, progress
        inputs[tag] = dict(input=pin(incoming), answer_sha256=digest(case))
    checkpoint(f"{name}_INPUTS", status="SEALED_INPUTS", cells=cells, cpu_s_per_case=budget, cases=inputs)
    complete = supervise(tasks, cutoff)
    seal = {}
    for tag in complete:
        _, output, progress = tasks[tag]
        seal[tag] = dict(output=pin(output), progress=pin(progress))
    checkpoint(f"{name}_SEAL", status="SEALED_OUTPUTS", cases=seal)
    evaluator.mkdir(exist_ok=True)
    total = {}
    for tag, case in cases.items():
        assert digest(case) == inputs[tag]["answer_sha256"]
        row = dict(role=case["role"], **meta[tag])
        if tag in complete:
            _, output, progress = tasks[tag]
            row.update(grade(case, output, cribs[tag], known[tag], rename=not oracle,
                             require_size=oracle, selected=evaluator / f"{tag}-selected.json"))
            last_epoch = [line for line in progress.read_text().splitlines() if " crib_errors " in line]
            if last_epoch:
                row["fewest_conditional_crib_errors"] = int(last_epoch[-1].rsplit(" ", 1)[-1])
            row["status"] = ("PRELUDE_INCONSISTENT" if not row["prelude"]["satisfiable"] else
                             "AWAKE_CAPPED" if row["awake_cap"] else
                             "CPU_CAPPED" if row["cpu_s"] >= budget else "COMPLETE")
        else:
            row["status"] = "UNRUN_AT_AWAKE_CAP"
        total[tag] = row
    return checkpoint(name, status="GRADED", cells=cells, cpu_s_per_case=budget,
                      cpu_s=sum(row.get("cpu_s", 0) for row in total.values()),
                      reads=sum(row.get("read", False) for row in total.values()),
                      legal_controls=sum(bool(row.get("saved_legal_keys")) for row in total.values()
                                         if row["role"] != "plant"), rows=total)


def pilot():
    assert read(OUT / "STAGE0.json")["status"] == "PASS"
    cutoff = stage_clock(1)
    subprocess.run([*BUILD, str(CPP), "-o", str(EXE)], check=True)
    plants = {tag: archived(2, tag)[0] for tag in DEV}
    checks = native_audit(plants, cutoff)
    checkpoint("PILOT_PROTOCOL", status="FIXED_BEFORE_PILOT", build=pin(EXE), source=pin(CPP),
               runner=pin(Path(__file__).resolve()), relations=pin(ROOT / "scripts/cd2018_relations.py"),
               budget_cpu_s=600, fixed_layout_samples=SAMPLES, move_sizes=SIZE_RANGE, seed_root=SEED_ROOT,
               native_controls=checks, gate_36_reads=4, gate_24_reads=3, gate_30_reads=3,
               order="36 including 2 controls, then 24 on a positive control, then 30 on 24 failure",
               qualification="2012 pilot rule: named >=1007 characters, true size, legal nine-body replay",
               control_pair=["archived fi2-W4", "en2 shuffled independently after all 36 crib cells"])
    results = {}
    for cells in (36, 24, 30):
        if awake() >= cutoff - 2:
            break
        cases = dict(plants)
        parents = {tag: tag for tag in DEV}
        if cells == 36:
            cases["fi2-W4"] = archived(2, "fi2-W4")[0]
            cases["en2-shuffle"] = prefix_shuffle(plants["en2"], cells)
            parents.update({"fi2-W4": "fi2", "en2-shuffle": "en2"})
        crib = {tag: opening_pattern(plants[parent]["plain"], cells) for tag, parent in parents.items()}
        relation_sheet = read(OUT / "STAGE0.json")["sheets"]
        oracle_deck = {}
        for tag, parent in parents.items():
            fixed = relation_sheet[parent]["relations"][str(cells)]["oracle_fixed"]
            key = canonical(plants[parent]["key"])
            oracle_deck[tag] = {int(p): key["physical"][int(p)] for p in fixed}
        row = run_panel(f"ORACLE_{cells}", cases, crib, oracle_deck, cells, 600, cutoff, oracle=True)
        results[cells] = row
        if cells == 36 and (row["reads"] < 4 or row["legal_controls"]):
            break
        if cells == 24 and row["reads"] >= 3:
            break
    positive = results.get(36, {})
    control_completed = all(positive.get("rows", {}).get(tag, {}).get("status") in
                            ("CPU_CAPPED", "COMPLETE", "PRELUDE_INCONSISTENT")
                            for tag in ("en2-shuffle", "fi2-W4"))
    known_fails = sum(row["role"] == "plant" and not row.get("read") and row["status"] in
                      ("CPU_CAPPED", "COMPLETE", "PRELUDE_INCONSISTENT")
                      for row in positive.get("rows", {}).values())
    if positive.get("legal_controls", 0) or known_fails >= 3:
        status = "FAIL_36_POSITIVE_CONTROL"
    elif positive.get("reads", 0) < 4 or not control_completed:
        status = "AWAKE_CAP"
    elif results.get(24, {}).get("reads", 0) >= 3:
        status = "PASS_24"
    elif results.get(30, {}).get("reads", 0) >= 3:
        status = "PASS_30"
    elif not all(c in results and all(row["status"] not in ("AWAKE_CAPPED", "UNRUN_AT_AWAKE_CAP")
                                      for row in results[c]["rows"].values()) for c in (24, 30)):
        status = "AWAKE_CAP"
    else:
        status = "FAIL_24_AND_30"
    return checkpoint("STAGE1", status=status, controls_complete=control_completed,
                      rungs={cells: {k: row[k] for k in ("reads", "cpu_s", "legal_controls")}
                             for cells, row in results.items()})


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("stage", choices=["intake", "pilot"])
    args = parser.parse_args()
    if args.stage == "intake":
        stage0()
    else:
        pilot()


if __name__ == "__main__":
    main()
