"""Repeat the opened replay and run the two-worker DECKCLAUSE ladder."""
import sys

from dc1483_grade import filenames
from dc1483_inputs import (
    OLD_CLAUSE, OLD_LADDER, PANEL, answer_path, build_root, check_pinned_sources, check_root,
    ladder_case, opened_replay, packet_path, root_job, root_path,
)
from dc1483_watch import GIB, Job, OUT, PYTHON, WORK, checkpoint, initialize_clock, setup, solo, supervise
from sc1409_replay_io import pin, read, verify

BUDGET = 1200
TEXT_LIMIT = 400
PILOT = ("en1", "fi0")
ENGINE = "scripts/dc1483_engine.py"
CHECKS = "scripts/dc1483_checks.py"
GRADER = "scripts/dc1483_grade.py"


def batch(jobs):
    def lane(job):
        return (yield job)

    return supervise(**{job.name: lane(job) for job in jobs})


def solve_job(label, packet=None, root=None):
    packet = packet or packet_path(label)
    root = root or root_path(label)
    output = filenames(label)[0]
    return Job(label, BUDGET, lambda began: [PYTHON, "-B", ENGINE, packet, root, output,
                                             began + BUDGET - 0.8, TEXT_LIMIT, began])


def checks_job(label, mode, cap, *args):
    return Job(label, cap, lambda _: [PYTHON, "-B", CHECKS, mode, WORK / "outputs" / f"{label}.json", *args])


def grading_job(label, *paths):
    return Job("grade_" + label, 150, lambda _: [PYTHON, "-B", GRADER, label, *paths])


def grade_files(labels):
    return {label: read(WORK / "outputs" / f"{label}.grade.json") for label in labels}


def grade_29():
    job = grading_job("29_replay", WORK / "inputs/29-replay.json", answer_path("29-en0"))
    timing = solo(job)
    assert timing["watchdog"] is None
    return grade_files(["29_replay"])["29_replay"]


def stage0_preflight():
    pins = check_pinned_sources()
    opened, packet = opened_replay()
    checkpoint("STAGE0_START", status="RUNNING", opened_29=opened, solver_packet=packet)
    checkpoint("PINS", status="VERIFIED", **pins)
    for n in (31, 33):
        for name in ("en0", "en1"):
            ladder_case(n, name)


def stage0_runs():
    packet = WORK / "inputs/29-replay.json"
    root = root_path("29-en0")
    replay = solve_job("29_replay", packet, root)
    formula = checks_job("formula", "hash", 300, packet, root)

    def replay_lane():
        return (yield replay)

    def check_lane():
        jobs = [formula, checks_job("toy", "toys", 480, packet)]
        for n in (31, 33):
            jobs.append(checks_job(f"known{n}", "known", 180,
                                   packet_path(f"opened{n}_en0"), answer_path(f"opened{n}_en0"),
                                   answer_path(f"opened{n}_en1")))
        for job in jobs:
            timing = yield job
            assert timing["watchdog"] is None

    supervise(replay=replay_lane(), checks=check_lane())


def finish_stage0():
    if not (OUT / "PINS.json").exists():
        checkpoint("PINS", status="VERIFIED", **check_pinned_sources())
    archived = read(OLD_CLAUSE / "STAGE3.json")["cases"]["en0_lean"]
    replay = grade_29()
    assert replay["C1"]["correct"] == 1027 and replay["C1"]["exact_messages"] == 9
    assert replay["initial_cnf"] == archived["initial_cnf"]
    assert replay["final_cnf"] == archived["current_cnf"]
    formula = read(WORK / "outputs/formula.json")
    assert all(formula["pinned"]["initial"][field] == count
               for field, count in replay["initial_cnf"].items())
    assert formula["pinned"] == formula["general"]
    known = [read(WORK / "outputs" / f"known{n}.json") for n in (31, 33)]
    assert all(row["truth"] == "SAT" and row["wrong_legal_row"] == "UNSAT" and
               row["reencrypted_messages"] == 9 for row in known)
    toy = read(WORK / "outputs/toy.json")
    assert len(toy["cases"]) == 24 and {row["n"] for row in toy["cases"]} == {7, 9}
    return checkpoint("STAGE0", status="PASS", replay=replay, archive_initial_cnf=archived["initial_cnf"],
                      archive_final_cnf=archived["current_cnf"], formula=formula, toys=toy, known_keys=known,
                      final_cnf_equals_archive=replay["final_cnf"] == archived["current_cnf"],
                      checks_timing={label: read(WORK / "outputs" / f"{label}.timing.json")
                                     for label in ("formula", "toy", "known31", "known33")})


def frontier_pair(name):
    fields = ("status", "distinct_texts", "eligible_distinct", "certified_completions", "C1",
              "best_retained_correct", "first_certificate_seconds", "nodes_per_second",
              "planted_branch", "budget")
    from_published = {}
    for arm in ("F1", "F2"):
        path = OLD_LADDER / f"CASE_ladder_31_{arm}_{name}.json"
        if path.exists():
            receipt = read(path)
            from_published[arm] = {field: receipt[field] for field in fields} | {
                "peak_rss_bytes": receipt["timing"]["peak_rss_bytes"], "receipt": str(path),
            }
    return from_published


def prepare_roots(labels):
    result = {}
    for start in range(0, len(labels), 2):
        group = labels[start:start+2]
        children = batch([root_job(label) for label in group])
        for label in group:
            timing = children[f"root_{label}"]
            assert timing["watchdog"] is None
            result[label] = dict(check_root(label), timing=timing)
    return result


def solve_groups(labels):
    for start in range(0, len(labels), 2):
        group = labels[start:start+2]
        batch([solve_job(label) for label in group])


def grade_groups(labels):
    for start in range(0, len(labels), 2):
        batch([grading_job(label) for label in labels[start:start+2]])
    return grade_files(labels)


def practice():
    assert read(OUT / "STAGE0.json")["status"] == "PASS"
    checkpoint("STAGE1_START", status="RUNNING", deck=31, pilot=list(PILOT),
               seconds_per_case=BUDGET, text_limit=TEXT_LIMIT, workers=2)
    if not (OUT / "ROOT_BUILD.json").exists():
        checkpoint("ROOT_BUILD", status="VERIFIED", **build_root())
    else:
        verify(read(OUT / "ROOT_BUILD.json")["binary"])
    inputs = {name: ladder_case(31, name) for name in (*PANEL, "null")}
    labels = {name: f"opened31_{name}" for name in inputs}
    paired = {name: frontier_pair(name) for name in inputs}
    pilot_labels = [labels[name] for name in PILOT]
    roots = prepare_roots(pilot_labels)
    checkpoint("STAGE1_PILOT_INPUTS", status="READY", packets=inputs, pilot_roots=roots, frontier=paired)
    solve_groups(pilot_labels)
    pilot = grade_groups(pilot_labels)
    cases = {name: dict(clause=pilot[labels[name]], frontier=paired[name]) for name in PILOT}
    loaded = all(row["initial_cnf"] and 0 < (row["initial_peak_rss_bytes"] or 0) < 4*GIB
                 for row in pilot.values())
    same_wall = loaded and all(not row["certificates"] for row in pilot.values())
    checkpoint("STAGE1_PILOT", status="STOP_SAME_WALL" if same_wall else "CONTINUE",
               pilot=list(PILOT), cases=cases, both_loaded_under_memory_cap=loaded)
    if same_wall:
        return checkpoint("STAGE1", status="STOP_SAME_WALL", pass_98=0, scored_plants=2,
                          cases=cases, unrun=[name for name in inputs if name not in PILOT],
                          unrun_frontier={name: paired[name] for name in inputs if name not in PILOT})
    rest = [name for name in inputs if name not in PILOT]
    remainder = [labels[name] for name in rest]
    roots = prepare_roots(remainder)
    checkpoint("STAGE1_PANEL_INPUTS", status="READY", roots=roots)
    solve_groups(remainder)
    grades = grade_groups(remainder)
    cases.update({name: dict(clause=grades[labels[name]], frontier=paired[name]) for name in rest})
    passes = sum(cases[name]["clause"]["pass_98"] for name in PANEL)
    silent = cases["null"]["clause"]["null_clean"]
    return checkpoint("STAGE1", status="PASS" if passes >= 3 and silent else "FAIL", pass_98=passes,
                      scored_plants=4, null_clean=silent, cases=cases)


if __name__ == "__main__":
    setup()
    action, = sys.argv[1:]
    if action == "all0":
        initialize_clock()
        stage0_preflight()
        stage0_runs()
        finish_stage0()
    elif action in ("finish0", "finish0-practice"):
        try:
            finish_stage0()
        except Exception as error:
            checkpoint("STAGE0", status="FAIL", error=str(error), error_type=type(error).__name__)
            raise
        if action == "finish0-practice":
            practice()
    else:
        assert action == "practice"
        practice()
