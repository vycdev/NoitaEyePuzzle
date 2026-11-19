"""Pin and replay CLAUSELEAN, then solve, seal and grade the fresh puzzle packets."""
from dataclasses import dataclass, replace
import os
from pathlib import Path
import shutil
import signal
import subprocess
import sys
import time

from cn1420_run import resident
from lr1434_score import Model, select
from lb1394_common import FLOOR, PREFIXES
from sc1409_replay_io import native_input
from se1468_grade import planted_scores
from se1468_packets import replay
from se1468_selector import c1s, summarize
from sg1470_common import (
    CAP, CASES, CL, ENGINE_WAIT, INPUTS, LANE2, LIMIT, OUT, PLANTS, PYTHON, ROOT, TEXT_LIMIT, WORK,
    awake, checked, checkpoint, committed, ensure, git, load, pin, remaining, setup, utc, write,
)
from sg1470_packets import PROTOCOL, SEAL, materialize, normalized_hash, scope

GIB = 1 << 30
BUILD = WORK / "build"
ROOT_BIN = BUILD / "root_export"
ENGINE_PIN = OUT / "ENGINE_PIN.json"
STAGE0 = OUT / "STAGE0.json"
STAGE2_START = OUT / "STAGE2_START.json"
RAW = OUT / "OUTPUT_SEAL.json"
DECISIONS = OUT / "DECISION_SEAL.json"
REPORT = OUT / "STAGE2.json"
DRIVER = ROOT / "scripts/cl1466_engine.py"


@dataclass
class Job:
    directory: Path
    cap: int
    command: object


class Child:
    """Sample each owned solver's RSS and reap with the kernel's lifetime peak."""

    def __init__(self, job):
        self.job = job
        directory = job.directory
        directory.mkdir(parents=True, exist_ok=False)
        free = shutil.disk_usage(ROOT).free
        began = awake()
        ensure(free >= 6*GIB, f"Free disk below 6 GiB before launching {directory.name}: {free}")
        ensure(remaining() >= job.cap, f"Insufficient awake time for {directory.name}")
        self.began = began
        self.command = list(map(str, job.command(began)))
        self.launch = dict(argv=self.command, cap_seconds=job.cap, free_bytes=free, launched_utc=utc())
        write(directory / "launch.json", self.launch)
        with (directory / "log").open("wb") as output:
            self.proc = subprocess.Popen(self.command, cwd=ROOT, stdin=subprocess.DEVNULL,
                                         stdout=output, stderr=subprocess.STDOUT, process_group=0)
        self.peak = 0
        self.samples = []
        self.next_sample = 0

    def kill(self):
        try:
            os.killpg(self.proc.pid, signal.SIGKILL)
        except ProcessLookupError:
            pass

    def poll(self):
        sample = resident(self.proc.pid)
        self.peak = max(self.peak, sample)
        waited, status, metrics = os.wait4(self.proc.pid, os.WNOHANG)
        elapsed = awake() - self.began
        reason = None
        if not waited:
            if self.peak >= 4*GIB:
                reason = "RSS_4_GiB"
            elif elapsed >= self.job.cap:
                reason = "AWAKE_TIMEOUT"
            if reason:
                self.kill()
                waited, status, metrics = os.wait4(self.proc.pid, 0)
        if waited:
            self.proc.returncode = os.waitstatus_to_exitcode(status)
            self.peak = max(self.peak, metrics.ru_maxrss)
            if self.peak >= 4*GIB:
                reason = "RSS_4_GiB"
        if elapsed >= self.next_sample or waited:
            self.samples.append([round(elapsed, 3), sample, self.peak])
            self.next_sample = elapsed + 1
        if not waited:
            return None
        directory = self.job.directory
        write(directory / "rss.json", self.samples)
        report = dict(**self.launch, watchdog=reason, awake_seconds=elapsed, peak_rss_bytes=self.peak,
                      pid=self.proc.pid, returncode=self.proc.returncode, reaped=True,
                      rss=pin(directory / "rss.json"), log=pin(directory / "log"))
        write(directory / "child.json", report)
        return report

    def stop(self):
        if self.proc.returncode is None:
            self.kill()
            self.proc.wait()


def children(*jobs):
    ensure(1 <= len(jobs) <= 2 and len({job.directory for job in jobs}) == len(jobs), "Invalid worker batch")
    active, results = {}, {}
    try:
        for job in jobs:
            active[job.directory] = Child(job)
        while active:
            for key, child in list(active.items()):
                report = child.poll()
                if report is not None:
                    results[key] = report
                    del active[key]
            if active:
                time.sleep(.15)
    finally:
        for child in active.values():
            child.stop()
    return [results[job.directory] for job in jobs]


def child(argv, directory, cap):
    return children(Job(directory, cap, lambda _: argv))[0]


def clean(report):
    ensure(report["returncode"] == 0 and report["watchdog"] is None,
           f"Required child did not finish: {report}")
    return report


def compile_cpp(source, binary, label):
    obj = binary.with_suffix(".o")
    binary.parent.mkdir(parents=True, exist_ok=True)
    common = ["clang++", "-O3", "-std=c++17", "-Wno-deprecated-declarations", "-I", ROOT / "scripts"]
    compiler = clean(child([*common, "-c", source, "-o", obj], BUILD / f"{label}_compile", 120))
    linker = clean(child(["clang++", obj, "-o", binary], BUILD / f"{label}_link", 30))
    return dict(source=pin(source), binary=pin(binary), compile=compiler, link=linker)


def frozen_engine():
    report = ROOT / "notes/CLAUSELEAN_20261119.md"
    official = git("log", "--format=%H", "-1", "origin/main", "--", str(report.relative_to(ROOT))).decode().strip()
    ensure(official, "CLAUSELEAN report is pending on origin/main")
    subject = git("show", "-s", "--format=%s", official).decode().strip()
    ensure("CLAUSELEAN" in subject.upper(), f"Unexpected CLAUSELEAN publication subject: {subject}")
    for path in (report, CL / "FREEZE.json", CL / "STAGE2.json", CL / "STAGE3.json",
                 CL / "STAGE3_INPUTS.json", CL / "STAGE4.json", CL / "FREEZE_BUILD_AMENDMENT.json"):
        committed(path, official)
    spec = load(CL / "FREEZE.json")
    code = []
    for frozen in spec["implementation"]:
        name = Path(frozen["path"]).name
        if name in {"cl1466_engine.py", "cl1466_lean.py", "cs1464_engine.py", "lf1458_family.py", "tq1283_common.py"}:
            path = checked(frozen)
            committed(path, official)
            code.append(pin(path))
    # Imported implementation helpers come from the same commit.
    for name in ("sc1409_replay_io.py", "sc1409_replay_sat.py", "nm1399_run.py",
                 "sc1409_sat.py", "cg1426_pool.py"):
        path = ROOT / "scripts" / name
        if path.exists():
            committed(path, official)
            code.append(pin(path))
    return official, subject, code


def engine_pin():
    ensure(LIMIT-remaining() < ENGINE_WAIT, "75 minute origin wait expired")
    checkpoint("STAGE0_ENGINE_START", status="PINNING_PUBLISHED_ENGINE")
    revision, subject, code = frozen_engine()
    # This ignored C++ artifact was produced by the pinned 1466 adapter.
    # Copy source only, verify its published pin, and compile in this clone.
    expected = load(CL / "STAGE2.json")["build"]["source"]
    BUILD.mkdir(exist_ok=True)
    source = BUILD / "root_export.cpp"
    shutil.copyfile(checked(expected, LANE2), source)
    checked({**expected, "path": str(source)})
    build = compile_cpp(source, ROOT_BIN, "compact_root")
    from importlib.metadata import version
    data = dict(revision=revision, subject=subject, implementation=code, build=build,
                root_upstream_source=expected, python=sys.version, python_sat=version("python-sat"),
                numpy=version("numpy"))
    write(ENGINE_PIN, data)
    return data


def root_job(path, directory):
    from cl1466_engine import load_case

    case = load_case(path)
    known = [row[:count] for row, count in zip(case.crib, PREFIXES, strict=True)]
    ensure(all(x is not None for row in known for x in row), "Missing root-prefix letter")
    prefix = replace(case, crib=known,
                     ciphertext=[row[:count] for row, count in zip(case.ciphertext, PREFIXES, strict=True)])
    directory.mkdir(parents=True, exist_ok=True)
    target, layout, root = (directory / name for name in ("input.txt", "readers.txt", "root.json"))
    native_input(prefix, target, 90)
    layout.write_text(" ".join(map(str, case.readers)) + "\n")
    return Job(directory / "worker", 90, lambda _: [ROOT_BIN, target, root, "root", layout]), root


def solve_job(packet, root, directory):
    target = directory / "native.json"
    argv = lambda began: [PYTHON, "-B", DRIVER, "solve", packet, root, target,
                          began + CAP - .8, TEXT_LIMIT, began, "lean"]
    return Job(directory, CAP, argv), target


def grading_packet(case):
    return {**case.packet(), "language": Path(case.lm).stem.removeprefix("lm_")}


def selectable(path, timing):
    result = load(path) if path.exists() else {}
    records = [row for row in result.get("certificates", [])
               if row["seconds"] + result["solver_startup_seconds"] <= CAP and row["peak_rss_bytes"] < 4*GIB]
    ensure(timing["cap_seconds"] == CAP and len(records) <= TEXT_LIMIT
           and len({row["text_sha256"] for row in records}) == len(records), "Certificate budget or uniqueness failed")
    return result, records


def select_blind(packet_path, records, rule, config):
    from cl1466_engine import load_case

    case = load_case(packet_path)
    packet = grading_packet(case)
    texts = [replay(packet, record["witness"]) for record in records]
    from hashlib import sha256
    ensure(all(sha256(text).hexdigest() == row["text_sha256"]
               for text, row in zip(texts, records, strict=True)), "Physical certificate text hash differs")
    model = Model(case)
    picks, scores = select(model, records, rule["worst_message"])
    indexed = [dict(score, rank=i+1, text_sha256=record["text_sha256"], seconds=record["seconds"])
               for i, (score, record) in enumerate(zip(scores, records, strict=True))]
    ranked = sorted(indexed, key=lambda r: (-r["S"], r["rank"]))
    top = [texts[row["rank"]-1] for row in ranked[:20]]
    selection = summarize(packet, ranked, top, rule)
    i = picks["C1"]
    expected = indexed[i] if i is not None else None
    ensure(selection["C1"] == expected, "Frozen C1 implementations disagree")
    secondary, route = c1s(selection, config)
    common = {k: v for k, v in selection.items() if k != "C1"}
    return dict(common, C1=expected, C1_S=secondary, C1_S_source=route,
                exact_nine_message_replays=len(texts)), ranked, texts


def replay_opened():
    ensure(not STAGE0.exists(), "Preserve existing Stage 0 replay")
    engine = engine_pin()
    folder = WORK / "opened_1466_en0"
    folder.mkdir()
    published = load(CL / "STAGE3_INPUTS.json")["cases"]["en0"]
    expected = load(CL / "STAGE3.json")["cases"]["en0_lean"]
    ensure(published["layout"] == "floor-02-rev", "Incorrect opened comparison")
    for field in ("packet", "answer"):
        shutil.copyfile(checked(published[field], LANE2), folder / f"{field}.json")
    packet = folder / "packet.json"
    data = load(packet)
    language = Path(data["lm"]).stem.removeprefix("lm_")
    from sg1470_common import ASSETS
    data.update(lm=str((ASSETS / f"lm_{language}.bin").relative_to(ROOT)),
                source_model=str((ASSETS / f"S_{language}.bin").relative_to(ROOT)))
    write(packet, data)
    job, root = root_job(packet, folder / "root")
    root_child = children(job)[0]
    clean(root_child)
    new_root = load(root)
    old_root = load(checked(published["root"], LANE2))
    ensure(new_root["status"] == old_root["status"] == "ROOT_COMPLETE"
           and new_root["root_domains"] == old_root["root_domains"], "Published root domain replay differs")
    job, output = solve_job(packet, root, folder / "solve")
    timing = children(job)[0]
    ensure(timing["watchdog"] != "RSS_4_GiB" and (timing["returncode"] == 0 or timing["watchdog"]),
           "Opened input solver failed")
    result, rows = selectable(output, timing)
    rules = load(PROTOCOL)["primary"]
    decisions, _, texts = select_blind(packet, rows, rules, load(PROTOCOL)["secondary"]["config"])
    from cl1466_engine import load_case
    truth = replay(grading_packet(load_case(packet)), load(folder / "answer.json"))
    pick = decisions["C1"]
    correct = None if pick is None else sum(x == y for x, y in zip(texts[pick["rank"]-1], truth, strict=True))
    ensure(pick is not None and pick["text_sha256"] == expected["C1"]["text_sha256"]
           and correct == expected["C1"]["correct"] == 1027, "Opened 1466 C1 replay differs")
    checkpoint("STAGE0", status="PASS", engine=pin(ENGINE_PIN), revision=engine["revision"],
               case="1466 en0 floor-02-rev", opened_comparison=expected["C1"], C1=pick,
               correct=correct, selected_message_replays=9, planted_message_replays=9,
               root_domains_equal=True, root=root_child, child=timing, output=pin(output),
               certificates=len(rows), native_status=result["status"])


def run_gate():
    ensure(not STAGE2_START.exists(), "Fresh solver runs are single-shot")
    ensure(load(STAGE0)["status"] == "PASS", "Opened replay must pass before solving")
    for path in (PROTOCOL, SEAL, ENGINE_PIN, STAGE0):
        committed(path, "origin/main")
    ensure(remaining() >= 4500, "Too little awake time to start the complete gate")
    protocol, inputs = load(PROTOCOL), load(SEAL)["cases"]
    for spec in [*protocol["code"], *protocol["scoring_tables"],
                 *load(ENGINE_PIN)["implementation"], load(ENGINE_PIN)["build"]["binary"]]:
        checked(spec)
    paths = {case: checked(row["input"]) for case, row in inputs.items()}
    checkpoint("STAGE2_START", status="SOLVING_SEALED_INPUTS", input_commit=committed(SEAL, "origin/main"),
               engine_commit=load(ENGINE_PIN)["revision"], order=CASES)
    rows = {}
    for i in range(0, len(CASES), 2):
        batch = CASES[i:i+2]
        prepared = [root_job(paths[case], WORK / "gate" / case / "root") for case in batch]
        roots = children(*(j for j, _ in prepared))
        jobs, labels = [], []
        for case, (_, root), timing in zip(batch, prepared, roots, strict=True):
            state = load(root)["status"] if root.exists() else "BEFORE_SNAPSHOT"
            rows[case] = dict(root=timing, root_status=state, root_output=pin(root) if root.exists() else None,
                              timing=None, output=None)
            if timing["watchdog"] is None and timing["returncode"] == 0 and state == "ROOT_COMPLETE":
                jobs.append(solve_job(paths[case], root, WORK / "gate" / case / "solve"))
                labels.append(case)
        for case, (_, target), timing in zip(labels, jobs, children(*(j for j, _ in jobs)) if jobs else (),
                                             strict=True):
            rows[case].update(timing=timing, output=pin(target) if target.exists() else None)
        checkpoint(f"STAGE2_BATCH_{i//2+1}", status="REAPED", cases={case: rows[case] for case in batch})
    write(RAW, dict(cases=rows, inputs=pin(SEAL), engine=pin(ENGINE_PIN), input_review="sealed"))
    picks = {}
    for case in CASES:
        row = rows[case]
        path = checked(row["output"]) if row["output"] else WORK / "gate" / case / "solve/native.json"
        if row["timing"]:
            result, records = selectable(path, row["timing"])
        else:
            result, records = dict(status=row["root_status"]), []
        decisions, _, _ = select_blind(paths[case], records, protocol["primary"], protocol["secondary"]["config"])
        picks[case] = dict(decisions, native_status=result.get("status", "BEFORE_SNAPSHOT"),
                           conflicts=result.get("sat", {}).get("conflicts"),
                           policy=result.get("policy"))
    write(DECISIONS, dict(cases=picks, outputs=pin(RAW), before_answer_reveal=True))
    checkpoint("STAGE2_BLIND", status="READY_TO_COMMIT", outputs=pin(RAW), decisions=pin(DECISIONS))


def classify(pick, best_correct, ranked, scores, memory):
    if pick and pick["correct"] >= 1007:
        return None
    if memory:
        return "memory"
    if best_correct is not None and best_correct >= 1007:
        return "selection-limited"
    if scores["old4"] < FLOOR or (ranked and ranked[0]["S"] > scores["S"] + 1e-10):
        return "model-limited"
    return "search-limited"


def grade():
    from cl1466_engine import load_case

    checkpoint("STAGE2_GRADE_START", status="VERIFYING_PUBLISHED_DECISION_SEAL")
    output_commit = committed(RAW, "origin/main")
    decisions_commit = committed(DECISIONS, "origin/main")
    ensure(output_commit == decisions_commit, "Publish outputs and selector decisions in the same commit")
    protocol, packets = load(PROTOCOL), load(SEAL)["cases"]
    raw, sealed = load(RAW)["cases"], load(DECISIONS)["cases"]
    model, _ = scope()
    books = load(checked(protocol["sources"]))["books"]
    provenance = {row["case"]: (row, book) for row, book in zip(protocol["cases"], books, strict=True)}
    rows = {}
    for case in CASES:
        source, status = packets[case], raw[case]
        path = checked(source["input"])
        if status["output"]:
            native, records = selectable(checked(status["output"]), status["timing"])
        else:
            native, records = {}, []
        picks, ranked, texts = select_blind(path, records, protocol["primary"], protocol["secondary"]["config"])
        ensure(all(sealed[case][key] == value for key, value in picks.items()), "Sealed selector decision changed")
        row = dict(sealed[case], timing=status["timing"], root=status["root"], input=source["input"])
        rows[case] = row
        if case not in provenance:
            row.update(null_C1_clean=picks["C1"] is None, null_C1_S_clean=picks["C1_S"] is None)
            continue
        packet, solver, answer, offsets, tries, _ = materialize(*provenance[case], model)
        ensure(load(path) == solver and normalized_hash(answer) == source["answer_sha256"],
               f"Sealed planted answer changed: {case}")
        scores = planted_scores(packet, answer)
        ensure(scores == source["suffix_scores"], "Pre-search planted scores differ")
        truth = replay(grading_packet(load_case(path)), answer)
        best = max((sum(x == y for x, y in zip(text, truth, strict=True)) for text in texts), default=None)
        memory = any(t and t["watchdog"] == "RSS_4_GiB" for t in (status["timing"], status["root"]))
        row.update(planted=scores, source=source["source_id"], layout=source["layout"],
                   planted_message_replays=9, best_correct=best, draw_offsets=offsets, row_rejections=tries,
                   exact_S_rank=next((i for i, r in enumerate(ranked, 1)
                                      if r["text_sha256"] == scores["text_sha256"]), None))
        for name in ("C1", "C1_S"):
            pick = picks[name]
            if pick:
                text = texts[pick["rank"]-1]
                residuals = [i for i, (x, y) in enumerate(zip(text, truth, strict=True)) if x != y]
                pick = dict(pick, correct=1027-len(residuals), equivalent_differences=residuals,
                            equivalence_certified=True, reencrypted_messages=9)
            row[name] = pick
            row[f"{name}_miss"] = classify(pick, best, ranked, scores, memory)
    passes = {}
    for key in ("C1", "C1_S"):
        count = sum(bool(rows[case][key] and rows[case][key]["correct"] >= 1007) for case in PLANTS)
        clean_null = rows["null_en0"][f"null_{key}_clean"]
        passes[key] = dict(passing_plants=count, clean_null=clean_null, pass_rule=count >= 3 and clean_null)
    checkpoint("STAGE2", status="PASS" if passes["C1"]["pass_rule"] else "FAIL",
               published_before_reveal=decisions_commit, graders=passes, cases=rows)


if __name__ == "__main__":
    setup()
    {"replay": replay_opened, "run": run_gate, "grade": grade}[sys.argv[1]]()
