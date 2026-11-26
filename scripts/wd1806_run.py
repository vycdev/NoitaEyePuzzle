"""Guard, supervise, and record the W6 practice stages."""

from collections import deque
import os
import signal
import subprocess
import sys
import time
from unittest.mock import patch

from wd1806_data import (ARCHIVE, ARCHIVE_WORK, DEVELOPMENT, LIMIT, OUT, ROOT, WORK,
                         answer_path, awake, checkpoint, free_disk, packet_path, pin, read, replay,
                         setup, stage, utc, verify, write)

SCHEDULE = ROOT / "results/multistart43_1705_20261123/FREEZE.json"
OLD_ASSETS = ARCHIVE_WORK / "assets"
ENTRY = ROOT / "scripts/wd1806_run.py"


def job_path(tag, phase):
    return WORK / "solve" / f"{tag}-{phase}.json"


def public_update(path, row):
    write(path, row)
    print(row["status"], row.get("depth"), row.get("cpu_seconds"), flush=True)


def old_root_build():
    from w83_1758_build import native_source, replace_once

    old = "readers.resize(a);for(int x=0;x<a;++x)readers[x]=n*x/a;"
    new = """readers.resize(a);
  for(int& site:readers)if(!(in>>site)||site<0||site>=n)
   throw runtime_error("invalid explicit reader");"""
    source = WORK / "assets/old-root-explicit.cpp"
    library = WORK / "assets/old-root-explicit.dylib"
    if not library.exists():
        source.write_text(replace_once(native_source(), old, new))
        subprocess.run(["clang++", "-O3", "-std=c++17", "-Wno-deprecated-declarations",
                        "-I", str(ROOT / "scripts"), "-dynamiclib", str(source),
                        "-o", str(library)], check=True, timeout=120)
    return library


def legacy_worker(tag, phase, output, idx=None):
    import ch1704_native
    from lw1780_layout import check_packet, native_request
    from s83_1739_work import replace
    import ss1686_moves
    import w83_1758_worker as old
    import wt1694_solver

    packet = packet_path(tag)
    root = job_path(tag, "old-root")
    if phase == "old-root":
        rootlib = WORK / "assets/old-root-explicit.dylib"
        with patch.multiple(ch1704_native, NATIVE_LIBRARY=rootlib,
                            prefix_packet=lambda case, path, cap: native_request(6, case, path, cap)):
            case = wt1694_solver.stock.load_case(packet)
            native = ch1704_native.NativeRoot(output.with_name(output.stem + ".export"))
            result = native.propagate(case, [], (), cap=100)
            if result is None:
                write(output, {"status": "ROOT_CAP"})
            else:
                write(output, {k: result[k] for k in ("status", "root_complete",
                                                      "root_consistent", "root_domains")})
        return
    adapted = replace(wt1694_solver.adapt, ((
        "    assert case.readers == [case.n * x // case.a for x in range(case.a)]\n", ""),))
    with patch.object(wt1694_solver, "adapt", adapted), patch.object(ss1686_moves, "check_packet", check_packet):
        old.proposal(6, packet, root, SCHEDULE, output, int(idx))


def run_worker(phase, tag, *arguments):
    from w83_1758_worker import check_limit
    check_limit(LIMIT)
    if phase == "tiny":
        from wd1806_oracle import tiny
        from wd1806_sat import finite_checks
        return write(job_path(tag, phase), dict(status="PASS", exact_menu_cases=tiny(),
                                                transfer_sat_cases=finite_checks()))
    if phase.startswith("old-"):
        return legacy_worker(tag, phase, job_path(tag, phase), *arguments)
    packet = read(packet_path(tag))
    if phase in {"oracle", "oracle-crosscheck"}:
        from wd1806_oracle import ladder
        from wd1806_sat import pinned_prefix
        if tag.startswith("w6-"):
            original = read(ARCHIVE / f"INPUT_{tag}.json")
            verify(original["packet"])
            verify(original["evaluator_commitment"])
        truth = read(answer_path(tag))
        check = replay(packet, truth)
        receipt = ladder(packet, truth, 6)
        if phase == "oracle-crosscheck":
            receipt["pinned_formula_control"] = pinned_prefix(packet, truth, 6)
        return write(job_path(tag, phase), dict(status="PASS", known_replay=check, **receipt))
    from wd1806_sat import run
    output = job_path(tag, phase)
    # This deliberately supplies only q on the joint Stage 1 rung.
    reset = read(WORK / "inputs" / f"{tag}-supplied-names.json") if phase == "known-reset" else None
    # The solve worker receives no evaluator path. The opened experiments use a
    # read allowlist for JSON data, in addition to the separate evaluator folder.
    from wt1694_solver import limit_search_reads
    allowed = [packet_path(tag), output, output.with_suffix(".json.tmp")]
    limit_search_reads(allowed)
    result = run(packet, 6, lambda row: public_update(output, row), reset=reset)
    public_update(output, result)


class Job:
    def __init__(self, tag, phase, cap, *arguments):
        self.tag, self.phase, self.cap = tag, phase, cap
        self.disk = free_disk()
        self.log = WORK / "logs" / f"{tag}-{phase}.log"
        self.started = awake()
        self.start_utc = utc()
        self.peak = 0
        self.threads = 0
        self.result = None
        with self.log.open("w") as stream:
            command = [OLD_ASSETS / "footprint", LIMIT, cap, sys.executable, "-B", ENTRY,
                       "worker", phase, tag, *arguments]
            self.proc = subprocess.Popen(list(map(str, command)), stdout=stream,
                                         stderr=subprocess.STDOUT)

    def poll(self, stop=None):
        from ft1578_runtime import task_info
        if self.result is not None:
            return self.result
        pid, status, usage = os.wait4(self.proc.pid, os.WNOHANG)
        if not pid:
            rss, _, threads = task_info(self.proc.pid)
            self.peak = max(self.peak, rss)
            self.threads = max(self.threads, threads)
            if stop is None and self.phase.startswith("old-start") and awake() - self.started >= 210:
                stop = "AWAKE_START_CAP"
            if stop is None:
                return None
            self.proc.kill()
            _, status, usage = os.wait4(self.proc.pid, 0)
        code = self.proc.returncode = os.waitstatus_to_exitcode(status)
        text = self.log.read_text()
        confirmed = f"FOOTPRINT_ACTIVE {LIMIT}" in text
        peak = max(self.peak, usage.ru_maxrss)
        if stop is None:
            if code == 0 and confirmed:
                stop = "FINISHED"
            elif code in (-signal.SIGPROF, -signal.SIGXCPU):
                stop = "CPU_CAP"
            elif code == -signal.SIGKILL and peak >= LIMIT * .9:
                stop = "MEMORY_CAP"
            else:
                stop = "ERROR"
        cpu = usage.ru_utime + usage.ru_stime
        self.result = dict(status=stop, cpu_seconds=round(cpu, 6), cpu_cap=self.cap,
                           free_bytes=self.disk, returncode=code, pre_exec_confirmed=confirmed,
                           peak_rss_bytes=peak, peak_sampled_threads=self.threads, log=pin(self.log),
                           awake_seconds=round(awake() - self.started, 3),
                           start_utc=self.start_utc, end_utc=utc())
        return self.result


def run_jobs(plans, deadline, receipt):
    """Reuse completed jobs only. Record each child exit before launching another."""
    queue = deque(plans)
    active = {}
    ledger = OUT / f"{receipt}.json"
    rows = read(ledger) or {}
    try:
        while queue or active:
            while queue and len(active) < 2 and awake() < deadline:
                tag, phase, cap, *args = queue.popleft()
                name = f"{tag}/{phase}"
                if name in rows and rows[name]["status"] != "ERROR":
                    continue
                active[name] = Job(tag, phase, cap, *args)
            for name, job in list(active.items()):
                result = job.poll("AWAKE_STAGE_CAP" if awake() >= deadline else None)
                if result:
                    rows[name] = result
                    write(ledger, rows)
                    print(name, result["status"], result["cpu_seconds"], flush=True)
                    del active[name]
            if awake() >= deadline and not active:
                break
            if active:
                time.sleep(.6)
    finally:
        for name, job in active.items():
            rows[name] = job.poll("INTERRUPTED")
        write(ledger, rows)
    return rows


def stage1_oracles():
    deadline = stage(1, 3600)
    for tag in DEVELOPMENT:
        write(WORK / "inputs" / f"{tag}-supplied-names.json", read(answer_path(tag))["q"])
    run_jobs([("finite", "tiny", 60), *((tag, "oracle", 90) for tag in DEVELOPMENT),
              *((tag, "known-reset", 600) for tag in DEVELOPMENT)], deadline, "ORACLE_TIMINGS")


def split_proposal(packet, truth, proposal, used, weights):
    import numpy as np
    from fm1577_common import encrypt

    def hits(q, rows):
        cipher = encrypt(packet["crib"], q, rows, packet["sites"])
        return sum(a == b for left, right in zip(cipher, packet["ciphertext"], strict=True)
                   for a, b in zip(left, right, strict=True))

    def wrong(q):
        return sum(a != b for a, b in zip(q, truth["q"], strict=True))

    assert proposal["prefix_hits"] == hits(proposal["q"], proposal["T"])
    initial = proposal["stats"].get("initial_reset")
    with np.load(weights, allow_pickle=False) as arrays:
        soft_names = arrays["q"].tolist()
        trace = np.trace(arrays["moves"], axis1=1, axis2=2)
        off_diagonal = [float(83 - trace[x]) for x in used]
    listed = [x for x in used if truth["T"][x] in proposal["rankings"][x]]
    return dict(hits=proposal["prefix_hits"], raw_hits=proposal["rounded_name_hits"],
                initial_wrong_names=wrong(initial) if initial else None,
                soft_wrong_names=wrong(soft_names), wrong_names=wrong(proposal["q"]),
                wrong_rows=sum(proposal["T"][x] != truth["T"][x] for x in used),
                present_rows=len(listed), listed_planted_rows=listed,
                hits_with_real_reset=hits(truth["q"], proposal["T"]),
                hits_with_real_rows=hits(proposal["q"], truth["T"]),
                off_diagonal_mass_range=[min(off_diagonal), max(off_diagonal)],
                loss=proposal["stats"]["best_surrogate_loss"])


def root_split(packet, truth, root, used):
    if not root or not root.get("root_consistent"):
        return {}
    n, a = packet["n"], packet["a"]
    domains = root["root_domains"]
    name_domains = domains[a*n:(a + 1)*n]
    return dict(root_forced_names=sum(mask.bit_count() == 1 for mask in name_domains),
                root_excluded_names=sum(not mask & (1 << g)
                                        for mask, g in zip(name_domains, truth["q"], strict=True)),
                root_excluded_arcs=sum(not domains[x*n+i] & (1 << ((g + 1) % n))
                                       for x in used for i, g in enumerate(truth["T"][x])))


def assess_legacy(tag):
    from w83_1758_common import legal_row
    packet, truth = read(packet_path(tag)), read(answer_path(tag))
    used = sorted({x for body in packet["crib"] for x in body[:-1] if x})
    forbidden = [x for x in used if not legal_row(truth["T"][x], x, packet["sites"], 83, 6)]
    if tag.startswith("w6-"):
        previous = read(ARCHIVE / f"PROPOSAL_{tag}.json")
        proposal = read(ROOT / verify(previous["selection"])["path"])
        stats = split_proposal(packet, truth, proposal, used, ROOT / verify(previous["weights"])["path"])
        decision = read(ARCHIVE / f"DECISION_{tag}.json")
        root_ref = read(ARCHIVE / f"INPUT_{tag}.json")["root"]
        root = read(ROOT / verify(root_ref)["path"])
        old_grade = read(ARCHIVE / f"GRADE_{tag}.json")["oracle"]
        assert stats["wrong_names"] == old_grade["wrong_reset_names"]
        assert stats["hits"] == decision["proposal_hits"]
        return dict(status="ARCHIVED", used=len(used), completed=previous["completed"],
                    initial_start=previous["best"]["index"], universal_ban_excluded=forbidden,
                    cpu_seconds=decision["proposal_cpu"],
                    any_start_present_rows=old_grade["any_start_stores_planted"],
                    **root_split(packet, truth, root, used), **stats)
    root = read(job_path(tag, "old-root"))
    import numpy as np
    from zipfile import BadZipFile

    timings = read(OUT / "LEGACY_TIMINGS.json") or {}
    grades, partial = [], []
    for idx in range(16):
        path = job_path(tag, f"old-start{idx:02}")
        row = read(path)
        weights = path.with_suffix(".npz")
        timing = timings.get(f"{tag}/old-start{idx:02}", {})
        if row and timing.get("status") == "FINISHED":
            grades.append(dict(start=idx, **split_proposal(packet, truth, row, used, weights)))
        elif weights.exists() and timing:
            try:
                with np.load(weights, allow_pickle=False) as soft:
                    wrong = sum(a != b for a, b in zip(soft["q"].tolist(), truth["q"], strict=True))
            except (OSError, ValueError, EOFError, BadZipFile):
                wrong = None
            partial.append(dict(start=idx, soft_wrong_names=wrong, finished_menu=False))
    best = min(grades, key=lambda g: (-g["hits"], g["loss"], g["start"])) if grades else {}
    return dict(status="PROPOSALS" if grades else root["status"] if root else "ROOT_NOT_FINISHED",
                used=len(used), universal_ban_excluded=forbidden, completed=len(grades),
                any_start_present_rows=len({x for row in grades for x in row["listed_planted_rows"]}),
                starts=grades, smoothing_only_starts=partial,
                **root_split(packet, truth, root, used), **best)


def stage1_legacy():
    deadline = stage(1, 3600)
    old_root_build()
    new = ("dev-en", "dev-fi")
    run_jobs([(tag, "old-root", 110) for tag in new], deadline, "LEGACY_TIMINGS")
    eligible = [tag for tag in new if (read(job_path(tag, "old-root")) or {}).get("root_consistent")]
    plans = [(tag, f"old-start{idx:02}", 210, idx) for idx in range(16) for tag in eligible]
    crosschecks = [(tag, "oracle-crosscheck", 90) for tag in DEVELOPMENT]
    run_jobs([*crosschecks, ("finite-extended", "tiny", 60), *plans], deadline, "LEGACY_TIMINGS")


if __name__ == "__main__":
    setup()
    if sys.argv[1] == "worker":
        run_worker(*sys.argv[2:])
    elif sys.argv[1] == "oracles":
        stage1_oracles()
    elif sys.argv[1] == "legacy":
        stage1_legacy()
