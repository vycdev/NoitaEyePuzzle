"""Run the frozen eager puzzle engine on the opened 29-card practice inputs."""
from dataclasses import replace
from hashlib import sha256
from importlib.metadata import version
from pathlib import Path
import subprocess
import sys

from ep1490_inputs import controls

from ep1490_watch import GIB, Job, OUT, PYTHON, WORK, checkpoint, initialize_clock, remaining, setup, supervise
from cl1466_engine import load_case
from ds1484_packets import graph, replay
from sc1409_replay_io import native_input, pin, read, text_hash, verify, write

ROOT = Path.cwd()
LANE2 = ROOT.with_name("NoitaEyePuzzle-lane2")
SOURCE = Path("results/frontier38_1477_20261119")
TRACE = Path("results/trace38_1480_20261119")
TEXTFIRST = Path("results/textfirst38_1485_20261119")
TYPEPROBE = Path("results/typeprobe38_1488_20261120")
UPSTREAM = WORK / "upstream"
REVISION = "b06879a83b24d2484e07ba5718fd71852a42fd75"
UPSTREAM_OUT = "results/eagersuffix30_1487_20261120"
OPENED = ("opened_en0", "opened_en1", "opened_fi0", "opened_fi1")
DEV = ("dev_EN_a", "dev_EN_c", "dev_en1", "dev_fi0")
NULLS = ("null_en", "null_fi")
PILOT = ("dev_EN_a", "opened_en0")
MINIMUM = 1007
CAP_TEXT = 400
ARM = "E+P"
PREFIXES = (37, 38, 44, 38, 51, 46, 44, 45, 42)


def output(label):
    return WORK / "outputs" / f"{label}.json"


def batch(jobs):
    def lane(queue):
        for job in queue:
            print("Starting", job.name, flush=True)
            yield job

    queues = [jobs[i::2] for i in range(min(len(jobs), 2))]
    if queues:
        supervise(**{str(i): lane(queue) for i, queue in enumerate(queues)})
    return {job.name: read(output(job.name + ".timing")) for job in jobs}


def historical(spec, alternate=LANE2):
    path = Path(spec["path"])
    if not path.is_file():
        path = alternate / path
    actual = pin(path)
    assert all(actual[key] == spec[key] for key in ("bytes", "sha256")), (spec, actual)
    return actual


def original_pins():
    paths = {f"scripts/es1487_{part}.py": UPSTREAM / f"ep1490_{part}.py"
             for part in ("engine", "run", "checks", "watch")}
    paths.update({f"{UPSTREAM_OUT}/{name}.json": UPSTREAM / f"{name}.json"
                  for name in ("PINS", "SIZE", "STAGE0", "STAGE1", "STAGE2")})
    records = {}
    for origin, local in paths.items():
        data = local.read_bytes()
        oid = sha256(data).hexdigest()
        blob = subprocess.check_output(["git", "hash-object", str(local)], text=True).strip()
        records[origin] = dict(bytes=len(data), sha256=oid, git_blob=blob)
    assert Path("scripts/ep1490_engine.py").read_bytes() == paths["scripts/es1487_engine.py"].read_bytes()
    return records


def prepare_roots(entries, receipt_name="ROOTS"):
    upstream = read(UPSTREAM / "PINS.json")
    stock = read(TYPEPROBE / "PINS.json")
    assert stock["root_source"]["sha256"] == upstream["files"][-1]["sha256"]
    root_binary = historical(stock["root_binary"])
    root_source = historical(stock["root_source"])
    jobs = []
    for label, entry in entries.items():
        case = load_case(entry["clause"]["path"])
        prefix = replace(case, crib=[line[:k] for line, k in zip(case.crib, PREFIXES, strict=True)],
                         ciphertext=[line[:k] for line, k in zip(case.ciphertext, PREFIXES, strict=True)])
        target = WORK / "inputs" / f"{label}.root.txt"
        root = WORK / "inputs" / f"{label}.root.json"
        native_input(prefix, target, 90)
        jobs.append(Job("root_" + label, 90, lambda _, target=target, root=root:
                        [root_binary["path"], target, root, "root"]))
    timing = batch(jobs)
    for label, entry in entries.items():
        path = WORK / "inputs" / f"{label}.root.json"
        root = read(path)
        assert timing["root_" + label]["watchdog"] is None
        if root["status"] == "ROOT_COMPLETE":
            case = load_case(entry["clause"]["path"])
            masks = root["root_domains"]
            assert len(masks) == (graph(case.packet())[0] + case.a) * case.n
            assert all(0 < mask < 1 << case.n for mask in masks)
        else:
            assert root["status"] == "UNSAT" and label.startswith("null_"), (label, root["status"])
        entry["root"] = pin(path)
    checkpoint(receipt_name, status="PASS", roots={label: entry["root"] for label, entry in entries.items()},
               timing=timing, binary=root_binary, source=root_source)
    return entries


def intake():
    provenance = read(TRACE / "PINS.json")
    receipts = [verify(item) for item in provenance["receipts"]]
    pins = read(SOURCE / "PINS.json")
    selector = read(verify(pins["freeze"])["path"])
    files = [verify(item) for item in (*selector["implementation"], *selector["scoring"], selector["guards"])]
    specs = read(SOURCE / "OPENED_INTAKE.json")
    inputs = {}
    for label in (*PILOT, *[x for x in OPENED + DEV + NULLS if x not in PILOT]):
        spec = specs[label]
        packet = verify(spec["clause"])
        case = load_case(packet["path"])
        assert (case.n, case.a, len(case.crib), sum(map(len, case.crib))) == (29, 27, 9, 1027)
        assert case.readers == spec["reader_coordinates"] == [29 * x // 27 for x in range(27)]
        assert all(all(x is not None for x in line[:k]) and all(x is None for x in line[k:])
                   for line, k in zip(case.crib, PREFIXES, strict=True))
        inputs[label] = dict(clause=packet)
    return inputs, receipts, files, pins["freeze"]


def check_job(name, mode, cap, *extra, manifest="PINS"):
    return Job(name, cap, lambda _: [PYTHON, "-B", "scripts/ep1490_checks.py", mode,
                                     output(name), OUT / f"{manifest}.json", *extra])


def start():
    checkpoint("STAGE0_START", status="RUNNING")
    entries, receipts, selector_files, selector = intake()
    prepare_roots(entries)
    # At fixed 29 cards and 642 hidden reads, rank candidate sizes by the
    # amount of reachable prefix support before exact count-only builds.
    def support(label):
        root = read(entries[label]["root"]["path"])
        return sum(m.bit_count() for m in root.get("root_domains", ()))

    count_order = sorted(entries, key=support, reverse=True)
    primary = original_pins()
    engine_files = [verify(item) for item in read(UPSTREAM / "PINS.json")["files"]
                    if item["path"].startswith("scripts/")]
    checkpoint("PINS", status="INPUTS_PINNED", upstream_revision=REVISION, upstream=primary,
               engine_dependencies=engine_files, receipts=receipts, selector=selector, selector_files=selector_files,
               cases=entries, count_order=count_order, stage1_seconds=600, stage2_seconds=1200,
               text_cap=CAP_TEXT, minimum_characters=MINIMUM, workers=2,
               disk_floor=6 * GIB, per_child_rss_limit=4 * GIB,
               pilot_progress="A 1007-character certificate, any C1 return, or any opened_en0 certificate.")
    timings = batch([check_job("estimate", "estimate", 300, ARM)])
    formulas = read(output("estimate"))
    history = read(UPSTREAM / "SIZE.json")
    largest = max(formulas, key=lambda label: formulas[label]["cnf"]["clauses"])
    clauses = formulas[largest]["cnf"]["clauses"]
    estimated = round(clauses * history["historical_peak_bytes_per_clause"])
    checkpoint("SIZE", status="ESTIMATED", arm=ARM, largest=largest, count_order=count_order, formulas=formulas,
               estimated_search_peak_bytes=estimated, historical_peak_bytes_per_clause=history["historical_peak_bytes_per_clause"],
               estimated_load_bytes=round(clauses * history["historical_load_bytes_per_clause"]), timing=timings)
    if estimated > 3.5 * GIB:
        checkpoint("STAGE0", status="MEMORY_PREFLIGHT_STOP", threshold_bytes=int(3.5 * GIB))
        return
    checkpoint("STAGE0_COUNT_DONE", status="PASS", next_stage="Toy and archived correctness checks")



def stage0():
    assert read(OUT / "STAGE0_COUNT_DONE.json")["status"] == "PASS"
    entries = read(OUT / "PINS.json")["cases"]
    checkpoint("STAGE0_CONTROLS_START", status="RUNNING")
    checks = controls(entries, WORK, OPENED, DEV, TEXTFIRST, TYPEPROBE, load_case, historical)
    checkpoint("CONTROL_INPUTS", status="PINNED", cases=checks)
    jobs = [check_job("toys", "toys", 300, ARM, manifest="CONTROL_INPUTS"),
            check_job("wrong", "wrong", 300, ARM, manifest="CONTROL_INPUTS")]
    jobs.extend(check_job("check_" + label, "archive", 800 if label == "dev_EN_a" else 220,
                          label, ARM, manifest="CONTROL_INPUTS") for label in (*DEV, *OPENED))
    timing = batch(jobs)
    assert all(row["reaped"] and row["watchdog"] is None for row in timing.values()), timing
    toys, wrong = (read(output(name)) for name in ("toys", "wrong"))
    assert len(toys["cases"]) == 12 and toys["replay_rejections"] == 0
    assert wrong["wrong_legal_row"] == "UNSAT" and wrong["prefix_compatible"]
    records = {label: read(output("check_" + label)) for label in OPENED + DEV}
    assert all(row["status"] == "PASS" and row["planted"] == "SAT" for row in records.values())
    counts = {step: sum(row["samples"].get(step, 0) for row in records.values()) for step in ("1485", "1488")}
    assert counts == {"1485": 50, "1488": 50}
    checkpoint("STAGE0", status="PASS", arm=ARM, toys=toys, wrong=wrong, supplied=records,
               archived_samples=counts, timing=timing, peak_rss_bytes=max(x["peak_rss_bytes"] for x in timing.values()))


def run_job(prefix, label, cap, entries):
    entry = entries[label]
    name = f"{prefix}_{label}"
    return Job(name, cap, lambda start: [PYTHON, "-B", "scripts/ep1490_engine.py", entry["clause"]["path"],
                                         entry["root"]["path"], output(name), start + cap - .8,
                                         CAP_TEXT, start, ARM])


def solve_panel(prefix, labels, cap, entries):
    jobs = [run_job(prefix, label, cap, entries) for label in labels]
    times = batch(jobs)
    seals = {}
    for label, job in zip(labels, jobs, strict=True):
        path = output(job.name)
        seals[label] = dict(output=pin(path) if path.is_file() else None, timing=times[job.name])
    checkpoint(prefix.upper() + "_SEAL", status="SEALED", cases=seals)
    return seals


def baseline_1488(label):
    rows = {}
    for stage in ("STAGE1", "ABSENT"):
        path = TYPEPROBE / f"{stage}_{label}_SEALED.json"
        for arm, item in read(path)["rows"].items():
            result = read(historical(item["output"])["path"])
            timing = item["timing"]
            records = [row for row in result.get("certificates", ()) if row["seconds"] +
                       result.get("solver_startup_seconds", 0) <= timing["cap_seconds"] and
                       row["peak_rss_bytes"] < 4 * GIB]
            startup = result.get("solver_startup_seconds", 0)
            rows[arm] = dict(certificates=len(records), status=item["status"],
                             first_model_seconds=result.get("first_model_seconds"),
                             first_certificate_seconds=records[0]["seconds"] + startup if records else None,
                             replay_rejections=result.get("rejected_partial_models"),
                             conflicts=result.get("sat", {}).get("conflicts"),
                             peak_rss_bytes=timing["peak_rss_bytes"], output=historical(item["output"]))
    return rows


def assert_published(file):
    for ref in ("HEAD", "origin/main"):
        assert subprocess.check_output(["git", "show", f"{ref}:{file}"], timeout=25) == file.read_bytes()


def git(*args):
    return subprocess.check_output(["git", "-c", "pack.threads=1", *args], text=True, timeout=80).strip()


def publish(paths, message):
    git("add", "--", *(str(path) for path in paths))
    subprocess.run([PYTHON, "-B", "scripts/check_artifact_budget.py"], check=True, timeout=60)
    git("diff", "--cached", "--check")
    print(git("commit", "-m", message), flush=True)
    for _ in range(10):
        result = subprocess.run(["git", "-c", "pack.threads=1", "push", "origin", "main"],
                                capture_output=True, text=True, timeout=80)
        if result.returncode == 0:
            print(result.stderr, flush=True)
            return git("rev-parse", "HEAD")
        if "non-fast-forward" not in result.stderr and "fetch first" not in result.stderr:
            raise RuntimeError(result.stderr)
        print(git("pull", "--rebase", "origin", "main"), flush=True)
    raise RuntimeError("Ten pushes collided with other lanes")


def versions():
    return dict(python=sys.version.split()[0], pysat=version("python-sat"), numpy=version("numpy"))


def verify_freeze():
    assert_published(OUT / "FREEZE.json")
    frozen = read(OUT / "FREEZE.json")
    assert versions() == frozen["versions"]
    for spec in [*frozen["source"], *frozen["receipts"]]:
        verify(spec)
    pins = read(OUT / "PINS.json")
    for spec in [*pins["engine_dependencies"], *pins["selector_files"], pins["selector"]]:
        verify(spec)
    for entry in pins["cases"].values():
        verify(entry["clause"])
        verify(entry["root"])
    return pins["cases"]


def freeze():
    assert read(OUT / "STAGE0.json")["status"] == "PASS"
    source = [Path("scripts") / f"ep1490_{name}.py" for name in
              ("engine", "watch", "checks", "run", "inputs", "grade", "union", "fresh")]
    patch = OUT / "PORT.patch"
    chunks = []
    for name in ("engine", "watch", "checks", "run"):
        old = UPSTREAM / f"ep1490_{name}.py"
        new = Path("scripts") / old.name
        diff = subprocess.run(["diff", "-U0", "--label", f"b06879a83:scripts/es1487_{name}.py",
                               "--label", str(new), old, new], capture_output=True, text=True, timeout=15)
        assert diff.returncode in (0, 1), diff.stderr
        if diff.stdout:
            chunks.append(diff.stdout)
    patch.write_text("".join(chunks))
    receipts = [OUT / f"{name}.json" for name in
                ("START", "STAGE0_START", "ROOTS", "PINS", "SIZE", "STAGE0_COUNT_DONE",
                 "STAGE0_CONTROLS_START", "CONTROL_INPUTS", "STAGE0")]
    checkpoint("FREEZE", status="FROZEN", source=[pin(path) for path in source],
               receipts=[pin(path) for path in [*receipts, patch]], versions=versions(),
               arm=ARM, cards=29, readers=[29*x//27 for x in range(27)], known_prefixes=PREFIXES,
               known=385, hidden=642, pilot_cases=PILOT, pilot_seconds=600, panel_seconds=1200,
               text_cap=CAP_TEXT, opened=OPENED, dev=DEV, shuffles=NULLS,
               gate_minimum=3, minimum_correct=MINIMUM, exact_messages=9, null_readability_floor=-2.46,
               selector="Pinned step 1474 C1 and C1-P. Pilot calls C1 only.",
               port="Search engine byte-for-byte identical. Its packet supplies card count and opening lengths.",
               fresh="After Stage 2 PASS only. Two EN, two FI, unused works, plus one shuffle. "
                     "Publish sources, framing, and success rule before drawing. "
                     "Publish givens before solving and output commitments before grading.")
    publish([*source, *receipts, patch, OUT / "FREEZE.json"], "Freeze E+P on 29-card three-eighths practice puzzles")


def stage1():
    from ep1490_grade import grade_panel, previous_trials

    setup()
    entries = verify_freeze()
    assert read(OUT / "STAGE0.json")["status"] == "PASS"
    checkpoint("STAGE1_START", status="RUNNING", labels=PILOT, cap_seconds=600)
    seals = solve_panel("pilot", PILOT, 600, entries)
    grades = grade_panel("pilot", entries, seals, use_proofs=False)
    comparisons = previous_trials(PILOT, entries, baseline_1488)
    go = (any((row["best_correct"] or 0) >= MINIMUM or row["C1"] for row in grades.values())
          or grades["opened_en0"]["certificates"] > 0)
    checkpoint("STAGE1", status="CONTINUE" if go else "STOP_RULE", cases=grades, comparisons=comparisons)
    if not go:
        checkpoint("STAGE2", status="HELD_BY_PILOT", opened_run=0, dev_run=0, nulls_run=0, union_run=False)
        checkpoint("STAGE3", status="HELD_BY_STAGE2", packets_generated=0, solver_calls=0)


def stage2():
    from ep1490_grade import grade_panel

    setup()
    entries = verify_freeze()
    assert read(OUT / "STAGE1.json")["status"] == "CONTINUE"
    checkpoint("STAGE2_START", status="RUNNING", opened=OPENED, dev=DEV, nulls=NULLS,
               cap_seconds=1200, text_cap=CAP_TEXT)
    labels = [*OPENED, *DEV, *NULLS]
    dropped = []
    if remaining() < 5 * 1200 + 240:
        labels.remove(NULLS[1])
        dropped.append(NULLS[1])
    seals = solve_panel("panel", labels, 1200, entries)
    grades = grade_panel("panel", entries, seals, use_proofs=True)
    counts = {group: {rule: sum(bool(grades[tag][rule]) and
                               grades[tag][rule]["correct"] >= MINIMUM for tag in tags)
                      for rule in ("C1", "C1_P")} for group, tags in (("opened", OPENED), ("dev", DEV))}
    nulls = {label: grades[label]["null_silent"] for label in NULLS if label in grades}
    passed = all(row["C1"] >= 3 for row in counts.values()) and len(nulls) == 2 and all(nulls.values())
    checkpoint("STAGE2", status="PASS" if passed else "FAIL" if not dropped else "TIME_LIMIT", cases=grades,
               counts=counts, nulls=nulls, dropped=dropped)
    if not passed:
        checkpoint("STAGE3", status="HELD_BY_STAGE2", packets_generated=0, solver_calls=0)


if __name__ == "__main__":
    setup()
    initialize_clock()
    {"start": start, "stage0": stage0, "freeze": freeze, "stage1": stage1, "stage2": stage2}[sys.argv[1]]()
