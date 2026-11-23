"""Run the frozen proposal repair and 1691 finishers on synthetic prefixes."""

from nj1606_common import replay
from px1695_packets import LABELS, build, select_sources
from px1695_preflight import OPENED
from px1695_prefix import key_only, native, prefix_problem
from px1695_runtime import (OUT, ROOT, RUNS, STOCK, TMP, awake, boundary, checkpoint, committed,
                            hard_end, pin, read, seal, setup, verify, write)
from ss1686_moves import load_ranks, used_rows
from ss1691_run import (ARM_43, call_arm, first_grade, prepare_proposal, proposal_ranks,
                        qualifies, readings)

PANEL_LABELS = LABELS[1:]
PANEL = tuple(f"43-{label}-960" for label in PANEL_LABELS)
MIN_PANEL_SECONDS = 80 * 60
PACKET_RESERVE = 480
FROZEN = OUT / "FREEZE.json"


def authorization():
    assert committed(FROZEN)
    for spec in read(FROZEN)["dependencies"]:
        verify(spec)
    verify(read(OUT / "STAGE0.json")["freeze_1691"])
    assert "split" in read(STOCK)


def checked_paths(receipt, tag):
    return tuple(ROOT / verify(receipt["inputs"][tag][field])["path"] for field in ("packet", "root"))


def make_proposal(path, directory, end, *, random=False):
    directory.mkdir(exist_ok=True)
    proposal_timing = {}
    started = awake()
    original = prepare_proposal(path, end-10, directory, proposal_timing, random=random)
    problem = prefix_problem(read(path))
    proposal = read(original)
    repaired, timing, payload, native_output = native(problem, proposal, directory, "repair", end)
    target = directory / "repaired.json"
    write(target, proposal | key_only(repaired) | dict(prefix_hits=repaired["final"][1]))
    return dict(original=pin(original), repaired=pin(target), native=pin(native_output), payload=pin(payload),
                repair={k: v for k, v in repaired.items() if k not in ("q", "T")},
                timings=proposal_timing | {"repair": timing}, end_to_end_seconds=awake()-started), problem


def finish_case(tag, path, root, info, end, *, same_prefix=False):
    directory = RUNS / tag
    directory.mkdir(exist_ok=True)
    proposal = ROOT / verify(info["repaired"])["path"]
    started = awake()
    attempts = {}
    selected = None
    for index, (arm, width, maximum) in enumerate(ARM_43):
        name = f"{arm}{width}"
        left = end - awake()
        # Preserve both attempts if the run-wide hard deadline forces shorter ceilings.
        cap = min(maximum, max(0, left - 1) / (len(ARM_43) - index))
        if cap < 5:
            row = dict(status="NOT_RUN_TIME_LIMIT")
        else:
            row = call_arm(path, root, proposal, arm, width, cap, directory)
            row["requested_cap_awake_seconds"] = cap
        attempts[name] = row
        if not selected and row["status"] == "REPLAY":
            selected = name
        write(directory / "decision.json", dict(status="RUNNING", attempts=attempts, selected=selected))
    states = {arm["status"] for arm in attempts.values()}
    status = "REPLAY" if selected else ("ERROR" if "ERROR" in states else
             ("TIME_CAP" if states & {"TIME_CAP", "NOT_RUN_TIME_LIMIT"} else "RESTRICTED_EXHAUSTED"))
    row = dict(tag=tag, status=status, attempts=attempts, selected=selected, proposal=info,
               shared_identical_prefix=same_prefix, finish_elapsed=awake()-started,
               first_replay_finish_phase_seconds=None)
    if selected:
        prior_arms = list(attempts.values())[:list(attempts).index(selected)]
        row["first_replay_finish_phase_seconds"] = (
            sum(a.get("timing", {}).get("awake_seconds", 0) for a in prior_arms)
            + attempts[selected]["first_replay_seconds"])
        row["first_replay_with_proposal_seconds"] = (
            info["end_to_end_seconds"] + row["first_replay_finish_phase_seconds"])
    write(directory / "decision.json", row)
    print(tag, status, round(row["finish_elapsed"], 2), flush=True)
    return row


def pair(receipt, tag, end):
    path, root = checked_paths(receipt, tag)
    # One prefix computation is shared because both inputs are byte-identical after cropping.
    null_tag = tag + "-shuffle"
    null, null_root = checked_paths(receipt, null_tag)
    info, problem = make_proposal(path, RUNS / tag, end - 360)
    assert prefix_problem(read(null)) == problem
    plant = finish_case(tag, path, root, info, end - 180)
    write(TMP / "last-plant.json", plant)
    shuffle = finish_case(null_tag, null, null_root, info, end, same_prefix=True)
    return {tag: plant, null_tag: shuffle}


def silent_at_budget(decision):
    finished = {"RESTRICTED_EXHAUSTED", "BASE_ROOT_UNSAT"}
    arms = decision["attempts"]
    return len(arms) == len(ARM_43) and all(
        row["status"] in finished or (
            row["status"] == "TIME_CAP" and row.get("requested_cap_awake_seconds") == maximum
        )
        for arm, width, maximum in ARM_43
        for row in (arms[f"{arm}{width}"],)
    )


def opened_grades(rows, receipt):
    grades = {}
    for tag, row in rows.items():
        original = OPENED[1] if tag.endswith("-random") else tag
        path, _ = checked_paths(receipt, original)
        if tag.endswith("-shuffle"):
            distinct = readings(row, path)
            grades[tag] = dict(silent=silent_at_budget(row), replays=len(distinct), distinct_readings=distinct)
            continue
        truth = read(ROOT / verify(receipt["answers"][original])["path"])
        distinct = readings(row, path, truth)
        primary = first_grade(row, distinct)
        grades[tag] = dict(first=primary, qualifies=qualifies(primary), distinct_readings=distinct)
        if tag.endswith("-random"):
            continue
        directory = RUNS / tag
        baseline = proposal_ranks(path, ROOT / row["proposal"]["original"]["path"], truth, directory, hard_end()-25)
        ranks = load_ranks(directory / "opened-ranks.txt")
        key = read(ROOT / row["proposal"]["repaired"]["path"])
        exercised = used_rows(read(path))
        wrong = {str(j): ranks[j]["true_rank"] for j, move in enumerate(key["T"]) if move != truth["T"][j]}
        grades[tag]["smoother_ranks"] = baseline
        grades[tag]["repaired_ranks"] = dict(
            wrong_rows=wrong, wrong_used_rows={j: rank for j, rank in wrong.items() if int(j) in exercised},
            wrong_pins={str(j): wrong[str(j)] for j in key["frequent"][:8] if str(j) in wrong},
            reset_names_correct=sum(x == y for x, y in zip(key["q"], truth["q"], strict=True)))
    return grades


def pilot():
    authorization()
    assert read(OUT / "STAGE1.json")["status"] == "PASS"
    end = boundary("STAGE2") - PACKET_RESERVE
    receipt = read(OUT / "STAGE0.json")
    rows = {}
    for index, tag in enumerate(OPENED):
        # Keep enough time to start each remaining pipeline, while allowing full arm caps.
        reserve = 960 * (len(OPENED) - 1 - index) + 900
        rows.update(pair(receipt, tag, end - reserve))
        write(TMP / "opened-progress.json", rows)
    random_tag = "43-en-random"
    path, root = checked_paths(receipt, OPENED[1])
    info, _ = make_proposal(path, RUNS / random_tag, end - 185, random=True)
    rows[random_tag] = finish_case(random_tag, path, root, info, end)
    write(TMP / "opened-progress.json", rows)
    grades = opened_grades(rows, receipt)
    good = sum(grades[tag]["qualifies"] for tag in OPENED)
    silent = sum(grades[tag + "-shuffle"]["silent"] for tag in OPENED)
    shuffles_with_replay = sum(bool(grades[tag + "-shuffle"]["replays"]) for tag in OPENED)
    passed = good == len(OPENED) and silent == len(OPENED)
    checkpoint("STAGE2", status="PASS" if passed else "DID_NOT_PASS",
               qualifying_plants=good, silent_shuffles=silent, shuffles_with_replay=shuffles_with_replay,
               cases=rows, grades=grades)


def prepare_panel():
    authorization()
    end = boundary("STAGE3_PREPARE")
    source, manifest = OUT / "SEALED43_SOURCES.json", OUT / "SEALED43_INPUTS.json"
    if not source.exists():
        select_sources(PANEL_LABELS, source)
    if not manifest.exists():
        build(43, source, manifest, end, matched=True)
    prepared = read(manifest)
    assert len(prepared["inputs"]) == 8 and len(prepared["answer_commitments"]) == 4
    sample = read(OUT / "STAGE2.json")
    start = read(OUT / "STAGE3_PREPARE_START.json")
    eligible = sample["status"] == "PASS" and start["remaining_awake_seconds"] >= MIN_PANEL_SECONDS
    write(OUT / "STAGE3_ELIGIBILITY.json", dict(opened_gate=sample["status"], eligible=eligible,
                                               remaining_at_stage_start=start["remaining_awake_seconds"]))
    seal([OUT / "STAGE1_DIAGNOSTIC_START.json", OUT / "STAGE1.json", OUT / "STAGE2_START.json",
          OUT / "STAGE2.json", OUT / "STAGE3_PREPARE_START.json", OUT / "STAGE3_ELIGIBILITY.json",
          source, manifest], "Seal four 43-card plants and four matched shuffle inputs")
    checkpoint("STAGE3_PREPARE", status="SEALED", eligible_for_search=eligible,
               inputs_commit=committed(manifest), packets=8, answers_opened_by_search=0)


def search_panel():
    authorization()
    assert read(OUT / "STAGE3_ELIGIBILITY.json")["eligible"]
    end = boundary("STAGE3_SEARCH") - 90
    manifest, decisions = (OUT / f"SEALED43_{suffix}.json" for suffix in ("INPUTS", "DECISIONS"))
    revision = committed(manifest)
    receipt = read(manifest)
    rows = {}
    for index, tag in enumerate(PANEL):
        share = (end - awake()) / (len(PANEL) - index)
        rows.update(pair(receipt, tag, min(end, awake() + share)))
        write(TMP / "panel-progress.json", rows)
    write(decisions, dict(status="SEALED_BEFORE_ANSWERS", input_commit=revision, cases=rows))
    seal([OUT / "STAGE3_SEARCH_START.json", decisions], "Commit blind 43-card decisions before grading")
    decision_commit = committed(decisions)
    grades = {}
    for tag, row in read(decisions)["cases"].items():
        path, _ = checked_paths(receipt, tag)
        if tag.endswith("-shuffle"):
            distinct = readings(row, path)
            grades[tag] = dict(silent=silent_at_budget(row), replays=len(distinct), distinct_readings=distinct)
            continue
        truth = read(ROOT / verify(receipt["answer_commitments"][tag])["path"])
        replay(read(path), truth, "L1249")
        distinct = readings(row, path, truth)
        primary = first_grade(row, distinct)
        grades[tag] = dict(first=primary, qualifies=qualifies(primary), distinct_readings=distinct)
    correct = sum(grades[tag]["qualifies"] for tag in PANEL)
    silent = sum(grades[tag + "-shuffle"]["silent"] for tag in PANEL)
    passed = correct >= 3 and silent == 4
    checkpoint("STAGE3", status="PASS" if passed else "DID_NOT_PASS", grades=grades,
               qualifying_plants=correct, silent_shuffles=silent, decision_commit=decision_commit)


if __name__ == "__main__":
    import sys

    setup()
    mode, = sys.argv[1:]
    if mode == "pilot":
        pilot()
    elif mode == "panel":
        prepare_panel()
        if read(OUT / "STAGE3_ELIGIBILITY.json")["eligible"]:
            search_panel()
        else:
            checkpoint("STAGE3", status="SEALED_ONLY", input_commit=committed(OUT / "SEALED43_INPUTS.json"),
                       reason="Opened gate failed or fewer than 80 minutes remained at Stage 3 entry")
    else:
        raise SystemExit("Use pilot or panel")
