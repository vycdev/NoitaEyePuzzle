"""Stage and audit the frozen hybrid search on synthetic L1249 packets only."""
from importlib.metadata import version
from pathlib import Path
import difflib
import subprocess
import sys

from hy1497_case import load_case
from hy1497_engine import EAGER_MESSAGES
from hy1497_io import pin, read, verify, write
from hy1497_packets import graph
from hy1497_watch import GIB, Job, OUT, PYTHON, WORK, checkpoint, remaining, setup, supervise

LANE2 = Path.cwd().with_name("NoitaEyePuzzle-lane2")
EAGER = Path("results/eplus38_1490_20261120")
KNOWN25 = Path("results/known25_1493_20261120")
TYPEPROBE = Path("results/typeprobe38_1488_20261120")
ARMS = tuple(EAGER_MESSAGES)
PILOT = ("dev_EN_a", "opened_en0")
DEV = ("dev_EN_a", "dev_EN_c", "dev_en1", "dev_fi0")
SHUFFLE = "null_en"
CONTRAST = "sanity_dev_EN_c"
PREFIXES = (37, 38, 44, 38, 51, 46, 44, 45, 42)
MINIMUM = 1007
TEXT_CAP = 400
SOLVE_CAP = 1200
FLOOR = -2.46


def output(name):
    return WORK / "outputs" / f"{name}.json"


def batch(jobs):
    def lane(queue):
        for job in queue:
            print("Starting", job.name, flush=True)
            yield job

    queues = [jobs[i::2] for i in range(min(2, len(jobs)))]
    if queues:
        supervise(**{str(i): lane(queue) for i, queue in enumerate(queues)})
    return {job.name: read(output(job.name + ".timing")) for job in jobs}


def relocate(item, base):
    return verify(dict(item, path=str(base / item["path"])))


def intake():
    previous = read(EAGER / "FREEZE.json")
    assert previous["known_prefixes"] == list(PREFIXES) and previous["dev"] == list(DEV)
    assert SHUFFLE in previous["shuffles"]
    old = read(EAGER / "CONTROL_INPUTS.json")["cases"]
    pins = read(EAGER / "PINS.json")
    cases = {label: old[label] for label in (*DEV, "opened_en0", "opened_en1")}
    cases[SHUFFLE] = pins["cases"][SHUFFLE]
    for label, entry in cases.items():
        case = load_case(verify(entry["clause"])["path"])
        root = read(verify(entry["root"])["path"])
        assert (case.n, case.a, len(case.crib), sum(map(len, case.crib))) == (29, 27, 9, 1027)
        assert case.readers == previous["readers"] and not case.names
        assert all(all(x is not None for x in line[:k]) and all(x is None for x in line[k:])
                   for line, k in zip(case.crib, PREFIXES, strict=True))
        if root["status"] == "ROOT_COMPLETE":
            assert len(root["root_domains"]) == (graph(case.packet())[0] + case.a) * case.n
        else:
            assert root["status"] == "UNSAT" and label == SHUFFLE
        if "answer" in entry:
            verify(entry["answer"])
        for item in entry.get("archived_outputs", ()):
            verify(item["path"])
            if "metadata" in item:
                verify(item["metadata"])
    contrast = read(KNOWN25 / "CONTROL_INPUTS.json")
    row = contrast["cases"]["dev_EN_c"]
    cases[CONTRAST] = dict(clause=relocate(row["packet"], LANE2), root=relocate(row["root"], LANE2),
                           answer=relocate(contrast["answers"]["dev_EN_c"]["answer"], LANE2))
    case = load_case(cases[CONTRAST]["clause"]["path"])
    assert (case.n, case.a) == (29, 27) and not case.names
    assert sum(x is not None for line in case.crib for x in line) == 410
    files = [verify(item) for item in pins["selector_files"]]
    stock = {Path(item["path"]).name: item["sha256"] for item in files}
    assert all(stock[Path(item["path"]).name] == item["sha256"] for item in contrast["assets"])
    return checkpoint("INPUTS", status="PINNED", cases=cases, count_order=list(cases),
                      selector=verify(pins["selector"]), selector_files=files,
                      provenance=[pin(EAGER / filename) for filename in ("FREEZE.json", "CONTROL_INPUTS.json", "REPRODUCE.md")]
                      + [pin(KNOWN25 / filename) for filename in ("FREEZE.json", "CONTROL_INPUTS.json", "STAGE2.json")])


def check_job(name, mode, cap, *extra):
    return Job(name, cap, lambda _: [PYTHON, "-B", "scripts/hy1497_checks.py", mode,
                                     output(name), OUT / "INPUTS.json", *extra])


def counts():
    checkpoint("STAGE0_START", status="RUNNING")
    intake()
    jobs = [check_job("size_" + arm, "estimate", 420, arm) for arm in ARMS]
    timing = batch(jobs)
    assert all(row["returncode"] == 0 and row["watchdog"] is None for row in timing.values())
    sizes = {arm: read(output("size_" + arm)) for arm in ARMS}
    # The previous eager estimate used 604 bytes per fully routed clause.
    # Reserve 800 per clause, plus 128 MiB for replay and blocking state.
    estimates = {arm: max(800 * row["full_routes"]["clauses"] + (128 << 20)
                          for row in data.values()) for arm, data in sizes.items()}
    good = all(value < 3.5 * GIB for value in estimates.values())
    checkpoint("SIZE", status="PASS" if good else "ESTIMATE_STOP", sizes=sizes,
               estimated_peak_rss_bytes=estimates, bytes_per_fully_routed_clause=800,
               extra_bytes=128 << 20, timing=timing)
    assert good, estimates


def controls():
    assert read(OUT / "SIZE.json")["status"] == "PASS"
    cases = read(OUT / "INPUTS.json")["cases"]
    checkpoint("STAGE0_CONTROLS_START", status="RUNNING")
    jobs = []
    for kind, cap, labels in (("toys", 420, [""]), ("wrong", 180, [""]),
                              ("archive", 240, [label for label in cases if label in (*DEV, "opened_en0", "opened_en1")])):
        for label in labels:
            for arm in ARMS:
                name = "_".join(filter(None, (kind, label, arm)))
                jobs.append(check_job(name, kind, cap, *([label] if label else []), arm))
    timing = batch(jobs)
    assert all(row["returncode"] == 0 and row["watchdog"] is None for row in timing.values()), timing
    results = {job.name: read(output(job.name)) for job in jobs}
    totals = {arm: {str(step): sum(result.get("samples", {}).get(str(step), 0)
                                   for name, result in results.items() if name.endswith(arm))
                    for step in (1485, 1488)} for arm in ARMS}
    assert all(sum(row.values()) >= 50 and min(row.values()) > 0 for row in totals.values())
    checkpoint("STAGE0", status="PASS", checks=results, archived_by_step=totals,
               peak_rss_bytes=max(row["peak_rss_bytes"] for row in timing.values()), timing=timing)


def toy_addendum():
    assert read(OUT / "STAGE0.json")["status"] == "PASS"
    jobs = [check_job(f"targeted_toys_{arm}", "toys", 420, arm) for arm in ARMS]
    timing = batch(jobs)
    assert all(row["returncode"] == 0 and row["watchdog"] is None for row in timing.values())
    checkpoint("STAGE0_TOYS_ADDENDUM", status="PASS", checks={job.name: read(output(job.name)) for job in jobs},
               timing=timing)


def git(*args, capture=False):
    return subprocess.run(["git", *args], check=True, text=True, capture_output=capture, timeout=120)


def publish(paths, message):
    git("add", "--", *map(str, paths))
    subprocess.run([PYTHON, "-B", "scripts/check_artifact_budget.py"], check=True, timeout=60)
    git("commit", "-m", message)
    for attempt in range(5):
        push = subprocess.run(["git", "push", "origin", "main"], text=True, capture_output=True, timeout=120)
        if push.returncode == 0:
            print(push.stderr, end="", flush=True)
            return
        print(push.stderr, end="", flush=True)
        if attempt == 4 or not any(term in push.stderr for term in ("fetch first", "non-fast-forward")):
            raise RuntimeError(f"Could not publish commit: {push.stderr.strip()}")
        git("pull", "--rebase", "origin", "main")


def published(path):
    assert git("show", f"origin/main:{path}", capture=True).stdout == path.read_text(), path


def build_patch():
    upstream = read(OUT / "UPSTREAM.json")
    chunks = []
    for local, record in upstream.items():
        source = subprocess.check_output(["git", "show", record["ref"]], timeout=20)
        assert source == (WORK / "upstream" / local).read_bytes()
        chunks.extend(difflib.unified_diff(source.decode().splitlines(keepends=True),
                                         (Path("scripts") / local).read_text().splitlines(keepends=True),
                                         fromfile=f"a/scripts/{local}", tofile=f"b/scripts/{local}"))
    for path in sorted(Path("scripts").glob("hy1497_*.py")):
        if path.name not in upstream:
            chunks.extend(difflib.unified_diff([], path.read_text().splitlines(keepends=True),
                                             fromfile="/dev/null", tofile=f"b/{path}"))
    (OUT / "PORT.patch").write_text("".join(chunks))


def freeze():
    from hy1497_union import archive_pins

    assert read(OUT / "STAGE0.json")["status"] == "PASS"
    provenance = read(OUT / "INPUTS.json")
    build_patch()
    sources = sorted(Path("scripts").glob("hy1497_*.py"))
    receipts = [OUT / f"{name}.json" for name in ("START", "STAGE0_INITIAL_START", "STAGE0_START", "UPSTREAM", "INPUTS",
                                                   "SIZE", "STAGE0_CONTROLS_START", "STAGE0_CONTROLS_INITIAL_START",
                                                   "STAGE0_INITIAL_TOY_ERROR", "STAGE0_TOYS_ADDENDUM", "STAGE0")]
    receipts.extend([OUT / "PORT.patch", OUT / "REPRODUCE.md"])
    checkpoint("FREEZE", status="FROZEN", sources=[pin(path) for path in sources],
               receipts=[pin(path) for path in receipts],
               selector=provenance["selector"], selector_files=provenance["selector_files"],
               versions={name: version(name) for name in ("python-sat", "numpy")}, python=sys.version.split()[0],
               law="L1249", cards=29, readers=[29 * x // 27 for x in range(27)], supplied_names=0,
               prefixes=PREFIXES, known=sum(PREFIXES), engine="compact E+P shared key and known prefix, lazy B loop",
               arms={arm: [i + 1 for i in cells] for arm, cells in EAGER_MESSAGES.items()},
               pilot_cases=PILOT, dev=DEV, shuffle=SHUFFLE, contrast=CONTRAST,
               pilot_admission="Any opened_en0 certificate or EN_a C1 >=1007 or EN_a best >=1010. H59 if both.",
               pilot_awake_seconds=SOLVE_CAP, contrast_awake_seconds=600, panel_awake_seconds=SOLVE_CAP,
               text_cap=TEXT_CAP, thresholds=dict(correct=MINIMUM, plants=3, exact_messages=9, readable_4gram=FLOOR),
               union="report only, archive order 1426 then 1488 B, followed by hybrid",
               union_sources=archive_pins(provenance["cases"]),
               fresh="Stage 2 PASS only. Four unused works, two Finnish works published after 1870, plus one matched suffix shuffle. Seal before search and seal outputs and picks before grading. Handoff if below 100 minutes at entry.",
               drop_order=["fresh search", "union report", "sanity contrast"],
               workers=2, per_child_rss_limit=4 * GIB, synthetic_only=True)
    publish([*sources, *receipts, OUT / "FREEZE.json"], "Freeze the hybrid 29-card puzzle pilot")


def verify_freeze():
    path = OUT / "FREEZE.json"
    published(path)
    frozen = read(path)
    for family in ("sources", "receipts", "selector_files"):
        for item in frozen[family]:
            verify(item)
    verify(frozen["selector"])
    assert read(KNOWN25 / "FREEZE.json")["c1"]["implementation"] == "scripts/pf1474_select.py"
    return frozen


def search_set(prefix, entries, settings, solver_dir=None):
    jobs = []
    children = {}
    for name, label, arm, cap in settings:
        entry = entries[label]
        clause, root = (Path(verify(entry[field])["path"]).resolve() for field in ("clause", "root"))
        tag = f"{prefix}_{name}"
        target = output(tag).resolve()
        engine = ((solver_dir or Path.cwd()) / "scripts" / "hy1497_engine.py").resolve()
        children[name] = (tag, target, label, arm)

        def command(invoked, target=target, clause=clause, root=root, cap=cap, arm=arm, engine=engine):
            return [PYTHON, "-B", engine, clause, root, target, invoked + cap, TEXT_CAP, invoked, arm]

        jobs.append(Job(tag, cap, command, cwd=solver_dir))
    timings = batch(jobs)
    seals = {name: dict(case=label, arm=arm, input=entries[label]["clause"], root=entries[label]["root"],
                        output=pin(target) if target.is_file() else None, timing=timings[tag])
             for name, (tag, target, label, arm) in children.items()}
    checkpoint(prefix.upper() + "_SEAL", status="SEALED", cases=seals)
    return seals


def baseline():
    old = read(EAGER / "STAGE1.json")
    prior = read(KNOWN25 / "STAGE2.json")["cases"]["dev_EN_c"]
    records = {}
    for label in PILOT:
        eager = dict(old["cases"][label], budget_seconds=600)
        lazy = dict(old["comparisons"][label]["1488"]["B"], budget_seconds=600)
        raw = read(verify(lazy["output"])["path"])
        lazy["complete_sat_models"] = raw["complete_sat_models"]
        lazy["initial_cnf"] = raw["initial_cnf"]
        records[label] = {"E+P": eager, "lazy_B": lazy}
    return dict(records, **{CONTRAST: dict(prior, budget_seconds=1200)})


def stage1():
    from hy1497_grade import answers, grade_all, pick_all

    verify_freeze()
    entries = read(OUT / "INPUTS.json")["cases"]
    include_contrast = remaining() > 2 * SOLVE_CAP + 600 + 3 * SOLVE_CAP + 900
    settings = [(f"{arm}_{label}", label, arm, SOLVE_CAP) for label in PILOT for arm in ARMS]
    if include_contrast:
        settings.append(("H59_" + CONTRAST, CONTRAST, "H59", 600))
    checkpoint("STAGE1_START", status="RUNNING", settings=settings, contrast_included=include_contrast)
    seals = search_set("pilot", entries, settings)
    decisions, pools = pick_all("pilot", entries, seals, pilot=True)
    grades = grade_all(seals, decisions, pools, answers(entries), MINIMUM)
    admitted = {}
    for arm in ARMS:
        dev, opened = (grades[f"{arm}_{label}"]["full"] for label in PILOT)
        admitted[arm] = dict(opened_certificate=opened["certificates"] > 0, C1_98=dev["passed"],
                             best_1010=(dev["best_correct"] or 0) >= 1010)
    selected = next((arm for arm in ARMS if any(admitted[arm].values())), None)
    return checkpoint("STAGE1", status="CONTINUE" if selected else "STOP", arm=selected,
                      admission=admitted, cases=grades, archived_baselines=baseline(),
                      contrast_included=include_contrast)


def stage2():
    from hy1497_grade import answers, grade_all, pick_all

    verify_freeze()
    pilot = read(OUT / "STAGE1.json")
    if pilot["status"] != "CONTINUE":
        return checkpoint("STAGE2", status="CLOSED_BY_PILOT", searched=0)
    assert remaining() >= 3 * SOLVE_CAP + 360
    entries = read(OUT / "INPUTS.json")["cases"]
    arm = pilot["arm"]
    labels = (*DEV, SHUFFLE)
    # The development budget starts with a fresh child even for EN_a.
    settings = [(label, label, arm, SOLVE_CAP) for label in labels]
    checkpoint("STAGE2_START", status="RUNNING", settings=settings, arm=arm)
    seals = search_set("panel", entries, settings)
    decisions, pools = pick_all("panel", entries, seals)
    grade = grade_all(seals, decisions, pools, answers(entries), MINIMUM)
    passes = sum(grade[label]["full"]["passed"] for label in DEV)
    silent = grade[SHUFFLE]["full"]["null_silent"]
    return checkpoint("STAGE2", status="PASS" if passes >= 3 and silent else "FAIL", cases=grade,
                      c1_passes=passes, null_silent=silent, arm=arm)


if __name__ == "__main__":
    setup()
    action, = sys.argv[1:]
    try:
        {"counts": counts, "controls": controls, "toys": toy_addendum, "freeze": freeze, "pilot": stage1, "panel": stage2}[action]()
    except Exception as error:
        checkpoint(action.upper() + "_ERROR", status="ERROR", error=repr(error))
        raise
