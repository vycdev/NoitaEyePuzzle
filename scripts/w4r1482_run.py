"""Bounded development controller for opened synthetic W4 puzzles."""
from pathlib import Path
import subprocess
import sys

from cl1466_engine import load_case
from lr1434_score import Model, select
from pf1451_pool import score_config
from sc1409_replay_io import pin, read, verify, write
from w4c1471_grade import replay, w4_physical
from w4l1473_moves import RUNGS, move_type
from w4r1482_watch import GIB, OUT, PYTHON, WORK, Job, checkpoint, remaining, setup, supervise

REV = "bf6a0a175"
OLD = Path("results/w4english_1476_20261119")
LADDER = Path("results/w4ladder_1473_20261119")
ENGINE = "scripts/w4l1473_engine.py"
ENGLISH = ("A_en", "C_en", "new_en_C1", "new_en_C2", "new_en_A")
CASES = (*ENGLISH, "C_fi")
BUDGET, LIMIT = 1200, 400


def start_stage(number, reserve=180):
    if remaining() <= reserve:
        raise TimeoutError(f"Insufficient awake time before Stage {number}")
    checkpoint(f"STAGE{number}_START", status="STARTED")


def manifest(folder):
    return {row["path"]: row for row in read(folder / "BULK_MANIFEST.json")["files"]}


def verified_path(spec, expected):
    assert spec["path"] == str(expected), (spec, expected)
    return Path(verify(spec)["path"])


def inputs(include_answers=False):
    earlier = read(LADDER / "DEV_INPUTS.json")["cases"]
    later = read(OLD / "DEV_INPUTS.json")
    archived = manifest(OLD)
    cases = {}
    for name in CASES:
        new = name.startswith("new_")
        spec = later["new_plants"][name] if new else earlier[name]
        prefix = Path("generated/w4e1476" if new else "generated/w4l1473")
        files = dict(
            packet=verified_path(spec["packet"], prefix / "inputs" / f"{name}.json"),
            C=verified_path(later["roots"][name], f"generated/w4e1476/inputs/{name}_C.root.json"),
        )
        if name == "A_en":
            path = "generated/w4e1476/inputs/A_en_A.root.json"
            files["A"] = verified_path(archived[path], path)
        if include_answers:
            files["answer"] = verified_path(spec["answer"], prefix / "answers" / f"{name}.json")
        cases[name] = files
    return cases


def verified_record(case, record, rung):
    replay(case, record, w4_physical)
    assert all(move_type(row) in RUNGS[rung] for row in record["witness"]["T"])


def records(path):
    return read(path)["certificates"]


def matching(truth, candidate):
    return sum(a == b for left, right in zip(truth, candidate, strict=True)
               for a, b in zip(left, right, strict=True))


def diff_runs(truth, candidate):
    runs = []
    for pos, (left, right) in enumerate(zip(truth, candidate, strict=True), 1):
        if left != right:
            if runs and runs[-1][1] == pos - 1:
                runs[-1][1] = pos
            else:
                runs.append([pos, pos])
    return runs


def score_comparison(case, truth, record):
    model = Model(case)
    other = record["witness"]["plaintext"]
    rows = []
    for hidden, left, right in zip(model.hidden, truth, other, strict=True):
        scores = {}
        for label, order in (("S5", 5), ("old4", 4)):
            left_terms, right_terms = model.terms(left, order), model.terms(right, order)
            a = sum(left_terms[i] for i in hidden) / max(1, len(hidden))
            b = sum(right_terms[i] for i in hidden) / max(1, len(hidden))
            scores[label] = dict(truth=a, candidate=b, higher=higher(a, b))
        runs = diff_runs(left, right)
        rows.append(dict(correct=len(left) - sum(end - start + 1 for start, end in runs),
                         length=len(left), wrong_runs_1_based_inclusive=runs, **scores))
    totals = {}
    for label, order in (("S5", 5), ("old4", 4)):
        a, b = model.score(truth, order), model.score(other, order)
        totals[label] = dict(truth=a, candidate=b, higher=higher(a, b))
    selection, _ = select(model, [{"witness": {"plaintext": truth}}, record],
                          score_config()["thresholds"])
    return dict(correct=matching(truth, other), text_sha256=record["text_sha256"],
                by_message=rows, total=totals,
                C1_pair={None: "abstain", 0: "truth", 1: "candidate"}[selection["C1"]])


def higher(a, b):
    return "truth" if a > b else "candidate" if b > a else "tie"


def archive_capture(folder, short, tag, entries):
    path = f"generated/{short}/outputs/{tag}.json"
    return verified_path(entries[path], path)


def stage0():
    start_stage(0)
    git = lambda *args: subprocess.check_output(["git", *args])
    revision = git("rev-parse", REV + "^{commit}").decode().strip()
    subprocess.run(["git", "merge-base", "--is-ancestor", revision, "HEAD"], check=True)
    code = (
        ENGINE, "scripts/w4e1476_engine.py", "scripts/w4e1476_run.py",
        "scripts/w4c1471_engine.py", "scripts/w4c1471_grade.py", "scripts/w4l1473_moves.py",
        "scripts/cl1466_engine.py", "scripts/cl1466_lean.py", "scripts/cs1464_engine.py",
        "scripts/cg1426_pool.py", "scripts/sc1409_sat.py", "scripts/sc1409_replay_sat.py",
        "scripts/sc1409_replay_io.py", "scripts/lr1434_score.py", "scripts/pf1451_pool.py",
        "scripts/cn1420_stages.py", "scripts/lb1394_common.py", "scripts/nm1399_run.py",
    )
    tracked = [*code, *[OLD / name for name in ("PINS.json", "STAGE0.json",
                                               "STAGE1.json", "STAGE3.json", "DEV_INPUTS.json",
                                               "BULK_MANIFEST.json")],
               *[LADDER / name for name in ("FREEZE.json", "DEV_INPUTS.json", "BULK_MANIFEST.json")]]
    for file in tracked:
        assert Path(file).read_bytes() == git("show", f"{revision}:{file}"), file
    freeze = read(LADDER / "FREEZE.json")
    assets = [verify(asset) for asset in freeze["assets"]]
    cases = inputs(include_answers=True)
    old_entries, ladder_entries = manifest(OLD), manifest(LADDER)

    def old(tag):
        return archive_capture(OLD, "w4e1476", tag, old_entries)

    def ladder(tag):
        return archive_capture(LADDER, "w4l1473", tag, ladder_entries)

    paths = {
        "A_en": [old("A_en_O0"), ladder("A_en")],
        "C_en": [ladder("C_en"), old("C_en_O0")],
        **{name: [old("control_" + name)] for name in ENGLISH if name.startswith("new_")},
    }
    summaries = {}
    for name in ENGLISH:
        case = load_case(cases[name]["packet"])
        answer = read(cases[name]["answer"])
        truth = answer["plaintext"]
        w4_physical(case.packet(), answer, truth, case.names, case.moves)
        rung = "A" if name == "A_en" else "C"
        archived = [(path, record) for path in paths[name] for record in records(path)]
        row = dict(rung=rung, archive=[pin(path) for path in paths[name]],
                   archived_certificates=len(archived), planted_witness_replayed_messages=9)
        if archived:
            primary = max(archived, key=lambda item: matching(truth, item[1]["witness"]["plaintext"]))
            wrongs = [item for item in archived if item[1]["witness"]["plaintext"] != truth]
            wrong = max(wrongs, key=lambda item: matching(truth, item[1]["witness"]["plaintext"]),
                        default=None)
            model = Model(case)
            strongest_wrong = max(wrongs, key=lambda item: model.score(item[1]["witness"]["plaintext"]),
                                  default=None)
            for label, item in (("best_certificate", primary), ("best_wrong", wrong),
                                ("highest_S5_wrong", strongest_wrong)):
                if item is not None:
                    path, record = item
                    verified_record(case, record, rung)
                    row[label] = dict(archive=str(path), reencrypted_messages=9,
                                      **score_comparison(case, truth, record))
            if name == "A_en":
                assert row["best_certificate"]["correct"] == 909
                write(WORK / "inputs" / "pilot_A_en_start.json", primary[1])
        else:
            row["archive_gap"] = "1476 control emitted zero certificates; replayed the opened planted witness"
        summaries[name] = row
    pilot_truth_higher = summaries["A_en"]["highest_S5_wrong"]["total"]["S5"]["higher"] == "truth"
    checkpoint("STAGE0", status="PASS", revision=revision, start=read(WORK / "start.json"),
               tracked_files=[pin(path) for path in tracked], score_assets=assets,
               framing=dict(cards=29, readers="floor", names="unknown", known=449, length=1027),
               inputs={name: {kind: pin(file) for kind, file in files.items()}
                       for name, files in cases.items()},
               cases=summaries, pilot_A_en_truth_scores_higher=pilot_truth_higher)


def output(tag):
    return WORK / "outputs" / f"{tag}.json"


def puzzle_job(tag, spec, rung, arm, budget=BUDGET, seed=1409, incumbent=None):
    return Job(tag, budget, lambda started: [
        PYTHON, "-B", "scripts/w4r1482_engine.py", arm, spec["packet"], spec[rung], output(tag),
        started + budget - .8, LIMIT, started, rung, "--seed", seed,
        *(("--seed-certificate", incumbent) if incumbent else ()),
    ])


def supervise_jobs(jobs, on_end=None):
    def lane():
        while jobs:
            job = jobs.pop(0)
            child = yield job
            captures[job.name] = child
            if on_end:
                on_end(job.name, child)

    captures = {}
    supervise(first=lane(), second=lane())
    return captures


def stage1():
    from w4r1482_engine import WINDOW_SECONDS, WINDOW_SIZES, WINDOW_STRIDE, WINDOWS_PER_OPEN_RECORD
    from w4r1482_paths import NARROW, NEAR, ROUNDS

    start_stage(1)
    prior = read(OUT / "STAGE0.json")
    assert prior["status"] == "PASS"
    specs = inputs()
    profiles = [("A_en", "A"), *((name, "C") for name in CASES)]
    jobs = [Job("toys", 300, lambda _: [PYTHON, "-B", "scripts/w4r1482_checks.py", output("toys")]),
            *(puzzle_job(f"profile_{name}_{rung}", specs[name], rung, "profile", 90)
              for name, rung in profiles)]
    try:
        timers = supervise_jobs(jobs)
        toys = read(output("toys"))
        assert toys["status"] == "PASS"
        sizes = {}
        for name, rung in profiles:
            tag = f"profile_{name}_{rung}"
            profile = read(output(tag))
            assert profile["status"] == "PROFILE"
            additions = {k: v for k, v in profile["initial_families"].items()
                         if k.startswith("w4r_prefix_")}
            sizes[f"{name}:{rung}"] = dict(
                total=profile["initial_cnf"], additions=additions,
                clauses_added=sum(x.get("clauses", 0) for x in additions.values()),
                propagation={k: v for k, v in profile["topology"].items() if k.startswith("w4r_")},
                output=pin(output(tag)), build_seconds=profile["build_and_root_seconds"],
                peak_rss_bytes=timers[tag]["peak_rss_bytes"],
            )
    except (AssertionError, FileNotFoundError, RuntimeError) as error:
        checkpoint("STAGE1", status="CHECK_FAILED", error=str(error))
        raise
    checkpoint("STAGE1", status="PASS", toys=toys, P_at_449_known=sizes)
    checkpoint(
        "FREEZE", status="FROZEN_BEFORE_PILOT", baseline=prior["revision"], limit=LIMIT,
        budget_per_case=BUDGET, seed=1409, variance_seed=1482, watchdog_gib=4, disk_floor_gib=6,
        sources=[pin(file) for file in sorted(Path("scripts").glob("w4r1482_*.py"))],
        stage1=pin(OUT / "STAGE1.json"), path=dict(rounds=ROUNDS, nearby=NEAR, narrow=NARROW),
        repair=dict(sizes=WINDOW_SIZES, stride=WINDOW_STRIDE, window_cap_awake_seconds=WINDOW_SECONDS,
                    windows_per_open_record=WINDOWS_PER_OPEN_RECORD,
                    score="mean of frozen C1 S5 terms in window; strictly higher hidden-text S5 to accept",
                    assumptions="every hidden letter outside one contiguous within-message window",
                    pilot_schedule="cycle widths; lowest untried first; revisit capped windows after coverage",
                    panel_schedule="up to one window per width after each open certificate; restart widths on improvement"),
        pilot=dict(A_en="seeded rung A PR; archived 909 start; stage0 truth must outscore wrong",
                   new_en_C1="rung C P and rung C pinned control with variance seed",
                   proceed="A_en improves by 30 correct characters or P returns a SAT assignment",
                   raw_and_physical_first_times_reported=True),
        panel=dict(rung="C", arms=("P", "PR"), minimum_correct=1007, english_passes=3,
                   finnish_required=1027, paired="strictly more English passes than the control",
                   drop_order=("P:C_fi", "P:new_en_A")),
    )


if __name__ == "__main__":
    setup()
    {"stage0": stage0, "stage1": stage1}[sys.argv[1]]()
