"""Checkpointed synthetic shared-bank experiment runner."""

from fractions import Fraction
from hashlib import sha256
from itertools import islice
from math import comb
from pathlib import Path
from random import Random
from statistics import median
import os
import resource
import shutil
import subprocess
import sys
import time

from dc2006_model import legal_unit, physical_replay, reverse_replay
from ft1578_runtime import ROOT, awake, environment, pin, read, utc, verify, write
from sz1996_practice import digest
from wb2008_cases import BOOK_RECIPE, CONTROLS, load_sources, make_controls, save_cases, seed
from wb2008_model import brute_toys, detector_edges, encode, prefix_schedule, replay, score
from wd2007_archive import Detector, replay_detector, replay_reader
from wd2007_model import (affine_distance, charts_for, check_windows, inverse, observed_arrows,
                          score as old_arrow_score, space_schedule)
from wj1969_windows import equalities

OUT = ROOT / "results/windowbank_2008_20261128"
WORK = OUT / "generated"
ARCHIVE = ROOT / "results/windowdeck_2007_20261128"
SIBLING = ROOT.with_name("NoitaEyePuzzle")
EXE = WORK / "wb2008-v1"
BUILD = ["clang++", "-std=c++20", "-O3", "-Wall", "-Wextra", "-Werror"]
READER = "baa324048"
BUDGET = {"oracle": 60, "ceiling": 150, "blind": 450, "reader": 900}
N = 83
START = read(OUT / "START.json")
HEADER = ("cpu_s", "awake_cap", "single", "double_three_glyph", "double_disjoint",
          "legal_neighbors", "neighbors_at_or_above", "best_neighbor_score", "proposals",
          "restarts", "prefix_nodes", "prefix_completions", "prefix_anchor_sites",
          "prefix_anchored_glyphs", "exhaustive", "bad_hot", "hot_cpu_s")


def deadline():
    return START["start_awake"] + START["awake_limit_s"] - 150


def check():
    if awake() >= deadline():
        raise TimeoutError("Global awake cap reached with 150 seconds reserved for closeout")


def checkpoint(label, **fields):
    path = OUT / f"{label}.json"
    if path.exists():
        raise FileExistsError(path)
    record = dict(utc=utc(), awake_s=round(awake() - START["start_awake"], 3), **fields)
    write(path, record)
    print(label, fields.get("status", ""), record["awake_s"], flush=True)


def stage(label):
    check()
    checkpoint(f"{label}_START", deadline_awake=deadline())


def cpu():
    child = resource.getrusage(resource.RUSAGE_CHILDREN)
    return time.process_time() + child.ru_utime + child.ru_stime


def git(*args):
    return subprocess.check_output(["git", "-c", "pack.threads=1", *args], cwd=ROOT, timeout=30)


def packet_wire(mode, packet, rng, cap=0, deck=None, move=None, flags=None):
    glyphs = packet["ciphertext"]
    starts = [0]
    for body in glyphs:
        starts.append(starts[-1] + len(body))
    edges = detector_edges(packet["windows"])
    rows = [[mode, rng, cap, deadline()], [len(glyphs), len(edges)]]
    rows += [[len(body), *body] for body in glyphs]
    rows += [[starts[i] + s, starts[j] + t] for (i, s), (j, t) in edges]
    rows.extend(item for item in (deck, move) if item is not None)
    if flags is not None:
        rows.extend(flags)
    return "".join(" ".join(map(str, row)) + "\n" for row in rows)


def unpack(text):
    lines = text.splitlines()
    if len(lines) not in (4, 7):
        raise ValueError("Incomplete native result")
    columns = [float(token) if column.endswith("cpu_s") else int(token)
               for column, token in zip(HEADER, lines[0].split(), strict=True)]
    record = dict(zip(HEADER, columns, strict=True))

    def key(rows):
        match, guide, raw, flags, site = map(int, rows[0].split())
        return dict(legal=match >= 0, score=match, guide=guide, raw_pairs=raw,
                    disagreements=flags, space_site=site, deck=list(map(int, rows[1].split())),
                    move=list(map(int, rows[2].split())))

    record["selected"] = key(lines[1:4])
    if len(lines) == 7:
        record["counterexample"] = key(lines[4:7])
    return record


def audit_key(packet, key, flags=None, size=27):
    deck, move = key["deck"], key["move"]
    n = len(deck)
    assert sorted(deck) == sorted(move) == list(range(n))
    assert n != 83 or sum(i != x for i, x in enumerate(move)) == 16
    solution = replay(packet["ciphertext"], deck, move, key["space_site"], flags, size)
    assert bool(solution) == key["legal"]
    if solution:
        trace, bank = solution
        assert score(trace, detector_edges(packet["windows"])) == key["score"] == key["raw_pairs"]
        readers = [p for p in bank if p != key["space_site"]] + [key["space_site"]]
        letter = {p: i for i, p in enumerate(readers)}
        plain = [[letter[p] for p in body] for body in trace]
        assert encode(plain, deck, move, readers) == packet["ciphertext"]
        return trace, readers
    assert key["score"] == -1
    return None


def evaluate(mode, packet, label, *, executable=EXE, deck=None, move=None, flags=None):
    wire = packet_wire(mode, packet, seed(label), deck=deck, move=move, flags=flags)
    child = subprocess.run([str(executable)], input=wire, capture_output=True, text=True,
                           timeout=min(35, deadline() - awake()), check=True)
    return unpack(child.stdout)


def native_toys():
    rng = Random(20081172)
    tests = legal = 0
    for n, size in ((4, 2), (5, 2), (6, 3), (7, 3), (8, 3)):
        check()
        binary = WORK / f"toy-{n}"
        subprocess.run([*BUILD, f"-DWB_CARDS={n}", f"-DWB_READERS={size}",
                        str(ROOT / "scripts/wb2008_v1.cpp"), "-o", str(binary)],
                       check=True, timeout=60)
        cases, wires = [], []
        for i in range(32):
            deck = rng.sample(range(n), n)
            mode = "free" if i % 2 else "fixed"
            # Some plants start in a legal bank, others test rejection under a random move.
            move = list(range(n)) if i % 4 < 2 else rng.sample(range(n), n)
            bank = list(range(0, 2 * size, 2))
            text = [[rng.randrange(size) for _ in range(length)] for length in (4, 6)]
            glyphs = encode(text, deck, move, bank)
            if i % 5 == 0:
                glyphs[0][3] = rng.randrange(n)
            flags = None if mode == "free" else [[int(a == size - 1) for a in row] for row in text]
            packet = dict(ciphertext=glyphs, windows=[[0, 0, 1, 1, 3], [0, 1, 1, 3, 3]])
            wires.append(packet_wire(mode, packet, seed(f"toy/{n}/{i}"), deck=deck, move=move,
                                     flags=flags))
            cases.append((packet, deck, move, flags))
        run = subprocess.run([str(binary)], input="".join(wires), capture_output=True, text=True,
                             check=True, timeout=30)
        lines = run.stdout.splitlines()
        assert len(lines) == 4 * len(cases)
        for i, (packet, deck, move, flags) in enumerate(cases):
            result = unpack("\n".join(lines[4 * i:4 * i + 4]))["selected"]
            matches = [score(solution[0], detector_edges(packet["windows"]))
                       for s in range(n)
                       if (solution := replay(packet["ciphertext"], deck, move, s, flags, size))]
            assert result["score"] == max(matches, default=-1)
            audit_key(packet, result, flags, size)
            tests += 1
            legal += result["legal"]
    return dict(native_scalar_comparisons=tests, native_feasible=legal)


def archived_sheets(detector, frame):
    manifests = read(ARCHIVE / "DRAWS.json")["cohorts"]["oracle"]
    retained = {item["path"]: item for item in read(ARCHIVE / "RETAINED.json")["retained"]}
    old_oracle = read(ARCHIVE / "STAGE0.json")["rows"]
    old_audit = read(ARCHIVE / "WITNESS_AUDIT.json")["cases"]
    rows = {}
    for label, spec in manifests.items():
        check()
        for name in ("packet", "answer"):
            assert verify(spec[name]) == retained[spec[name]["path"]]
        packet, answer = (read(ROOT / spec[name]["path"]) for name in ("packet", "answer"))
        old_result = ARCHIVE / "generated" / "oracle" / f"{label}-result.json"
        verify(retained[str(old_result.relative_to(ROOT))])
        assert read(old_result).get("fixed_profile_witness") == old_oracle[label].get("fixed_profile_witness")
        assert packet["windows"] == list(map(list, detector(packet["ciphertext"])))
        assert digest(packet["ciphertext"]) == spec["glyph_sha256"]
        assert digest(packet["windows"]) == spec["detector_sha256"]
        glyphs, plain, deck, move, readers = (packet["ciphertext"], answer["plaintext"], answer["q"],
                                             answer["separator_row"], answer["sites"])
        assert reverse_replay(glyphs, deck, readers, move) == plain
        checks = check_windows(answer, glyphs, frame["planted_windows"])
        flags = [list(map(int, row)) for row in space_schedule(plain)]
        old_charts = charts_for(move, flags, packet["windows"])
        old_arrows = observed_arrows(glyphs, packet["windows"])
        old_planted = old_arrow_score(inverse(deck), old_charts, old_arrows)
        assert old_planted == old_oracle[label]["planted_matches"]
        fixed = evaluate("fixed", packet, f"archive/{label}/fixed", deck=deck, move=move, flags=flags)
        free = evaluate("free", packet, f"archive/{label}/free", deck=deck, move=move)
        traced, _ = audit_key(packet, fixed["selected"], flags)
        audit_key(packet, free["selected"])
        assert traced == [[readers[a] for a in body] for body in plain]
        edges = detector_edges(packet["windows"])
        actual_equalities = score(plain, edges)
        assert fixed["selected"]["score"] == actual_equalities
        assert score(traced, list(equalities(frame["planted_windows"]))) == checks["aligned_cells"]
        row = dict(packet=spec["packet"], answer=spec["answer"], archive_result=pin(old_result),
                   known_round_trip_bodies=len(glyphs), old_planted_votes=old_planted,
                   score=fixed["selected"]["score"],
                   available_pairs=len(edges), false_detector_pairs=len(edges) - actual_equalities,
                   free_score=free["selected"]["score"], free_cpu_s=free["cpu_s"], **checks)
        if label in old_audit:
            witness = old_oracle[label]["fixed_profile_witness"]
            assert witness["score"] == old_audit[label]["physical_witness_score"]
            assert witness["score"] == old_arrow_score(inverse(witness["deck"]), old_charts, old_arrows)
            assert affine_distance(witness["deck"], deck)["transpositions"] == 1
            evaluated = evaluate("free", packet, f"archive/{label}/witness", deck=witness["deck"], move=move)
            audit_key(packet, evaluated["selected"])
            candidate = evaluated["selected"]["score"]
            row["witness"] = dict(old_score=witness["score"], deck_sha256=digest(witness["deck"]),
                                  legal=evaluated["selected"]["legal"], score=candidate,
                                  cpu_s=evaluated["cpu_s"], passed=candidate < row["score"])
        rows[label] = row
    assert len(rows) == 8 and sum("witness" in row for row in rows.values()) == 4
    return rows


def intake():
    started = cpu()
    archive = WORK / "archive"
    archive.mkdir(exist_ok=True)
    immutable = read(ARCHIVE / "INTAKE.json")
    for spec in immutable["archive_reader"]["archive_files"].values():
        original = ROOT / verify(spec)["path"]
        shutil.copy2(original, archive / original.name)
    replayed = replay_reader(archive)
    reference = ROOT / "scripts/wj1969_windows.py"
    lane_source = SIBLING / "scripts/wj1969_windows.py"
    assert reference.read_bytes() == lane_source.read_bytes()
    detector = Detector(WORK)
    detector_receipt = replay_detector(detector)
    assert detector_receipt["output_sha256"] == immutable["detector"]["output_sha256"]
    for filename in ("STAGE1.json", "DETECTOR_PACKETS.json", "PILOT_CIPHERTEXT.json"):
        relative = Path("results/windowjoin_1969_20261128") / filename
        verify(pin(ROOT / relative), SIBLING / relative)
    frame, _, sources = load_sources(WORK / "sources")
    subprocess.run([*BUILD, str(ROOT / "scripts/wb2008_v1.cpp"), "-o", str(EXE)],
                   check=True, timeout=60)
    checks = brute_toys() | native_toys()
    archived = archived_sheets(detector, frame)
    samples = [row["free_cpu_s"] for row in archived.values()]
    samples += [row["witness"]["cpu_s"] for row in archived.values() if "witness" in row]
    passes = sum(row["witness"]["passed"] for row in archived.values() if "witness" in row)
    median_cpu = median(samples)
    status = ("OBJECTIVE_TOO_SLOW" if median_cpu > 2 else
              "PASS" if passes == 4 else "WITNESS_REGRESSION_MISS")
    checkpoint("INTAKE", status=status, witness_passes=passes, deck_evaluation_median_cpu_s=median_cpu,
               deck_evaluation_samples=len(samples), total_cpu_s=cpu()-started, archive_sheets=archived,
               archive_reader=replayed, detector=detector_receipt, detector_lane_source=pin(lane_source),
               sources=sources, checks=checks)


def freeze():
    assert read(OUT / "INTAKE.json")["status"] == "PASS"
    stage("FREEZE")
    reader_dir = WORK / "reader"
    reader_dir.mkdir(exist_ok=True)
    reader_hashes = {}
    for name in ("dr2003_v1.cpp", "dr2003_run.py", "dr2003_grade.py"):
        path = f"scripts/{name}"
        content = git("show", f"origin/main:{path}")
        assert content == git("show", f"{READER}:{path}")
        reader_hashes[path] = sha256(content).hexdigest()
        if name.endswith(".cpp"):
            (reader_dir / name).write_bytes(content)
    reader = reader_dir / "dr2003-v1"
    subprocess.run([*BUILD, str(reader_dir / "dr2003_v1.cpp"), "-o", str(reader)],
                   check=True, timeout=60)
    models = {}
    protocol = read(ROOT / "results/cipheronly_2000_20261128/PROTOCOL.json")
    for lang, data in protocol["model_pins"].items():
        spec = data["pin"]
        bases = (ROOT, ROOT.with_name("NoitaEyePuzzle-lane3"), SIBLING)
        source = next(base / spec["path"] for base in bases if (base / spec["path"]).is_file())
        verify(spec, source)
        local = reader_dir / f"{lang}.lm"
        shutil.copyfile(source, local)
        models[lang] = verify(spec, local)
    files = ("wb2008_v1.cpp", "wb2008_model.py", "wb2008_cases.py", "wb2008_run.py",
             "wd2007_archive.py", "wd2007_model.py", "ft1578_runtime.py", "wj1969_windows.py",
             "wj1969_cases.py", "eg1279_detect.cpp", "fs1883_geometry.py", "dc2006_model.py")
    checkpoint("PROTOCOL", status="FROZEN_BEFORE_FRESH_DRAWS", version="wb2008-v1/Separator16",
               scope="Synthetic practice only. No Eye ciphertext, letter crib, or actual-input recovery gate.",
               exact_repeat="None in IDEAS or research-map. Steps 1759 and 1969 used hard detected ties in crib joins. Step 2007 scored independent window entry maps. Step 2000 supplied the deck.",
               family="83 glyphs, cycle advance 1 before a width-16 move on spaces only, 27 fixed distinct nonadjacent reader sites, universal no-double, reset each body.",
               objective="For each deck and move enumerate the eligible space site(s). A site dictates every action and is shared across bodies. The occupied reader sites must extend to one legal bank for all 1,027 glyphs. One unit per unique detected aligned cell pair whose two sites agree; retractions are exactly detector suggestions whose sites differ. No truth labels enter the scoring. An illegal key has score -1. Compare legal scores as fractions of total detected pairs. Guidance is used to select an initializer among incomplete replays only and earns no legal score.",
               gauge="Local oracle fixes supplied unit move in planted coordinates. All one/two-swap representatives are distinct modulo affine changes at this radius (a nonidentity map changes at least 82 slots). Report full 83x82 affine deck distance, plus rotation-only unit distance.",
               oracle="Supply move and complete space flags. Exhaust every one-swap, two disjoint swaps and both orientations of every 3-cycle. Native propagation uses one untouched supplied-space glyph to pin the site when at least five are available. Any legal neighbour must score below truth. Eight hot starts from zero to seven random swaps, sampled by the frozen pair and bank guide with supplied move and times. Any tested key at or above truth must exactly replay with the same unnamed text up to a global letter renaming fixing space. Pass at 7/8.",
               ceiling="Supply move and space/nonspace flags before the latest detected window entry of each body, with no flags on bodies without a window. Determine coordinates of all known space glyphs, enumerate compatible assignments for remaining glyphs under the common partial bank, then grade all full replays with the same objective. Stop if at least three sealed decks exceed 16 swaps. A capped result is a budgeted search outcome.",
               withheld="Search deck, move and space site jointly with 20 starts using early glyph phase guidance and shared-bank/window guidance. For each dev case or matched control only ciphertext and detected windows enter the same native mode with the same CPU budget. Require 3/4 plant decks within 16 affine transpositions and strictly above both control scores.",
               controls="One glyph shuffle preserves opening tree, every planted copy span, the parent detected spans, per-body counts and zero doubles. One W4 re-encodes its parent's full source with the same copy geometry. Re-run identical detector on each control.",
               chained="Only after withheld pass, unchanged dr2003-v1 mode 1, starting deck at advance one. Independent legal exact nine-body replay gate 3/4 plants and 0/2 controls. Feasibility only.",
               budgets=BUDGET | {"max_workers": 2, "intake_median_cpu_max": 2, "awake_cap": 12600},
               cohorts=BOOK_RECIPE, controls_parents=CONTROLS,
               seed_rule="First 8 bytes of SHA-256 wb2008-v1/<label>, big-endian",
               master_seeds={group: {k: seed(f"source/{group}/{k}/0") for k in cases}
                             for group, cases in BOOK_RECIPE.items()},
               reader_revision=READER, reader_origin_hashes=reader_hashes, reader_binary=pin(reader),
               reader_models=models, source_pins=[pin(ROOT / "scripts" / name) for name in files],
               parent_revision=git("rev-parse", "HEAD").decode().strip(),
               input_pins=read(OUT / "INTAKE.json")["sources"], executable=pin(EXE),
               detector=pin(WORK / "eg1279_detector.dylib"), build=BUILD,
               toolchain=dict(python=sys.version.split()[0], clang=subprocess.check_output(
                   ["clang++", "--version"], text=True, timeout=10).splitlines()[0]))


def assert_frozen():
    protocol = read(OUT / "PROTOCOL.json")
    for spec in [*protocol["source_pins"], protocol["executable"], protocol["detector"],
                 protocol["reader_binary"], *protocol["reader_models"].values()]:
        verify(spec)
    rel = str((OUT / "PROTOCOL.json").relative_to(ROOT))
    revision = git("log", "-1", "--format=%H", "--", rel).decode().strip()
    assert revision and git("show", f"{revision}:{rel}") == (ROOT / rel).read_bytes()
    git("merge-base", "--is-ancestor", revision, "origin/main")
    return revision


def draw(phase):
    frame, corpus, sources = load_sources(WORK / "sources")
    assert sources == read(OUT / "PROTOCOL.json")["input_pins"]
    cases = save_cases(WORK, phase, frame, corpus, Detector(WORK), check)
    checkpoint(f"{phase.upper()}_DRAWS", cases=cases)
    return cases, frame


def batch(name, jobs, executable=EXE, arguments=None):
    folder = WORK / name
    folder.mkdir(exist_ok=True)
    arguments = arguments or {}
    outputs = {}
    entries = iter(jobs.items())
    while pair := list(islice(entries, 2)):
        check()
        procs = {}
        try:
            for label, wire in pair:
                paths = {kind: folder / f"{label}.{kind}" for kind in ("in", "out", "err")}
                paths["in"].write_text(wire)
                with paths["in"].open("rb") as source, paths["out"].open("wb") as output, \
                        paths["err"].open("wb") as error:
                    child = subprocess.Popen([str(executable), *arguments.get(label, [])],
                                             stdin=source, stdout=output, stderr=error)
                procs[label] = (child, paths)
            for label, (child, paths) in procs.items():
                child.wait(timeout=max(1, deadline() - awake() + 2))
                if child.returncode:
                    raise RuntimeError(f"{name}/{label} exited {child.returncode}: {paths['err'].read_text()}")
                outputs[label] = {key: pin(value) for key, value in paths.items()}
        finally:
            for child, _ in procs.values():
                if child.poll() is None:
                    child.kill()
                    child.wait()
    return outputs


def graded_inputs(cases):
    return {label: read(ROOT / verify(spec["packet"])["path"]) for label, spec in cases.items()}


def grading_truth(spec):
    return read(ROOT / verify(spec["answer"])["path"])


def distances(deck, reference):
    return dict(affine_distance=affine_distance(deck, reference),
                unit_distance=affine_distance(deck, reference, full=False))


def oracle():
    revision = assert_frozen()
    stage("STAGE1")
    initial_cpu = cpu()
    cases, frame = draw("oracle")
    packets = graded_inputs(cases)
    jobs = {}
    for label, spec in cases.items():
        answer = grading_truth(spec)
        flags = [list(map(int, row)) for row in space_schedule(answer["plaintext"])]
        jobs[label] = packet_wire("oracle", packets[label], seed(f"oracle/hot/{label}"),
                                  BUDGET["oracle"], answer["q"], answer["separator_row"], flags)
    outputs = batch("oracle-runs", jobs)
    checkpoint("STAGE1_SEAL", outputs=outputs)
    rows = {}
    for label, spec in cases.items():
        result = unpack((ROOT / verify(outputs[label]["out"])["path"]).read_text())
        packet, answer = packets[label], grading_truth(spec)
        glyphs, plain, deck, move, readers = (packet["ciphertext"], answer["plaintext"], answer["q"],
                                             answer["separator_row"], answer["sites"])
        flags = [list(map(int, row)) for row in space_schedule(plain)]
        truth = replay(glyphs, deck, move, readers[-1], flags)
        assert truth and truth[0] == [[readers[a] for a in body] for body in plain]
        truth_score = score(truth[0], detector_edges(packet["windows"]))
        window_checks = check_windows(answer, glyphs, frame["planted_windows"])
        assert score(truth[0], list(equalities(frame["planted_windows"]))) == window_checks["aligned_cells"]
        assert result["selected"]["score"] >= truth_score
        audit_key(packet, result["selected"], flags)
        if "counterexample" in result:
            assert audit_key(packet, result["counterexample"], flags)
        capped = result["awake_cap"]
        expected = (comb(N, 2), 2 * comb(N, 3), 3 * comb(N, 4))
        certified = (not capped and result["exhaustive"] and result["restarts"] == 8 and
                     result["hot_cpu_s"] <= BUDGET["oracle"] and not result["bad_hot"] and
                     result["neighbors_at_or_above"] == 0)
        if result["exhaustive"]:
            assert tuple(result[k] for k in ("single", "double_three_glyph", "double_disjoint")) == expected
        rows[label] = result | dict(certified=bool(certified), truth_score=truth_score,
                                    available_pairs=len(detector_edges(packet["windows"])),
                                    hot_distance=distances(result["selected"]["deck"], deck),
                                    checks=window_checks)
        print(label, "PASS" if certified else "MISS", truth_score,
              result["legal_neighbors"], result["neighbors_at_or_above"], flush=True)
    passes = sum(row["certified"] for row in rows.values())
    checkpoint("STAGE1", status="PASS" if passes >= 7 else "OBJECTIVE_ORACLE_MISS", passes=passes,
               rows=rows, freeze_revision=revision, total_cpu_s=cpu()-initial_cpu)


def ceiling():
    assert_frozen()
    assert read(OUT / "STAGE1.json")["status"] == "PASS"
    stage("STAGE2")
    started = cpu()
    cases, _ = draw("dev")
    packets = graded_inputs(cases)
    flags = {label: prefix_schedule(packets[label], grading_truth(spec)["plaintext"])
             for label, spec in cases.items()}
    jobs = {label: packet_wire("ceiling", packets[label], seed(f"ceiling/{label}"), BUDGET["ceiling"],
                               move=grading_truth(spec)["separator_row"], flags=flags[label])
            for label, spec in cases.items()}
    outputs = batch("ceiling-runs", jobs)
    checkpoint("STAGE2_SEAL", outputs=outputs)
    rows = {}
    for label, spec in cases.items():
        item = unpack((ROOT / verify(outputs[label]["out"])["path"]).read_text())
        audit_key(packets[label], item["selected"], flags[label])
        rows[label] = item | distances(item["selected"]["deck"], grading_truth(spec)["q"])
        rows[label]["supplied_time_flags"] = sum(f >= 0 for row in flags[label] for f in row)
        rows[label]["available_pairs"] = len(detector_edges(packets[label]["windows"]))
    misses = sum(item["affine_distance"]["transpositions"] > 16 for item in rows.values())
    status = ("AWAKE_CAP" if any(row["awake_cap"] for row in rows.values()) else
              "CEILING_STOP" if misses >= 3 else "PASS")
    checkpoint("STAGE2", status=status, beyond_16=misses, rows=rows, total_cpu_s=cpu()-started)


def withheld():
    assert_frozen()
    assert read(OUT / "STAGE2.json")["status"] == "PASS"
    stage("STAGE3")
    started = cpu()
    cases = read(OUT / "DEV_DRAWS.json")["cases"]
    frame, _, _ = load_sources(WORK / "sources")
    controls = make_controls(WORK, frame, Detector(WORK), check)
    checkpoint("CONTROL_DRAWS", cases=controls)
    packets = graded_inputs(cases | controls)
    jobs = {label: packet_wire("blind", packet, seed(f"withheld/{label}"), BUDGET["blind"])
            for label, packet in packets.items()}
    outputs = batch("withheld-runs", jobs)
    checkpoint("STAGE3_SEAL", outputs=outputs)
    rows, scores = {}, {}
    for label, packet in packets.items():
        row = unpack((ROOT / verify(outputs[label]["out"])["path"]).read_text())
        key = row["selected"]
        audit_key(packet, key)
        opportunities = len(detector_edges(packet["windows"]))
        scores[label] = Fraction(key["score"], max(1, opportunities)) if key["legal"] else Fraction(-1)
        rows[label] = row | dict(available_pairs=opportunities, objective_fraction=str(scores[label]))
        if label in cases:
            rows[label].update(distances(key["deck"], grading_truth(cases[label])["q"]))
    ceiling_score = max(scores[label] for label in controls)
    qualifying = 0
    for label in cases:
        rows[label]["strictly_above_both_controls"] = scores[label] > ceiling_score
        qualifying += (rows[label]["strictly_above_both_controls"] and
                       rows[label]["affine_distance"]["transpositions"] <= 16)
    full = all(not row["awake_cap"] and row["cpu_s"] >= BUDGET["blind"] for row in rows.values())
    checkpoint("STAGE3", status="PASS" if full and qualifying >= 3 else "WITHHELD_STOP",
               complete_budget=full, qualifying=qualifying, rows=rows, total_cpu_s=cpu()-started)


def chained():
    assert_frozen()
    withheld_result = read(OUT / "STAGE3.json")
    assert withheld_result["status"] == "PASS"
    stage("STAGE4")
    started = cpu()
    cases = read(OUT / "DEV_DRAWS.json")["cases"]
    controls = read(OUT / "CONTROL_DRAWS.json")["cases"]
    packets = graded_inputs(cases | controls)
    jobs, language = {}, {}
    for label, packet in packets.items():
        fit = withheld_result["rows"][label]["selected"]
        fields = [[1, 1, seed(f"reader/{label}"), BUDGET["reader"], deadline()], fit["deck"]]
        fields += [[len(body), *body] for body in packet["ciphertext"]]
        jobs[label] = "".join(" ".join(map(str, row)) + "\n" for row in fields)
        language[label] = [str(WORK / "reader" / f"{controls.get(label, {}).get('parent', label)[:2]}.lm")]
    outputs = batch("chained-runs", jobs, WORK / "reader" / "dr2003-v1", language)
    checkpoint("STAGE4_SEAL", outputs=outputs)
    rows = {}
    for label, files in outputs.items():
        lines = (ROOT / verify(files["out"])["path"]).read_text().splitlines()
        glyphs = packets[label]["ciphertext"]
        deck, sites, move = [list(map(int, line.split())) for line in lines[4:7]]
        cpu_s = float(lines[2].split()[1])
        assert legal_unit(deck, sites, move)
        plain = reverse_replay(glyphs, deck, sites, move)
        if plain:
            assert physical_replay(plain, deck, 1, sites, move, 26) == glyphs
            write(WORK / "chained-runs" / f"{label}-plaintext.json", plain)
        rows[label] = dict(cpu_s=cpu_s, exact_nine_body_replay=plain is not None,
                           text_sha256=digest(plain) if plain is not None else None)
    plants = sum(rows[k]["exact_nine_body_replay"] for k in cases)
    nulls = sum(rows[k]["exact_nine_body_replay"] for k in controls)
    checkpoint("STAGE4", status="PASS" if plants >= 3 and nulls == 0 else "READER_STOP",
               plant_replays=plants, control_replays=nulls, rows=rows, total_cpu_s=cpu()-started)


def main():
    environment(WORK / "tmp")
    commands = {"intake": intake, "freeze": freeze, "oracle": oracle, "ceiling": ceiling,
                "withheld": withheld, "chained": chained}
    commands[sys.argv[1]]()


if __name__ == "__main__":
    main()
