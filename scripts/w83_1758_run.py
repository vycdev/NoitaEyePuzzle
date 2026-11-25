"""Run the opened width ladder, then commit only the widest eligible seal."""
from collections import deque
from pathlib import Path
import json
import os
import secrets
import subprocess
import sys
import time
from urllib.request import urlopen

import w83_1758_runtime as runtime
from w83_1758_common import WIDTHS, answer_path, create, files, grade, predicate_checks, replay
from w83_1758_runtime import (ASSETS, GIB, OUT, ROOT, WORK, Worker, begin, checkpoint,
                              free_disk, owned_workers, pin, read, remaining, setup, write)

FROZEN = ROOT / "results/sealed83_1716_20261124/FREEZE.json"
GUARD_SOURCE = ROOT / "scripts/sh1723_footprint.c"
SCHEDULE = ROOT / "results/multistart43_1705_20261123/FREEZE.json"
REPAIR = ROOT / "results/exacthit57_1708_20261123/FREEZE.json"
START_CAP = 210
EXACT_CAP = 1200
SEARCH_CAP = 1800
BOOKS = {
    "en": (482, "The Woodlanders", "The-Woodlanders_482/master/482.txt"),
    "fi": (41416, "Aikansa lapsipuoli", "Aikansa-lapsipuoli_41416/master/41416-8.txt"),
}
SEALED_BOOKS = {
    "en0": (79023, "The Master Hope", None),
    "en1": (355, "The Parasite", "The-Parasite_355/master/355.txt"),
    "fi0": (26141, "Iltapuhteeksi 1", "Iltapuhteeksi-1Kokoelma-pieni-kertomuksia_26141/master/26141-8.txt"),
    "fi1": (79898, "Jumalten ja ihmisten suosikit", None),
}


def git(*args):
    return subprocess.check_output(["git", *args], cwd=ROOT)


def publish(message, paths):
    subprocess.run(["git", "add", "--", *map(str, paths)], cwd=ROOT, check=True)
    subprocess.run([sys.executable, "-B", "scripts/check_artifact_budget.py"], cwd=ROOT, check=True)
    subprocess.run(["git", "commit", "-m", message], cwd=ROOT, check=True)
    while remaining() > 40:
        if subprocess.run(["git", "push", "origin", "main"], cwd=ROOT).returncode == 0:
            return git("rev-parse", "HEAD").decode().strip()
        subprocess.run(["git", "pull", "--rebase", "origin", "main"], cwd=ROOT, check=True)
    raise TimeoutError("Could not publish inside the awake limit")


def solver_file(tag, kind):
    return WORK / "solve" / f"{tag}.{kind}"


def frozen_pins():
    from ft1578_runtime import verify
    from sd1716_run import verify_freeze

    free_disk()
    settings = verify_freeze("9a573a639")
    assert git("show", f"6ceee4c52:{GUARD_SOURCE.relative_to(ROOT)}") == GUARD_SOURCE.read_bytes()
    assert list(range(16)) == settings["proposal"]["start_order"]
    assert START_CAP == settings["proposal"]["cap_awake_seconds"]
    assert settings["search"]["order"] == ["exact", "ranked"]
    for spec in (*settings["calibration"], *(s["source"] for s in settings["sources"].values())):
        verify(spec)
    specs = [*settings["code"].values(), *settings["assets"], *settings["calibration"],
             settings["geometry"], settings["schedule"], settings["repair"],
             *(s["source"] for s in settings["sources"].values())]
    return dict(commit="9a573a639", freeze=pin(FROZEN), verified_references=len(specs),
                verified_paths=len({row["path"] for row in specs}), hard_guard=pin(GUARD_SOURCE),
                generator=[pin(ROOT / "scripts" / name) for name in
                           ("ws1262_common.py", "wd1259_model.py", "rw1264_common.py", "nh1266_width.py")])


def worker(tag, args, cpu, **options):
    outcome = Worker(tag, args, cpu, **options).wait()
    if outcome["status"] == "ERROR":
        raise RuntimeError(f"{tag}: {(ROOT / outcome['log']['path']).read_text()[-3500:]}")
    return outcome


def export_root(tag, width):
    timing = worker(f"{tag}-root", ("root", width, *files(tag)), 110)
    assert timing["status"] == "FINISHED", timing
    state = read(files(tag)[1])
    assert state["root_complete"]
    return dict(root=pin(files(tag)[1]), root_status=state["status"], worker=timing)


def stage0():
    from w83_1758_build import build

    begin("STAGE0")
    frozen = frozen_pins()
    assets = build()
    probe = worker("footprint-probe", ("probe",), 10, limit=64 << 20)
    assert probe["status"] == "FOOTPRINT_CAP" and probe["footprint_confirmed"], probe
    checks = predicate_checks()
    source = ROOT / read(FROZEN)["sources"]["hidden-en"]["source"]["path"]
    controls = {}
    for width in WIDTHS:
        tag = f"smoke-w{width}"
        made = create(tag, width, source, 1758001000 + width, 1758000000 + width)
        exported = export_root(tag, width)
        ranking = solver_file(tag, "ranking.json")
        rank_time = worker(f"{tag}-rank-test", ("ranking_test", width, ranking), 120)
        assert rank_time["status"] == "FINISHED", rank_time
        output = solver_file(tag, "known.json")
        smoke = worker(f"{tag}-known", ("known", width, *files(tag), answer_path(tag), output), 150)
        assert smoke["status"] == "FINISHED" and read(output)["status"] == "PASS", smoke
        controls[tag] = dict(**made, exported=exported, known=read(output), known_worker=smoke,
                             rank_oracle=read(ranking), rank_oracle_worker=rank_time)
    checkpoint("STAGE0", status="PASS", freeze=frozen, build=assets, small_footprint_probe=probe,
               rows=checks, controls=controls)


def source_of(book):
    from sd1716_packets import source_info

    number, title, mirror = book
    path = WORK / "sources" / f"pg{number}.txt"
    candidates = [f"https://www.gutenberg.org/cache/epub/{number}/pg{number}.txt",
                  f"https://www.gutenberg.org/ebooks/{number}.txt.utf-8",
                  f"https://www.gutenberg.org/files/{number}/{number}-0.txt"]
    if mirror:
        candidates.insert(0, "https://raw.githubusercontent.com/GITenberg/" + mirror)
    digits = str(number)
    mirror_base = "https://gutenberg.pglaf.org/" + "/".join([*digits[:-1], digits])
    candidates.extend(f"{mirror_base}/{number}{suffix}.txt" for suffix in ("-0", "-8", ""))
    provenance = path.with_suffix(".json")
    if path.exists() and not provenance.exists():
        # This is the already downloaded ordered mirror intake for the pilot.
        assert number == 482 and mirror
        write(provenance, dict(url=candidates[0]))
    if not path.exists():
        errors = []
        for url in candidates:
            try:
                with urlopen(url, timeout=15) as response:
                    path.write_bytes(response.read())
                source_info(path)
            except (OSError, ValueError) as error:
                errors.append(f"{url} {error}")
                path.unlink(missing_ok=True)
            else:
                write(provenance, dict(url=url))
                break
        else:
            raise OSError("No public plain-text copy available: " + " | ".join(errors))
    return dict(id=number, title=title, catalogue=f"https://www.gutenberg.org/ebooks/{number}",
                **read(provenance), **source_info(path)[1])


def draw_opened(width, lang):
    tag = f"w{width}-{lang}"
    source = source_of(BOOKS[lang])
    text_seed = 1758002000 + 100*width + 50*(lang == "fi")
    key_seed = 1758010000 + 100*width + (lang == "fi")
    record = create(tag, width, ROOT / source["source"]["path"], text_seed, key_seed)
    checkpoint(f"INPUT_{tag}", status="OPENED_PLANT_DRAWN", **record, **export_root(tag, width),
               source=source, text_seed_start=text_seed, key_seed=key_seed)
    return tag


def draw_shuffle(width, plant_tag, lang="en", seed=None):
    from unittest.mock import patch
    from wt1713_worker import shuffle_case

    tag = f"{plant_tag}-shuffle"
    evidence = solver_file(tag, "construction.json")
    seed = 1758020000 + 100*width + (lang == "fi") if seed is None else seed

    def widened(packet, root):
        # The matching code checks geometry first. Export under the same width
        # as the associated plant once the packet has been written.
        assert (packet, root) == files(tag)

    with patch("ws1709_worker.export_root", widened):
        shuffle_case(*files(plant_tag), *files(tag), evidence, seed=seed)
    return tag, dict(packet=pin(files(tag)[0]), construction=read(evidence), **export_root(tag, width))


def proposals(tag, width):
    prepared = deque(range(16))
    outcomes = {}
    with owned_workers() as running:
        while prepared or running:
            while prepared and len(running) < 2 and remaining() > runtime.RESERVE:
                index = prepared.popleft()
                running[index] = launch_start(tag, width, index)
            for index, child in list(running.items()):
                timing = child.poll()
                if timing is not None:
                    outcomes[index] = timing
                    del running[index]
                    print(f"{tag} start {index:02d} {timing['status']} {timing['cpu_seconds']:.2f} CPU s",
                          flush=True)
            if running:
                time.sleep(.2)
            elif remaining() <= runtime.RESERVE:
                break
    return select_proposals(tag, outcomes)


def launch_start(tag, width, index):
    stem = f"{tag}-start{index:02d}"
    path = solver_file(stem, "json")
    return Worker(stem, ("proposal", width, *files(tag), SCHEDULE, path, index),
                  START_CAP, awake_cap=START_CAP)


def select_proposals(tag, outcomes):
    from shutil import copyfile
    from ss1686_moves import prefix_hits

    document = read(files(tag)[0])
    scores = []
    for index, timing in sorted(outcomes.items()):
        if timing["status"] != "FINISHED":
            continue
        path = solver_file(f"{tag}-start{index:02d}", "json")
        guess = read(path)
        hits = prefix_hits(document, guess)
        assert hits == guess["prefix_hits"]
        scores.append(dict(index=index, hits=hits, loss=guess["stats"]["best_surrogate_loss"],
                           proposal=pin(path)))
    status = "SELECTED" if len(scores) == 16 else "PROPOSAL_INCOMPLETE"
    result = dict(status=status, starts=outcomes, scores=scores, completed=len(scores),
                  cpu_seconds=sum(row["cpu_seconds"] for row in outcomes.values()))
    if scores:
        best = min(scores, key=lambda row: (-row["hits"], row["loss"], row["index"]))
        src = ROOT / best["proposal"]["path"]
        selected = solver_file(tag, "selected.json")
        copyfile(src, selected)
        copyfile(src.with_suffix(".npz"), selected.with_suffix(".npz"))
        result.update(best=best, selection=pin(selected), weights=pin(selected.with_suffix(".npz")))
    checkpoint(f"PROPOSAL_{tag}", **result)
    if any(row["status"] == "ERROR" for row in outcomes.values()):
        errors = [row["log"]["path"] for row in outcomes.values() if row["status"] == "ERROR"]
        raise RuntimeError(f"Proposal worker error: {errors}")
    return result


def launch_engine(tag, width, engine, cap):
    from wt1713_worker import margins

    packet, root = files(tag)
    chosen = solver_file(tag, "selected.json")
    output = solver_file(tag, engine + ".json")
    if engine == "exact":
        guess = read(chosen)
        first, config, journal = [solver_file(tag, suffix)
                                  for suffix in ("first.json", "config.json", "cores.jsonl")]
        write(first, dict(guess={k: guess[k] for k in ("q", "T")}, margins=margins(chosen, guess)))
        write(config, dict(read(REPAIR)["settings"], schedule=[["A", .88 * cap], ["B", cap]]))
        args = engine, width, packet, root, first, config, output, journal, cap
    else:
        args = engine, width, packet, root, chosen, output, cap
    return Worker(f"{tag}-{engine}", args, cap)


def engine_verdict(tag, width, engine, timing):
    if timing["status"] == "ERROR":
        raise RuntimeError(f"{tag}-{engine}: {(ROOT / timing['log']['path']).read_text()[-3500:]}")
    packet, _ = files(tag)
    output = solver_file(tag, engine + ".json")
    raw = read(output) or {}
    status = raw.get("status") if timing["status"] == "FINISHED" else timing["status"]
    if status in {"HARD_UNSAT", "UNSAT", "BASE_ROOT_UNSAT"}:
        status = "PROVED_KEYLESS"
    metrics = {key: raw[key] for key in ("lower_bound", "build_seconds", "sat", "rounds",
                                        "sizes_tried", "known_cores", "final_cores",
                                        "certificate_seconds", "certificate_branch", "counts") if key in raw}
    verdict = dict(engine=engine, status=status, worker=timing, **metrics)
    if raw.get("status") == "CERTIFIED":
        key = raw["certificate"]
        physical = replay(read(packet), key, width)
        destination = solver_file(tag, "witness.json")
        write(destination, key)
        verdict.update(status="CERTIFIED", witness=pin(destination), roundtrip=physical)
    checkpoint(f"SEARCH_{tag}-{engine}", **verdict)
    return verdict


def run_engine(tag, width, engine, cap):
    return engine_verdict(tag, width, engine, launch_engine(tag, width, engine, cap).wait())


def oracle(tag, width, selection, trials, answer):
    from w83_1758_sat import activate
    from rr1702_solver import pull_rows, reset_witness, used_rows
    from wt1694_solver import stock

    case = stock.load_case(files(tag)[0])
    used = used_rows(case)
    if not selection.get("selection"):
        return dict(used_rows=len(used), status="NO_COMPLETED_PROPOSAL")
    chosen = read(ROOT / selection["selection"]["path"])
    missed = {x for x in used if chosen["T"][x] != answer["T"][x]}
    names = sum(a != b for a, b in zip(chosen["q"], answer["q"], strict=True))
    stored = [x for x in used if answer["T"][x] in chosen["rankings"][x]]
    union = set()
    for entry in selection["scores"]:
        rankings = read(ROOT / entry["proposal"]["path"])["rankings"]
        union.update(x for x in used if answer["T"][x] in rankings[x])
    journal = solver_file(tag, "cores.jsonl")
    events = [json.loads(line) for line in journal.read_text().splitlines()] if journal.exists() else []
    branches = [set(event["released"]) for event in events if event.get("arm") == "A" and "released" in event]
    probed = set().union(*branches) & missed
    bound = read(REPAIR)["settings"]["size_bound"]
    bounded_probes = sorted({e["bound"] for e in events if e.get("arm") == "B" and "bound" in e})
    exact = next((row for row in trials if row["engine"] == "exact"), None)
    ranked = next((row for row in trials if row["engine"] == "ranked"), None)
    ruled = None
    if ranked and ranked.get("rounds"):
        final = ranked["rounds"][-1]
        cutoffs = final["m_before"]
        pinned = set(final["pins_before"])
        ruled = []
        for x in used:
            cutoff = cutoffs.get(str(x))
            if ((x in pinned and x in missed) or
                    (cutoff is not None and answer["T"][x] not in chosen["rankings"][x][:cutoff])):
                ruled.append(x)
    fixed = chosen["T"].copy()
    for x in missed:
        fixed[x] = answer["T"][x]
    with activate(width):
        reset_key = reset_witness(case, fixed, pull_rows(case, fixed))
    assert reset_key is not None
    replay(read(files(tag)[0]), reset_key, width)
    return dict(used_rows=len(used), wrong_used_rows=len(missed), wrong_used_letters=sorted(missed),
                wrong_reset_names=names, reset_names=83, selected_stores_planted=len(stored),
                any_start_stores_planted=len(union), repair_radius=bound,
                exact_distance_reachable=len(missed) <= bound,
                wrong_rows_in_any_released_branch=len(probed),
                max_wrong_rows_released_together=max((len(x & missed) for x in branches), default=0),
                exact_selector_branches=len(branches), bounded_sat_radii_completed=bounded_probes,
                exact_lower_bound=exact.get("lower_bound") if exact else None,
                planted_rows_ruled_out_at_final_ranked_round=ruled,
                planted_used_rows_with_reset_inferred=True)


def run_case(tag, width, *, shuffle=False, opened=True):
    begin(f"CASE_{tag}")
    selection = proposals(tag, width)
    trials = []
    if selection["status"] == "SELECTED" and remaining() > runtime.RESERVE:
        trials.append(run_engine(tag, width, "exact", EXACT_CAP))
        exact = trials[0]
        continue_search = exact["status"] not in {"CERTIFIED", "PROVED_KEYLESS"}
        if continue_search and remaining() > runtime.RESERVE:
            cap = min(SEARCH_CAP, max(1, SEARCH_CAP - exact["worker"]["cpu_seconds"]))
            trials.append(run_engine(tag, width, "ranked", cap))
    return finish_case(tag, width, selection, trials, shuffle=shuffle, opened=opened)


def finish_case(tag, width, selection, trials, *, shuffle=False, opened=True):
    grade_row = None
    final = next((row for row in trials if row["status"] in {"CERTIFIED", "PROVED_KEYLESS"}),
                 trials[-1] if trials else dict(status=selection["status"]))
    decision = dict(status=final["status"], width=width, shuffle=shuffle,
                    proposal_hits=selection.get("best", {}).get("hits"),
                    proposal_cpu=selection["cpu_seconds"], repair_and_ranked_cpu=sum(
                        row["worker"]["cpu_seconds"] for row in trials),
                    phases=[{k: row[k] for k in ("engine", "status", "worker")} for row in trials],
                    witness=final.get("witness"), decision_locked_before_oracle=True)
    checkpoint(f"DECISION_{tag}", **decision)
    if opened and not shuffle:
        answer = read(answer_path(tag))
        if decision["witness"]:
            grade_row = grade(read(files(tag)[0]), read(ROOT / decision["witness"]["path"]), answer, width)
        diagnostics = oracle(tag, width, selection, trials, answer)
        checkpoint(f"GRADE_{tag}", status="PASS" if grade_row and grade_row["qualifies"] else "MISS",
                   grade=grade_row, oracle=diagnostics)
    return decision, grade_row


def pair_case(tag, width):
    """Yield one owned child at a time so both languages can make progress."""
    begin(f"CASE_{tag}")
    outcomes = {}
    for index in range(16):
        result = yield launch_start(tag, width, index)
        outcomes[index] = result
        print(f"{tag} start {index:02d} {result['status']} {result['cpu_seconds']:.2f} CPU s", flush=True)
        if result["status"] == "STAGE_TIME_LIMIT" or remaining() <= runtime.RESERVE:
            break
    selection = select_proposals(tag, outcomes)
    trials = []
    if selection["status"] == "SELECTED" and remaining() > runtime.RESERVE:
        result = yield launch_engine(tag, width, "exact", EXACT_CAP)
        exact = engine_verdict(tag, width, "exact", result)
        trials.append(exact)
        if remaining() > runtime.RESERVE and exact["status"] not in {"CERTIFIED", "PROVED_KEYLESS"}:
            cap = min(SEARCH_CAP, max(1, SEARCH_CAP - exact["worker"]["cpu_seconds"]))
            result = yield launch_engine(tag, width, "ranked", cap)
            trials.append(engine_verdict(tag, width, "ranked", result))
    return finish_case(tag, width, selection, trials)


def paired_width(width):
    tags = [draw_opened(width, lang) for lang in ("en", "fi")]
    plans = {tag: pair_case(tag, width) for tag in tags}
    cases, qualified = {}, 0
    with owned_workers() as running:
        for tag, plan in plans.items():
            running[tag] = next(plan)
        while running:
            for tag, child in list(running.items()):
                timing = child.poll()
                if timing is None:
                    continue
                try:
                    running[tag] = plans[tag].send(timing)
                except StopIteration as done:
                    del running[tag]
                    decision, result = done.value
                    cases[tag] = decision
                    qualified += bool(result and result["qualifies"])
            if running:
                time.sleep(.2)
    control_good = False
    shuffle_ran = qualified == 2 and remaining() > runtime.RESERVE
    if shuffle_ran:
        tag, construction = draw_shuffle(width, tags[0])
        checkpoint(f"INPUT_{tag}", status="MATCHED_SHUFFLE", **construction)
        cases[tag], _ = run_case(tag, width, shuffle=True)
        control_good = cases[tag]["status"] in {"PROVED_KEYLESS", "TIME_CAP", "CPU_CAP", "FOOTPRINT_CAP"}
    return dict(width=width, cases=cases, plants_tried=len(cases) - int(shuffle_ran), reads=qualified,
                shuffle_without_key=control_good, passed=qualified == 2 and control_good)


def opened_width(width, *, pilot=False):
    cases, qualified, control_good = {}, [], False
    for lang in ("en", "fi"):
        tag = draw_opened(width, lang)
        decision, result = run_case(tag, width)
        cases[tag] = decision
        qualified.append(bool(result and result["qualifies"]))
        if pilot and not qualified[0]:
            break
    if len(qualified) == 2 and all(qualified):
        tag, construction = draw_shuffle(width, f"w{width}-en")
        checkpoint(f"INPUT_{tag}", status="MATCHED_SHUFFLE", **construction)
        cases[tag], _ = run_case(tag, width, shuffle=True)
        control_good = cases[tag]["status"] in {"PROVED_KEYLESS", "TIME_CAP", "CPU_CAP", "FOOTPRINT_CAP"}
    return dict(width=width, cases=cases, plants_tried=len(qualified), reads=sum(qualified),
                shuffle_without_key=control_good, passed=len(qualified) == 2 and all(qualified) and control_good)


def seal(width):
    from ft1578_runtime import verify
    from ws1709_generate import CUTS

    begin("STAGE3")
    sources = {tag: source_of(book) for tag, book in SEALED_BOOKS.items()}
    assert len({spec["normalized_sha256"] for spec in sources.values()}) == 4
    assert {spec["id"] for spec in sources.values()}.isdisjoint(x[0] for x in BOOKS.values())
    upstream = read(FROZEN)
    assert {spec["normalized_sha256"] for spec in sources.values()}.isdisjoint(
        item["normalized_sha256"] for item in upstream["sources"].values())
    tracked = sorted((ROOT / "scripts").glob("w83_1758_*"))
    freeze = checkpoint("FREEZE", status="FROZEN_BEFORE_DRAW", width=width, sources=sources,
                        baseline=pin(FROZEN), code=list(map(pin, tracked)), data_geometry=upstream["geometry"],
                        start_schedule=pin(SCHEDULE), exact_settings=pin(REPAIR),
                        assets=read(OUT / "STAGE0.json")["build"]["products"],
                        full_letters=1027, cards=83, reader="floor(83*x/27)", starts=list(range(16)),
                        start_awake_cap=START_CAP, exact_cpu_cap=EXACT_CAP,
                        exact_arm_a_share=.88, combined_cpu_cap=SEARCH_CAP,
                        workers=2, pre_exec_footprint_bytes=5*GIB, launch_disk_floor_bytes=6*GIB,
                        proposal_selection="All 16 starts required. Maximize physical supplied replay, "
                                           "then minimize surrogate loss, then use the lowest start index.",
                        shuffle_supplied_letters=899, shuffle_cuts=CUTS, shuffle_tags=["en0", "fi0"],
                        shuffle_construction="Frozen 1716 count-preserving and no-double shuffle with 185 "
                                             "protected positions. Use the paired English and Finnish first plants.",
                        seal_before_grading="Pin all six solver decisions before reading the evaluator files.",
                        pass_rule="3/4 plants at 1007/1027 or higher with certified residual equivalence, "
                                  "exact nine-message re-encryption, and both matched shuffles without a key",
                        seeds="Independent 64-bit key seeds; text seeds start 1758030000 + 100*index; "
                              "shuffle seeds 1758040000 + index")
    revision = publish(f"Freeze the 83-card W{width} whole-text practice protocol",
                       [*tracked, WORK / ".gitignore", OUT / "FREEZE.json"])
    assert git("show", f"{revision}:{(OUT / 'FREEZE.json').relative_to(ROOT)}") == (OUT / "FREEZE.json").read_bytes()
    git("merge-base", "--is-ancestor", revision, "origin/main")
    commitments = {}
    for index, (label, spec) in enumerate(sources.items()):
        if remaining() <= 240:
            raise TimeoutError("The awake closeout reserve was reached during packet construction")
        tag = f"sealed-w{width}-{label}"
        record = create(tag, width, ROOT / verify(spec["source"])["path"],
                        1758030000 + 100*index, secrets.randbits(64))
        commitments[tag] = dict(**record, **export_root(tag, width))
        if label in freeze["shuffle_tags"]:
            shuffle, record = draw_shuffle(width, tag, label[:2], seed=1758040000+index)
            commitments[shuffle] = record
    compact = checkpoint("SEALED_INPUTS", status="SEALED_NO_SEARCH", protocol_commit=revision,
                         protocol=pin(OUT / "FREEZE.json"), width=width, packets=commitments)
    sealed = publish(f"Commit six sealed W{width} whole-text practice packets", [OUT / "SEALED_INPUTS.json"])
    checkpoint("STAGE3", status="SEALED_NO_SEARCH", width=width, packets=len(compact["packets"]),
               protocol_commit=revision, commitment_commit=sealed)


def ladder():
    begin("STAGE1")
    result = opened_width(4, pilot=True)
    checkpoint("STAGE1", status="PASS" if result["passed"] else "STOP", **result)
    if not result["passed"]:
        return
    climb()


def climb():
    assert read(OUT / "STAGE1.json")["passed"]
    begin("STAGE2")
    closeout = runtime.RESERVE
    runtime.RESERVE = 480
    try:
        wide = paired_width(8)
        rungs = [wide]
        if not wide["passed"] and remaining() > runtime.RESERVE + 120:
            checkpoint("STAGE2_W8", status="COMPLETE", **wide)
            rungs.append(paired_width(6))
    finally:
        runtime.RESERVE = closeout
    widest = max([4, *(row["width"] for row in rungs if row["passed"])])
    checkpoint("STAGE2", status="TIME_LIMIT" if remaining() <= 480 else "COMPLETE",
               widths=rungs, widest=widest, seal_and_closeout_reserve_seconds=480)
    if remaining() > 240:
        seal(widest)


def main():
    from ft1578_runtime import interruptible

    setup()
    interruptible()
    action = sys.argv[1] if len(sys.argv) > 1 else "run"
    if action == "run":
        stage0()
        ladder()
    elif action == "case":
        _, _, tag, width = sys.argv
        run_case(tag, int(width), shuffle=tag.endswith("-shuffle"), opened=False)
    else:
        globals()[action]()


if __name__ == "__main__":
    main()
