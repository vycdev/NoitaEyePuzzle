"""Freeze, run and seal the 30-card two-fifths Noita puzzle experiment."""
from importlib.metadata import version
from pathlib import Path
import sys

import kn25_1493_grade as grade
import kn25_1493_inputs as previous_inputs
import kn25_1493_run as previous
import kn25_1493_watch as watch
from ds1484_packets import graph, replay
from lb1394_common import LENGTHS, awake
from nm1399_run import physical
from sc1409_replay_io import pin, read, verify, write
from u3025_inputs import (
    ARCHIVE, CARDS, DECK, DEV, NULL, OUT, PILOT, PLANTS, PREFIXES, PREVIOUS, READERS,
    SHUFFLE_SEED, TOTAL, WORK, answers, prepare, runtime_assets,
)

ENGINES = ("lazy", "eager")
SCRIPT = Path("scripts")
CONTROL = OUT / "CONTROL_INPUTS.json"
FROZEN = OUT / "FREEZE.json"
MINIMUM = 1007
STAGE0_CAP = 3000
GIB = watch.GIB
RESERVE = watch.RESERVE
PYTHON = watch.PYTHON
batch, git, publish, published = previous.batch, previous.git, previous.publish, previous.published
checkpoint = watch.checkpoint


def remaining():
    return watch.started() + read(OUT / "START.json")["hard_seconds"] - awake()


def kill_child(process):
    # Neither engine nor the root exporter starts other processes.
    try:
        process.kill()
    except ProcessLookupError:
        pass


def setup():
    watch.WORK, watch.OUT = WORK, OUT
    watch.remaining, watch.terminate = remaining, kill_child
    previous.WORK, previous.OUT = WORK, OUT
    previous_inputs.WORK = WORK
    grade.WORK = WORK
    grade.c1.verify_key = replay_key
    previous.environment()
    (WORK / ".gitignore").write_text("*\n")


def replay_key(case, key):
    if "readers" in key:
        assert key["readers"] == case.readers
    physical(case.packet(), key, key["plaintext"], case.names, case.moves)
    return replay(case.packet(), key)


def output(tag):
    return WORK / "outputs" / f"{tag}.json"


def stage0_deadline():
    return watch.started() + STAGE0_CAP


def root_inputs(labels, cases, binary, *, stage0=False):
    entries = {label: {} for label in labels}
    timings = {}
    pending = []
    for tag in labels:
        spec, job = previous_inputs.serialize(tag, cases[tag], binary)
        if stage0:
            job.deadline = stage0_deadline()
        entries[tag] = spec
        if not output(job.name + ".timing").is_file():
            pending.append(job)
    timings.update(batch(pending))
    for tag, spec in entries.items():
        name = "root_" + tag
        timings[name] = read(output(name + ".timing"))
        assert timings[name]["watchdog"] is None
        path = Path(spec.pop("root_path"))
        masks = read(path)
        assert masks["status"] == "ROOT_COMPLETE"
        domains = masks["root_domains"]
        assert len(domains) == (graph(cases[tag].packet())[0] + 27) * CARDS
        assert all(0 < mask < 1 << CARDS for mask in domains)
        spec["root"] = pin(path)
    return entries, timings


def engine_job(stage, label, cap, entry, arm, *, cwd=None, limit=400):
    name = f"{stage}_{label}_{arm}"
    packet, root = (Path(verify(entry[field])["path"]).resolve() for field in ("packet", "root"))
    script = SCRIPT / f"u3025_{arm}.py"
    if cwd:
        script = cwd / script
    dest = output(name).resolve()

    def command(start):
        tail = [packet, root, dest, start + cap - .8, limit, start]
        if arm == "lazy":
            return [PYTHON, "-B", script, "solve", "B", *tail, "adaptive"]
        return [PYTHON, "-B", script, *tail, "E+P"]

    return watch.Job(name, cap, command, observe_lazy=arm == "lazy", cwd=cwd,
                     deadline=stage0_deadline() if stage.startswith("probe") else None)


def check_job(name, action, cap, *args):
    return watch.Job(name, cap, lambda _: [PYTHON, "-B", SCRIPT / "u3025_checks.py",
                                           action, output(name), CONTROL, *args],
                     deadline=stage0_deadline())


def pending_jobs(jobs):
    batch(job for job in jobs if not output(job.name + ".timing").is_file())
    return {job.name: read(output(job.name + ".timing")) for job in jobs}


def stage0():
    if not (OUT / "STAGE0_START.json").is_file():
        checkpoint("STAGE0_START", status="RUNNING", stage_deadline_seconds=STAGE0_CAP)
    if CONTROL.is_file():
        control = read(CONTROL)
    else:
        assets = runtime_assets()
        cases, entries, pilot_answers, archived = prepare()
        setup()
        roots, timing = root_inputs((*PILOT, *DEV), cases, WORK / "root_export", stage0=True)
        for tag in entries:
            entries[tag].update(roots[tag])
        control = checkpoint("CONTROL_INPUTS", status="FIXED", cases=entries, assets=assets,
                             pilot_answers=pilot_answers, archive_outputs=archived, root_timing=timing)

    basic = [check_job("root_lazy_count", "root", 240, "lazy"),
             check_job("root_eager_count", "root", 240, "eager")]
    timing = pending_jobs(basic)
    root_peak = timing["root_lazy_count"]["peak_rss_bytes"]
    roots = {job.name: read(output(job.name)) for job in basic if output(job.name).is_file()}
    if root_peak > int(3.5 * GIB):
        return checkpoint("STAGE0", status="MEMORY_PREFLIGHT_STOP", root_peak_bytes=root_peak,
                          roots=roots, timing=timing)

    probe = engine_job("probe", PILOT[0], 120, control["cases"][PILOT[0]], "lazy", limit=0)
    jobs = [
        probe, check_job("toys", "toys", 180),
        check_job("wrong_lazy", "wrong", 180, "lazy"), check_job("wrong_eager", "wrong", 180, "eager"),
        check_job("planted_lazy", "plant", 240, "lazy"), check_job("planted_eager", "plant", 240, "eager"),
        check_job("archive", "archive", 90),
    ]
    timing.update(pending_jobs(jobs))
    validated = {}
    for arm in ENGINES:
        name = "planted_" + arm
        if timing[name]["watchdog"] == "time":
            singleton = check_job(name + "_singleton", "plant", 120, arm, "singleton")
            timing.update(pending_jobs([singleton]))
            name = singleton.name
        validated[arm] = read(output(name))
        assert validated[arm]["status"] == "SAT" and not timing[name]["watchdog"]
    checks = {name: read(output(name)) for name in ("toys", "wrong_lazy", "wrong_eager", "archive")}
    assert all(row["status"] == "PASS" and not timing[name]["watchdog"] for name, row in checks.items())
    raw = read(output(probe.name)) if output(probe.name).exists() else {}
    if not raw:
        retry = engine_job("probe_retry", PILOT[0], 120, control["cases"][PILOT[0]], "lazy", limit=0)
        timing.update(pending_jobs([retry]))
        if output(retry.name).is_file():
            probe, raw = retry, read(output(retry.name))
    if raw:
        assert all(raw["initial_cnf"][key] == roots["root_lazy_count"]["cnf"][key]
                   for key in ("variables", "clauses", "literals"))
    assert awake() < stage0_deadline()
    return checkpoint("STAGE0", status="PASS", roots=roots, root_peak_bytes=root_peak,
                      planted=validated, checks=checks, profile=dict(
                          job=probe.name, status=raw.get("status"), initial_cnf=raw.get("initial_cnf"),
                          policy=raw.get("policy"), sample_seconds=120,
                          peak_rss_bytes=timing[probe.name]["peak_rss_bytes"]),
                      timing=timing)


def versions():
    return dict(python=sys.version.split()[0], pysat=version("python-sat"), numpy=version("numpy"))


def freeze():
    stage = read(OUT / "STAGE0.json")
    diagnostic = stage["status"] != "PASS"
    if not diagnostic:
        assert awake() < stage0_deadline(), "Stage 0 ran past its 50-minute deadline"
    base = PREVIOUS / "FREEZE.json"
    assert git("show", f"67c0e5b66:{base}") == base.read_bytes()
    old = read(base)
    assert versions() == old["versions"]
    dependencies = {row["path"]: row for row in (*old["deps"], *old["sources"])}
    for path in (DECK, ARCHIVE / "DEV_SEAL.json", ARCHIVE / "GATE_INPUTS.json",
                 Path("scripts/es1487_engine.py"), Path("scripts/es1487_checks.py"),
                 Path("scripts/ds1484_checks.py"), Path("scripts/cl1466_checks.py"),
                 Path("scripts/kn25_1498_fresh.py")):
        dependencies[str(path)] = pin(path)
    for spec in dependencies.values():
        verify(spec)
    originals = (
        ("lazy", SCRIPT / "kn25_1493_lazy.py", "67c0e5b66"),
        ("eager", SCRIPT / "es1487_engine.py", git("log", "-1", "--format=%H", "--",
                                                  "scripts/es1487_engine.py").decode().strip()),
    )
    engines = {}
    for arm, original, rev in originals:
        local = SCRIPT / f"u3025_{arm}.py"
        assert git("show", f"{rev}:{original}") == original.read_bytes() == local.read_bytes()
        engines[arm] = dict(copy=pin(local), original=str(original), commit=rev,
                            changes="None. Card count and reader positions come from the packet.")
    assert engines["eager"]["copy"]["sha256"] == old["copies"][1]["copy"]["sha256"]
    scripts = [SCRIPT / f"u3025_{name}.py" for name in ("lazy", "eager", "checks", "inputs", "run")]
    receipts = [OUT / f"{name}.json" for name in ("START", "STAGE0_START", "CONTROL_INPUTS", "STAGE0")]
    checkpoint("FREEZE", status="DIAGNOSTIC_ONLY" if diagnostic else "FROZEN", law="L1249",
               cards=CARDS, alphabet=27, supplied_floor_readers=READERS,
               supplied_card_names=0, prefix_fraction="2/5",
               prefix_rule="Round 2/5 of each message length to the nearest integer.",
               prefixes=PREFIXES, lengths=LENGTHS, known=sum(PREFIXES), total=TOTAL,
               prior_union=pin(base), engines=engines, settings=old["settings"], versions=versions(),
               sources=list(map(pin, scripts)), deps=list(dependencies.values()), receipts=list(map(pin, receipts)),
               pool_limit_per_engine=old["pool_limit_per_engine"], workers=2,
               memory_watchdog_bytes=4 * GIB, lazy_root_ceiling_bytes=int(3.5 * GIB),
               disk_floor_bytes=6 * GIB, stage_seconds_per_child=old["stage_seconds_per_child"],
               order=dict(pilot=PILOT, dev=DEV, dev_reduced=DEV[:-1],
                          fresh=("fresh_shuffle", "fresh_en0", "fresh_fi0", "fresh_en1", "fresh_fi1")),
               pilot_panel_selection="One English and one Finnish 1487 development plant with archived certificates.",
               development_panel="All four formerly sealed step-1487 plants, whose evaluations are already public.",
               development_shuffle=dict(parent="en0", seed=SHUFFLE_SEED,
                   rule="Independently shuffle each hidden ciphertext suffix, preserving counts and adjacency exclusion."),
               union=old["union"], c1=old["c1"],
               pilot_admission="Any of the two C1 returns has at least 1007 correct letters, "
                               "or any eligible engine certificate has at least 1010 correct letters.",
               watchdog_admission="Apply frozen C1 to each watchdog-stopped eligible snapshot. "
                                  "It enters the union only if R2 or the guarded fallback returns a text.",
               cutoff=old["cutoff"], fresh_minimum_remaining_seconds=6000,
               drop_order=["Seal Stage 3 for handoff", "Reduce Stage 2 to three plants plus shuffle, no PASS"],
               synthetic_only=True)
    publish([*scripts, *receipts, FROZEN], "Freeze the thirty-card Noita puzzle union at two-fifths known")
    published(FROZEN)


def verify_freeze():
    published(FROZEN)
    rule = read(FROZEN)
    assert versions() == rule["versions"]
    for item in (*rule["sources"], *rule["deps"], *rule["receipts"]):
        verify(item)
    control = read(CONTROL)
    for item in control["assets"]:
        verify(item)
    return rule, control


def seal_panel(stage, entries, labels, cap, arms=ENGINES, *, cwd=None):
    raw, admitted, checks = {}, {}, {}
    for label in labels:
        jobs = {arm: engine_job(stage, label, cap, entries[label], arm, cwd=cwd) for arm in arms}
        timing = pending_jobs(jobs.values())
        raw[label] = {
            arm: dict(output=pin(output(job.name)) if output(job.name).is_file() else None,
                      timing=timing[job.name])
            for arm, job in jobs.items()
        }
        assert all(row["timing"]["reaped"] for row in raw[label].values())
        admitted[label], checks[label] = previous_admission(grade, entries[label], raw[label])
        checkpoint(f"{stage.upper()}_{label}_SEAL", status="SEALED", engines=raw[label],
                   watchdog_checks=checks[label])
    checkpoint(stage.upper() + "_SEAL", status="SEALED", cases=raw, union_inputs=admitted,
               watchdog_checks=checks)
    grade.select_all(stage, entries, admitted)


def previous_admission(grades, entry, seals):
    # This is the watchdog admission used in the fresh step-1498 pass.
    from kn25_1498_fresh import arm_admission

    setup()
    return arm_admission(grades, entry, seals)


def evaluate(stage, entries, truth, null):
    seal = read(OUT / f"{stage.upper()}_SEAL.json")
    decisions = read(OUT / f"{stage.upper()}_DECISIONS.json")["cases"]
    pools = {tag: grade.solution_pool(entries[tag], seals)
             for tag, seals in seal["union_inputs"].items()}
    cases = grade.grade_all(pools, decisions, truth, MINIMUM)
    for tag, checks in seal["watchdog_checks"].items():
        for arm, row in checks.items():
            if not row["admitted"]:
                raw = grade.solution_pool(entries[tag], {arm: seal["cases"][tag][arm]})
                diagnostic = grade.grade_all({tag: raw}, {tag: dict(decisions[tag], C1=None)},
                                             truth, MINIMUM)[tag]["arms"][arm]
                cases[tag]["arms"][arm].update(diagnostic, eligible_for_union=False)
    if null is not None:
        cases[null]["null_silent"] = (cases[null]["C1"] is None and cases[null]["readable"] == 0)
    return cases


def pilot():
    rule, control = verify_freeze()
    arms = ENGINES if rule["status"] == "FROZEN" else ("eager",)
    cap = rule["stage_seconds_per_child"]["pilot"]
    assert remaining() > cap * len(PILOT) + RESERVE
    checkpoint("STAGE1_START", status="RUNNING", labels=PILOT, arms=arms, seconds_per_child=cap)
    seal_panel("pilot", control["cases"], PILOT, cap, arms)
    cases = evaluate("pilot", control["cases"], answers(control, PILOT, "pilot"), None)
    best = max((arm["best_correct"] or 0 for row in cases.values() for arm in row["arms"].values()))
    passes = sum(row["passed"] for row in cases.values())
    proceed = (passes or best >= 1010) and len(arms) == 2
    checkpoint("STAGE1", status="GO" if proceed else ("DIAGNOSTIC_ONLY" if len(arms) == 1 else "PILOT_STOP"),
               cases=cases, c1_passes=passes, best_certificate=best or None)


def seal_files(stage, labels):
    prefix = stage.upper()
    return [OUT / f"{prefix}_{name}.json" for name in (*[f"{label}_SEAL" for label in labels],
                                                       "SEAL", "DECISIONS")]


def development():
    assert read(OUT / "STAGE1.json")["status"] == "GO"
    rule, control = verify_freeze()
    cap = rule["stage_seconds_per_child"]["dev"]
    start = OUT / "STAGE2_START.json"
    if start.is_file():
        labels = tuple(read(start)["labels"])
    else:
        labels = DEV if remaining() >= cap * len(DEV) + 300 else DEV[:-1]
        assert remaining() >= cap * len(labels) + 300, "Time limit leaves fewer than four full Stage 2 slots"
        checkpoint("STAGE2_START", status="RUNNING", labels=labels,
                   omitted=[tag for tag in DEV if tag not in labels], seconds_per_child=cap)
    if not (OUT / "DEV_DECISIONS.json").exists():
        seal_panel("dev", control["cases"], labels, cap)
    files = seal_files("dev", labels)
    if git("ls-files", files[-1]).decode().strip() == "":
        publish([start, *files, *seal_files("pilot", PILOT), OUT / "STAGE1_START.json", OUT / "STAGE1.json"],
                "Seal the step 1501 puzzle development outputs and C1 decisions")
    for path in files[-2:]:
        published(path)
    checkpoint("DEV_GRADE_START", status="REPLAY",
               seal_commit=git("log", "-1", "--format=%H", "origin/main", "--", files[-1]).decode().strip())
    cases = evaluate("dev", control["cases"], answers(control, labels, "dev"), NULL)
    passes = sum(row["passed"] for row in cases.values())
    silent = cases[NULL]["null_silent"]
    status = ("PASS" if passes >= 3 and silent else "FAIL") if labels == DEV else "PARTIAL"
    checkpoint("STAGE2", status=status, cases=cases, c1_passes=passes,
               null_silent=silent, omitted=[tag for tag in DEV if tag not in labels])


if __name__ == "__main__":
    setup()
    assert Path(sys.executable) == PYTHON
    action, = sys.argv[1:]
    try:
        {"stage0": stage0, "freeze": freeze, "pilot": pilot, "dev": development}[action]()
    except Exception as error:
        checkpoint(action.upper() + "_ERROR", status="ERROR", error=repr(error))
        raise
