"""Execute and seal the reset-supplied synthetic panel."""

from collections import Counter, deque
from pathlib import Path
import os
import signal
import subprocess
import sys
import time

from ft1578_runtime import ROOT, awake, free_disk, pin, read, task_info, verify, write
from ra1818_run import DEVELOPMENT, NULL, OUT, WIDTH, WORK, checkpoint, setup, stage

CPU_CAP = 900
LIMIT = 5 * 2**30
ASSETS = ROOT / "generated/width83_1758/assets"
ENTRY = ROOT / "scripts/ra1818_run.py"


def payload(tag):
    return WORK / "inputs" / (tag + ".json")


def decision(tag):
    return WORK / "decisions" / (tag + ".json")


def worker(tag):
    from w83_1758_runtime import check_limit

    check_limit(LIMIT)
    if tag == "controls":
        from ra1818_checks import run

        write(decision(tag), run())
        return
    from ra1818_paths import extract
    from ra1818_search import menus, row_search
    from sp1809_panel import allow_only_packet

    start = time.process_time()
    source, target = payload(tag), decision(tag)
    allow_only_packet([source, target, target.with_suffix(".json.tmp")])
    packet = read(source)
    assert sorted(packet["reset"]) == list(range(packet["n"]))
    assert packet["moves"] == [[0, list(range(packet["n"]))]]

    def save(fields):
        write(target, dict(fields, cpu_seconds=time.process_time() - start))

    anchors = extract(packet)
    report = menus(packet, anchors, start, save)
    if report["status"] != "UNSAT":
        row_search(packet, anchors, report, start + CPU_CAP - 4, save)
    print(tag, report["status"], round(time.process_time()-start, 3), flush=True)


class Job:
    def __init__(self, tag, cap, label="stage1"):
        self.peak = self.threads = 0
        self.begin = awake()
        self.cap = cap
        self.log = WORK / "logs" / f"{label}-{tag}.log"
        free_disk()
        args = (ASSETS / "footprint", LIMIT, cap, sys.executable, "-B", ENTRY, "worker", tag)
        with self.log.open("w") as log:
            self.process = subprocess.Popen(list(map(str, args)), stdout=log, stderr=subprocess.STDOUT)

    def poll(self, stop=None):
        pid, code, usage = os.wait4(self.process.pid, os.WNOHANG)
        if not pid:
            rss, _, threads = task_info(self.process.pid)
            self.peak = max(self.peak, rss)
            self.threads = max(self.threads, threads)
            if stop is None:
                return None
            self.process.kill()
            _, code, usage = os.wait4(self.process.pid, 0)
        code = self.process.returncode = os.waitstatus_to_exitcode(code)
        peak = max(self.peak, usage.ru_maxrss)
        confirmed = f"FOOTPRINT_ACTIVE {LIMIT}" in self.log.read_text()
        if stop is None:
            if not confirmed:
                stop = "ERROR"
            elif code == 0:
                stop = "FINISHED"
            elif code in (-signal.SIGPROF, -signal.SIGXCPU):
                stop = "CPU_CAP"
            elif code == -signal.SIGKILL and peak >= LIMIT * .9:
                stop = "MEMORY_CAP"
            else:
                stop = "ERROR"
        return dict(status=stop, cpu_seconds=usage.ru_utime + usage.ru_stime, cpu_cap=self.cap,
                    awake_seconds=awake()-self.begin, returncode=code, peak_rss_bytes=peak,
                    peak_sampled_threads=self.threads, footprint_confirmed=confirmed,
                    log=pin(self.log), reaped=True)


def run_workers(tags, deadline, *, label="stage1", cap=CPU_CAP):
    timings = OUT / (label.upper() + "_TIMINGS.json")
    active = {}
    results = {}
    waiting = deque(tags)
    try:
        while waiting or active:
            while waiting and len(active) < 2 and awake() < deadline:
                tag = waiting.popleft()
                active[tag] = Job(tag, cap, label)
            for tag, job in list(active.items()):
                result = job.poll("STAGE_TIME_LIMIT" if awake() >= deadline else None)
                if result:
                    del active[tag]
                    results[tag] = result
                    write(timings, results)
                    print(tag, result["status"], round(result["cpu_seconds"], 3), flush=True)
            if not active and awake() >= deadline:
                break
            if active:
                time.sleep(.75)
    finally:
        for tag, job in active.items():
            results[tag] = job.poll("INTERRUPTED")
        write(timings, results)
    for tag in waiting:
        results[tag] = dict(status="STAGE_TIME_LIMIT_UNRUN", cpu_seconds=0)
    write(timings, results)
    return results


def grade(tag, result, timing, answer_spec):
    from ra1818_run import replay
    from sp1809_support import signature

    status = result.get("status", timing["status"])
    if status == "RUNNING":
        status = timing["status"] if timing["status"] != "FINISHED" else "INCOMPLETE"
    row = {k: result[k] for k in ("observations", "clauses", "global_support", "row_status",
          "candidates_examined", "best_satisfied_windows", "expanded_windows", "learned_path_cuts",
          "joint_stats", "menu_phase_cpu_seconds", "row_cpu_seconds") if k in result}
    row.update(status=status, timing=timing, read=False)
    if answer_spec is None:
        if "key" in result:
            row.update(replay=replay(read(payload(tag)), result["key"], WIDTH), read=True)
        return row
    packet = read(payload(tag))
    key = read(ROOT / verify(answer_spec)["path"])
    n = packet["n"]
    used = Counter(x for text in packet["crib"] for x in text[:-1] if x)
    sig = signature(key["T"], n)
    assert set(result.get("forced", ())) <= sig
    by_letter = {}
    for x in sorted(used):
        support = [p for p in range(n) if n*x+p+1 in sig]
        menu = result.get("menus", {}).get(str(x), {})
        choices = menu.get("candidates", [])
        assert len(choices) <= 8
        unique = menu.get("complete", False) and len(choices) == 1
        hit = support in choices
        if unique:
            assert hit
        by_letter[x] = dict(occurrences=used[x], menu_size=len(choices), planted_in_menu=hit,
                            unique=unique, projection=menu.get("projection", menu.get("scope")),
                            forced_on=sum(n*x+p+1 in result.get("forced", []) for p in support))
    row.update(used_letters=len(used),
               support_hits=sum(v["planted_in_menu"] for v in by_letter.values()),
               unique_supports=sum(v["unique"] for v in by_letter.values()),
               support_menus=sum(v["menu_size"] > 0 for v in by_letter.values()),
               forced_on=sum(v["forced_on"] for v in by_letter.values()), letters=by_letter)
    if "key" in result:
        candidate = result["key"]
        row.update(replay=replay(packet, candidate, WIDTH), ciphertext_equivalent=True,
                   correct=sum(a == b for x, y in zip(key["plaintext"], candidate["plaintext"], strict=True)
                               for a, b in zip(x, y, strict=True)),
                   exact_used_rows=sum(candidate["T"][x] == key["T"][x] for x in used))
        row["read"] = row["correct"] >= 1007
    return row


def opened():
    deadline = stage(1)
    refs = read(OUT / "STAGE0.json")["archived"]
    tags = ("controls", NULL, *DEVELOPMENT)
    checkpoint("STAGE1_PROTOCOL", status="PINNED_BEFORE_SEARCH", reset="supplied", width=WIDTH,
        letters=1027, menu_max=8, cpu_cap=CPU_CAP, workers=2,
        inputs={t: pin(payload(t)) for t in tags if t != "controls"},
        code=[pin(ROOT / "scripts" / f"ra1818_{part}.py") for part in
              ("run", "panel", "paths", "search", "checks")],
        success="At least three exact all-nine key replays with >=98% text agreement; "
                "matched shuffled letters produce no certificate.",
        selection="Try global at-most-six support projection, then local at-most-six checks "
                  "with an optional exact-six ordering prior. Joint search uses complete unique "
                  "supports as hard constraints and other menus only for phases.")
    timings = run_workers(tags, deadline)
    controls = read(decision("controls"))
    checkpoint("STAGE1_SEAL", status="SEALED_BEFORE_GRADING",
               decisions={t: pin(decision(t)) for t in tags if decision(t).exists()})
    if controls is not None:
        write(OUT / "SOUNDNESS.json", controls)
    rows = {t: grade(t, read(decision(t)) or {}, timings[t], refs.get(t, {}).get("answer"))
            for t in tags if t != "controls"}
    reads = sum(rows[t]["read"] for t in DEVELOPMENT)
    sound = controls is not None and controls["status"] == "PASS"
    gate = reads >= 3 and not rows[NULL]["read"] and sound
    checkpoint("STAGE1", status="PASS" if gate else "GATE_UNMET", rows=rows, reads=reads,
               gate_pass=gate, supplied_reset=True, control_proved_keyless=rows[NULL]["status"]=="UNSAT",
               soundness_pass=sound, control_worker=timings["controls"])
    if not gate:
        checkpoint("STAGE2", status="GATED", reset_supplied=False, reads=0, decks_run=0,
                   cpu_seconds=0, per_deck_cpu_cap=1500, wrong_names=None)
        checkpoint("STAGE3", status="GATED", reset_supplied=False, reads=0, decks_run=0,
                   cpu_seconds=0, per_deck_cpu_cap=1500)


def main(command, *args):
    if command == "worker":
        worker(*args)
    elif command == "opened":
        setup()
        opened()
    else:
        raise ValueError(command)
