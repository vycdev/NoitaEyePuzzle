"""Run the frozen SATPORT29 pilot and capped synthetic development panel."""
from collections import Counter
from functools import cache
from pathlib import Path
import json
import subprocess
import sys

from cl1466_engine import load_case
from ds1484_packets import replay
from kn25_1493_fresh import digest
from lr1434_score import Model
import pf1474_select as c1
from sc1409_replay_io import pin, read, text_hash, verify, write
from sp1534_formula import CERTS, GIB, OUT, PILOT, WORK, awake, files
from sp1534_watch import Job, RESERVE, checkpoint, remaining, run_jobs

PLAN = OUT / "PLAN.md"
MISSES = ("391_EN0", "400_EN1", "360_P3")
HITS = ("360_P1", "400_EN0")
SHUFFLE = "360_shuffle"
ENGINE = "sp1534_formula.py"
MINIMUM = 1007
FLOOR = -2.46
BASE_391 = Path("results/known391_1525_20261120")
BASE_400 = Path("results/known718_1520_20261120")
BASE_360 = Path("results/findesc29_1530_20261120")


def git(*args):
    return subprocess.check_output(("git", *args), text=True).strip()


def verify_plan():
    published = git("show", f"origin/main:{PLAN}")
    assert published == PLAN.read_text().strip()
    assert read(OUT / "STAGE0.json")["status"] == "PASS"


def job(stage, backend, label, cap):
    return Job(f"{stage}_{backend}_{label}", cap, ENGINE, ("solve", label, backend), solve=True)


def baseline_hits():
    r360 = read(BASE_360 / "R360_P1_GRADE.json")["union"]
    r400 = read(BASE_400 / "FRESH_GRADE.json")["cases"]["fresh_en0"]
    for data in (r360, r400):
        assert data["C1"]["correct"] == 1027
    return {label: row["arms"]["eager"]["first_certificate_seconds"]
            for label, row in zip(HITS, (r360, r400), strict=True)}


@cache
def case_for(label):
    case = load_case(files(label)[0])
    # Use the pinned copies of the four shared tables even if an older packet
    # embeds a different absolute path from its original run.
    c1.ASSETS = Path("generated/k391_1525/fresh_solver/assets")
    language = Path(case.lm).stem.removeprefix("lm_")
    case.lm, case.source_model = c1.paths(language)
    return case


def certificate_rows(path):
    if not path.exists():
        return
    with path.open() as stream:
        for line in stream:
            if not line.endswith("\n"):
                break
            yield json.loads(line)


def select_pool(item, timing):
    _, label, backend = item.args
    case = case_for(label)
    path = CERTS / f"{item.name}.jsonl"
    state_path = WORK / f"{item.name}.state.json"
    state = read(state_path) if state_path.exists() else {}
    status = {"time": "CAPPED", "memory": "MEMORY"}.get(timing["watchdog"])
    if status is None:
        status = state.get("status") if timing["returncode"] == 0 else "CRASH"
    status = status or "NO_RESULT"
    assert timing["reaped"]
    pool = c1.Pool(files(label)[0], case, [], {})
    accepted = []
    seen = set()
    scorer = None
    for row in certificate_rows(path):
        if row["seconds"] > item.cap or row["peak_rss_bytes"] >= 4 * GIB:
            continue
        key = row["witness"]
        flat = replay(case.packet(), key)
        assert flat == c1.verify_key(case, key)
        assert row["text_sha256"] == text_hash(key["plaintext"]) and flat not in seen
        seen.add(flat)
        if scorer is None:
            scorer = Model(case)
        pool.entries.append(dict(rank=len(pool.entries) + 1, flat=flat, witness=key,
                                 text_sha256=row["text_sha256"], old4=scorer.score(key["plaintext"], 4),
                                 S=scorer.score(key["plaintext"], 5)))
        accepted.append(row)
    assert len(accepted) <= 400
    if timing["returncode"] == 0 and timing["watchdog"] is None:
        assert len(accepted) == state["certificates"]
    chosen, rule = c1.choose_c1(pool, c1.ranked(pool))
    stats = dict(label=label, backend=backend, status=status, timing=timing,
                 certificates=len(accepted), first_certificate_seconds=accepted[0]["seconds"] if accepted else None,
                 certificate_file=pin(path) if accepted else None,
                 readable_pool=sum(row["old4"] >= FLOOR for row in pool.entries),
                 C1_rule=rule, C1_pick_sha256=chosen["text_sha256"] if chosen else None,
                 final_worker_state=state)
    return stats, pool, chosen


@cache
def reference(label):
    """Only the evaluator opens these synthetic sources, after sealing C1."""
    assert label != SHUFFLE
    if label.startswith("360_"):
        path = Path("generated/fd1530/answers") / (label.split("_")[1] + ".json")
        return replay(case_for(label).packet(), read(path))
    elif label == "400_EN0":
        archived = read(BASE_400 / "FRESH_GRADE.json")["cases"]["fresh_en0"]["C1"]
        assert archived["correct"] == 1027
        return replay(case_for(label).packet(), read(verify(archived["witness"])["path"]))
    elif label == "400_EN1":
        base, grade = BASE_400, BASE_400 / "FRESH_GRADE.json"
        tag = "fresh_en1"
    else:
        assert label == "391_EN0"
        base, grade = BASE_391, BASE_391 / "STAGE3.json"
        tag = "fresh_en0"
    from fg1389_run import model_source
    from lf1458_family import make_context

    plan = read(base / "FRESH_PLAN.json")
    seeds = read(grade)["revealed_seeds"]
    assert digest(seeds) == plan["seeds_sha256"]
    model = model_source(plan["framing"])
    ring = make_context(plan["readers"])
    prose = Path(verify(plan["cases"][tag]["body"])["path"]).read_text()
    plaintext, _ = model["source"](prose, seeds[tag]["source_seed"])
    key, _ = ring["keygen"](seeds[tag]["key_seed"], 29)
    answer = dict(key, plaintext=plaintext)
    assert digest(answer) == read(base / "FRESH_PACKETS.json")["answer_sha256"][tag]
    return replay(case_for(label).packet(), answer)


def grade(name, jobs, timings):
    sealed = {item.name: select_pool(item, timings[item.name]) for item in jobs}
    checkpoint(f"{name}_SEAL", status="SEALED",
               runs={key: row for key, (row, _, _) in sealed.items()})
    for data, pool, chosen in sealed.values():
        label = data["label"]
        data.update(best_correct=None, C1_correct=None, C1_residual_positions=None,
                    wrong_pick=bool(label == SHUFFLE and chosen))
        if label == SHUFFLE:
            data["silent"] = (data["status"] in {"UNSAT", "EXHAUSTED", "CAPPED", "TEXT_LIMIT"}
                              and chosen is None and data["readable_pool"] == 0)
        elif pool.entries:
            truth = reference(label)
            scores = [sum(a == b for a, b in zip(row["flat"], truth, strict=True)) for row in pool.entries]
            data["best_correct"] = max(scores)
            if chosen:
                residuals = [i for i, (a, b) in enumerate(zip(chosen["flat"], truth, strict=True)) if a != b]
                data["C1_correct"] = len(truth) - len(residuals)
                data["C1_residual_positions"] = residuals
                data["wrong_pick"] = data["C1_correct"] < MINIMUM
    return {key: row for key, (row, _, _) in sealed.items()}


def run_batch(stage, jobs):
    # File hashes are taken once the batch is over, with no concurrent watchdogs.
    timings = run_jobs(jobs, lambda _, row: row)
    return grade(stage, jobs, timings)


def stage1():
    verify_plan()
    assert not (OUT / "STAGE1.json").exists()
    checkpoint("STAGE1_START", status="RUNNING", pilot_seconds=600)
    control = [job("reproduction", "cadical195", HITS[0], 600)]
    reproduced = next(iter(run_batch("REPRODUCTION", control).values()))
    baseline = baseline_hits()
    if not reproduced["certificates"] or reproduced["status"] in {"CRASH", "NO_RESULT"}:
        checkpoint("STAGE1", status="REPRODUCTION_FAILED", reproduction=reproduced, E_plus_P_seconds=baseline)
        return
    print("P1 reproduced", reproduced["certificates"], reproduced["first_certificate_seconds"], flush=True)
    pilot = [job("pilot", backend, MISSES[0], 600) for backend in PILOT]
    rows = run_batch("PILOT", pilot)
    crashed = [row["backend"] for row in rows.values() if row["status"] == "CRASH"]
    fallback = None
    if crashed and remaining() > 600 + 6_000 + RESERVE + 30:
        fallback = [job("pilot", "lingeling", MISSES[0], 600)]
        rows.update(run_batch("PILOT_FALLBACK", fallback))
    winners = [row["backend"] for row in rows.values()
               if row["certificates"] and row["status"] not in {"CRASH", "NO_RESULT"}]
    selected = winners[:3] or list(PILOT[:2])
    checkpoint("STAGE1", status="PASS", reproduction=reproduced, pilot=rows, E_plus_P_seconds=baseline,
               selected_backends=selected, crashed=crashed, fallback_launched=bool(fallback))


def order_for(backends, use_english_hit):
    panel = [(label, 1_200) for label in MISSES]
    panel += [(HITS[0], 600)]
    if use_english_hit:
        panel += [(HITS[1], 600)]
    panel += [(SHUFFLE, 1_200)]
    return [job("main", backend, label, cap) for label, cap in panel for backend in backends]


def planned_seconds(jobs):
    slots = [0, 0]
    for item in jobs:
        idx = min(range(2), key=slots.__getitem__)
        slots[idx] += item.cap + 2
    return max(slots)


def stage2():
    verify_plan()
    pilot = read(OUT / "STAGE1.json")
    assert pilot["status"] == "PASS" and not (OUT / "STAGE2.json").exists()
    backends = pilot["selected_backends"]
    with_english_hit = True
    dropped = []
    while planned_seconds(order_for(backends, with_english_hit)) + RESERVE + 45 > remaining():
        if "lingeling" in backends and len(backends) > 1:
            backends.remove("lingeling")
            dropped.append("lingeling")
        elif len(backends) == 3:
            dropped.append(backends.pop())
        elif with_english_hit:
            with_english_hit = False
            dropped.append(HITS[1])
        else:
            checkpoint("STAGE2", status="TIME_LIMIT", planned_backends=backends, dropped=dropped)
            return
    jobs = order_for(backends, with_english_hit)
    checkpoint("STAGE2_START", status="RUNNING", backends=backends, dropped=dropped,
               worst_case_wall_seconds=planned_seconds(jobs),
               schedule=[dict(job=item.name, cap=item.cap) for item in jobs])
    rows = run_batch("STAGE2", jobs)
    baseline = pilot["E_plus_P_seconds"]
    grades = {}
    for backend in backends:
        lookup = {row["label"]: row for row in rows.values() if row["backend"] == backend}
        misses = {label: lookup[label]["best_correct"] for label in MISSES}
        rescued = [label for label, best in misses.items() if best is not None and best >= MINIMUM]
        wrong = sum(row["wrong_pick"] for row in lookup.values())
        hits = {}
        for label in HITS:
            found = lookup.get(label, {})
            first = found.get("first_certificate_seconds")
            hits[label] = dict(first_seconds=first, E_plus_P_seconds=baseline[label],
                               speedup=baseline[label] / first if first else None,
                               C1_correct=found.get("C1_correct"),
                               kept=(found.get("C1_correct") or 0) >= MINIMUM)
        silent = lookup[SHUFFLE]["silent"]
        evaluable = all(row["status"] in {"UNSAT", "EXHAUSTED", "CAPPED", "TEXT_LIMIT"}
                        for row in lookup.values())
        passed = evaluable and len(rescued) >= 2 and wrong == 0 and all(row["kept"] for row in hits.values()) and silent
        lead = all(row["kept"] and (row["speedup"] or 0) >= 3 for row in hits.values())
        grades[backend] = dict(rescued=rescued, best_misses=misses, wrong_picks=wrong,
                               hits=hits, shuffle_silent=silent, passes=passed, speed_lead=lead,
                               control_panel_completed=evaluable and with_english_hit)
    status = "PASS" if any(row["passes"] for row in grades.values()) else (
        "FAIL" if all(row["control_panel_completed"] for row in grades.values()) else "INCOMPLETE")
    checkpoint("STAGE2", status=status, backends=grades, runs=rows, dropped=dropped,
               worker_status_counts=dict(Counter(row["status"] for row in rows.values())))


if __name__ == "__main__":
    action = sys.argv[1]
    if action == "stage1":
        stage1()
    elif action == "stage2":
        stage2()
    else:
        assert action == "run"
        if not (OUT / "STAGE1.json").exists():
            stage1()
        if read(OUT / "STAGE1.json")["status"] == "PASS":
            stage2()
