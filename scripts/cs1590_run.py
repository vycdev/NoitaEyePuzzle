"""Time and seal the synthetic W4 score search, then grade the sealed picks."""
from dataclasses import dataclass
from importlib.metadata import version
import os
from pathlib import Path
import resource
import shutil
import signal
import subprocess
import sys
from time import sleep

from cf1583_pins import cuts_of, mask
from cf1583_worker import prefix_packet
from cl1466_engine import load_case
from cs1590_pins import ENV, FIRST, OUT, POOL_TAGS, WORK, checkpoint, copy, pin, verify
from cs1590_worker import text_id
from fm1577_common import GIB, LENGTHS, PYTHON, ROOT, awake, read, replay, utc, write
from lr1434_score import Model
from sc1409_replay_io import text_hash
from wd1579_run import resident

CLOSEOUT = 300
TARGET = 1007
PILOT_LIMIT = 3000
DEV_GUIDES = tuple(WORK / "pins" / f"{tag}.json" for tag in POOL_TAGS[:2])
FACTS = WORK / "pins/dev-en-forced-values.json"


def input_path(tag):
    return WORK / "inputs" / f"{tag}.json"


def prefix_path(tag):
    return WORK / "pins" / f"CERT_{tag}-prefix.json"


def table(language, order):
    return WORK / "assets" / f"{'S' if order == 5 else 'lm'}_{language}.bin"


def end():
    data = read(OUT / "START.json")
    return data["start_awake"] + data["hard_awake_seconds"]


def available():
    return end()-CLOSEOUT-awake()


def safe_environment():
    os.environ.update(ENV)
    resource.setrlimit(resource.RLIMIT_CORE, (0, 0))


def timed(label, mode, cap, command):
    start = awake()
    started = utc()
    disk = shutil.disk_usage(WORK).free
    if disk < 6*GIB:
        raise OSError(f"{label} launch has {disk} bytes free, below 6 GiB")
    if cap > available():
        raise TimeoutError(f"{label} lacks its {cap}s budget plus closeout")
    output = WORK / "outputs" / f"{label}.json"
    assert not output.exists(), output
    log = WORK / "tmp" / f"{label}.log"
    args = command(output, start)
    call = [str(PYTHON), "-B", str(ROOT / "scripts" / args[0]), *map(str, args[1:])]
    with log.open("w") as stream:
        proc = subprocess.Popen(call, stdout=stream, stderr=subprocess.STDOUT)
    print(f"{label} started at {started} with {cap:.1f}s", flush=True)
    watchdog, sampled = None, 0
    try:
        while True:
            pid, state, usage = os.wait4(proc.pid, os.WNOHANG)
            if pid:
                break
            sampled = max(sampled, resident(proc.pid))
            if sampled >= 4*GIB:
                watchdog = "memory"
            elif awake() >= start+cap:
                watchdog = "time"
            if watchdog:
                proc.kill()
                _, state, usage = os.wait4(proc.pid, 0)
                break
            sleep(.3)
    except BaseException:
        proc.kill()
        _, state, usage = os.wait4(proc.pid, 0)
        watchdog = "interrupted"
        raise
    finally:
        proc.returncode = os.waitstatus_to_exitcode(state)
        raw = read(output) if output.exists() else {}
        peak = max(sampled, usage.ru_maxrss, raw.get("peak_rss_bytes", 0))
        if peak >= 4*GIB:
            watchdog = "memory"
        status = {"memory": "MEMORY_CAP", "time": "TIME_CAP", "interrupted": "INTERRUPTED"}.get(watchdog)
        status = status or ("ERROR" if proc.returncode else raw.get("status", "ERROR"))
        metadata = {k: v for k, v in raw.items() if k not in ("certificate", "certificates", "coupling", "rows")}
        row = checkpoint(f"RUN_{label}", status=status, phase=mode, cap_seconds=cap, started_utc=started,
                         elapsed_awake_seconds=awake()-start, cpu_seconds=usage.ru_utime+usage.ru_stime,
                         peak_rss_bytes=peak, exit_code=proc.returncode, launch_free_bytes=disk,
                         reaped=True, watchdog=watchdog, log=pin(log), solver=metadata,
                         output=pin(output) if output.exists() else None)
    if status == "ERROR":
        raise RuntimeError(f"{label} worker failed\n{log.read_text()[-4500:]}")
    return row, raw


def run_toys():
    data = read(OUT / "STAGE1_START.json")
    deadline = read(OUT / "START.json")["start_awake"] + data["awake_seconds"] + 2400
    cap = min(300, deadline-awake()-10)
    assert cap > 0
    args = lambda output, start: ("cs1590_toys.py", output, table("en", 4), table("en", 5))
    try:
        run, result = timed("toys", "toy", cap, args)
        assert run["status"] == "PASS" and result["cases"] >= 40 and result["impossible"] >= 10
    except Exception as err:
        checkpoint("TOYS", status="STEER-BUG", error=repr(err))
        raise
    checkpoint("TOYS", **result)


def freeze():
    import pf1474_select
    import pysolvers
    import cs1590_toys

    assert read(OUT / "STAGE0.json")["status"] == read(OUT / "TOYS.json")["status"] == "PASS"
    start = read(OUT / "STAGE1_START.json")["awake_seconds"]
    assert awake()-read(OUT / "START.json")["start_awake"] < start+2400
    inputs = [ROOT / "scripts/cf1583_worker.py", ROOT / "scripts/cs1590_run.py"]
    for m in tuple(sys.modules.values()):
        name = getattr(m, "__file__", None)
        if name and Path(name).is_relative_to(ROOT / "scripts"):
            inputs.append(Path(name))
    checkpoint("STAGE1", status="FROZEN", plan=pin(OUT / "PLAN.md"),
               stages=[pin(OUT / f"{name}.json") for name in ("STAGE0", "TOYS")],
               source=[pin(path) for path in sorted(set(inputs))],
               versions=dict(python=sys.version, numpy=version("numpy"), sat=version("python-sat"),
                             native=pin(Path(pysolvers.__file__))),
               toy_seed=cs1590_toys.SEED)


@dataclass
class Trial:
    tag: str
    language: str
    budget: int
    prior: Path | None
    facts: Path | None = None
    guides: tuple = ()

    @property
    def label(self):
        return f"{self.tag}-steer-{self.language}"

    @property
    def native(self):
        return "fi" if "-fi-" in self.tag else "en"


def steer(trial):
    args = lambda output, start: (
        "cs1590_worker.py", input_path(trial.tag), output, trial.prior or "-",
        table(trial.language, 5), trial.facts or "-", start, start+trial.budget, *trial.guides)
    run, raw = timed(trial.label, "steer", trial.budget, args)
    if "coupling" in raw:
        path = WORK / "outputs" / f"{trial.label}-coupling.json"
        write(path, raw["coupling"])
        checkpoint(f"COUPLING_{trial.label}", status="RECORDED", map=pin(path),
                   positions=len(raw["coupling"].get("positions", [])),
                   cores=len(raw["coupling"].get("unsat_cores", [])))
    return run


def phase_a(tag):
    packet = input_path(tag)
    path = WORK / "inputs" / f"{tag}-prefix.json"
    write(path, prefix_packet(read(packet)))
    args = lambda output, start: ("cf1583_worker.py", "prefix", path, output, start+900, "-")
    run, raw = timed(f"{tag}-prefix", "prefix", 900, args)
    key = raw.get("certificate") if run["status"] == "SAT" else None
    if key is None:
        return run, None
    assert replay(read(path), key, "W4") == 9
    retained = prefix_path(tag)
    write(retained, dict(certificate=key))
    checkpoint(f"KEY_{tag}", status="REPLAYED", messages=9, packet=pin(path), key=pin(retained))
    return run, retained


def choose(trial, run, include=()):
    """Deduplicate in five-gram score order and call the original C1 code."""
    import pf1474_select as c1

    path = input_path(trial.tag)
    packet, case = read(path), load_case(path)
    c1.ASSETS = WORK / "assets"
    case.lm, case.source_model = c1.paths(trial.native)
    scorer = Model(case)
    steering = scorer if trial.native == trial.language else Model(
        load_case_for_scoring(path, trial.language))
    records = []
    if run["output"] is not None:
        verified = ROOT / run["output"]["path"]
        verify(verified, run["output"])
        for record in read(verified).get("certificates", ()):
            if record["seconds"] <= trial.budget and record["peak_rss_bytes"] < 4*GIB:
                records.append(("steered", record))
    for archive in include:
        records.extend((archive.stem, record) for record in read(archive)["certificates"])
    unique = {}
    for origin, record in records:
        key = record["certificate"]
        assert replay(packet, key, "W4") == 9
        text = key["plaintext"]
        flat = text_id(text)
        s5 = steering.score(text)
        if origin == "steered":
            assert record["score"] == s5
        if flat in unique:
            unique[flat]["origins"].append(origin)
        else:
            unique[flat] = dict(flat=flat, witness=key, origins=[origin], text_sha256=text_hash(text),
                                old4=scorer.score(text, 4), S=scorer.score(text), steering_score=s5)
    ordered = sorted(unique.values(), key=lambda row: -row["S"])
    for i, entry in enumerate(ordered, 1):
        entry["rank"] = i
    converted = c1.Pool(path, case, ordered, {})
    pick, rule = c1.choose_c1(converted, c1.ranked(converted))
    chosen_path = None
    if pick is not None:
        chosen_path = WORK / "outputs" / f"{trial.label}-pick.json"
        write(chosen_path, pick["witness"])
    pool_path = WORK / "outputs" / f"{trial.label}-c1-pool.json"
    write(pool_path, [dict(rank=row["rank"], certificate=row["witness"]) for row in ordered])
    scores = [{k: v for k, v in row.items() if k not in ("witness", "flat")} for row in ordered]
    return checkpoint(f"SEAL_{trial.label}", status="SEALED", rule=rule,
                      run=pin(OUT / f"RUN_{trial.label}.json"), pool=pin(pool_path),
                      pick=pin(chosen_path) if chosen_path else None,
                      pick_rank=pick["rank"] if pick else None, packet=pin(path),
                      readable=sum(row["old4"] >= -2.46 for row in ordered),
                      steering_language=trial.language, c1_language=trial.native,
                      count=len(ordered), scores=scores)


def load_case_for_scoring(path, language):
    case = load_case(path)
    case.lm = table(language, 4)
    case.source_model = table(language, 5)
    return case


def open_answer(tag):
    source = ROOT / "generated/cf1583"
    stem = tag.rsplit("-", 1)[0]
    if stem == "1577-en":
        ref = source / "pins/CERT_W4-en-full.json"
    else:
        assert stem in ("dev-en", "dev-fi")
        ref = source / "answers" / f"{stem}.answer.json"
    specs = read(FIRST / "STAGE0.json")["copied"]
    spec = next(row["local"] for row in specs if row["local"]["path"] == str(ref.relative_to(ROOT)))
    path = WORK / "pins" / f"{stem}.answer.json"
    copy(ref, path, spec)
    return path


def grade(trial, seal):
    assert read(OUT / f"SEAL_{trial.label}.json") == seal
    if "-shuffle-" in trial.tag:
        return checkpoint(f"GRADE_{trial.label}", status="SILENT" if not seal["count"] else "SOUNDNESS_ALARM",
                          count=seal["count"], readable=seal["readable"], qualifies=False, rule=seal["rule"])
    path = input_path(trial.tag)
    packet = read(path)
    answer_path = open_answer(trial.tag)
    answer = read(answer_path)
    assert replay(packet, answer, "W4") == 9
    actual = answer["plaintext"]
    actual_score = Model(load_case_for_scoring(path, trial.language)).score(actual)
    actual_native_score = (actual_score if trial.language == trial.native else
                           Model(load_case_for_scoring(path, trial.native)).score(actual))
    pool_path = ROOT / seal["pool"]["path"]
    verify(pool_path, seal["pool"])
    grades = []
    for record, score in zip(read(pool_path), seal["scores"], strict=True):
        assert record["rank"] == score["rank"]
        key = record["certificate"]
        text = key["plaintext"]
        assert replay(packet, key, "W4") == 9 and text_hash(text) == score["text_sha256"]
        differences = [[m, t, x, y] for m, (row, truth) in enumerate(zip(text, actual, strict=True), 1)
                       for t, (x, y) in enumerate(zip(row, truth, strict=True), 1) if x != y]
        assert all(packet["crib"][m-1][t-1] is None for m,t,_,_ in differences)
        grades.append(dict(rank=record["rank"], correct=sum(LENGTHS)-len(differences),
                           residuals=differences, exact_messages=9, equivalent=True, **{
                               field: score[field] for field in ("steering_score", "S", "text_sha256", "origins")}))
    pick = next((r for r in grades if r["rank"] == seal["pick_rank"]), None)
    if pick:
        path = ROOT / seal["pick"]["path"]
        assert text_hash(read(path)["plaintext"]) == pick["text_sha256"]
        verify(path, seal["pick"])
    steered = [row for row in grades if "steered" in row["origins"]]
    best = max(steered, key=lambda row: row["steering_score"], default=None)
    high_wrong = max((row for row in steered if row["correct"] < sum(LENGTHS)),
                     key=lambda row: row["steering_score"], default=None)
    return checkpoint(f"GRADE_{trial.label}", status="GRADED", answer=pin(answer_path),
                      read_rule=seal["rule"], qualifies=bool(pick and pick["correct"] >= TARGET),
                      planted_score=actual_score, planted_c1_score=actual_native_score, best_steered=best,
                      highest_wrong=high_wrong, best_steered_correct=max((r["correct"] for r in steered), default=None),
                      best_c1_pool_correct=max((r["correct"] for r in grades), default=None), pick=pick,
                      candidates=grades)


def pilot():
    checkpoint("STAGE2_START", status="RUNNING", cap_seconds=PILOT_LIMIT)
    start = awake()
    primary = Trial("dev-en-899", "en", 1200, prefix_path("dev-en-899"), FACTS, DEV_GUIDES)
    null = Trial("dev-fi-shuffle-899", "fi", 600, prefix_path("dev-fi-shuffle-899"))
    wrong = Trial("dev-en-899", "fi", 600, primary.prior, FACTS, DEV_GUIDES)
    assert available() > primary.budget + null.budget
    runs = [(primary, steer(primary)), (null, steer(null))]
    if available() > wrong.budget and awake()+wrong.budget < start+PILOT_LIMIT:
        runs.append((wrong, steer(wrong)))
    else:
        checkpoint("WRONG_LANGUAGE_SKIP", status="TIME_LIMIT", needed_seconds=wrong.budget)
    sealed = [(trial, choose(trial, run, include=trial.guides), run) for trial, run in runs]
    grades = {trial.label: grade(trial, seal) for trial, seal, _ in sealed}
    result = grades[primary.label]
    if grades[null.label]["status"] == "SOUNDNESS_ALARM":
        verdict = "SOUNDNESS_ALARM"
    elif result["qualifies"]:
        verdict = "STEER-READS-899"
    elif result["highest_wrong"] and result["highest_wrong"]["steering_score"] >= result["planted_score"]:
        verdict = "STEER-OUTSCORED"
    else:
        verdict = "STEER-SHORT"
    return checkpoint("STAGE2", status=verdict, primary=primary.label, null=null.label,
                      wrong=wrong.label if wrong.label in grades else None,
                      runs={trial.label: dict(run=pin(OUT / f"RUN_{trial.label}.json"),
                                              seal=pin(OUT / f"SEAL_{trial.label}.json"),
                                              grade=pin(OUT / f"GRADE_{trial.label}.json"))
                            for trial, _, _ in sealed}, elapsed=awake()-start)


def revealed_960():
    path = input_path("dev-en-899")
    packet = read(path)
    base = cuts_of(packet["crib"])
    cuts = [cut+(length-cut)//2 for cut, length in zip(base, LENGTHS, strict=True)]
    assert sum(cuts) == 960
    source = ROOT / read(OUT / "GRADE_dev-en-899-steer-en.json")["answer"]["path"]
    reference = read(source)["plaintext"]
    new_path = input_path("dev-en-960")
    write(new_path, packet | {"crib": mask(reference, cuts)})
    assert mask(read(new_path)["crib"], base) == packet["crib"]
    checkpoint("MASK_960", status="PINNED", parent=pin(path), packet=pin(new_path), cuts=cuts,
               reveal_by_message=[after-before for before, after in zip(base, cuts, strict=True)],
               mask=pin_value(cuts))


def pin_value(cuts):
    path = WORK / "pins/mask_960.json"
    write(path, cuts)
    return pin(path)


def complete(trial):
    run = steer(trial)
    return grade(trial, choose(trial, run))


def ladder_trial(tag, language, facts=None):
    phase, key = phase_a(tag)
    trial = Trial(tag, language, 900, key, facts)
    # Absence of a prefix witness leaves the full exact formula usable.
    result = complete(trial)
    return dict(tag=tag, label=trial.label, prefix=phase["status"], qualifies=result["qualifies"],
                grade=pin(OUT / f"GRADE_{trial.label}.json"))


def ladder(verdict):
    checkpoint("STAGE3_START", status="RUNNING", branch=verdict)
    rungs, matched, confirmation, dropped = {}, None, None, []
    if verdict == "STEER-READS-899":
        lowest = None
        for rung in (770, 640):
            # Reserve the full matched null at the lowest readable rung.
            if available() < 5400+20:
                dropped.append(dict(rung=rung, reason="two 1800s plants and one 1800s null do not fit"))
                break
            rows = [ladder_trial(f"dev-{lang}-{rung}", lang) for lang in ("en", "fi")]
            rungs[str(rung)] = rows
            passing = [row for row in rows if row["qualifies"]]
            if passing:
                lowest = passing[0]["tag"]
            if len(passing) != 2:
                break
        if lowest:
            _, lang, rung = lowest.split("-")
            matched = ladder_trial(f"dev-{lang}-shuffle-{rung}", lang)
    elif verdict in ("STEER-SHORT", "STEER-OUTSCORED"):
        if available() > 1820:
            revealed_960()
            row = ladder_trial("dev-en-960", "en", FACTS)
            rungs["960"] = [row]
            if row["qualifies"]:
                if available() > 1220:
                    trial = Trial("1577-en-899", "en", 1200, prefix_path("1577-en-899"))
                    result = complete(trial)
                    confirmation = dict(tag=trial.tag, label=trial.label, qualifies=result["qualifies"],
                                        grade=pin(OUT / f"GRADE_{trial.label}.json"))
                else:
                    dropped.append(dict(rung="1577-en-899", reason="1200s confirmation budget does not fit"))
        else:
            dropped.append(dict(rung=960, reason="900s prefix and 900s completion do not fit"))
    alarm = verdict == "SOUNDNESS_ALARM" or (
        matched and read(ROOT / matched["grade"]["path"])["status"] == "SOUNDNESS_ALARM")
    return checkpoint("STAGE3", status="SOUNDNESS_ALARM" if alarm else "DONE", rungs=rungs,
                      matched_shuffle=matched, confirmation=confirmation, dropped=dropped)


def run():
    plan, frozen = OUT / "PLAN.md", read(OUT / "STAGE1.json")
    assert frozen["status"] == "FROZEN"
    for spec in [frozen["plan"], *frozen["source"], *frozen["stages"]]:
        verify(ROOT / spec["path"], spec)
    commit = subprocess.check_output(["git", "rev-parse", "HEAD"], text=True).strip()
    assert subprocess.check_output(["git", "show", f"{commit}:{plan.relative_to(ROOT)}"]) == plan.read_bytes()
    checkpoint("EXECUTION", status="FROZEN_COMMIT", commit=commit)
    result = pilot()
    ladder(result["status"])


def interrupted(_signum, _frame):
    raise KeyboardInterrupt


if __name__ == "__main__":
    safe_environment()
    signal.signal(signal.SIGTERM, interrupted)
    {"toys": run_toys, "freeze": freeze, "run": run}[sys.argv[1]]()
