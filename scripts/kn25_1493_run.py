"""Freeze and run the two existing 29-card Noita puzzle solvers at 2/5 known."""
from importlib.metadata import version
from pathlib import Path
import os
import subprocess
import sys

from kn25_1493_inputs import (
    DEV, MINIMUM, NULL, OLD_EAGER, PILOT, PREFIXES, TOTAL, TYPEPROBE,
    assets, historical, prepare, root_exporter, serialize,
)
from kn25_1493_watch import GIB, Job, OUT, PYTHON, WORK, checkpoint, remaining, setup, started, supervise
from lb1394_common import LENGTHS, READERS, awake
from sc1409_replay_io import parse, pin, read, verify, write

ENGINES = ("lazy", "eager")
SCRIPTS = Path("scripts")
HISTORY = ("dev_EN_a", "dev_fi0", "opened_en0", "opened_fi1")
STAGE0_DEADLINE = 2700
TEXT_CAP = 400
FLOOR = -2.46
LIMIT = int(3.5 * GIB)


def output(name):
    return WORK / "outputs" / f"{name}.json"


def environment():
    setup()
    # Several read-only repository modules set legacy cache locations at import.
    # Reapply the task's environment before launching any child.
    for variable in ("TMPDIR", "TMP", "TEMP"):
        os.environ[variable] = str((WORK / "tmp").resolve())
    os.environ.update(XDG_CACHE_HOME=str((WORK / "cache").resolve()),
                      CLANG_MODULE_CACHE_PATH=str((WORK / "cache" / "clang").resolve()))


def git(*args):
    return subprocess.check_output(["git", "-c", "pack.threads=1", *map(str, args)], timeout=90)


def publish(paths, message):
    git("add", "--", *paths)
    subprocess.run([PYTHON, "-B", "scripts/check_artifact_budget.py"], check=True, timeout=60)
    git("diff", "--cached", "--check")
    print(git("commit", "-m", message).decode(), flush=True)
    for _ in range(10):
        result = subprocess.run(["git", "-c", "pack.threads=1", "push", "origin", "main"],
                                capture_output=True, text=True, timeout=90)
        if result.returncode == 0:
            print(result.stderr, flush=True)
            return
        if not any(word in result.stderr for word in ("non-fast-forward", "fetch first")):
            raise RuntimeError(result.stderr)
        print(git("pull", "--rebase", "origin", "main").decode(), flush=True)
    raise RuntimeError("Ten pushes collided with other lanes")


def published(path):
    assert git("show", f"HEAD:{path}") == git("show", f"origin/main:{path}") == path.read_bytes()


def batch(jobs):
    jobs = list(jobs)

    def lane(queue):
        for job in queue:
            print("Starting", job.name, flush=True)
            yield job

    queues = [jobs[i::2] for i in range(min(len(jobs), 2))]
    if queues:
        supervise(**{str(i): lane(queue) for i, queue in enumerate(queues)})
    return {job.name: read(output(job.name + ".timing")) for job in jobs}


def prepare_roots(cases, entries, binary, *, stage0=False):
    jobs = []
    for label, case in cases.items():
        spec, job = serialize(label, case, binary)
        if stage0:
            job.deadline = started() + STAGE0_DEADLINE
        entries[label].update(spec)
        jobs.append(job)
    timing = batch(jobs)
    from ds1484_packets import graph
    for label, spec in entries.items():
        assert timing["root_" + label]["watchdog"] is None
        root_path = Path(spec.pop("root_path"))
        root = read(root_path)
        assert root["status"] == "ROOT_COMPLETE"
        masks = root["root_domains"]
        assert len(masks) == (graph(cases[label].packet())[0] + cases[label].a) * cases[label].n
        assert all(0 < mask < 1 << cases[label].n for mask in masks)
        spec["root"] = pin(root_path)
    return timing


def source_pin(rev, original, copy):
    data = git("show", f"{rev}:{original}")
    assert copy.read_bytes() == data
    return dict(revision=git("rev-parse", rev).decode().strip(), path=str(original),
                git_blob=git("rev-parse", f"{rev}:{original}").decode().strip(),
                copy=pin(copy), patch="none")


def historical_cases():
    receipt = read(TYPEPROBE / "STAGE1_INPUTS.json")["cases"]
    cases = {}
    for label in HISTORY:
        old = read(TYPEPROBE / f"STAGE1_{label}_SEALED.json")["rows"]["B"]
        assert old["timing"]["argv"][2:5] == ["scripts/cg1426_pool.py", "solve", "B"]
        cases[label] = dict(packet=pin(historical(receipt[label]["packet"])), root=pin(historical(receipt[label]["root"])),
                            output=pin(historical(old["output"])), search_peak=old["timing"]["peak_rss_bytes"])
    return cases


def check_job(name, action, cap, *args):
    return Job(name, cap, lambda _: [PYTHON, "-B", SCRIPTS / "kn25_1493_checks.py", action,
                                     output(name), OUT / "CONTROL_INPUTS.json", *args],
               deadline=started() + STAGE0_DEADLINE)


def stage0():
    control_path = OUT / "CONTROL_INPUTS.json"
    if control_path.is_file():
        control = read(control_path)
        answers = control["answers"]
        checkpoint("STAGE0_RESUME", status="COUNT_PER_CASE", reused_roots=len(control["cases"]))
    else:
        checkpoint("STAGE0_START", status="RUNNING", stage_deadline_seconds=STAGE0_DEADLINE)
        asset_specs = assets()
        binary, exporter = root_exporter()
        cases, entries, answers = prepare()
        environment()
        roots = prepare_roots(cases, entries, binary, stage0=True)
        historical_ = historical_cases()
        control = checkpoint("CONTROL_INPUTS", status="FIXED", cases=entries, answers=answers,
                             historical=historical_, root_exporter=exporter, roots=roots, assets=asset_specs)
    count_jobs = {}
    pending = []
    for group in ("historical", "cases"):
        count_jobs[group] = {}
        for label in control[group]:
            name = f"count_{group}_{label}"
            job = check_job(name, "estimate", 150, group, label)
            previous = output(name + ".timing")
            if previous.is_file() and read(previous)["watchdog"]:
                job = check_job(name + "_retry", "estimate", 210, group, label)
            count_jobs[group][label] = job
            if not output(job.name + ".timing").is_file():
                pending.append(job)
    batch(pending)
    timing = {job.name: read(output(job.name + ".timing"))
              for group in count_jobs.values() for job in group.values()}
    assert all(not row["watchdog"] for row in timing.values()), timing
    prior, new = ({label: read(output(job.name)) for label, job in group.items()}
                  for group in count_jobs.values())
    prices = {layout: max(row["full_clause_price"] for row in prior.values() if row["layout"] == layout)
              for layout in ("sparse", "thin")}
    eager_price = read(OLD_EAGER / "SIZE.json")["historical_peak_bytes_per_clause"]
    for item in new.values():
        lazy, eager = item["lazy"], item["eager"]
        lazy["estimate_bytes"] = round(lazy["full"]["clauses"] * prices[lazy["layout"]])
        eager["estimate_bytes"] = round(eager["initial"]["clauses"] * eager_price)
    size = dict(cases=new, prior_lazy=prior, lazy_full_clause_price=prices, eager_clause_price=eager_price)
    largest = {arm: max((row[arm]["estimate_bytes"], label) for label, row in size["cases"].items())
               for arm in ENGINES}
    checkpoint("SIZE", status="ESTIMATED", **size, largest=largest, threshold_bytes=LIMIT, timing=timing)
    if any(bytes_ > LIMIT for bytes_, label in largest.values()):
        checkpoint("STAGE0", status="MEMORY_PREFLIGHT_STOP", largest=largest, threshold_bytes=LIMIT)
        return

    jobs = {"toys": check_job("toys", "toys", 120), "wrong": check_job("wrong", "wrong", 200)}
    for label in (*PILOT, *DEV):
        for arm in ENGINES:
            name = f"planted_{label}_{arm}"
            previous = output(name + ".timing")
            if previous.is_file() and read(previous)["watchdog"] == "time":
                jobs[name] = check_job(name + "_singleton", "plant", 125, label, arm, "singleton")
            else:
                jobs[name] = check_job(name, "plant", 120, label, arm)
    batch(job for job in jobs.values() if not output(job.name + ".timing").is_file())
    timing = {name: read(output(job.name + ".timing")) for name, job in jobs.items()}
    assert all(not row["watchdog"] for row in timing.values()), timing
    prior_archive = output("archive.timing")
    archive_name = "archive_retry" if prior_archive.is_file() and read(prior_archive)["watchdog"] else "archive"
    count = 20 if awake() + 105 < started() + STAGE0_DEADLINE else 5
    arch = batch([check_job(archive_name, "archive", 95 if count == 20 else 45, count)])
    if arch[archive_name]["watchdog"] == "time" and count == 20:
        archive_name, count = "archive_five", 5
        arch.update(batch([check_job(archive_name, "archive", 45, count)]))
    assert not arch[archive_name]["watchdog"]
    timing.update(arch)
    results = {name: read(output(job.name)) for name, job in jobs.items()}
    results["archive"] = read(output(archive_name))
    assert results["toys"]["status"] == results["wrong"]["status"] == results["archive"]["status"] == "PASS"
    assert all(results[f"planted_{label}_{arm}"]["status"] == "SAT" for label in answers for arm in ENGINES)
    assert awake() < started() + STAGE0_DEADLINE
    checkpoint("STAGE0", status="PASS", results=results, timing=timing, largest=largest,
               first_checks_exact_messages=108, archived_samples=count)


def versions():
    return dict(python=sys.version.split()[0], pysat=version("python-sat"), numpy=version("numpy"))


def freeze():
    stage = read(OUT / "STAGE0.json")
    assert stage["status"] == "PASS"
    assert awake() < started() + STAGE0_DEADLINE
    old = read(OLD_EAGER / "PINS.json")
    typeprobe = read(TYPEPROBE / "PINS.json")
    assert versions() == typeprobe["versions"]
    copies = [
        source_pin("cd3353196", "scripts/cg1426_pool.py", SCRIPTS / "kn25_1493_lazy.py"),
        source_pin("1741ad1cc", "scripts/ep1490_engine.py", SCRIPTS / "kn25_1493_eager.py"),
    ]
    assert git("rev-parse", "693c3c04b:scripts/cg1426_pool.py").decode().strip() == copies[0]["git_blob"]
    assert git("show", "693c3c04b:scripts/tp1488_run.py").find(b"engine = ENGINE if baseline") >= 0
    files = {spec["path"]: spec for spec in (*old["engine_dependencies"], *old["selector_files"],
                                           old["selector"], *typeprobe["dependencies"])
             if not spec["path"].startswith("generated/")}
    for path in ("scripts/w4r1482_paths.py", "scripts/ds1484_packets.py", "scripts/fg1412_sources.py",
                 "scripts/fg1389_sources.py", "scripts/lf1458_family.py", "scripts/pf1474_panel.py",
                 "scripts/ds1484_watch.py", "scripts/cn1420_run.py",
                 "results/freshgate716c_1412_20261118/GENERATION_FREEZE.json"):
        assert git("show", f"1741ad1cc:{path}") == Path(path).read_bytes()
        files[path] = pin(path)
    for spec in files.values():
        verify(spec)
    fresh = SCRIPTS / "kn25_1493_fresh.py"
    paths = [SCRIPTS / f"kn25_1493_{name}.py" for name in
             ("lazy", "eager", "watch", "inputs", "checks", "grade", "run", "fresh")]
    assert fresh.is_file()
    receipts = [OUT / f"{name}.json" for name in ("START", "STAGE0_START", "CONTROL_INPUTS", "SIZE", "STAGE0")]
    receipts += [path for name in ("ESTIMATE_INITIAL_STOP", "ESTIMATE_SPLIT_STOP", "SUPPLIED_INITIAL_STOP", "ARCHIVE_INITIAL_STOP", "STAGE0_RESUME")
                 if (path := OUT / f"{name}.json").is_file()]
    checkpoint("FREEZE", status="FROZEN", law="L1249", cards=29, supplied_floor_readers=READERS,
               supplied_card_names=0, prefix_fraction="2/5", prefixes=PREFIXES, lengths=LENGTHS,
               known=sum(PREFIXES), total=TOTAL, settings=dict(lazy="adaptive, B, no type or phase oracle",
               eager="E+P"), copies=copies, deps=list(files.values()), sources=list(map(pin, paths)),
               receipts=list(map(pin, receipts)), versions=versions(), pool_limit_per_engine=TEXT_CAP,
               workers=2, memory_watchdog_bytes=4*GIB, disk_floor_bytes=6*GIB,
               stage_seconds_per_child=dict(pilot=600, dev=1200, fresh=1200),
               order=dict(pilot=PILOT, dev=(NULL, *DEV), null=NULL),
               union="Eligible certificates in lazy encounter order then eager encounter order, deduplicated "
                     "by full plaintext; rank ties by this encounter order; frozen C1 only.",
               c1=dict(implementation="scripts/pf1474_select.py", ranked_candidates=20, r2_max_spread=.02,
                       guarded_r0_gap=.00533242767891994, old4_floor=FLOOR, min_correct=MINIMUM,
                       worst_message_floors=read("results/guard38_1404_20261118/GUARD_THRESHOLDS.json")
                       ["cutoffs"]["worst_message"],
                       require_legal_witness_and_exact_nine=True, min_passes=3, planted_cases=4,
                       null="Both jobs reach evaluable endpoints, no C1 return, no certificate at the four-gram floor."),
               pilot_admission="Either pilot has a legal >=1007 certificate or a union C1 return, "
                               "or the lazy EN_a best is >=1014 (999+15).",
               cutoff="Child awake time includes startup; eligible records stamped within budget and below 4 GiB.",
               drop_order=["20 archived certificates reduced to 5", "eager arm on Finnish dev pair"],
               synthetic_only=True)
    publish([*paths, *receipts, OUT / "FREEZE.json"], "Freeze two Noita puzzle solvers at two-fifths known")


def verify_freeze():
    frozen = OUT / "FREEZE.json"
    published(frozen)
    spec = read(frozen)
    assert versions() == spec["versions"]
    for item in (*spec["sources"], *spec["deps"], *spec["receipts"]):
        verify(item)
    control = read(OUT / "CONTROL_INPUTS.json")
    for asset in control["assets"]:
        verify(asset)
    return control


def run_job(stage, label, cap, entry, arm, solver_workspace):
    name = f"{stage}_{label}_{arm}"
    packet = verify(entry["packet"])["path"]
    root = verify(entry["root"])["path"]
    engine = SCRIPTS / f"kn25_1493_{arm}.py"
    dest = output(name).resolve()
    if solver_workspace is not None:
        engine = solver_workspace / engine
        packet = solver_workspace / "inputs" / Path(packet).name
        root = solver_workspace / "inputs" / Path(root).name
    if arm == "lazy":
        def command(start):
            return [PYTHON, "-B", engine, "solve", "B", packet, root, dest, start + cap - .8,
                    TEXT_CAP, start, "adaptive"]
    else:
        def command(start):
            return [PYTHON, "-B", engine, packet, root, dest, start + cap - .8,
                    TEXT_CAP, start, "E+P"]
    return Job(name, cap, command, observe_lazy=arm == "lazy", cwd=solver_workspace)


def search(stage, entries, labels, cap, *, dropped=(), solver_workspace=None):
    job_sets = {label: {arm: run_job(stage, label, cap, entries[label], arm, solver_workspace) for arm in ENGINES
                        if (label, arm) not in dropped} for label in labels}
    paired = [[label] for label in labels if len(job_sets[label]) == 2]
    singles = [label for label in labels if len(job_sets[label]) == 1]
    batches = [*paired, *(singles[i:i + 2] for i in range(0, len(singles), 2))]
    combined = {}
    for group in batches:
        timings = batch(job for label in group for job in job_sets[label].values()
                        if not output(job.name + ".timing").is_file())
        for label in group:
            prior = OUT / f"{stage.upper()}_{label}_SEAL.json"
            if prior.is_file():
                combined[label] = read(prior)["engines"]
                for row in combined[label].values():
                    if row["output"]:
                        verify(row["output"])
                continue
            seals = {}
            for arm, job in job_sets[label].items():
                path = output(job.name)
                seals[arm] = dict(output=pin(path) if path.is_file() else None,
                                  timing=timings.get(job.name) or read(output(job.name + ".timing")))
            combined[label] = seals
            checkpoint(f"{stage.upper()}_{label}_SEAL", status="SEALED", engines=seals)
    checkpoint(stage.upper() + "_SEAL", status="SEALED", cases=combined, omitted=list(dropped))
    return combined


def old_pilot():
    grade = {row["case"]: row["arms"]["B"] for row in read(TYPEPROBE / "STAGE1.json")["cases"]}
    old_eager = read(OLD_EAGER / "STAGE1.json")["cases"]
    results = {}
    for label in PILOT:
        frozen = read(TYPEPROBE / f"STAGE1_{label}_SEALED.json")["rows"]["B"]
        raw = read(historical(frozen["output"]))
        assert raw["certificates"]
        results[label] = dict(lazy=dict(
            certificates=grade[label]["pool"], best_correct=grade[label]["best"], C1=grade[label]["C1"],
            first_model_seconds=raw.get("first_model_seconds"),
            first_certificate_seconds=raw["certificates"][0]["seconds"] + raw["solver_startup_seconds"],
            peak_rss_bytes=frozen["timing"]["peak_rss_bytes"]))
        if label in old_eager:
            results[label]["eager"] = {name: old_eager[label][name] for name in
                                       ("certificates", "best_correct", "C1", "first_model_seconds",
                                        "first_certificate_seconds", "peak_rss_bytes")}
    return results


def opened_grades(stage, control, labels, cap, *, dropped=()):
    from kn25_1493_grade import grade_all, select_all

    environment()
    sealed = search(stage, control["cases"], labels, cap, dropped=dropped)
    pools, selections = select_all(stage, control["cases"], sealed)
    answers = {label: read(verify(spec["answer"])["path"]) for label, spec in control["answers"].items()
               if label in labels}
    return grade_all(pools, selections, answers, MINIMUM)


def pilot():
    control = verify_freeze()
    checkpoint("STAGE1_START", status="RUNNING", labels=PILOT, budget_seconds=600)
    grades = opened_grades("pilot", control, PILOT, 600)
    certificates_at_98 = any((arm["best_correct"] or 0) >= MINIMUM for row in grades.values()
                             for arm in row["arms"].values())
    c1_returns = any(row["C1"] for row in grades.values())
    improvement = (grades["dev_EN_a"]["arms"]["lazy"]["best_correct"] or 0) >= 999 + 15
    proceed = certificates_at_98 or c1_returns or improvement
    checkpoint("STAGE1", status="GO" if proceed else "PILOT_STOP", cases=grades,
               certificates_at_98=certificates_at_98, c1_returns=c1_returns,
               en_a_improved_at_least_15=improvement, archived_3_8=old_pilot())


def development():
    assert read(OUT / "STAGE1.json")["status"] == "GO"
    control = verify_freeze()
    # Each pair occupies one 1200-second slot. Reduce two Finnish pairs to
    # sequential single-engine jobs only if this restores the time budget.
    dropped = ()
    labels = (NULL, *DEV)
    if remaining() < 5 * 1200 + 300:
        dropped = tuple((label, "eager") for label in DEV if control["cases"][label]["language"] == "fi")
    checkpoint("STAGE2_START", status="RUNNING", labels=labels, omitted=dropped, budget_seconds=1200)
    grades = opened_grades("dev", control, labels, 1200, dropped=dropped)
    passes = sum(grades[label]["passed"] for label in DEV)
    silent = grades[NULL]["null_silent"]
    checkpoint("STAGE2", status="PASS" if passes >= 3 and silent else "FAIL", cases=grades,
               c1_passes=passes, null_silent=silent, omitted=dropped)


if __name__ == "__main__":
    assert Path(sys.executable) == PYTHON
    environment()
    action, = sys.argv[1:]
    try:
        {"stage0": stage0, "freeze": freeze, "pilot": pilot, "dev": development}[action]()
    except Exception as error:
        checkpoint(action.upper() + "_ERROR", status="ERROR", error=repr(error))
        raise
