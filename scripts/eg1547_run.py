"""Freeze, run and grade the copy-tied 360-letter Noita practice gate."""
from collections import Counter
from dataclasses import replace
from pathlib import Path
import ast
import secrets
import shutil
import subprocess
import sys
from types import SimpleNamespace

import ag1539_grade as grading
import ag1539_run as harness
from bg1535_run import case_from
from cl1466_engine import load_case
from cr1413_common import geometry, opening, recipe
from cr1413_prepare import matched_null, selected_classes, source_corpus
from ct1544_run import closure, known_mask
from ct1544_worker import matches
from cs1464_engine import prefix_packet
from ds1484_packets import replay
from eg1547_checks import archived_replay
from eg1547_sources import FINNISH_VERSE_OR_PLAY, OUT, PLANTS, REPLACEMENT, RESERVATION, WORK, git, reserve, verify_new
from lf1458_family import make_context
from nm1399_run import physical
from sc1409_replay_io import native_input, pin, read, text_hash, verify, write
from sc1409_sat import SEED

REV = "bc9655da8ee3648ebab0106da239c1e366ccc0c1"
OLD = Path("results/copytie29_1544_20261121")
SOLVER = WORK / "solver"
VAULT = WORK / "evaluator"
TIES = OUT / "TIES.json"
START = OUT / "START.json"
PLAN = OUT / "PLAN.md"
PINS = OUT / "PINS.json"
INPUTS = OUT / "INPUTS.json"
MANIFEST = VAULT / "draws.json"
SEEDS = VAULT / "seeds.json"
PREFIXES = (34, 36, 42, 35, 48, 43, 41, 41, 40)
LOWER = (28, 30, 35, 29, 40, 36, 35, 34, 33)
SHUFFLES = tuple(f"{tag}-shuffle" for tag in PLANTS)
CAP, NULL_CAP, LOWER_CAP = 1500, 900, 1200
HARD, PREFLIGHT, RESERVE = 14400, 4500, 300
AVAILABLE = {"UNSAT_ROOT", "UNSAT", "EXHAUSTED", "CAPPED", "TEXT_LIMIT"}
DYNAMIC_SOLVER_FILES = {Path("scripts") / name for name in
                        ("tq1283_common.py", "ln1350_run.py", "lb1370_run.py", "op1410_portfolio.py",
                         "mc1383_run.py", "bp1400_run.py", "gd1404_guard.py", "fg1386_run.py")}
awake, utc = harness.awake, harness.utc


def configure():
    harness.WORK, harness.OUT, harness.START = WORK, OUT, START
    harness.configure()
    for path in ("assets", "certificates", "inputs", "outputs", "scripts"):
        (SOLVER / path).mkdir(parents=True, exist_ok=True)
    VAULT.mkdir(mode=0o700, exist_ok=True)
    VAULT.chmod(0o700)
    assert shutil.disk_usage(WORK).free >= 6 * grading.GIB, "Less than 6 GiB free"


def start():
    return read(START)["awake_clock"]


def checkpoint(name, **fields):
    elapsed = awake() - start()
    entry = dict(utc=utc(), awake_seconds=round(elapsed, 3),
                 remaining_seconds=round(HARD - elapsed, 3), free_bytes=shutil.disk_usage(WORK).free,
                 **fields)
    write(OUT / f"{name}.json", entry)
    print(name, entry.get("status"), entry["awake_seconds"], flush=True)
    return entry


def check_time(end):
    if awake() >= end:
        raise TimeoutError("Measured awake deadline reached")
    if shutil.disk_usage(WORK).free < 6 * grading.GIB:
        raise OSError("Less than 6 GiB free")


def at_revision(path, rev):
    assert git("show", f"{rev}:{path}") == Path(path).read_bytes(), (rev, path)
    return pin(path)


def published(*paths):
    for path in paths:
        at_revision(path, "origin/main")


def publish(paths, message):
    check_time(start() + HARD)
    git("add", "--", *map(str, paths))
    subprocess.run([harness.PYTHON, "-B", "scripts/check_artifact_budget.py"], check=True, timeout=40)
    git("commit", "-m", message)
    try:
        git("push", "origin", "main")
    except subprocess.CalledProcessError:
        git("pull", "--rebase", "origin", "main")
        git("push", "origin", "main")
    git("fetch", "origin", "main")
    published(*paths)


def imports(paths):
    """Resolve repository Python imports without opening any research data."""
    pending, found = set(map(Path, paths)), set()
    while pending:
        path = pending.pop()
        found.add(path)
        for node in ast.walk(ast.parse(path.read_bytes(), filename=str(path))):
            if isinstance(node, ast.ImportFrom) and node.module:
                names = [node.module]
            elif isinstance(node, ast.Import):
                names = [item.name for item in node.names]
            else:
                continue
            for name in names:
                local = Path("scripts") / f'{name.split(".", 1)[0]}.py'
                if local.is_file() and local not in found:
                    pending.add(local)
    return sorted(found)


def pin_stage():
    end = start() + PREFLIGHT
    check_time(end)
    name = "STAGE0_PIN_RETRY" if (OUT / "STAGE0_START.json").is_file() else "STAGE0_START"
    checkpoint(name, status="RUNNING", deadline_awake_clock=end)
    old_files = {name: at_revision(OLD / name, REV) for name in
                 ("PLAN.md", "INPUTS.json", "TIES.json", "STAGE0.json", "STAGE2_PLANTS_SEAL.json")}
    old_inputs = read(OLD / "INPUTS.json")
    retained = read(OLD / "STAGE0.json")
    stage0 = retained["inputs"]
    assert verify(stage0) == old_files["INPUTS.json"]
    layout = old_inputs["prefixes"]
    assert tuple(layout["360"]) == PREFIXES == tuple(harness.lengths(360))
    assert tuple(layout["300"]) == LOWER == tuple(harness.lengths(300))
    assert SEED == 1409 and grading.MINIMUM == 1007 and grading.FLOOR == -2.46
    core = set(imports(["scripts/ct1544_run.py", "scripts/ct1544_worker.py", "scripts/ag1539_grade.py"]))
    core.update(DYNAMIC_SOLVER_FILES)
    solver = set(imports(["scripts/ct1544_worker.py"])) | DYNAMIC_SOLVER_FILES
    previous = [at_revision(path, REV) for path in sorted(core)]
    for item in (*old_inputs["frozen_scripts"], *old_inputs["copy_recipe"],
                 old_inputs["geometry"], old_inputs["exporter"], *old_inputs["assets"]):
        verify(item)
    shutil.copyfile(OLD / "TIES.json", TIES)
    assert verify(dict(old_files["TIES.json"], path=str(TIES)))
    archive = archived_replay(old_inputs["labels"]["fi0-360"]["packet"],
                              read(OLD / "STAGE2_PLANTS_SEAL.json")["main-fi0-360-tied"]["certificate_file"],
                              old_files["TIES.json"])
    checkpoint("ARCHIVE_REPLAY", **archive, revision=REV)
    write(PINS, dict(revision=REV, archive_files=old_files, dependencies=previous,
                     adapter_imports=[pin(path) for path in imports(["scripts/eg1547_run.py"]) if path not in core],
                     solver_scripts=[str(path) for path in sorted(solver)],
                     archived_direct_pins=old_inputs["frozen_scripts"],
                     C1_guard=verify(next(item for item in old_inputs["frozen_scripts"]
                                          if Path(item["path"]) == grading.c1.GUARDS.relative_to(Path.cwd()))),
                     assets=old_inputs["assets"], exporter=old_inputs["exporter"], geometry=old_inputs["geometry"],
                     builder=old_inputs["copy_recipe"], tie_map=pin(TIES), solver="E+P + COPYTIE29",
                     cadical_seed=SEED, distinct_text_cap=400, snapshot_reserve_seconds=.8))
    export_solver(checked_pins())
    smoke_timing = isolated_smoke()
    checkpoint("ISOLATED_SMOKE", status="PASS", known_seed=SEED, exact_toy_checks=6,
               dynamic_scripts=[pin(path) for path in sorted(DYNAMIC_SOLVER_FILES)], timing=smoke_timing)
    if not RESERVATION.is_file():
        reserve(old_inputs["assets"], lambda: check_time(end))
    else:
        earlier = read(RESERVATION)
        if any(tag.startswith("fi") and FINNISH_VERSE_OR_PLAY.search(book["title"])
               for tag, book in earlier["books"].items()):
            assert not INPUTS.exists() and not any(answer(tag).exists() for tag in PLANTS)
            reserve(old_inputs["assets"], lambda: check_time(end), earlier)
    git("fetch", "origin", "main")
    revision = git("rev-parse", "origin/main").decode().strip()
    books = read(RESERVATION)["books"]
    audit = verify_new(books, revision, old_inputs["assets"])
    checkpoint("SOURCE_AUDIT", status="PASS", audit=audit, reservation=pin(RESERVATION))
    if SEEDS.exists():
        assert not INPUTS.exists() and not any(answer(tag).exists() for tag in PLANTS)
        assert pin(SEEDS)["sha256"] == read(OUT / "FREEZE_READY.json")["seeds_sha256"]
    else:
        write(SEEDS, {tag: dict(text=secrets.randbits(80), key=secrets.randbits(80), shuffle=secrets.randbits(80))
                      for tag in PLANTS})
        SEEDS.chmod(0o600)
    checkpoint("FREEZE_READY", status="PASS", seeds_sha256=pin(SEEDS)["sha256"],
               plan=pin(PLAN), pins=pin(PINS), archive=pin(OUT / "ARCHIVE_REPLAY.json"))
    check_time(end)


def checked_pins():
    spec = read(PINS)
    for item in (*spec["archive_files"].values(), *spec["dependencies"], *spec["adapter_imports"],
                 *spec["archived_direct_pins"], *spec["assets"], *spec["builder"],
                 spec["exporter"], spec["geometry"], spec["tie_map"], spec["C1_guard"]):
        verify(item)
    assert (spec["cadical_seed"], spec["distinct_text_cap"], spec["snapshot_reserve_seconds"]) == (1409, 400, .8)
    return spec


def export_solver(spec):
    exported = {}
    for label, items in (("scripts", [pin(path) for path in spec["solver_scripts"]]), ("assets", spec["assets"])):
        for item in items:
            source = Path(verify(item)["path"])
            target = SOLVER / label / source.name
            if not target.exists():
                if label == "assets":
                    target.symlink_to(source.resolve())
                else:
                    shutil.copyfile(source, target)
            exported[str(target)] = verify(dict(item, path=str(target)))
    target = SOLVER / "TIES.json"
    if not target.exists():
        shutil.copyfile(TIES, target)
    exported[str(target)] = verify(dict(spec["tie_map"], path=str(target)))
    assert not VAULT.resolve().is_relative_to(SOLVER.resolve())
    return exported


def isolated_smoke():
    """Check the real worker import path and six finite tied puzzles before drawing."""
    command = ("/usr/bin/env", "-C", SOLVER.resolve(), "PYTHONPATH=scripts", harness.PYTHON, "-B", "-c",
               "import ct1544_worker as tied; assert tied.SEED == 1409; "
               "assert len(tied.toy_checks()['cases']) == 6")
    name = "isolated-smoke"
    return controls([harness.Job(name, 90, command)], start() + PREFLIGHT)[name]


def files(label):
    folder = SOLVER / "inputs"
    return tuple(folder / f"{label}.{suffix}" for suffix in ("txt", "root.txt", "root.json"))


def save_case(label, case, cap):
    packet, prefix, _ = files(label)
    native_input(case, packet, cap)
    prefix_packet(case, prefix, 90)


def answer(tag):
    return VAULT / f"{tag}.json"


def jobs(rows, end, *, resume_checks=False):
    check_time(end)
    timings = harness.run_jobs(rows, end, resume_checks=resume_checks)
    assert set(timings) == {job.name for job in rows} and all(row["reaped"] for row in timings.values())
    return timings


def controls(rows, end):
    timings = jobs(rows, end, resume_checks=True)
    for name, row in timings.items():
        if row["returncode"] or row["watchdog"]:
            log = Path(row["log"]["path"]).read_text(errors="replace").strip()
            raise RuntimeError(f"Preflight {name} failed ({row['returncode']}, {row['watchdog']}): {log[-2400:]}")
    return timings


def export_roots(labels, spec, end):
    exporter = spec["exporter"]["path"]
    pending = [harness.Job(f"root-{tag}", 90, (exporter, *files(tag)[1:], "root")) for tag in labels]
    timings = controls(pending, end)
    for tag, entry in labels.items():
        packet, prefix, root = files(tag)
        root_data = read(root)
        assert root_data["status"] == "ROOT_COMPLETE" and root_data["root_consistent"]
        entry.update(packet=pin(packet), root=pin(root), prefix=pin(prefix))
        for sidecar in root.parent.glob(f"{root.name}.*"):
            sidecar.unlink()
    return timings


def check_solver_export(spec):
    expected = set(spec["solver_export"])
    for entry in spec["labels"].values():
        expected.update(entry[key]["path"] for key in ("packet", "root", "prefix"))
    actual = {str(file) for file in SOLVER.rglob("*") if file.is_file()}
    assert actual == expected, (actual - expected, expected - actual)


def label_info(crib, effective, groups):
    return dict(nominal=sum(x is not None for row in crib for x in row),
                effective=sum(x is not None for row in effective for x in row),
                known_classes=sum(any(crib[b][t] is not None for b, t in group) for group in groups))


def build_stage0():
    end = start() + PREFLIGHT
    check_time(end)
    published(PLAN, PINS, TIES, RESERVATION, OUT / "FREEZE_READY.json", OUT / "SOURCE_AUDIT.json")
    spec = checked_pins()
    exported = export_solver(spec)
    action = "DRAW_REPLAY_START" if (OUT / "DRAW_START.json").exists() else "DRAW_START"
    checkpoint(action, status="RUNNING", freeze=pin(PLAN), seed_commitment=read(OUT / "FREEZE_READY.json")["seeds_sha256"])
    seeds = read(SEEDS)
    assert pin(SEEDS)["sha256"] == read(OUT / "FREEZE_READY.json")["seeds_sha256"]
    books = read(RESERVATION)["books"]
    g, env = geometry(), recipe()
    groups, ties, protected = selected_classes(g, env)
    assert len(groups) == 651 and ties == read(TIES)["nonsingleton_classes"]
    readers = list(harness.READERS)
    ring = make_context(readers)
    labels, draw, shuffles, hashes = {}, {}, {}, set()
    for tag in PLANTS:
        check_time(end)
        book, seed = books[tag], seeds[tag]
        text, provenance = env["source"](source_corpus(book), seed["text"], "P")
        key, retries = ring["keygen"](seed["key"], 29)
        cipher = ring["encrypt"](text, key, 29)
        assert opening(cipher, g["opening_pairs"], env["lcp"]) and matches(text, ties)
        assert list(map(len, cipher)) == g["lengths"]
        assert all(a != b for row in cipher for a, b in zip(row, row[1:]))
        digest = text_hash(cipher)
        assert digest not in hashes
        hashes.add(digest)
        crib = known_mask(text, PREFIXES)
        effective = closure(crib, ties)
        labels[tag] = label_info(crib, effective, groups)
        assert (labels[tag]["nominal"], labels[tag]["effective"], labels[tag]["known_classes"]) == (360, 380, 231)
        case = case_from(dict(language=tag[:2], ciphertext=cipher, crib=crib, readers=readers),
                         (SOLVER / "assets").resolve())
        key = dict(key, plaintext=text)
        assert len(replay(case.packet(), key)) == 1027
        physical(case.packet(), key, text, case.names, case.moves)
        write(answer(tag), key)
        answer(tag).chmod(0o600)
        save_case(tag, case, CAP)
        draw[tag] = dict(ciphertext_sha256=digest, body=verify(book["body"]), provenance=provenance,
                         row_rejections=retries)
        shuffle_tag = f"{tag}-shuffle"
        masked = [[-1 if x is None else x for x in row] for row in effective]
        shuffled, checks = matched_null(cipher, masked, protected, seed["shuffle"])
        assert opening(shuffled, g["opening_pairs"], env["lcp"])
        for b, (parent, null) in enumerate(zip(cipher, shuffled, strict=True)):
            eligible = [t for t, letter in enumerate(effective[b]) if letter is None and (b, t) not in protected]
            assert Counter(parent[t] for t in eligible) == Counter(null[t] for t in eligible)
            assert all(parent[t] == null[t] for t in set(range(len(parent))) - set(eligible))
            assert any(parent[t] != null[t] for t in eligible)
        assert all(a != b for row in shuffled for a, b in zip(row, row[1:]))
        save_case(shuffle_tag, replace(case, ciphertext=shuffled), NULL_CAP)
        assert files(tag)[1].read_bytes() == files(shuffle_tag)[1].read_bytes()
        labels[shuffle_tag] = dict(labels[tag])
        shuffles[shuffle_tag] = dict(parent=tag, ciphertext_sha256=text_hash(shuffled), checks=checks)

    # Phase exports are answer-free. The separate control children get a supplied key.
    timings = export_roots(labels, spec, end)
    for tag in PLANTS:
        assert read(files(tag)[2])["root_domains"] == read(files(f"{tag}-shuffle")[2])["root_domains"]
    pending = [harness.Job(f"key-{tag}", 180,
               (harness.PYTHON, "-B", "scripts/eg1547_checks.py", WORK / f"{tag}.check.json",
                files(tag)[0], files(tag)[2], answer(tag), TIES, 15477030 + i))
               for i, tag in enumerate(PLANTS)]
    for key, row in controls(pending, end).items():
        row["command"] = row["command"][:5] + ["<sealed evaluator arguments>"]
        timings[key] = row
    checks = {tag: read(WORK / f"{tag}.check.json") for tag in PLANTS}
    assert all(row["planted_key"] == "SAT" and row["legal_wrong_row"] == "UNSAT" for row in checks.values())
    write(MANIFEST, draw)
    MANIFEST.chmod(0o600)
    write(INPUTS, dict(plan=pin(PLAN), tie_map=pin(TIES), source_reservation=pin(RESERVATION),
                       labels=labels, shuffles=shuffles, solver_export=exported,
                       answer_sha256={tag: pin(answer(tag))["sha256"] for tag in PLANTS},
                       draw_provenance_sha256=pin(MANIFEST)["sha256"], sealed_before_search=True))
    check_solver_export(read(INPUTS))
    assert all(answer(tag).stat().st_mode & 0o777 == 0o600 for tag in PLANTS)
    check_time(end)
    checkpoint("STAGE0", status="PASS", inputs=pin(INPUTS), controls=checks, timings=timings,
               unknown_key_search_children=0, root_and_shuffle_domains_match=True)


def search_job(label, cap, stage):
    name = f"{stage}-{label}"
    packet, _, root = files(label)

    def command(began):
        return list(map(str, ("/usr/bin/env", "-C", SOLVER.resolve(), harness.PYTHON, "-B",
            "scripts/ct1544_worker.py", "solve", f"inputs/{packet.name}", f"inputs/{root.name}",
            f"outputs/{name}.json", began + cap - .8, began, "TIES.json")))

    return SimpleNamespace(name=name, cap=cap, command=command)


def select(stage, labels, entries, cap, end):
    grading.WORK = SOLVER
    selected = {}
    if not labels:
        return selected
    pending = [search_job(tag, cap, stage) for tag in labels]
    timing = jobs(pending, end)
    for name, row in timing.items():
        if row["returncode"] and row["watchdog"] is None:
            log = Path(row["log"]["path"]).read_text(errors="replace")
            raise RuntimeError(f"{name} exited before live selection. Preserving evaluator seal. {log[-1800:]}")
    groups = read(TIES)["nonsingleton_classes"]
    for tag, job in zip(labels, pending, strict=True):
        stats, pool, chosen = grading.select(job.name, tag, grading.EAGER, timing[job.name])
        assert all(matches(item["witness"]["plaintext"], groups) for item in pool)
        snapshot = read(stats["solver_snapshot"]["path"]) if stats["solver_snapshot"] else {}
        stats.update(nominal=entries[tag]["nominal"], effective=entries[tag]["effective"],
                     known_classes=entries[tag]["known_classes"], initial_cnf=snapshot.get("initial_cnf"),
                     tie_clauses=snapshot.get("initial_families", {}).get("copy_ties"),
                     best_S_unknown_mean=max((row["S"] for row in pool), default=None),
                     diagnostic_minus_2_46_max=max((row["old4"] for row in pool), default=None),
                     C1_rank=chosen["rank"] if chosen else None,
                     C1_S_unknown_mean=chosen["S"] if chosen else None,
                     C1_old4=chosen["old4"] if chosen else None,
                     evaluable=bool(snapshot and stats["status"] in AVAILABLE))
        selected[tag] = stats, pool, chosen
    return selected


def seal(stage, selections, missing=()):
    return checkpoint(f"{stage}_SEAL", status="SEALED", plan=pin(PLAN),
                      runs={tag: selection[0] for tag, selection in selections.items()}, missing=list(missing))


def grade(stage, selections, *, missing=(), practice=True):
    published(OUT / f"{stage}_SEAL.json")
    frozen = read(OUT / f"{stage}_SEAL.json")["runs"]
    assert frozen == {tag: selected[0] for tag, selected in selections.items()}
    spec = read(INPUTS)
    rows = {}
    opened = utc()
    for tag, (stats, pool, chosen) in selections.items():
        if stats["certificate_file"]:
            verify(stats["certificate_file"])
        case = load_case(files(tag)[0])
        is_shuffle = tag in SHUFFLES
        plant = tag.removesuffix("-300")
        row = dict(status=stats["status"], evaluable=stats["evaluable"], C1_correct=None,
                   best_correct=None, hit=False, wrong_pick=False, C1_equivalence=None)
        if is_shuffle:
            row.update(wrong_pick=chosen is not None, silent=stats["evaluable"] and chosen is None)
        else:
            assert pin(answer(plant))["sha256"] == spec["answer_sha256"][plant]
            planted = read(answer(plant))
            reference = replay(case.packet(), planted)
            physical(case.packet(), planted, planted["plaintext"], case.names, case.moves)
            groups = read(TIES)["nonsingleton_classes"]
            assert matches(planted["plaintext"], groups)

            def errors(flat):
                return [i for i, (actual, expected) in enumerate(zip(flat, reference, strict=True))
                        if actual != expected]

            row["best_correct"] = max((1027 - len(errors(entry["flat"])) for entry in pool), default=None)
            if chosen:
                witness = chosen["witness"]
                selected = replay(case.packet(), witness)
                physical(case.packet(), witness, witness["plaintext"], case.names, case.moves)
                assert selected == chosen["flat"] and matches(witness["plaintext"], groups)
                assert text_hash(witness["plaintext"]) == frozen[tag]["C1_pick_sha256"]
                residuals = errors(selected)
                used = set(reference) | set(selected)
                changed = [letter for letter, (a, b) in enumerate(zip(planted["T"], witness["T"], strict=True))
                           if a != b]
                correct = 1027 - len(residuals)
                row.update(C1_correct=correct, hit=stats["evaluable"] and correct >= grading.MINIMUM,
                           wrong_pick=correct < grading.MINIMUM, C1_equivalence=dict(
                               exact_messages=9, both_legal=True, both_satisfy_copy_ties=True,
                               certified_residual_positions=residuals, unused_move_rows=[i for i in changed if i not in used],
                               used_move_rows_in_joint_equivalence=[i for i in changed if i in used],
                               reset_permutation_changed=planted["q"] != witness["q"]))
        rows[tag] = row
    hits = sum(row["hit"] for row in rows.values())
    wrong = sum(row["wrong_pick"] for row in rows.values())
    silent = sum(row.get("silent", False) for row in rows.values())
    status = "PASS" if hits >= 3 and not wrong and silent == 4 else "FAIL"
    if not practice:
        status = "DEVELOPMENT"
    assert pin(MANIFEST)["sha256"] == spec["draw_provenance_sha256"]
    assert pin(SEEDS)["sha256"] == read(OUT / "FREEZE_READY.json")["seeds_sha256"]
    return checkpoint(stage, status=status, reads=hits, wrong_picks=wrong, silent_shuffles=silent,
                      answers_opened_utc=opened, output_seal=pin(OUT / f"{stage}_SEAL.json"),
                      missing=list(missing), runs=rows, provenance=pin(MANIFEST), seeds_revealed_locally=True)


def stage1():
    end = start() + HARD - RESERVE
    check_time(end)
    published(PLAN, PINS, INPUTS, TIES, OUT / "STAGE0.json", OUT / "ISOLATED_SMOKE.json")
    assert read(OUT / "STAGE0.json")["status"] == "PASS"
    checked_pins()
    spec = read(INPUTS)
    check_solver_export(spec)
    for item in spec["solver_export"].values():
        verify(item)
    for entry in spec["labels"].values():
        for key in ("packet", "root", "prefix"):
            verify(entry[key])
    assert not list((SOLVER / "outputs").iterdir())
    checkpoint("STAGE1_START", status="RUNNING", end_awake_clock=end, input_manifest=pin(INPUTS),
               solver_working_directory=str(SOLVER), answer_files_in_export=0)
    selections = select("gate", PLANTS, spec["labels"], CAP, end)
    checkpoint("STAGE1_PLANTS", status="COMPLETE", runs={tag: selection[0] for tag, selection in selections.items()})
    missing = []
    for pair in (SHUFFLES[:2], SHUFFLES[2:]):
        if awake() + NULL_CAP + 10 >= end:
            missing.extend(pair)
            continue
        selections.update(select("gate", pair, spec["labels"], NULL_CAP, end))
    seal("STAGE1", selections, missing)
    publish([OUT / "STAGE1_PLANTS.json", OUT / "STAGE1_SEAL.json"],
            "Seal EYEGATE360 puzzle choices before opening answers")
    grade("STAGE1", selections, missing=missing)


def stage2():
    end = start() + HARD - RESERVE
    assert (OUT / "STAGE1.json").is_file()
    if awake() + 2 * LOWER_CAP + 180 >= end:
        checkpoint("STAGE2", status="DROPPED", reason="Measured awake limit", runs={})
        return
    check_time(end)
    checkpoint("STAGE2_START", status="RUNNING", end_awake_clock=end, order=PLANTS)
    spec = checked_pins()
    groups, ties, _ = selected_classes(geometry(), recipe())
    labels = {}
    for tag in PLANTS:
        lower = f"{tag}-300"
        case = load_case(files(tag)[0])
        truth = read(answer(tag))
        crib = known_mask(truth["plaintext"], LOWER)
        labels[lower] = label_info(crib, closure(crib, ties), groups)
        assert (labels[lower]["nominal"], labels[lower]["effective"], labels[lower]["known_classes"]) == (300, 302, 188)
        save_case(lower, replace(case, crib=crib), LOWER_CAP)
    timing = export_roots(labels, spec, end)
    lower_tags = tuple(labels)
    selected = {}
    for pair in (lower_tags[:2], lower_tags[2:]):
        selected.update(select("dev", pair, labels, LOWER_CAP, end))
    seal("STAGE2", selected)
    checkpoint("STAGE2_ROOTS", status="PASS", labels=labels, timings=timing)
    publish([OUT / "STAGE1.json", OUT / "STAGE2_ROOTS.json", OUT / "STAGE2_SEAL.json"],
            "Record EYEGATE360 grade and seal the opened 300-letter comparison")
    grade("STAGE2", selected, practice=False)


def cleanup():
    check_time(start() + HARD)
    retained = {SOLVER / "inputs", SOLVER / "certificates", VAULT, WORK / "sources"}
    removed = []
    for path in (WORK / "tmp", WORK / "cache", SOLVER / "outputs", WORK / "outputs", WORK / "archive",
                 WORK / "answers", WORK / "certificates", WORK / "formulas", WORK / "inputs"):
        if path.is_dir():
            removed.extend((str(item), item.stat().st_size) for item in path.rglob("*") if item.is_file())
            shutil.rmtree(path)
    for path in sorted((SOLVER / "inputs").glob("*.root.json.*")):
        removed.append((str(path), path.stat().st_size))
        path.unlink()
    for pattern in ("*.timing.json", "*.launch.json", "*.check.json"):
        for path in WORK.glob(pattern):
            removed.append((str(path), path.stat().st_size))
            path.unlink()
    kept = [pin(path) for folder in sorted(retained) for path in sorted(folder.rglob("*")) if path.is_file()]
    checkpoint("CLEANUP", status="DONE", retained=kept, retained_bytes=sum(row["bytes"] for row in kept),
               deleted_files=len(removed), deleted_bytes=sum(size for _, size in removed), tie_map=pin(TIES))


if __name__ == "__main__":
    action = sys.argv[1]
    configure()
    try:
        {"pins": pin_stage, "stage0": build_stage0, "stage1": stage1, "stage2": stage2, "cleanup": cleanup}[action]()
    except Exception as error:
        checkpoint(f"{action.upper()}_ERROR", status="ERROR", error=repr(error))
        raise
