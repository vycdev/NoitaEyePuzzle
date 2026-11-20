"""Transfer the frozen 1516 puzzle pipeline to the 31-card long-job packets."""
from dataclasses import replace
from importlib.metadata import version
from pathlib import Path
import shutil
import subprocess
import sys

from ag1502_common import pool_for, selected_record
from ag1502_select import choose, distance, first_choice
from ds1484_packets import graph, replay
from hy1497_case import load_case
from hy1497_engine import EAGER_MESSAGES
from hy1497_io import native_input
import hy1497_watch as watch
from hy3025_eval import replay_key
from lb1394_common import LENGTHS, PREFIXES, awake
from lg1522_checks import frame
from lg1522_common import COPY, GIB, LABELS, MINIMUM, OUT, PLAN, WORK, checkpoint, python, remaining
from pin1503_select import agreed, enumerate_pool, grade
import pf1474_select as c1
from sc1409_replay_io import pin, read, verify, write

LANE1 = Path("/Users/vycdev/code/NoitaEyePuzzle")
ARCHIVE = Path("results/pinsolve30_25_1514_20261120")
HYBRID = Path("results/hybrid30_25_1509_20261120")
PINNED = Path("results/pinsolve38_1503_20261120")
SPEC = OUT / "PIPELINE.json"
ASSETS = WORK / "assets"
ROOT_EXPORT = WORK / "root_export"
ARMS = ("H59", "H14")
HYBRID_SECONDS, HYBRID_TEXTS = 1200, 400
PIN_SECONDS, PIN_TEXTS = 900, 2000
PIN_RULE = "whole-minus-six"


def git(*args, timeout=90):
    return subprocess.run(["git", *args], check=True, capture_output=True, timeout=timeout).stdout


def publish(paths, message):
    paths = [str(path) for path in paths]
    git("add", "--", *paths)
    print(subprocess.check_output([*python(), "scripts/check_artifact_budget.py"], timeout=45).decode(), end="")
    git("diff", "--cached", "--check")
    git("commit", "-m", message, "--", *paths)
    for attempt in range(5):
        try:
            git("push", "origin", "main")
            break
        except subprocess.CalledProcessError as exc:
            if b"rejected" not in exc.stderr or attempt == 4:
                raise
            git("pull", "--rebase", "origin", "main")
    return git("rev-parse", "HEAD").decode().strip()


def committed(path, revision):
    assert path.read_bytes() == git("show", f"{revision}:{path}"), path
    return pin(path)


def setup():
    watch.WORK, watch.OUT, watch.RESERVE = WORK, OUT, 120
    watch.remaining = remaining
    watch.setup()
    (WORK / "assets").mkdir(exist_ok=True)
    c1.ASSETS = ASSETS
    c1.verify_key = replay_key


def freeze():
    base = read(HYBRID / "FREEZE.json")
    pins = read(PINNED / "FREEZE.json")
    fresh = read(ARCHIVE / "FRESH_PLAN.json")
    assert (base["primary"], base["search_seconds"], base["texts_per_arm"]) == (
        list(ARMS), HYBRID_SECONDS, HYBRID_TEXTS)
    assert tuple(EAGER_MESSAGES) == ARMS
    assert (pins["rule"], pins["tail"], pins["pin_cap"], pins["pin_text_cap"], pins["minimum"]) == (
        PIN_RULE, 6, PIN_SECONDS, PIN_TEXTS, MINIMUM)
    assert fresh["budgets"] == dict(hybrid_seconds=HYBRID_SECONDS, hybrid_texts=HYBRID_TEXTS,
                                    pin_seconds=PIN_SECONDS, pin_texts=PIN_TEXTS)
    assert fresh["framing"]["cards"] == 30 and fresh["framing"]["known_characters"] == 410
    assert sys.version.split()[0] == base["python"]
    assert {name: version(name) for name in base["versions"]} == base["versions"]
    source_inputs = read(HYBRID / "INPUTS.json")
    assets = []
    for item in source_inputs["assets"]:
        src = LANE1 / "generated/hy3025b_1511/assets" / Path(item["path"]).name
        dst = ASSETS / src.name
        verify(dict(item, path=str(src)))
        shutil.copy2(src, dst)
        assets.append(verify(dict(item, path=str(dst))))
    original = LANE1 / "generated/hy3025b_1511/root_export"
    verify(dict(source_inputs["root_exporter"], path=str(original)))
    shutil.copy2(original, ROOT_EXPORT)
    root = verify(dict(source_inputs["root_exporter"], path=str(ROOT_EXPORT)))
    code = [verify(item) for item in (*pins["engine"], *base["selector"])
            if item["path"].startswith("scripts/")]
    code.extend(committed(Path("scripts") / file, commit) for file, commit in (
        ("pin1503_engine.py", "14c89a98b"), ("pin1503_select.py", "14c89a98b"),
        ("ps3025_fresh.py", "f59659a7a"), ("ag1502_select.py", pins["selector_revision"]),
        ("hy3025_engine.py", "e11ebd12d")))
    new_launcher = Path("scripts/lg1522_hybrid.py")
    old_launcher = Path("scripts/hy3025_engine.py").read_text()
    assert new_launcher.read_text() == old_launcher.replace("30-card", "31-card").replace(
        "(30, 27)", "(31, 27)").replace("30 * x", "31 * x")
    code.extend(pin(Path("scripts") / file) for file in ("lg1522_hybrid.py", "lg1522_pipeline.py", "lg1522_common.py"))
    stage1 = read(OUT / "STAGE1.json")
    pilot = "en1" if stage1["cases"]["en1"]["cause"] != "soundness" else "en0"
    return checkpoint("PIPELINE", status="FROZEN_BEFORE_LAUNCH", pilot=pilot,
                      parents=[pin(ARCHIVE / name) for name in ("FRESH_PLAN.json", "FRESH_GRADE.json")]
                      + [pin(HYBRID / "FREEZE.json"), pin(PINNED / "FREEZE.json")],
                      previous_grade=pin(OUT / "STAGE1.json"), code=code, score_assets=assets,
                      root_exporter=root, root_seconds=90, readers=[31 * x // 27 for x in range(27)],
                      law="L1249", deck=31, known_prefixes=PREFIXES, known_letters=sum(PREFIXES),
                      known_fraction="7/16", message_lengths=LENGTHS, arms=list(ARMS),
                      eager_messages={arm: [i + 1 for i in EAGER_MESSAGES[arm]] for arm in ARMS},
                      hybrid_seconds=HYBRID_SECONDS, hybrid_texts=HYBRID_TEXTS,
                      pin_rule=PIN_RULE, last_letters_left_free_per_message=6,
                      pin_seconds=PIN_SECONDS, pin_texts=PIN_TEXTS,
                      no_pins="Skip if either hybrid pool is empty or there are no unanimous eligible letters.",
                      pool_order=["H59", "H14", "pinned"], fallback="1502 shared top-20 original hybrid text",
                      C1="1516 frozen C1 and worst-message guard",
                      pilot_rule="C1 pick, 1007 or more correct, all nine messages, every residual certified.",
                      dev_rule="At least 3 of 4 at 1007 or more, zero wrong picks, silent matched shuffle.",
                      truth_removed_hamming_radius=20, new_archive_streams=0,
                      workers=2, disk_floor_bytes=6 * GIB, rss_limit_bytes=4 * GIB,
                      python=base["python"], packages=base["versions"])


def load_spec():
    spec = read(SPEC)
    for item in (*spec["code"], *spec["score_assets"], spec["root_exporter"]):
        verify(item)
    return spec


def batch(jobs, deadline):
    if not jobs:
        return {}
    saved = watch.remaining
    watch.remaining = lambda: min(saved(), deadline - awake() + watch.RESERVE)
    try:
        def lane(queue):
            for job in queue:
                print("Starting", job.name, flush=True)
                yield job

        count = min(2, len(jobs))
        watch.supervise(**{str(i): lane(jobs[i::count]) for i in range(count)})
    finally:
        watch.remaining = saved
    return {job.name: read(WORK / "outputs" / f"{job.name}.timing.json") for job in jobs}


def export_case(tag, case, deadline):
    packet = WORK / "inputs" / f"{tag}.txt"
    opening = WORK / "inputs" / f"{tag}.root.txt"
    root = WORK / "inputs" / f"{tag}.root.json"
    lang = c1.language(case)
    from hy1497_io import Case
    fixed = Case(31, 27, {}, {0: list(range(31))}, case.ciphertext, case.crib,
                 str(ASSETS / f"lm_{lang}.bin"), str(ASSETS / f"S_{lang}.bin"))
    native_input(fixed, packet, HYBRID_SECONDS)
    assert load_case(packet) == fixed
    trimmed = replace(fixed, crib=[line[:k] for line, k in zip(case.crib, PREFIXES, strict=True)],
                      ciphertext=[line[:k] for line, k in zip(case.ciphertext, PREFIXES, strict=True)])
    native_input(trimmed, opening, 90)
    job = watch.Job(f"root_{tag}", 90, lambda _: [ROOT_EXPORT, opening, root, "root"])
    timing = batch([job], deadline)[job.name]
    data = read(root)
    assert timing["watchdog"] is None and data["status"] == "ROOT_COMPLETE"
    assert len(data["root_domains"]) == (graph(fixed.packet())[0] + fixed.a) * fixed.n
    return dict(clause=pin(packet), root=pin(root), root_input=pin(opening), root_timing=timing)


def result_path(name):
    return WORK / "outputs" / (name + ".json")


def search(entry, tag, deadline):
    packet, root = (verify(entry[field])["path"] for field in ("clause", "root"))
    jobs = []
    for arm in ARMS:
        name = f"{tag}_{arm}"
        jobs.append(watch.Job(name, HYBRID_SECONDS, lambda start, arm=arm, name=name: [
            *python(), "scripts/lg1522_hybrid.py", packet, root, result_path(name),
            start + HYBRID_SECONDS - 0.8, HYBRID_TEXTS, start, arm]))
    timings = batch(jobs, deadline)
    return {arm: dict(output=pin(path) if path.exists() else None, timing=timings[job.name])
            for arm, job in zip(ARMS, jobs, strict=True) for path in (result_path(job.name),)}


def prepare_view(entry, seals, tag, filter_reference=None, skip_pin=False):
    template, originals, stats = pool_for(entry["clause"], seals)
    arms = originals
    if filter_reference is not None:
        arms = tuple([row for row in rows if distance(row["flat"], filter_reference) > 20]
                     for rows in originals)
    pins = agreed(template.case, arms, PIN_RULE)
    pins_path = WORK / "inputs" / (tag + ".pins.json")
    write(pins_path, pins)
    solve = dict(pins=pin(pins_path), output=None, timing=None,
                 status="DROPPED_TIME" if pins and skip_pin else "SKIPPED_NO_PINS")
    job = None
    if pins and not skip_pin:
        paths = [verify(entry[key])["path"] for key in ("clause", "root")]
        job = watch.Job(tag + "_pinned", PIN_SECONDS, lambda start: [
            *python(), "scripts/pin1503_engine.py", *paths, pins_path, result_path(tag + "_pinned"),
            PIN_SECONDS, PIN_TEXTS, start])
    summary = dict(entry=entry, hybrids=seals, hybrid_stats=stats, solve=solve,
                   removed=[len(a) - len(b) for a, b in zip(originals, arms, strict=True)])
    return summary, (template, arms, pins), job


def finish_view(tag, prepared, timings):
    summary, (template, arms, pins), job = prepared
    solve = summary["solve"]
    if job:
        solve["timing"] = timings[job.name]
        path = result_path(job.name)
        if path.exists():
            solve.update(output=pin(path), status=read(path)["status"])
        else:
            solve["status"] = "BEFORE_SNAPSHOT"
    more = enumerate_pool(template, solve)
    primary = first_choice(template, (*arms, more))
    folder = WORK / "outputs" / (tag + "_pick")
    c1_decision = selected_record(template, *primary, folder / "c1")
    fallback = choose("shared", arms, primary)
    decision = selected_record(template, *fallback, folder / "pipeline")
    summary.update(c1=c1_decision, decision=decision)
    return summary, (template, arms, more, pins)


def resolve_views(prepared, deadline):
    jobs = [item[2] for item in prepared.values() if item[2]]
    timings = batch(jobs, deadline)
    return {tag: finish_view(tag, item, timings) for tag, item in prepared.items()}


def grade_view(summary, view_data, answer):
    template, arms, more, pins = view_data
    reference = replay(template.case.packet(), answer) if answer is not None else None
    result = grade(template, arms, more, summary["decision"], pins, reference)
    c1_pick = summary["c1"]["selected"]
    if c1_pick == summary["decision"]["selected"]:
        c1_score = result["pick"]
    else:
        c1_score = grade(template, arms, more, summary["c1"], pins, reference)["pick"]
    pick = result["pick"]
    qualifies = bool(reference and pick and pick["correct"] >= MINIMUM and pick["exact_messages"] == 9
                     and pick["residuals_certified"] == len(reference) - pick["correct"])
    result.update(C1=c1_score, qualifies=qualifies, wrong_pick=bool(pick and not qualifies),
                  pinned_status=summary["solve"]["status"], removed=summary["removed"],
                  evaluable=all(x["evaluable"] for x in summary["hybrid_stats"].values()) and (
                      summary["solve"]["timing"] is None or
                      (summary["solve"]["output"] is not None and
                       summary["solve"]["timing"]["watchdog"] in (None, "time"))))
    if reference is not None:
        result["hybrid_best"] = [max((len(reference) - distance(r["flat"], reference) for r in rows), default=None)
                                 for rows in arms]
        if not qualifies:
            result["miss"] = "selection" if (result["best"] or 0) >= MINIMUM else "search"
    return result


def case_input(tag):
    entry = read(PLAN)["cases"][tag]
    case = load_case(COPY / entry["clause"]["path"])
    frame(tag, case)
    return case


def answer(tag):
    item = read(PLAN)["cases"][tag]["answer"]
    return read(verify(dict(item, path=str(COPY / item["path"])))["path"]) if item else None


def seal(name, cases, **fields):
    path = OUT / f"{name}.json"
    checkpoint(name, status="SEALED", cases=cases, **fields)
    return publish([path], f"Seal step 1522 {name.lower()} puzzle outputs and decisions")


def pilot():
    start = awake()
    checkpoint("STAGE2_START", cap_seconds=3000)
    spec = load_spec()
    tag = spec["pilot"]
    cutoff = start + 3000
    entry = export_case(tag, case_input(tag), cutoff)
    streams = search(entry, tag, cutoff)
    summary, view_data = resolve_views({tag: prepare_view(entry, streams, tag)}, cutoff)[tag]
    commit = seal("PILOT_SEAL", {tag: summary}, spec=pin(SPEC))
    row = grade_view(summary, view_data, answer(tag))
    pick = row["C1"]
    passed = bool(row["evaluable"] and pick and pick["correct"] >= MINIMUM and pick["exact_messages"] == 9
                  and pick["residuals_certified"] == 1027 - pick["correct"])
    return checkpoint("STAGE2", status="PASS" if passed else "FAIL" if row["evaluable"] else "INCOMPLETE",
                      case=tag, grade=row, pushed_seal_commit=commit, spec=pin(SPEC))


if __name__ == "__main__":
    setup()
    action, = sys.argv[1:]
    if action == "freeze":
        freeze()
        print(pin(SPEC)["sha256"], flush=True)
    else:
        assert action == "pilot"
        print(pilot()["status"], flush=True)
