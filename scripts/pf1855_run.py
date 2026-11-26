"""Run the pinned, opened W6 practice panel with capped single-thread workers."""

import argparse
from contextlib import ExitStack
import ctypes
from hashlib import sha256
import json
import os
import signal
import subprocess
import sys
from time import process_time, sleep

from ft1578_runtime import ROOT, awake, environment, free_disk, pin, read, task_info, verify, write
from pf1855_preflight import LIMIT, OUT, SHUFFLES, TAGS, WORK, begin, checkpoint, clock, pinned_json

PROTOCOL = OUT / "pf1855_protocol.json"
ARTIFACT_BUDGET = 32 * (1 << 20)


def guard():
    source = ROOT / "scripts/sh1723_footprint.c"
    adapted = WORK / "pf1855_footprint.c"
    code = source.read_text()
    assert code.count("seconds <= 1500") == 1
    adapted.write_text(code.replace("seconds <= 1500", "seconds <= 1800"))
    for flags, name in [((), "pf1855_footprint"), (("-DSH1723_LIBRARY", "-dynamiclib"), "pf1855_footprint.dylib")]:
        subprocess.run(["clang", "-O2", *flags, str(adapted), "-o", str(WORK / name)],
                       check=True, timeout=60)
    return dict(files=[pin(path) for path in (source, adapted, WORK / "pf1855_footprint",
                                             WORK / "pf1855_footprint.dylib")],
                limit_bytes=LIMIT)


def worker(mode, request, result, evidence):
    limit = ctypes.CDLL(str(WORK / "pf1855_footprint.dylib")).sh1723_footprint_limit
    limit.restype = ctypes.c_uint64
    assert limit() == LIMIT
    print(f"FOOTPRINT_ACTIVE {LIMIT}", flush=True)
    from pf1855_checks import finite_checks
    from pf1855_solver import first_menu, search

    allowed = {request, result, result.with_suffix(".json.tmp"), evidence}

    def guard_open(event, args):
        if event == "open" and isinstance(args[0], (str, bytes, os.PathLike)):
            path = ROOT.joinpath(os.fsdecode(args[0])).resolve()
            protected = ("data", "generated", "notes", "raw", "results", "scratch")
            if path not in allowed and (
                any(path.is_relative_to(ROOT / folder) for folder in protected)
                or any(part.startswith(ROOT.name + "-lane") for part in path.parts)
            ):
                raise PermissionError(f"Unexported puzzle data: {path}")
        if event in {"subprocess.Popen", "os.exec", "os.posix_spawn", "os.fork"}:
            raise PermissionError("Workers run in one process")

    sys.addaudithook(guard_open)
    data = read(request)
    stop = data["cpu_budget"] - 0.30
    if mode == "toys":
        write(result, finite_checks(stop))
        return
    packet, reset, unknown = (data[k] for k in ("packet", "q", "unknown"))
    with evidence.open("xb") as stream:
        if mode == "pilot":
            def emit(family):
                line = (json.dumps(family, separators=(",", ":"), sort_keys=True) + "\n").encode()
                stream.write(line)

            state = first_menu(packet, reset, unknown, stop, emit)
        else:
            def reject(line):
                if stream.tell() < ARTIFACT_BUDGET:
                    stream.write(line)

            state = search(packet, reset, unknown, stop, lambda row: write(result, row), reject_log=reject,
                           whole_message_refutations=True)
        write(result, state)


def exported(tag, rung):
    if tag == "toys":
        return {}
    if tag.startswith("fresh-"):
        return read(WORK / f"pf1855_{tag}_source_request.json")
    pins = read(OUT / "pf1855_stage0.json")
    ref = pins["shuffles"][tag][rung] if tag in SHUFFLES else pins["cases"][tag]["archive_requests"][rung]
    source = pinned_json(ref)
    return {key: source[key] for key in ("packet", "q", "unknown")}


def grade(mode, tag, packet, state, evidence):
    if mode == "toys":
        return {}
    from pf1855_checks import verify_reason
    from pf1855_solver import Arcs, Replay
    from wd1806_data import legal, replay
    from wd1806_oracle import inverse

    if mode == "pilot":
        if state["status"] != "EXACT_MENU":
            return {}
        key = pinned_json(read(OUT / "pf1855_stage0.json")["cases"][tag]["key"])
        pull = key["T"][state["row"]]
        assert legal(pull, state["row"], packet["packet"]["n"], 6)
        target = inverse(pull)
        digest = sha256()
        rank = None
        count = families = 0
        largest = 0
        planted_family = None
        with evidence.open("rb") as stream:
            for line in stream:
                digest.update(line)
                group = json.loads(line)
                arcs = Arcs(len(target), 6)
                for src, dest in group["arcs"]:
                    arcs = arcs.extend(src, dest)
                assert arcs.count() == group["count"]
                local = arcs.rank(target)
                if local is not None:
                    assert rank is None
                    rank = count + local + 1
                    planted_family = dict(candidates=group["count"], bound_arcs=len(group["arcs"]),
                                          moved_sites=len(arcs.moved), fixed_sites=sum(src == dst for src, dst in arcs.push.items()))
                largest = max(largest, group["count"])
                count += group["count"]
                families += 1
        assert count == state["count"] and families == state["families"]
        physical = Replay(packet["packet"], packet["q"])
        physical.set_row(state["row"], pull)
        assert (rank is not None) == (not physical.check(state["after_cuts"]))
        return dict(planted_present=rank is not None, planted_rank=rank, max_family=largest,
                    planted_family=planted_family, family_stream_sha256=digest.hexdigest())

    rejects = state.get("lazy_refutations")
    proof = {}
    if rejects and evidence.exists() and state["status"] != "RUNNING":
        digest = sha256()
        count = 0
        from pf1855_refute import Refuter

        refuter = None
        with ExitStack() as stack:
            stream = stack.enter_context(evidence.open("rb"))
            for line in stream:
                digest.update(line)
                reason = json.loads(line)
                depth = reason["level"]
                target = state["order"][depth] if depth < len(state["order"]) else None
                if reason["kind"] == "global_query" and refuter is None:
                    refuter = Refuter(packet["packet"], packet["q"], state["order"], process_time() + 60)
                    stack.callback(refuter.close)
                verify_reason(packet["packet"], packet["q"], reason, target, refuter=refuter)
                count += 1
        assert count <= rejects["count"]
        if count == rejects["count"]:
            assert digest.hexdigest() == rejects["sha256"]
        proof = dict(verified_refutations=count, all_reasons_retained=count == rejects["count"])
    if "solution" not in state:
        return proof
    source = packet["packet"]
    table = [list(range(source["n"])) for _ in range(source["a"])]
    for row, pull in [*source["moves"], *state["solution"]]:
        table[row] = pull
    answer = replay(source, dict(q=packet["q"], plaintext=source["crib"], T=table))
    if tag.startswith("fresh-"):
        planted = read(WORK / f"pf1855_{tag}_key.json")
    else:
        planted = pinned_json(read(OUT / "pf1855_stage0.json")["cases"][tag]["key"])
    changed = [row for row, pull in state["solution"] if planted["T"][row] != pull]
    return proof | dict(replay=answer, changed_withheld_rows=changed)


class Child:
    def __init__(self, stage, mode, tag, rung, budget):
        free_disk()
        prefix = f"pf1855_{stage}_{tag}"
        self.request, self.result, self.evidence, self.log = (
            WORK / f"{prefix}.{suffix}" for suffix in ("request.json", "worker.json", "evidence.jsonl", "log"))
        self.mode, self.tag, self.rung, self.budget = mode, tag, rung, budget
        self.data = exported(tag, rung) | dict(cpu_budget=budget)
        write(self.request, self.data)
        command = [str(WORK / "pf1855_footprint"), str(LIMIT), str(budget), sys.executable, "-B",
                   __file__, "worker", mode, *map(str, (self.request, self.result, self.evidence))]
        self.started = awake()
        self.rss = self.threads = 0
        with self.log.open("xb") as stream:
            self.process = subprocess.Popen(command, stdout=stream, stderr=subprocess.STDOUT)

    def reap(self, stop=False):
        pid, code, usage = os.wait4(self.process.pid, os.WNOHANG)
        if not pid:
            rss, _, threads = task_info(self.process.pid)
            self.rss = max(self.rss, rss)
            self.threads = max(self.threads, threads)
            if not stop and self.rss < LIMIT:
                return None
            self.process.kill()
            _, code, usage = os.wait4(self.process.pid, 0)
        code = self.process.returncode = os.waitstatus_to_exitcode(code)
        state = read(self.result) or {}
        if code == 0:
            status = state["status"]
        elif stop and code == -signal.SIGKILL:
            status = "AWAKE_CAP"
        elif code in (-signal.SIGPROF, -signal.SIGXCPU):
            status = "CPU_CAP"
        elif code == -signal.SIGKILL and max(self.rss, usage.ru_maxrss) >= 0.90 * LIMIT:
            status = "MEMORY_CAP"
        else:
            raise RuntimeError(f"{self.tag}: worker exit {code}. {self.log.read_text()}")
        assert f"FOOTPRINT_ACTIVE {LIMIT}" in self.log.read_text()
        grades = grade(self.mode, self.tag, self.data, state, self.evidence) if code == 0 else {}
        assert self.threads <= 1
        return state | grades | dict(status=status, cpu_seconds=round(usage.ru_utime + usage.ru_stime, 6),
                                     awake_seconds=round(awake() - self.started, 6), cpu_budget=self.budget,
                                     peak_rss_bytes=max(self.rss, usage.ru_maxrss), sampled_threads=self.threads,
                                     returncode=code, reaped=True, tag=self.tag, rung=self.rung,
                                     files=[pin(path) for path in (self.request, self.result, self.evidence, self.log)
                                            if path.exists()])


def panel(stage, agenda):
    results = {}
    remaining = iter(agenda)
    active = []
    try:
        while True:
            stop = clock()["remaining_awake_seconds"] <= 180
            for child in active[:]:
                row = child.reap(stop)
                if row is not None:
                    active.remove(child)
                    results[child.tag] = row
                    print(child.tag, row["status"], row["cpu_seconds"],
                          row.get("count"), row.get("planted_rank"), flush=True)
                    write(WORK / f"pf1855_{stage}_progress.json", results)
            while len(active) < 2 and not stop:
                entry = next(remaining, None)
                if entry is None:
                    break
                active.append(Child(stage, *entry))
            if not active:
                break
            sleep(0.30)
    finally:
        for child in active:
            if child.process.returncode is None:
                child.process.kill()
                _, status, _ = os.wait4(child.process.pid, 0)
                child.process.returncode = os.waitstatus_to_exitcode(status)
    return results


def freeze(settings):
    code = ("pf1855_preflight.py", "pf1855_run.py", "pf1855_solver.py", "pf1855_checks.py",
            "pf1855_fresh.py", "pf1855_refute.py", "ft1578_runtime.py", "p61851_solver.py", "p61851_checks.py",
            "ld1828_solver.py", "wd1806_data.py", "wd1806_oracle.py", "sh1723_footprint.c")
    write(PROTOCOL, dict(step=1855, start=pin(OUT / "pf1855_start.json"),
                         stage0=pin(OUT / "pf1855_stage0.json"), stage1=pin(OUT / "pf1855_stage1.json"),
                         code=[pin(ROOT / "scripts" / name) for name in code],
                         scope="Opened synthetic W6, 83 cards, 1,027 letters, reset and readers supplied.",
                         cuts="Read before updating. Include the read at the first still-unopened row, then stop.",
                         row_order="First observable update, ties by message order, as in step 1851.",
                         candidate_order="Descending number of newly determined prefix reads. All surviving moves tie at a depth because the cut depends on row availability. Use deterministic arc partition order then lexicographic push inside each family for the pilot rank. Lazy refutations can skip or subdivide a selected family.",
                         candidate_count="All width-at-most-six bijections. Disjoint families fix only arcs forced or visited by prefix glyph paths. Count free positions and derangements exactly.",
                         lazy="Once a prefix family is selected, reject shared-history collisions and contradicted routes. Also check whether a selected arc subgroup contradicts the 1851 necessary whole-message paths. Record exact assumptions for each UNSAT and recheck against a separate reconstruction. Speculative answers can expose longer false glyph routes, which add exact clauses. Neither a satisfiable nor an unanswered query supplies moves or eliminates choices. Replay any full key.",
                         gates=dict(first_menu_present="4/4", first_menu_below_one_million="at least 3/4",
                                    eight_and_all_exact="at least 3/4 each", stage3_shuffles="both keyless",
                                    fresh="After the all-used rung passes and awake time remains. Opened feasibility only."),
                         budgets_cpu=dict(toys=180, four=600, shuffles_stage1=60, first_menu=600,
                                          eight=600, all_used=1800, fresh=1800),
                         max_workers=2, max_footprint_bytes=LIMIT, awake_cap=12600, guard=settings))


def check_frozen():
    pinned = subprocess.check_output(
        ["git", "show", f"origin/main:{PROTOCOL.relative_to(ROOT)}"], cwd=ROOT, timeout=15)
    assert pinned == PROTOCOL.read_bytes(), "Publish the frozen protocol before the pilot."
    settings = read(PROTOCOL)
    for spec in [*settings["code"], *settings["guard"]["files"],
                 settings["start"], settings["stage0"], settings["stage1"]]:
        verify(spec)


def stage1():
    begin("stage1")
    assert read(OUT / "pf1855_stage0.json")["status"] == "PASS"
    limits = guard()
    agenda = [("toys", "toys", "toy", 180)]
    agenda += [("peel", tag, "4", 600) for tag in TAGS]
    agenda += [("peel", tag, "all", 60) for tag in SHUFFLES]
    results = panel("stage1_v3", agenda)
    eight_control = panel("stage1_v3_eight_control", [("peel", SHUFFLES[0], "8", 60)])[SHUFFLES[0]]
    toys = results.get("toys", {})
    valid = (toys.get("status") == "PASS" and toys["exact_sets"] >= 30 and toys["multi_key_cases"] >= 2
             and all(results.get(tag, {}).get("status") == "SOLVED" for tag in TAGS)
             and all(results.get(tag, {}).get("status") == "KEYLESS" for tag in SHUFFLES)
             and eight_control["status"] == "KEYLESS")
    checkpoint("stage1", status="PASS" if valid else "FAIL", trials=results, eight_control=eight_control, guard=limits)
    if valid:
        freeze(limits)


def stage2():
    check_frozen()
    begin("stage2_pilot")
    results = panel("stage2_pilot", [("pilot", tag, "8", 600) for tag in TAGS])
    present = sum(row.get("planted_present", False) for row in results.values())
    small = sum(row["status"] == "EXACT_MENU" and row["count"] < 10**6 for row in results.values())
    proceed = present == 4 and small >= 3
    checkpoint("stage2_pilot", status="PASS" if proceed else "POWER_STOP", trials=results,
               planted_present=present, below_one_million=small)
    if not proceed:
        checkpoint("stage2", status="GATED", trials={}, reason="The first-row menu gate failed.")
        return
    begin("stage2_full")
    results = panel("stage2_full", [("peel", tag, "8", 600) for tag in TAGS])
    exact = sum(row["status"] == "SOLVED" for row in results.values())
    checkpoint("stage2", status="PASS" if exact >= 3 else "FAIL", trials=results, exact=exact)


def stage3():
    assert read(OUT / "pf1855_stage2.json")["status"] == "PASS"
    begin("stage3")
    results = panel("stage3", [("peel", tag, "all", 1800) for tag in (*TAGS, *SHUFFLES)])
    exact = sum(results.get(tag, {}).get("status") == "SOLVED" for tag in TAGS)
    keyless = sum(results.get(tag, {}).get("status") == "KEYLESS" for tag in SHUFFLES)
    checkpoint("stage3", status="PASS" if exact >= 3 and keyless == 2 else "FAIL",
               trials=results, exact=exact, keyless=keyless)


def stage4():
    from pf1855_fresh import prepare

    assert read(OUT / "pf1855_stage3.json")["status"] == "PASS"
    begin("stage4")
    tags = prepare()
    results = panel("stage4", [("peel", tag, "all", 1800) for tag in tags])
    checkpoint("stage4", status="FEASIBILITY", trials=results,
               exact=sum(row["status"] == "SOLVED" for row in results.values()))


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("action", choices=("stage1", "stage2", "stage3", "stage4", "worker"))
    parser.add_argument("args", nargs="*")
    options = parser.parse_args()
    environment(WORK / "pf1855_tmp")
    if options.action == "worker":
        mode, *paths = options.args
        worker(mode, *(ROOT / path for path in paths))
    else:
        globals()[options.action]()


if __name__ == "__main__":
    main()
