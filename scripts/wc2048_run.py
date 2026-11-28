"""Freeze, run and grade the two-stage coordinate-only window practice."""
import argparse
import ast
import os
from pathlib import Path
import secrets
import shutil
import signal
import subprocess
import sys
from importlib.metadata import version
from time import sleep

from fm1577_common import encrypt
from ft1578_runtime import ROOT, awake, environment, interruptible, pin, read, utc, verify, write
from jc1962_cases import replay
from jl1966_cases import at_zero, rotate, score
from nj1775_model import separated
from wc2048_geometry import OUT
from wc2048_sheets import DRAW_LIMIT, LEXICAL_LIMIT, Lexicon, draw_key, draw_source, shuffled, wide4, wrong_windows
from wj1969_cases import packet
from wj1969_model import chart
from wj1969_windows import agrees, equalities
from wl2011_cases import source_parts


WORK = OUT / "generated"
BUILD = WORK / "build"
GEOMETRY = OUT / "GEOMETRY.json"
FREEZE = OUT / "FREEZE.json"
LANE1 = ROOT.with_name("NoitaEyePuzzle")
TAGS = ("EN1", "EN2", "FI1", "FI2")
CONTROL_DONORS = ("EN1", "FI1")
RUNGS = (12, 0)
BUDGETS = {"P": 600, "G": 1200}
BOOKS = {
    "P": ("movedeck_2014_20261128", (2081, 34219, 11879, 43000)),
    "G": ("deckrung_2039_20261128", (1260, 1400, 65928, 71242)),
}
ARCHIVE = LANE1 / "results/softwindow_1972_20261128"
RSS = 5 << 30


def check(stage0=False, reserve=0):
    start = read(OUT / "START.json")["start_uptime_seconds"]
    elapsed = awake() - start
    cap = 1800 if stage0 else 12600
    if elapsed >= cap - reserve:
        raise TimeoutError(f"{elapsed:.3f} awake seconds, {cap - reserve} allowed before closeout")
    return round(elapsed, 6)


def checkpoint(label, **fields):
    elapsed = awake() - read(OUT / "START.json")["start_uptime_seconds"]
    write(OUT / f"{label}.json", dict(utc=utc(), awake_seconds=round(elapsed, 6), **fields))
    print(label, f"{elapsed:.3f} awake s", fields.get("status", ""), flush=True)


def fit_row(input_path, witness_path, answer_path, stats, total):
    data = read(input_path)
    witness = read(witness_path)[0]
    truth = read(answer_path)
    case = at_zero({k: v for k, v in data.items() if k != "windows"})
    message_count = replay(case, witness)
    assert all(agrees(witness["plaintext"], equalities([span])) for span in data["windows"])
    name = answer_path.name.removesuffix("-answer.json")
    row = dict(witness_count=1, input=pin(input_path), witnesses=pin(witness_path),
               reencrypted_messages=message_count)
    score(row, name, answer_path.parent, threshold=98)
    tag_map = row.pop("naming_map")
    mapped = [[tag_map[a] for a in line] for line in witness["plaintext"]]
    sites = [witness["sites"][a] for a in sorted(tag_map, key=tag_map.__getitem__)]
    n = data["n"]
    planted = rotate(truth, truth["sites"][-1])
    active = set(a for line in truth["plaintext"] for a in line)
    move = witness["separator_row"]
    rows = [list(range(n))] * (data["reader_count"] - 1) + [move]
    assert encrypt(mapped, witness["q"], rows, sites) == data["ciphertext"]
    differences = [[i, p, b, a] for i, line in enumerate(mapped)
                   for p, (a, b) in enumerate(zip(line, truth["plaintext"][i], strict=True)) if a != b]
    assert sum(map(len, mapped)) == total
    assert row["correct_characters"] == total - len(differences)
    fixed_deck_move = witness["q"] == planted["q"] and move == planted["separator_row"]
    active_sites = all(sites[a] == planted["sites"][a] for a in active)
    if stats.get("separated_readers"):
        assert separated(witness["sites"], n)
    if fixed_deck_move and active_sites and not differences:
        # Fill unused reader sites with a legal completion and physically replay it.
        assert separated(planted["sites"], n)
        assert encrypt(mapped, witness["q"], rows, planted["sites"]) == data["ciphertext"]
    return row | dict(
        exact_key_class=fixed_deck_move and active_sites and not differences,
        reset_and_move_exact=fixed_deck_move, active_reader_sites_exact=active_sites,
        returned_reader_bank_separated=separated(witness["sites"], n),
        legal_replay_equivalence=(message_count == 9 and
                                  (separated(witness["sites"], n) or
                                   (fixed_deck_move and active_sites and not differences))),
        residual_differences=differences,
        exact_unnamed_plaintext=not differences, raw_named_correct=sum(
            a == b for line, planted_line in zip(witness["plaintext"], truth["plaintext"], strict=True)
            for a, b in zip(line, planted_line, strict=True)))


def stage0():
    check(stage0=True)
    base = WORK / "positive"
    probe = read(base / "status.json")
    toys = read(WORK / "toys.json")
    separated_audit = read(WORK / "separated_toys.json")
    original = read(ARCHIVE / "ORACLE_K24.json")["cases"]["FI1"]
    verify(original["input"], base / "input.json")
    assert probe["status"] == "KEY"
    assert len(toys["checks"]) == 84 and separated_audit["status"] == "PASS"
    cpp_and_build = [ROOT / "scripts" / name for name in ("jl1966_limit.c", "sh1723_limit.c")]
    history = ARCHIVE / "generated/pilot-evaluator/FI1-answer.json"
    answer_dir = WORK / "positive-evaluator"
    answer_dir.mkdir(exist_ok=True)
    answer = answer_dir / history.name
    shutil.copyfile(history, answer)
    grade = fit_row(base / "input.json", base / "witnesses.json", answer, probe, 1027)
    assert grade["exact_key_class"] and grade["exact_unnamed_plaintext"]
    assert grade["reencrypted_messages"] == 9
    check(stage0=True)
    checkpoint("STAGE0", status="PASS", geometry=pin(GEOMETRY),
               ledger=dict(
                   searched=["notes/IDEAS.md", "data/research-map.json"],
                   exact_repeat=False,
                   nearest=["1969: detected windows at 36 and 24; different geometry",
                            "1972: planted oracle at 24 and 18; different geometry",
                            "2013: exact repaired geometry; schedule-first rather than pattern join",
                            "2020: 30-cell pattern join without windows",
                            "2041: coordinate-only move-size check"]),
               historical_positive=grade | dict(
                   archive_input=original["input"], historical_cpu_seconds=original["process"]["process_cpu_seconds"],
                   matched_witness_hash=grade["witnesses"]["sha256"] == original["witnesses"]["sha256"],
                   measured_worker_cpu_seconds=probe["search_cpu_seconds"] + probe["build_cpu_seconds"],
                   cpu_budget=900, planted_pairs=365, solver=probe["solver"],
                   archive_answer=pin(history)),
               toys=dict(tally=toys["tally"], count=len(toys["checks"]), archive_harness=pin(WORK / "toys.json"),
                         separated=separated_audit),
               build=dict(sources=list(map(pin, cpp_and_build)),
                          binaries=[pin(BUILD / name) for name in ("limit", "mf1956_vm.dylib")]))


def source_closure(*roots):
    pending = list(roots)
    found = set()
    while pending:
        path = ROOT / "scripts" / (pending.pop() + ".py")
        if path in found or not path.is_file():
            continue
        found.add(path)
        for node in ast.walk(ast.parse(path.read_bytes())):
            if isinstance(node, ast.Import):
                pending.extend(alias.name.split(".")[0] for alias in node.names)
            elif isinstance(node, ast.ImportFrom) and node.module:
                pending.append(node.module.split(".")[0])
    return sorted(found)


def freeze():
    check()
    assert read(OUT / "STAGE0.json")["status"] == "PASS"
    assert not FREEZE.exists()
    book_dir = WORK / "books"
    book_dir.mkdir(exist_ok=True)
    panels = {}
    for panel, (folder, ids) in BOOKS.items():
        panels[panel] = {}
        for label, number in zip(TAGS, ids, strict=True):
            name = f"pg{number}.txt"
            origin = LANE1 / "results" / folder / "generated/books" / name
            target = book_dir / name
            shutil.copyfile(origin, target)
            spec = pin(origin)
            panels[panel][label] = dict(id=number, original=spec, local=verify(spec, target),
                                        max_word=12 if label.startswith("EN") else 16)
    worker_files = source_closure("wc2048_worker")
    worker_dir = WORK / "worker-code"
    worker_dir.mkdir(exist_ok=True)
    for source in worker_files:
        shutil.copyfile(source, worker_dir / source.name)
    frozen = dict(
        engine="wc2048-v1", parent="Step 1972 hard oracle, jc1969-v3",
        family="Separator16, 83 cards, unit advance, 27 cyclically separated sites, reset each body",
        scope="Synthetic practice only. Coordinate-only Eye geometry. No Eye glyphs used.",
        root_seed=secrets.token_hex(16), inputs=panels, geometry=pin(GEOMETRY),
        source_pins=list(map(pin, source_closure("wc2048_run", "wc2048_worker"))),
        worker_pins=[pin(worker_dir / p.name) for p in worker_files],
        stage0=pin(OUT / "STAGE0.json"), build=read(OUT / "STAGE0.json")["build"],
        package_versions={k: version(k) for k in ("python-sat", "scipy", "numpy")},
        source_rule=("Per book use the middle half by normalized word count. Draw the inherited 2013 "
                     "opening-tree guide and project copy components and space schedule. Complete each word "
                     "from the same book's lexicon under all tied letters and fork inequalities; preserve "
                     "an admissible guide word where possible. Use first complete source for each label. "
                     "No solver-feedback filtering. Final cropped body can end after a space."),
        draw_limits=dict(source_attempts=DRAW_LIMIT, lexical_nodes_each=LEXICAL_LIMIT,
                         plant_move_retries=1000),
        frame=dict(reader_count=27, cards=83, separator_moved_cards=16, body_count=9,
                   geometry_pairs=246, glyph_relabelling_per_span=True, adjacent_doubles=0),
        solver_rule=("All window selectors remain assumed at all horizons. No retractions. "
                     "Use the inherited incremental join, plus cyclic reader separation for fresh cases. "
                     "Keep the first full witness. Worker receives only glyphs, equality patterns "
                     "and window coordinates, with no dictionary, plaintext, key or evaluator paths."),
        pilot=dict(rungs=RUNGS, budgets=BUDGETS["P"], cases=list(TAGS), controls=CONTROL_DONORS,
                   control_rule=("On EN1 and FI1 at 12, keep ciphertext and shift whole diagonal groups "
                                 "so all 246 wrong plaintext ties are false, and separately shuffle "
                                 "within both sheets preserving counts, openings, copy-window glyph cells "
                                 "and zero doubles. If intact shifts are unavailable, choose the nearest "
                                 "distinct false ties within the same body pairs as singleton spans."),
                   pass_rule=("At least two distinct plants have the exact key class at either rung, "
                              "and every control returns no key. A cap without a key is not UNSAT. "
                              "Exact key class requires the planted reset and move in the space-zero "
                              "gauge, exact plaintext under one crib-anchored global renaming and correct "
                              "reader sites for all active letters. Unused reader sites need a legal "
                              "completion, with no planted-coordinate equality requirement.")),
        gate=dict(budgets=BUDGETS["G"], cases=list(TAGS), controls=["W4-EN1", "shuffle-FI1"],
                  rung_rule="Lowest rung with two plant passes, or lowest witnessed rung if the two passes split.",
                  pass_rule=("At least 3 of 4 sheets at 98% (at least 1007 of 1027) after one "
                             "crib-anchored global renaming, all residuals listed and independently "
                             "certified by legal nine-body replay of both texts. Neither control "
                             "may produce a legal key or readable text. Report anonymous agreement "
                             "and whether names were independently recovered; answer-aided naming "
                             "alone gives no authority to fit the Eyes.")),
        awake_limit=12600, closeout_reserve=150, workers=2, threads_per_worker=1,
        seal_rule=("Keep generated answers in evaluator memory. Worker paths contain no answer "
                   "fields. Seal all attempted case outputs by hash before writing or grading answers. "
                   "Do not retry capped or completed calls. A controller restart may regenerate "
                   "deterministic inputs only after verifying their committed packet hashes."),
    )
    write(FREEZE, frozen)
    checkpoint("STAGE1_FREEZE", status="FROZEN_BEFORE_DRAW", protocol=pin(FREEZE))


def checked_protocol():
    data = read(FREEZE)
    relative = str(FREEZE.relative_to(ROOT))
    committed = subprocess.check_output(["git", "show", f"HEAD:{relative}"], cwd=ROOT)
    assert committed == FREEZE.read_bytes()
    for item in [data["geometry"], data["stage0"], *data["source_pins"], *data["worker_pins"],
                 *data["build"]["sources"], *data["build"]["binaries"],
                 *(book["local"] for books in data["inputs"].values() for book in books.values())]:
        verify(item)
    return data


def input_cases(name, protocol, rungs):
    layout = read(GEOMETRY)
    parts = source_parts(layout)
    root = protocol["root_seed"]
    check_time = lambda: check(reserve=protocol["closeout_reserve"])
    plants = {}
    details = {}
    cases = {}
    for label in TAGS:
        book = protocol["inputs"][name][label]
        lexicon = Lexicon(ROOT / book["local"]["path"], book["max_word"])
        text, details[label] = draw_source(layout, lexicon, parts, root, f"{name}/{label}",
                                           book["max_word"], check_time)
        cipher, answer, retries = draw_key(layout, text, root, f"{name}/{label}", check_time)
        details[label].update(book=book["id"], move_retries=retries)
        assert all(text != prev[1]["plaintext"] for prev in plants.values())
        assert agrees(text, equalities(layout["windows"]))
        assert all(chart(cipher, span) is not None for span in layout["windows"])
        plants[label] = (cipher, answer)
    for k in rungs:
        for label, (cipher, answer) in plants.items():
            cases[f"k{k:02}-{label}"] = packet(cipher, answer["plaintext"], k, layout["windows"])
    k = rungs[0]
    if name == "P":
        for label in CONTROL_DONORS:
            cipher, answer = plants[label]
            text = answer["plaintext"]
            shifted = wrong_windows(layout, text, k)
            if shifted is None:
                # Preserve false ties exactly even if no intact span shifts exist.
                shifted = wrong_singletons(layout, text, k)
            wrong = "wrong-" + label
            cases[wrong] = packet(cipher, text, k, shifted)
            details[wrong] = dict(unique_false_pairs=len(set(equalities(shifted))),
                                  spans=len(shifted), retained_prefix=k)
            mixed, info = shuffled(layout, cipher, root, f"{name}/shuffle/{label}", check_time)
            cases["shuffle-" + label] = packet(mixed, text, k, layout["windows"])
            details["shuffle-" + label] = info
    else:
        _, answer = plants["EN1"]
        mixed, info = wide4(layout, answer, root, f"{name}/W4", check_time)
        cases["W4-EN1"] = packet(mixed, answer["plaintext"], k, layout["windows"])
        details["W4-EN1"] = info
        cipher, answer = plants["FI1"]
        mixed, info = shuffled(layout, cipher, root, f"{name}/shuffle", check_time)
        cases["shuffle-FI1"] = packet(mixed, answer["plaintext"], k, layout["windows"])
        details["shuffle-FI1"] = info
    return cases, {label: value[1] for label, value in plants.items()}, details


def wrong_singletons(layout, text, k):
    """Fallback matches distinct false edges within each original body pair."""
    from collections import Counter

    counts = Counter((a[0], b[0]) for a, b in layout["cell_pairs"])
    forks = {(i, j): d for i, j, d in layout["opening_pairs"]}
    result = []
    for (i, j), count in sorted(counts.items()):
        lo = max(k, forks[i, j] + 1)
        original = {(s, t) for (a, s), (b, t) in layout["cell_pairs"] if (a, b) == (i, j)}
        shifted = [(s, t) for s in range(lo, len(text[i])) for t in range(lo, len(text[j]))
                   if text[i][s] != text[j][t]]
        shifted.sort(key=lambda pair: (min(abs(pair[0] - s) + abs(pair[1] - t) for s, t in original), pair))
        assert len(shifted) >= count
        result.extend((i, s, j, t, 1) for s, t in shifted[:count])
    return result


def run_cases(inputs, name, protocol):
    cap = BUDGETS[name]
    panel = WORK / name
    pending = list(inputs)
    active = {}
    finished = {}
    try:
        while pending or active:
            stop = check(reserve=0) >= protocol["awake_limit"] - protocol["closeout_reserve"]
            while pending and len(active) < protocol["workers"] and not stop:
                label = pending.pop(0)
                path = inputs[label]
                log = path.with_name("worker.log")
                cmd = [str(BUILD / "limit"), str(RSS), str(cap), sys.executable, "-B",
                       str(WORK / "worker-code/wc2048_worker.py"), str(BUILD), "solve", str(path)]
                with log.open("xb") as stream:
                    child = subprocess.Popen(cmd, cwd=ROOT, stdout=stream, stderr=subprocess.STDOUT)
                active[label] = (child, awake(), utc())
            for label, (child, launched, start_utc) in list(active.items()):
                if stop:
                    child.kill()
                pid, state, usage = os.wait4(child.pid, 0 if stop else os.WNOHANG)
                if not pid:
                    continue
                child.returncode = os.waitstatus_to_exitcode(state)
                cpu = usage.ru_utime + usage.ru_stime
                path = inputs[label]
                progress = read(path.with_name("status.json")) or {}
                witness = path.with_name("witnesses.json")
                status = "AWAKE_LIMIT" if stop else progress.get("status", "ERROR")
                if not stop and child.returncode in (-signal.SIGPROF, -signal.SIGXCPU):
                    status = "CAPPED"
                elif not stop and child.returncode != 0:
                    status = "ERROR"
                if not stop and status not in ("KEY", "KEYLESS", "CAPPED"):
                    status = "ERROR"
                finished[label] = dict(
                    status=status, cpu_seconds=round(cpu, 6), cpu_budget_seconds=cap,
                    startup_utc=start_utc, finish_utc=utc(), awake_seconds=round(awake() - launched, 6),
                    returncode=child.returncode, rss_bytes=usage.ru_maxrss, input=pin(path),
                    progress=progress, witness=pin(witness) if witness.is_file() else None,
                    worker_log=pin(path.with_name("worker.log")),
                    sites_bound=27 if witness.is_file() else progress.get("shape", {}).get(
                        "reader_domains", []).count(1))
                write(panel / "progress.json", finished)
                print(name, label, status, f"{cpu:.3f} CPU s", flush=True)
                del active[label]
            if stop:
                for label in pending:
                    finished[label] = dict(status="AWAKE_LIMIT_BEFORE_LAUNCH", input=pin(inputs[label]))
                break
            if active:
                sleep(1)
    finally:
        for child, _, _ in active.values():
            child.kill()
            child.wait()
    return finished


def panel(name):
    protocol = checked_protocol()
    check(reserve=protocol["closeout_reserve"])
    pilot = read(OUT / "STAGE1.json")
    rungs = RUNGS if name == "P" else (pilot["selected_rung"],)
    if name == "G":
        assert pilot["status"] == "PASS"
    stage = 1 if name == "P" else 2
    work = WORK / name
    work.mkdir()
    checkpoint(f"STAGE{stage}_START", status="START", protocol=pin(FREEZE), rungs=rungs)
    packets, answers, details = input_cases(name, protocol, rungs)
    paths = {}
    for label, data in packets.items():
        folder = work / label
        folder.mkdir()
        path = folder / "input.json"
        write(path, data)
        paths[label] = path
    checkpoint(f"{name}_PACKETS", cases={label: pin(path) for label, path in paths.items()})
    sealed = run_cases(paths, name, protocol)
    checkpoint(f"{name}_SEALED", cases=sealed, seal="All worker outputs sealed before grading.")
    evaluator = work / "evaluator"
    evaluator.mkdir()
    for label, truth in answers.items():
        write(evaluator / f"{label}-answer.json", truth)
    cases = {}
    passes = {k: set() for k in rungs}
    for label, run in sealed.items():
        item = {k: run.get(k) for k in ("cpu_seconds", "status", "sites_bound")}
        progress = run.get("progress", {})
        item.update(conflicts=progress.get("solver", {}).get("conflicts"),
                    window_core=progress.get("window_core"), active_horizon=progress.get("shape", {}).get(
                        "active_horizon"))
        if label.startswith("k"):
            k, tag = int(label[1:3]), label[4:]
            item.update(rung=k, draw=details[tag])
            if run.get("witness"):
                truth = evaluator / f"{tag}-answer.json"
                grade = fit_row(paths[label], ROOT / run["witness"]["path"], truth, progress, 1027)
                item.update(grade=grade)
                eligible = (grade["exact_key_class"] if name == "P" else
                            grade["correct_characters"] >= 1007 and grade["legal_replay_equivalence"])
                if run["status"] == "KEY" and eligible:
                    passes[k].add(tag)
        else:
            item.update(rung=rungs[0], draw=details[label], legal_key=bool(run.get("witness")))
            if run.get("witness"):
                data = read(paths[label])
                witness = read(ROOT / run["witness"]["path"])[0]
                assert replay(at_zero({k: v for k, v in data.items() if k != "windows"}), witness) == 9
                assert separated(witness["sites"], data["n"])
        cases[label] = item
    controls_ok = all(not row["legal_key"] and row["status"] in {"KEYLESS", "CAPPED"}
                      for label, row in cases.items() if not label.startswith("k"))
    union_reads = len(set().union(*passes.values()))
    enough = union_reads >= (2 if name == "P" else 3)
    incomplete = any(row["status"] not in ("KEY", "KEYLESS", "CAPPED") for row in cases.values())
    selected = None
    if name == "P" and enough and controls_ok and not incomplete:
        lowest = [k for k, tags in passes.items() if len(tags) >= 2]
        selected = min(lowest or [k for k, tags in passes.items() if tags])
    checkpoint(f"STAGE{stage}", status=("INCOMPLETE" if incomplete else
                                        "PASS" if enough and controls_ok else "FAIL"),
               distinct_plant_passes=union_reads, passes={k: sorted(tags) for k, tags in passes.items()},
               cases=cases, controls_ok=controls_ok, selected_rung=selected,
               naming="Accuracy after one global crib-anchored bijection; raw token agreement also recorded.",
               sites_bound="Full witness: 27. Otherwise singleton crib-preparation domains, a lower bound.",
               sealed_results=pin(OUT / f"{name}_SEALED.json"))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=["stage0", "freeze", "pilot", "gate"])
    action = parser.parse_args().stage
    environment(WORK / "tmp")
    interruptible()
    if action == "stage0":
        stage0()
    elif action == "freeze":
        freeze()
    else:
        panel("P" if action == "pilot" else "G")


if __name__ == "__main__":
    main()
