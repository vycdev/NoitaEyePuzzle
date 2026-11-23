"""Freeze, run, and seal practice-only decisions before reading evaluator keys."""
from collections import Counter
from functools import partial
import os
from pathlib import Path
import signal
import subprocess
import sys

from ft1578_runtime import ROOT, awake, environment, pin, read, throw_interrupt, verify, write
from ws1709_run import (CLOSEOUT, LANE3, MULTI, OPEN, OUT, SELECTION, WORK, checkpoint,
                        choose, deadline, local, opened, proposal_jobs, selected,
                        start_stage, supervise)

OPEN_PLANTS = ("57-en-full", "57-fi-full")
OPEN_NULL = "57-en-shuffle"
FRESH_PLANTS = ("en0", "en1", "fi0", "fi1")
EXACT_ARCHIVE = ROOT / "results/exacthit57_1708_20261123/FREEZE.json"
FREEZE = OUT / "FREEZE.json"
RANKED_REVISION = "4bdafecc6"
EXACT_REVISION = "fe4a5b975"
MULTI_REVISION = "b26332929"
SOURCE_ROOT = ROOT / "scripts"
FILE_PREFIX = "ws1709_"


def own(tag, suffix):
    return WORK / "run" / f"{FILE_PREFIX}{tag}.{suffix}"


def git(*args, **options):
    return subprocess.run(["git", *map(str, args)], cwd=ROOT, check=True, **options)


def publish(paths, title):
    git("add", "--", *paths)
    subprocess.run([sys.executable, "-B", SOURCE_ROOT / "check_artifact_budget.py"],
                   cwd=ROOT, check=True)
    git("commit", "-m", title)
    for attempt in range(5):
        push = subprocess.run(["git", "push", "origin", "main"], cwd=ROOT)
        if push.returncode == 0:
            return git("rev-parse", "HEAD", capture_output=True, text=True).stdout.strip()
        if attempt < 4:
            git("pull", "--rebase", "origin", "main")
    raise RuntimeError("Could not publish after five rebased attempts")


def check_code():
    relative = [
        (RANKED_REVISION, [SOURCE_ROOT / "wt1694_solver.py"]),
        (EXACT_REVISION, [ROOT / p["path"] for p in read(EXACT_ARCHIVE)["frozen_dependencies"]
                          if p["path"].startswith("scripts/")] + [EXACT_ARCHIVE]),
        (MULTI_REVISION, [SOURCE_ROOT / f"ms1705_{part}.py"
                          for part in ("moves", "worker", "protocol")] + [SELECTION]),
    ]
    checked = {}
    for version, files in relative:
        for path in files:
            rel = path.relative_to(ROOT)
            archived = git("show", f"{version}:{rel}", capture_output=True).stdout
            assert path.read_bytes() == archived, (version, rel)
            checked[str(rel)] = pin(path)
    for spec in read(SELECTION)["native"].values():
        verify(spec)
    return checked


def margins(tag, proposal):
    # Same row1 versus row2 log-margin and integer scale as step 1704.
    import numpy as np
    from ch1704_inputs import MARGIN_SCALE

    with np.load(selected(tag).with_suffix(".npz"), allow_pickle=False) as data:
        weights = np.log(np.maximum(data["moves"], 1e-250))
    pos = np.arange(weights.shape[1])
    gaps = []
    for log, ranking in zip(weights, proposal["rankings"], strict=True):
        if len(ranking) == 1:
            gaps.append(0)
        else:
            gap = float(np.sum(log[pos, ranking[0]] - log[pos, ranking[1]]))
            gaps.append(round(max(0, gap) * MARGIN_SCALE))
    return gaps


def ranked_job(tag, case, budget):
    def args(began, cap):
        return ("ranked", *case, selected(tag), own(tag, "ranked.json"),
                began + cap - .35, os.getpid())

    return (f"ranked-{tag}", "ws1709_worker.py", args, budget)


def exact_job(tag, case, budget, *, opened_plant, schedule_budget=None):
    proposal = read(selected(tag))
    first, settings = own(tag, "first.json"), own(tag, "exact-settings.json")
    output, journal = own(tag, "exact.json"), own(tag, "exact.jsonl")
    write(first, dict(guess={k: proposal[k] for k in ("q", "T")}, margins=margins(tag, proposal)))
    config = read(EXACT_ARCHIVE)
    nominal = schedule_budget if schedule_budget is not None else budget
    schedule = config["schedules"]["main"] if opened_plant else [
        ["A", .88 * nominal], ["B", nominal]]
    write(settings, dict(config["settings"], schedule=schedule))
    journal.unlink(missing_ok=True)

    def args(began, cap):
        return ("exact", *case, first, settings, output, journal, began + cap - .35, os.getpid())

    return (f"exact-{tag}", "ws1709_worker.py", args, budget)


def root_verdict(packet, root):
    data = read(root)
    if data["status"] == "UNSAT" and not data["root_consistent"]:
        return dict(status="PROVED_KEYLESS", engine="root", inputs=list(map(pin, (packet, root))))
    assert data["status"] == "ROOT_COMPLETE" and data["root_consistent"]
    return None


def summarize(tag, engine, timing, case, nominal):
    from nj1606_common import replay
    from sc1409_replay_io import text_hash

    output = own(tag, f"{engine}.json")
    raw = read(output) or {}
    status = raw.get("status")
    caps = {"time", "stage_deadline"}
    valid = timing["returncode"] == 0 and timing["watchdog"] is None
    if not valid:
        status = ("TIME_CAP" if timing["watchdog"] in caps
                  else "MEMORY_CAP" if timing["watchdog"] == "memory" else "ERROR")
    if status in {"HARD_UNSAT", "UNSAT", "BASE_ROOT_UNSAT"}:
        status = "PROVED_KEYLESS"
    if status == "TIME_CAP" and timing["cap_awake_seconds"] < nominal - 1:
        status = "RUN_TIME_LIMIT"
    state = dict(status=status, engine=engine, timing=timing, budget_seconds=nominal,
                 snapshot=pin(output) if raw else None,
                 stage_shortened=timing["cap_awake_seconds"] < nominal - 1)
    for field in ("lower_bound", "sizes_tried", "build_seconds", "sat", "ranked_prefix_hits"):
        if field in raw:
            state[field] = raw[field]
    if engine == "exact":
        journal = own(tag, "exact.jsonl")
        if journal.exists():
            state["journal"] = pin(journal)
    if status == "CERTIFIED":
        key = raw["certificate"]
        state.update(physical=replay(read(case[0]), key, "L1249"),
                     text_sha256=text_hash(key["plaintext"]),
                     certificate_seconds=raw.get("certificate_seconds", raw.get("awake_seconds")))
    return state


def limits(tag, sealed):
    if tag == OPEN_NULL or tag.endswith("-shuffle"):
        return 600, 300
    return (1800, 600) if sealed else (3600, 2400)


def run_panel(cases, choices, end, *, sealed):
    label = "SEALED" if sealed else "OPENED"
    trials = {tag: [] for tag in cases}
    jobs, completed = [], {}
    proposed = {}
    schedule = FREEZE if sealed else SELECTION
    for tag, case in cases.items():
        verdict = root_verdict(*case)
        if verdict:
            completed[tag] = verdict
        elif choices.get(tag, {}).get("status") == "SELECTED":
            jobs.append(ranked_job(tag, case, limits(tag, sealed)[0]))
        else:
            proposed[tag] = 0
            jobs.extend(proposal_jobs(tag, *case, schedule=schedule))

    def next_jobs(name, timings):
        prefix, tag = name.split("-", 1)
        if prefix == "start":
            tag = tag.rsplit("-", 1)[0]
            proposed[tag] += 1
            if proposed[tag] < 16:
                return ()
            choice = choices[tag] = choose(tag, cases[tag][0], timings)
            checkpoint(f"{label}_SELECTION_PROGRESS", status="SEARCH_ANSWERS_UNOPENED",
                       choices=choices)
            if choice["status"] == "SELECTED":
                return (ranked_job(tag, cases[tag], limits(tag, sealed)[0]),)
            completed[tag] = dict(status="PROPOSAL_INCOMPLETE")
            return ()
        first, fallback = limits(tag, sealed)
        nominal = first if prefix == "ranked" else fallback
        result = summarize(tag, prefix, timings[name], cases[tag], nominal)
        trials[tag].append(result)
        checkpoint(f"{label}_SEARCH_PROGRESS", status="SEARCH_ANSWERS_UNOPENED", trials=trials)
        if prefix == "ranked" and result["status"] == "TIME_CAP" and awake() < end - 2:
            return (exact_job(tag, cases[tag], fallback, opened_plant=tag in OPEN_PLANTS),)
        completed[tag] = result
        return ()

    timings = supervise(jobs, end, label.lower(), after=next_jobs)
    for tag in cases:
        if tag in completed:
            continue
        for engine, nominal in zip(("ranked", "exact"), limits(tag, sealed), strict=True):
            name = f"{engine}-{tag}"
            if name in timings and all(t["engine"] != engine for t in trials[tag]):
                trials[tag].append(summarize(tag, engine, timings[name], cases[tag], nominal))
        if trials[tag]:
            last = trials[tag][-1]
            completed[tag] = (dict(last, status="RUN_TIME_LIMIT")
                              if last["engine"] == "ranked" and last["status"] == "TIME_CAP"
                              else last)
        else:
            completed[tag] = dict(status="NOT_RUN_TIME_LIMIT")
    return checkpoint(f"{label}_DECISIONS", status="SEALED_BEFORE_GRADING", cases={
        tag: dict(decision=completed[tag], trials=trials[tag], selection=choices.get(tag),
                  inputs=list(map(pin, case))) for tag, case in cases.items()},
        timing_count=len(timings), cpu_seconds=sum(t["cpu_seconds"] for t in timings.values()),
        peak_rss_bytes=max((t["peak_rss_bytes"] for t in timings.values()), default=0),
        peak_threads_per_worker=max((t["peak_sampled_threads"] for t in timings.values()), default=0))


def grade(decisions, answers):
    from nj1606_common import grade as independent_grade
    from ss1686_moves import used_rows

    result = {}
    for tag, row in decisions["cases"].items():
        final = row["decision"]
        if tag not in answers:
            result[tag] = dict(status=final["status"])
            continue
        packet = read(ROOT / verify(row["inputs"][0])["path"])
        truth = read(answers[tag])
        used = sorted(used_rows(packet) - dict(packet["moves"]).keys())

        def counts(key):
            return dict(names_right=sum(x == y for x, y in zip(key["q"], truth["q"], strict=True)),
                        names_total=packet["n"], used_rows_right=sum(key["T"][i] == truth["T"][i] for i in used),
                        used_rows_total=len(used), rows_right=sum(
                            x == y for x, y in zip(key["T"], truth["T"], strict=True)),
                        rows_total=len(truth["T"]))

        result[tag] = dict(status=final["status"])
        if row["selection"] and row["selection"]["status"] == "SELECTED":
            result[tag]["proposal"] = counts(read(ROOT / verify(row["selection"]["proposal"])["path"]))
        if final["status"] == "CERTIFIED":
            key = read(ROOT / verify(final["snapshot"])["path"])["certificate"]
            grade = independent_grade(packet, truth, key, "L1249")
            result[tag].update(certificate=counts(key), certificate_seconds=final["certificate_seconds"],
                               **{k: grade[k] for k in ("correct", "total", "hidden",
                                                       "ciphertext_equivalent", "text_sha256")})
            assert grade["correct"] == 1027 and grade["hidden"] == 0
    return result


def stage0_finish():
    from ws1709_generate import make_shuffle

    fi = read(selected("57-fi-full").with_suffix(".decision.json"))
    assert fi and fi["status"] == "SELECTED"
    en = read(OUT / "ENGLISH_REPLAY.json")
    truth = {tag: OPEN / "evaluator" / f"{tag}.json" for tag in OPEN_PLANTS}
    # The replay selection receipt is written before the control opens a key.
    checkpoint("OPENED_PLANT_SELECTION", status="SELECTED_BEFORE_KNOWN_KEY_CONTROLS",
               choices={"57-en-full": en, "57-fi-full": fi})
    jobs = [("build-root", "ws1709_worker.py", ("build",), 120)]
    for tag in OPEN_PLANTS:
        jobs.append((f"known-{tag}", "ws1709_worker.py",
                     ("known", *opened(tag), truth[tag], own(tag, "known.json")), 60))
    packet, root = local(OPEN_NULL)
    evidence = make_shuffle(read(opened("57-en-full")[0]), 17090195, packet)

    def after(name, timings):
        if name != "build-root" or timings[name]["returncode"] != 0:
            return ()
        return (("root-open-shuffle", "ws1709_worker.py", ("root", packet, root), 100),)

    end = min(deadline() - CLOSEOUT, read(OUT / "STAGE0_START.json")["stage_deadline_awake"])
    timings = supervise(jobs, end, "stage0_checks", after=after)
    assert len(timings) == 4 and all(m["returncode"] == 0 and not m["watchdog"] for m in timings.values()), timings
    checkpoint("STAGE0", status="PASS", code=check_code(), selection=pin(OUT / "OPENED_PLANT_SELECTION.json"),
               known={tag: read(own(tag, "known.json")) for tag in OPEN_PLANTS},
               open_shuffle=dict(evidence, files=list(map(pin, (packet, root)))),
               native=pin(WORK / "assets/ws1709_root.dylib"), timings=timings,
               longjob=pin(OUT / "longjob1578/EXCERPT.json"))


def stage1():
    end = start_stage(1, cap=4200)
    assert read(OUT / "STAGE0.json")["status"] == "PASS" and end
    choices = read(OUT / "OPENED_PLANT_SELECTION.json")["choices"]
    cases = {tag: opened(tag) for tag in OPEN_PLANTS} | {OPEN_NULL: local(OPEN_NULL)}
    result = run_panel(cases, choices, end - 30, sealed=False)
    answers = {tag: OPEN / "evaluator" / f"{tag}.json" for tag in OPEN_PLANTS}
    grades = grade(result, answers)
    status = {tag: row["status"] for tag, row in grades.items()}
    passed = all(status[tag] == "CERTIFIED" for tag in OPEN_PLANTS) and status[OPEN_NULL] in {
        "PROVED_KEYLESS", "PROVED_ABOVE_BOUND", "TIME_CAP"}
    checkpoint("STAGE1", status="PASS" if passed else "DID_NOT_PASS", grades=grades,
               decisions=pin(OUT / "OPENED_DECISIONS.json"))
    return passed


def resume_opened_shuffle():
    import shutil

    end = start_stage(1, cap=4200)
    prior = OUT / "OPENED_DECISIONS.json"
    decisions = read(prior)
    row = decisions["cases"][OPEN_NULL]
    assert row["decision"]["status"] == "ERROR" and row["trials"][0]["status"] == "TIME_CAP"
    saved = OUT / "OPENED_DECISIONS_BEFORE_FALLBACK_RETRY.json"
    shutil.copyfile(prior, saved)
    journal = own(OPEN_NULL, "exact.jsonl")
    shutil.copyfile(journal, own(OPEN_NULL, "exact-before-retry.jsonl"))
    budget = 300 - row["decision"]["timing"]["awake_seconds"]
    assert end and budget > 0
    retry = exact_job(OPEN_NULL, local(OPEN_NULL), budget, opened_plant=False, schedule_budget=300)
    checkpoint("OPENED_FALLBACK_RETRY", status="RETRY_SAME_PROPOSAL_AND_REMAINING_BUDGET",
               original_decisions=pin(saved), original_journal=pin(own(OPEN_NULL, "exact-before-retry.jsonl")),
               issue="Compact suffix tried to route an empty alphabet after the formula had added an empty clause.",
               repair="The wrapper stops that impossible formula build at the existing empty clause.",
               remaining_fallback_seconds=budget)
    timings = supervise([retry], end - 30, "open-null-retry")
    timing = timings[retry[0]]
    result = summarize(OPEN_NULL, "exact", timing, local(OPEN_NULL), budget)
    row["trials"].append(result)
    row["decision"] = result
    metadata = {key: decisions[key] for key in ("cases", "timing_count", "cpu_seconds",
                                                "peak_rss_bytes", "peak_threads_per_worker")}
    metadata["timing_count"] += 1
    metadata["cpu_seconds"] += timing["cpu_seconds"]
    metadata["peak_rss_bytes"] = max(metadata["peak_rss_bytes"], timing["peak_rss_bytes"])
    metadata["peak_threads_per_worker"] = max(
        metadata["peak_threads_per_worker"], timing["peak_sampled_threads"])
    decisions = checkpoint("OPENED_DECISIONS", status="SEALED_BEFORE_GRADING", **metadata)
    answers = {tag: OPEN / "evaluator" / f"{tag}.json" for tag in OPEN_PLANTS}
    grades = grade(decisions, answers)
    passed = all(grades[tag]["status"] == "CERTIFIED" for tag in OPEN_PLANTS) and result["status"] in {
        "PROVED_KEYLESS", "PROVED_ABOVE_BOUND", "TIME_CAP"}
    checkpoint("STAGE1", status="PASS" if passed else "DID_NOT_PASS", grades=grades,
               decisions=pin(prior), retry=pin(OUT / "OPENED_FALLBACK_RETRY.json"))
    return passed


def stage2():
    from ws1709_generate import CUTS, GEOMETRY, prepare_sources
    from importlib.metadata import version
    import pysolvers

    assert read(OUT / "STAGE1.json")["status"] == "PASS"
    if not start_stage(2):
        return None
    code = check_code()
    code.update({str(p.relative_to(ROOT)): pin(p) for p in sorted(SOURCE_ROOT.glob("ws1709_*.py"))})
    sources = prepare_sources()
    checkpoint("FREEZE", status="FROZEN_BEFORE_FRESH_PLANTS", code=code,
               starts=read(SELECTION)["starts"], selection=(
                   "Require all 16 starts, then maximize actual supplied-position replay, "
                   "minimize joint loss, and take the earliest schedule index."),
               proposals=dict(cap_each=210, identical_packet_cache=False),
               opens=pin(OUT / "OPENED_DECISIONS.json"), ranker=read(SELECTION)["native"]["rank.dylib"],
               native=pin(WORK / "assets/ws1709_root.dylib"),
               solver=dict(primary=RANKED_REVISION, fallback=EXACT_REVISION, variant="compact",
                           use_fallback_after="primary time cap", settings=read(EXACT_ARCHIVE)["settings"],
                           exact_order="A for 88% of allowed fallback, then B",
                           adapter="Stop building a contradictory formula after an empty emission clause."),
               limits=dict(plant_ranked=1800, plant_fallback=600, shuffle_ranked=600, shuffle_fallback=300,
                           workers=2, threads_per_worker=1, child_rss_bytes=5 << 30),
               runtime=dict(python=sys.version.split()[0], native_sat=pin(Path(pysolvers.__file__)),
                            packages={p: version(p) for p in ("numpy", "scipy", "python-sat")}),
               framing=dict(cards=57, messages=9, letters=1027, floor_readers=True, rules="L1249",
                            shuffle_cuts=CUTS, geometry=pin(GEOMETRY)),
               public_sources=sources, key_seed="Independent 64-bit system entropy held in evaluator only",
               case_order=[*FRESH_PLANTS, *(tag + "-shuffle" for tag in FRESH_PLANTS)],
               acceptance=("At least three legal exact replays of all nine messages, zero shuffle witnesses. "
                           "Only an unrestricted proof is recorded as proved keyless. A cap or a "
                           "six-row-bound proof leaves global keylessness unresolved."),
               evaluation="Input hashes pushed before solving; decisions pushed before evaluator access.")
    paths = [FREEZE, OUT / "STAGE2_START.json", OUT / "STAGE0.json", OUT / "STAGE1.json",
             OUT / "START.json", OUT / "OPENED_DECISIONS.json", OUT / "OPENED_PLANT_SELECTION.json",
             OUT / "STAGE1_ADAPTER_RETRY.json", OUT / "OPENED_FALLBACK_RETRY.json",
             OUT / "OPENED_DECISIONS_BEFORE_FALLBACK_RETRY.json", OUT / "longjob1578", WORK / ".gitignore",
             *sorted(SOURCE_ROOT.glob("ws1709_*.py"))]
    revision = publish(paths, "Freeze the 57-card English and Finnish practice panel")
    checkpoint("STAGE2", status="PUSHED_BEFORE_FRESH_PLANTS", freeze_commit=revision, freeze=pin(FREEZE))
    return revision


def stage3():
    from ws1709_generate import answer_path

    revision = read(OUT / "STAGE2.json")["freeze_commit"]
    end = start_stage(3)
    if not end:
        return
    assert git("show", f"{revision}:{FREEZE.relative_to(ROOT)}", capture_output=True).stdout == FREEZE.read_bytes()
    # The evaluator is a separate child and returns commitments, never keys.
    output = OUT / "SEALED_INPUTS.json"
    assert not output.exists()
    timings = supervise([("generate", "ws1709_generate.py", (revision, output), 240)],
                        end, "generation")
    assert timings.get("generate", {}).get("returncode") == 0, timings
    generated = read(output)
    input_commit = publish([output, OUT / "STAGE3_START.json"], "Pin four sealed 57-card practice cases")
    checkpoint("SEALED_INPUT_PUSH", status="PUSHED_BEFORE_SOLVING", commit=input_commit,
               freeze_commit=revision)
    if deadline() - awake() < 6000:
        checkpoint("STAGE3", status="PACKETS_ONLY_TIME_LIMIT", needed_awake_seconds=6000,
                   input_commit=input_commit, generation_timing=timings["generate"])
        return
    cases = {tag: local(tag) for tag in read(FREEZE)["case_order"]}
    for tag, case in cases.items():
        for field, path in zip(("packet", "root"), case, strict=True):
            verify(generated["inputs"][tag][field], path)
    result = run_panel(cases, {}, end - 90, sealed=True)
    decision_commit = publish([OUT / "SEALED_DECISIONS.json"],
                              "Seal 57-card practice decisions before grading")
    answers = {tag: answer_path(tag) for tag in FRESH_PLANTS}
    for tag, path in answers.items():
        verify(generated["evaluator_commitments"][tag], path)
    grades = grade(result, answers)
    controls = Counter(grades[tag + "-shuffle"]["status"] for tag in FRESH_PLANTS)
    certs = sum(grades[tag]["status"] == "CERTIFIED" for tag in FRESH_PLANTS)
    completed_controls = {"CERTIFIED", "PROVED_KEYLESS", "TIME_CAP", "PROVED_ABOVE_BOUND"}
    ran_all = set(controls).issubset(completed_controls) and all(
        grades[tag]["status"] in completed_controls for tag in FRESH_PLANTS)
    passes = certs >= 3 and not controls["CERTIFIED"] and ran_all
    checkpoint("STAGE3", status="PASS" if passes else "DID_NOT_PASS" if ran_all else "INCOMPLETE",
               certificates=certs, controls=dict(controls), grades=grades,
               input_commit=input_commit, decision_commit=decision_commit,
               generation_timing=timings["generate"], decisions=pin(OUT / "SEALED_DECISIONS.json"))


def stage4():
    end = start_stage(4, minimum=1800)
    if end is None:
        checkpoint("STAGE4", status="NOT_RUN_TIME_LIMIT", needed_awake_seconds=1800)
        return
    path = LANE3 / "generated/dt1568/inputs"
    cases = {tag: (path / f"{tag}.json", path / f"{tag}.root.json")
             for tag in ("83-fi-full", "83-en-full")}
    ladder = read(ROOT / "results/decktext83_1568_20261121/STAGE0.json")
    stamps = {}
    for tag, files in cases.items():
        if not all(p.is_file() for p in files):
            stamps[tag] = dict(status="MISSING_INPUTS", inputs=list(map(str, files)))
    cases = {tag: files for tag, files in cases.items() if tag not in stamps}
    for tag, files in cases.items():
        archive = ladder["plants"][tag.removesuffix("-full")]["modes"]["full"]["files"]
        for field, file in zip(("packet", "root"), files, strict=True):
            verify(archive[field], file)
    # Finnish starts first. Process the English and Finnish schedules without loading any evaluator.
    jobs = [job for tag, files in cases.items() for job in proposal_jobs(tag, *files)]
    timings = supervise(jobs, end - 45, "report83")
    for tag, files in cases.items():
        keyed_pin = LANE3 / f"generated/ft1578/pins/{tag.removesuffix('-full')}.json"
        stamps[tag] = dict(choose(tag, files[0], timings), inputs=list(map(pin, files)),
                           archived_known_key_receipt=pin(keyed_pin) if keyed_pin.is_file() else None)
    checkpoint("STAGE4", status="REPORT_ONLY", cases=stamps, timings=timings)


def main():
    environment(WORK / "tmp")
    signal.signal(signal.SIGTERM, throw_interrupt)
    commands = dict(stage0=stage0_finish, stage1=stage1, retry_opened_shuffle=resume_opened_shuffle, stage2=stage2,
                    stage3=stage3, stage4=stage4)
    commands[sys.argv[1]]()


if __name__ == "__main__":
    main()
