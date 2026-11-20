"""Run the frozen 30-card synthetic puzzle protocol and publish its stage seals."""
from functools import cache
from importlib.metadata import version
from pathlib import Path
import shutil
import subprocess
import sys

from hy1497_engine import EAGER_MESSAGES
from hy1497_formula import awake
from hy1497_io import pin, read, verify, write
from hy1497_run import publish, published
import hy1497_watch as watch

from hy3025_inputs import (
    DECK, FRESH, HYBRID, MINIMUM, ORDER, OUT, PLANTS, PREFIXES, PRIOR, READERS, SHUFFLE, WORK, answer, intake,
)

ARMS = tuple(EAGER_MESSAGES)
SMOKE_SECONDS = 300
SEARCH_SECONDS = 1200
TEXT_CAP = 400
FRESH_ENTRY_SECONDS = 7200
GIB = 1 << 30
RESERVE = 240


@cache
def start():
    return read(OUT / "START.json")


def remaining():
    return start()["awake_clock"] + start()["hard_seconds"] - awake()


def setup():
    watch.WORK, watch.OUT, watch.RESERVE = WORK, OUT, RESERVE
    watch.started = lambda: start()["awake_clock"]
    watch.remaining = remaining
    watch.setup()


def checkpoint(name, **fields):
    return watch.checkpoint(name, **fields)


def output(name):
    return WORK / "outputs" / f"{name}.json"


def at_stage(name, **fields):
    if remaining() <= RESERVE:
        raise TimeoutError(f"{name} needs awake time for closeout")
    return checkpoint(name + "_START", status="RUNNING", **fields)


def batch(jobs):
    def lane(queue):
        for job in queue:
            print("Starting", job.name, flush=True)
            yield job

    queues = [jobs[i::2] for i in range(min(2, len(jobs)))]
    if queues:
        watch.supervise(**{str(i): lane(queue) for i, queue in enumerate(queues)})
    return {job.name: read(output(job.name + ".timing")) for job in jobs}


def freeze():
    at_stage("STAGE0")
    inputs = OUT / "INPUTS.json"
    if not inputs.exists():
        write(inputs, intake())
    previous = read(HYBRID / "FREEZE.json")
    engine = [verify(row) for row in previous["sources"]]
    selector = [verify(row) for row in previous["selector_files"] if not row["path"].endswith(".bin")]
    previous_union = read(PRIOR / "FREEZE.json")
    baseline_sources = [verify(row) for row in previous_union["sources"]]
    dependencies = [verify(row) for row in previous_union["deps"]]
    generator = read(Path("results/freshgate716c_1412_20261118/GENERATION_FREEZE.json"))
    generator_sources = [verify(row) for row in generator["source_model_pins"]]
    files = sorted(Path("scripts").glob("hy3025_*.py"))
    checkpoint("FREEZE", status="FROZEN_BEFORE_SOLVING",
               source=[pin(path) for path in files],
               frozen_hy1497=engine, selector=selector, baseline_sources=baseline_sources, dependencies=dependencies,
               generator_sources=generator_sources,
               provenance=[pin(path) for path in (inputs, HYBRID / "FREEZE.json", PRIOR / "FREEZE.json",
                                                    FRESH / "REPRODUCE.md")],
               versions={pkg: version(pkg) for pkg in ("python-sat", "numpy")}, python=sys.version.split()[0],
               law="L1249", cards=DECK, readers=READERS, known=sum(PREFIXES), prefixes=PREFIXES,
               arm_messages={arm: [x + 1 for x in values] for arm, values in EAGER_MESSAGES.items()},
               primary=["H59", "H14"], secondary_report_only=["H59", "H14", "lazy", "eager"],
               archive_union="Use the 1501 union admission and timestamp cutoff, preserving encounter order.",
               smoke_case="fi0", smoke_seconds=SMOKE_SECONDS, dev_order=ORDER,
               search_seconds=SEARCH_SECONDS, texts_per_arm=TEXT_CAP, working_memory_gib=3.5,
               watchdog_gib=4, workers=2, disk_floor_gib=6, hard_seconds=14400,
               smoke_rule="Both reach search, neither reaches 4 GiB, and either emits a certified text.",
               rule=dict(minimum_correct=MINIMUM, minimum_passes=3, wrong_picks=0, exact_replay_messages=9,
                         equivalence="Both planted and selected witnesses must legally re-encrypt the identical ciphertext.",
                         shuffle="C1 abstains and no certified candidate reaches the frozen four-gram floor of -2.46."),
               fresh_entry_seconds=FRESH_ENTRY_SECONDS,
               fresh="Two unused works per language, same generator, one matched EN suffix shuffle. "
                     "Publish packet hashes before search and output and C1 decision hashes before answers. "
                     "Seal a handoff below the entry threshold. Only complete arm pairs count if time runs short.")
    publish([*files, OUT / "START.json", OUT / "STAGE0_START.json", inputs, OUT / "FREEZE.json"],
            "Freeze the two-fifths 30-card hybrid puzzle test")
    verify_freeze()


def verify_freeze():
    path = OUT / "FREEZE.json"
    published(path)
    spec = read(path)
    for field in ("source", "frozen_hy1497", "selector", "baseline_sources", "dependencies",
                  "generator_sources", "provenance"):
        for item in spec[field]:
            verify(item)
    data = read(OUT / "INPUTS.json")
    for item in (*data["assets"], data["root_exporter"]):
        verify(item)


def check_job(name, mode, cap, *args):
    return watch.Job(name, cap, lambda _: [watch.PYTHON, "-B", "scripts/hy3025_checks.py",
                                           mode, output(name), OUT / "INPUTS.json", *args])


def preflight():
    verify_freeze()
    estimates = [check_job("size_" + arm, "estimate", 420, arm) for arm in ARMS]
    timing = batch(estimates)
    assert all(not row["watchdog"] and row["returncode"] == 0 for row in timing.values()), timing
    sizes = {arm: read(output("size_" + arm)) for arm in ARMS}
    # Retain the 1497 full-route planning estimate and its replay reserve.
    peaks = {arm: max(800 * row["full_routes"]["clauses"] + (128 << 20) for row in cases.values())
             for arm, cases in sizes.items()}
    excluded = [arm for arm, peak in peaks.items() if peak > 3.5 * GIB]
    checkpoint("SIZE", status="ESTIMATE_STOP" if excluded else "PASS", sizes=sizes,
               estimated_peak_rss_bytes=peaks, excluded_arms=excluded,
               bytes_per_full_clause=800, replay_reserve_bytes=128 << 20, timing=timing)
    arms = [arm for arm in ARMS if arm not in excluded]
    jobs = [check_job("archive_replay", "replay", 300)]
    jobs.extend(check_job(f"toys_{arm}", "toys", 420, arm) for arm in arms)
    jobs.extend(check_job(f"plant_{tag}_{arm}", "plant", 180, tag, arm) for tag in PLANTS for arm in arms)
    jobs.extend(check_job(f"wrong_{arm}", "wrong", 180, arm) for arm in arms)
    timing = batch(jobs)
    assert all(not row["watchdog"] and row["returncode"] == 0 for row in timing.values()), timing
    return checkpoint("STAGE0", status="ESTIMATE_STOP" if excluded else "PASS", excluded_arms=excluded,
                      checks={job.name: read(output(job.name)) for job in jobs}, timing=timing)


def search_job(stage, tag, entry, arm, cap, solver=None):
    clause = Path(verify(entry["clause"])["path"]).resolve()
    root = Path(verify(entry["root"])["path"]).resolve()
    name = f"{stage}_{tag}_{arm}"
    target = output(name).resolve()
    script = Path("scripts/hy3025_engine.py")
    return watch.Job(name, cap, lambda t: [watch.PYTHON, "-B", script, clause, root, target,
                                            t + cap - 0.8, TEXT_CAP, t, arm], solver)


def run_pairs(stage, entries, order, cap, solver=None):
    seals = {}
    for tag in order:
        if remaining() < cap + RESERVE + 30:
            break
        jobs = [search_job(stage, tag, entries[tag], arm, cap, solver) for arm in ARMS]
        if any(output(job.name).exists() or output(job.name + ".timing").exists() for job in jobs):
            raise RuntimeError(f"Existing evidence for {stage} {tag}")
        timing = batch(jobs)
        seals[tag] = {}
        for arm, job in zip(ARMS, jobs, strict=True):
            path = output(job.name)
            seals[tag][arm] = dict(output=pin(path) if path.exists() else None, timing=timing[job.name])
        checkpoint(f"{stage.upper()}_{tag}_PAIR", status="REAPED", arms=seals[tag])
    return seals


def seal_and_grade(stage, entries, seals, plants, shuffle, archive=None, fresh_answers=None):
    from hy3025_eval import evaluate, grade, summary

    seal = stage.upper() + "_SEAL"
    pairs = [OUT / f"{stage.upper()}_{tag}_PAIR.json" for tag in seals]
    checkpoint(seal, status="SEALED", cases=seals)
    publish([*pairs, OUT / f"{seal}.json"], f"Seal {stage} 30-card hybrid puzzle outputs")
    published(OUT / f"{seal}.json")

    data, decisions, files = {}, {}, {}
    for tag, pair in seals.items():
        stats, pools, decisions[tag], files[tag] = evaluate(stage, tag, entries[tag], pair,
                                                          archive[tag] if archive is not None else None)
        data[tag] = stats, pools
    picks = stage.upper() + "_DECISIONS"
    checkpoint(picks, status="SEALED", cases=decisions, files=files)
    publish([OUT / f"{picks}.json"], f"Seal {stage} 30-card hybrid C1 decisions")
    published(OUT / f"{picks}.json")
    keys = fresh_answers() if fresh_answers and len(seals) == len(plants) + 1 else (
        {tag: answer(entries[tag]["answer"]) for tag in plants if tag in seals} if not fresh_answers else {})
    if fresh_answers and not keys:
        return dict(status="INCOMPLETE", completed=list(seals), cases={}, answer_seals_retained=True)
    rows = {tag: grade(*data[tag], decisions[tag], keys.get(tag)) for tag in seals}
    primary = summary(rows, plants, shuffle, "primary")
    result = dict(status=primary["status"], cases=rows, primary=primary)
    if archive is not None:
        old = read(PRIOR / "STAGE2.json")["cases"]
        for tag in rows:
            chosen = lambda row: None if row["C1"] is None else row["C1"]["text_sha256"]
            assert chosen(old[tag]) == chosen(rows[tag]["prior_replay"]), tag
            rows[tag]["1501"] = old[tag]
        result["secondary"] = summary(rows, plants, shuffle, "secondary")
    return result


def smoke(entries):
    at_stage("STAGE1")
    seals = run_pairs("smoke", entries, ("fi0",), SMOKE_SECONDS)
    if not seals:
        return checkpoint("STAGE1", status="INCOMPLETE", reason="Insufficient awake time for the pair")
    result = seal_and_grade("smoke", entries, seals, ("fi0",), "shuffle")
    rows = result["cases"]["fi0"]["arms"]
    admission = all(row["reached_search"] and row["evaluable"] and row["peak_rss_bytes"] < 4 * GIB
                    for row in rows.values()) and any(row["certificates"] for row in rows.values())
    return checkpoint("STAGE1", status="PASS" if admission else "FAIL", arms=rows,
                      primary=result["cases"]["fi0"]["primary"])


def dev(entries, archive):
    at_stage("STAGE2")
    seals = run_pairs("dev", entries, ORDER, SEARCH_SECONDS)
    return checkpoint("STAGE2", **seal_and_grade("dev", entries, seals, PLANTS, SHUFFLE, archive))


def main(action):
    setup()
    if action == "freeze":
        freeze()
    elif action == "controls":
        preflight()
    else:
        verify_freeze()
        data = read(OUT / "INPUTS.json")
        if action == "smoke":
            assert read(OUT / "STAGE0.json")["status"] == "PASS"
            smoke(data["cases"])
        elif action == "dev":
            assert read(OUT / "STAGE1.json")["status"] == "PASS"
            dev(data["cases"], data["archives"])
        elif action == "fresh":
            from hy3025_fresh import fresh
            assert read(OUT / "STAGE2.json")["status"] == "PASS"
            fresh(data)
        else:
            raise ValueError(action)


if __name__ == "__main__":
    action, = sys.argv[1:]
    try:
        main(action)
    except Exception as exc:
        checkpoint(action.upper() + "_ERROR", status="ERROR", error=repr(exc))
        raise
