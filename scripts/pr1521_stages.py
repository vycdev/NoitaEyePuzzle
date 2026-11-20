"""Seal and grade the opened practice pool trials."""
import pr1521_run as run
from pr1521_run import CAP, CASES, MINIMUM, NULL, OUT, WORK, checked, committed, distance, pin, read, runtime


def run_views(phase, views, entries, aliases=None, deadline=None):
    aliases = aliases or {}
    folder = WORK / phase.lower()
    folder.mkdir(exist_ok=True)
    decision_path = OUT / f"{phase}_DECISIONS.json"
    if decision_path.is_file():
        sealed = read(decision_path)
        solves = read(checked(sealed["pools"]))["cases"]
    else:
        specs = {label: run.pin_inputs(label, view, entries[label], folder)
                 for label, view in views.items() if label not in aliases}
        for target, source in aliases.items():
            specs[target] = specs[source] if source in specs else read(OUT / "PILOT_EN1_INPUTS.json")["cases"][source]
        runtime.checkpoint(phase + "_INPUTS", status="SEALED", cases=specs, reused=aliases)
        solves = run.pin_search({label: spec for label, spec in specs.items() if label not in aliases},
                                folder, deadline)
        for target, source in aliases.items():
            solves[target] = solves[source] if source in solves else read(OUT / "PILOT_EN1_POOLS.json")["cases"][source]
        runtime.checkpoint(phase + "_POOLS", status="SEALED", cases=solves)
        sealed = None
    selected = {label: run.select_view(view, solves[label], folder / f"{label}_pick",
                                     recorded=sealed["cases"][label] if sealed else None)
                for label, view in views.items()}
    decisions = {label: item[0] for label, item in selected.items()}
    if sealed is None:
        runtime.checkpoint(phase + "_DECISIONS", status="SEALED", cases=decisions,
                           pools=pin(OUT / f"{phase}_POOLS.json"))
    else:
        assert decisions == sealed["cases"]
    extras = ()
    scripts = ()
    if phase == "PILOT_EN1":
        extras = ("START", "STAGE0_START", "STAGE0_PATH_RETRY", "STAGE0_TOY_RETRY",
                  "STAGE0", "STAGE1_START", "PILOT_SEAL_RETRY")
        extras = tuple(name for name in extras if (OUT / f"{name}.json").is_file())
        scripts = ("pr1521_run.py", "pr1521_checks.py", "pr1521_stages.py")
    elif phase == "FRESH":
        extras = ("FRESH_RUN_START", "FRESH_ROOTS", *(f"FRESH_SEARCH_{tag.upper()}" for tag in CASES))
    rev = run.publish((*extras, *(phase + suffix for suffix in ("_INPUTS", "_POOLS", "_DECISIONS"))),
                      f"Seal step 1521 {phase.lower()} practice pools and picks", scripts)
    committed(decision_path, rev)
    checked(read(decision_path)["pools"])
    return solves, selected, rev


def pilot():
    assert read(OUT / "STAGE0.json")["status"] == "PASS"
    start_path = OUT / "STAGE1_START.json"
    if start_path.is_file():
        deadline = read(OUT / "START.json")["start_awake"] + read(start_path)["awake_seconds"] + 45 * 60
        assert run.awake() < deadline
    else:
        deadline = run.stage("STAGE1", 45 * 60)
    _, entries, seals = run.archived_inputs()
    rows, commits = {}, {}
    for label in ("en1", "en0"):
        phase = "PILOT_" + label.upper()
        view = run.load_view(entries[label], seals[label]["engines"])
        solves, selected, revision = run_views(phase, {label: view}, {label: entries[label]}, deadline=deadline)
        # The plants are previously opened. The pilot still records its choices
        # before this scoring process reconstructs the references.
        answer = run.archived_answers()[label]
        rows[label] = run.grade_view(view, solves[label], *selected[label], answer)
        commits[label] = revision
        runtime.checkpoint(phase, status="PASS" if rows[label]["qualifies"] else "FAIL",
                           grade=rows[label], output_commit=revision)
        if label == "en1" and rows[label]["qualifies"] and rows[label]["evaluable"]:
            break
    passed = rows["en1"]["qualifies"] and rows["en1"]["evaluable"]
    runtime.checkpoint("STAGE1", status="PASS" if passed else "STOP",
                       cases=rows, output_commits=commits,
                       continuation="EN1 C1-pick required at 1007 correct with exact nine-message replay")


def develop():
    pilot_receipt = read(OUT / "STAGE1.json")
    assert pilot_receipt["status"] == "PASS"
    deadline = run.stage("STAGE2", 3 * CAP + 600)
    _, entries, seals = run.archived_inputs()
    originals = {label: run.load_view(entries[label], seals[label]["engines"]) for label in CASES}
    answers = run.archived_answers()
    views = dict(originals)
    control_entries = dict(entries)
    removed, reused = {}, {"en1": "en1"}
    for label, answer in answers.items():
        view = originals[label]
        reference = run.replay(answer["packet"], answer["key"])
        key = label + "_removed"
        views[key], removed[key] = {}, {}
        control_entries[key] = entries[label]
        for layout, (template, arms, stats) in view.items():
            filtered = tuple([row for row in arm if distance(row["flat"], reference) > 1027 - MINIMUM]
                             for arm in arms)
            removed[key][layout] = [len(a) - len(b) for a, b in zip(arms, filtered, strict=True)]
            views[key][layout] = (template, filtered, stats)
        if not any(n for counts in removed[key].values() for n in counts):
            reused[key] = label

    # Reuse the sealed EN1 pilot. An unchanged truth-removed view has the
    # identical inputs and frozen output as its original.
    solves, selected, revision = run_views("DEV", views, control_entries, reused, deadline)
    rows = {label: run.grade_view(views[label], solves[label], *item,
                                 answers.get(label.removesuffix("_removed")))
            for label, item in selected.items()}
    pilot_pick = pilot_receipt["cases"]["en1"]["pick"]
    dev_pick = rows["en1"]["pick"]
    assert (dev_pick["text_sha256"], dev_pick["correct"]) == (pilot_pick["text_sha256"], pilot_pick["correct"])
    successes = sum(rows[label]["qualifies"] for label in answers)
    wrong = sum(row["wrong_pick"] for row in rows.values())
    complete = all(row["evaluable"] for row in rows.values())
    shuffle = rows[NULL]["evaluable"] and not rows[NULL]["pick"] and rows[NULL]["readable"] == 0
    holds = all(rows[label]["qualifies"] for label in ("fi0", "fi1"))
    passed = complete and successes >= 3 and not wrong and shuffle and holds
    runtime.checkpoint("STAGE2", status="PASS" if passed else ("FAIL" if complete else "INCOMPLETE"),
                       passes=successes, finnish_picks_retained=holds, wrong_picks=wrong,
                       shuffle_silent=shuffle, filtered_counts=removed, cases=rows, output_commit=revision)
