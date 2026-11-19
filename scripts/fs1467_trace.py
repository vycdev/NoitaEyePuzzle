"""Reconstruct planted prefixes from answer-free frontier decision streams."""
from bisect import bisect_left, insort
from collections import deque
from dataclasses import dataclass
from pathlib import Path
import sys
import time

import fs1467_build as build
import fs1467_run as run
from lb1394_common import parse_packet
from rv1454_grade import verify

OUT, WORK, ROOT, guard = run.OUT, run.WORK, run.ROOT, run.guard
TIMES = ("other", "propagation", "row_support", "matching",
         "composition", "reader_lookup", "scoring")
PROTOCOL = OUT / "PROTOCOL.json"
CASES = (run.STRIDE[0], run.STRIDE[1], run.FLOOR[1])
CAP = 1200


def freeze():
    if PROTOCOL.exists():
        return
    guard.checkpoint("PROTOCOL", cases=CASES, max_children=2, solver_awake_seconds=CAP,
                     memory_watchdog_bytes=4 * guard.GIB,
                     definitions={
                         "COST": "The stride planted prefix remains queued at the budget cap and mean expansion costs at least three times the matched Finnish floor run.",
                         "ORDER": "The planted prefix is evicted by beam rank or remains queued while another branch at that depth is expanded.",
                         "PRUNE": "A compatible planted arm is rejected by a legality, propagation or suffix check. Stop and fix.",
                         "precedence": "A hard rejection is PRUNE. Beam eviction is ORDER. A queued cap is COST at the threefold threshold and otherwise ORDER only if same-depth competitors pass it. Record simultaneous same-depth competition as secondary evidence.",
                         "depth": "Tree depth counts binary decisions. Suffix depth counts deterministically read unknown letters across the nine messages and is the pilot's ten-letter metric.",
                         "profile": "Separate exclusive stopwatch totals for propagation, its row checks, matching and composition, reader traversal, scoring and other work. Compare means over finished and timed-out expansions, excluding the root.",
                         "pilot": "Proceed if either new C1 recovery is exact where old C1 misses, or both new runs certify at least ten more suffix letters along the planted path, and both floor elapsed ratios are at most 1.25.",
                     }, solver_reads_planted_key=False)


def read_values(case, packet, readers, directory):
    answer_path = run.ARCHIVE / "answers" / f"{case}.json"
    answer = run.load(answer_path)
    framed = parse_packet(run.ARCHIVE / "packets" / f"{case}.txt")
    assert len(verify(dict(answer, readers=readers), framed, "clamped")) == 1027
    lines = packet.read_text().splitlines()
    cards, alphabet, *_ = map(int, lines[0].split())
    state_count, edge_count, _ = map(int, lines[2 + alphabet].split())
    physical = [[(c + 1) % cards for c in row] for row in answer["T"]]
    states = [answer["q"]] + [None] * (state_count - 1)
    for line in lines[3 + alphabet:3 + alphabet + edge_count]:
        parent, child, letter = map(int, line.split())
        assert states[child] is None
        states[child] = [states[parent][site] for site in physical[letter]]
    values = []
    for row in [*physical, *states]:
        inverse = [row.index(card) for card in range(cards)]
        values.extend(row)
        values.extend(inverse)
    target = directory / "planted_values.txt"
    target.write_text(" ".join(map(str, values)) + "\n")
    return values, target


@dataclass
class Offer:
    serial: int
    decided: int
    priority: float
    evicted: int

    @classmethod
    def parse(cls, fields):
        serial, decided, priority, evicted = fields
        return cls(int(serial), int(decided), float(priority), int(evicted))


def reconstruct(case, directory, verifier, readers):
    packet, sites = directory / "input.txt", directory / "readers.txt"
    values, values_path = read_values(case, packet, readers, directory)
    native = run.load(directory / "native.json")
    ordered, entries = [], {}
    path, decisions = [], []
    waiting = None
    totals = dict.fromkeys(TIMES, 0)
    consumed = 0

    def remove(serial):
        key = entries.pop(serial)
        index = bisect_left(ordered, key)
        assert ordered[index] == key
        ordered.pop(index)

    def offer(row, depth, is_planted, seconds):
        nonlocal waiting
        if row.serial < 0:
            if is_planted:
                fate = {-1: "pruned by propagation", -2: "pruned by suffix legality",
                        -3: "not reached by the budget"}[row.serial]
                path.append(dict(depth=depth, generated=False, rank=None, fate=fate, seconds=seconds))
            return
        key = (row.priority, row.decided, depth, -row.serial)
        entries[row.serial] = key
        insort(ordered, key)
        if is_planted:
            waiting = row.serial
            rank = len(ordered) - bisect_left(ordered, key)
            path.append(dict(depth=depth, serial=row.serial, generated=True, fate="kept",
                             rank=rank, maximum_rank=rank, last_rank=rank, seconds=seconds,
                             suffix_letters=row.decided, same_depth_alternatives=0))
        if row.evicted >= 0:
            if row.evicted == waiting:
                path[-1]["fate"] = "ranked out"
                path[-1]["evicted_at_seconds"] = seconds
                waiting = None
            remove(row.evicted)

    with (directory / "native.json.decisions.txt").open() as stream:
        root = next(stream).split()
        assert root[0] == "root"
        offer(Offer.parse(root[2:]), 0, True, float(root[1]))
        for line in stream:
            fields = line.split()
            assert len(fields) == 15 + len(TIMES) and fields[0] == "node"
            serial, depth = map(int, fields[1:3])
            seconds = float(fields[3])
            variable, pivot, terminal = map(int, fields[4:7])
            children = [Offer.parse(fields[start:start + 4]) for start in (7, 11)]
            profile = dict(zip(TIMES, map(int, fields[15:]), strict=True))
            for part, nanos in profile.items():
                totals[part] += nanos
            consumed += 1
            ours = serial == waiting
            if waiting is not None:
                key = entries[waiting]
                rank = len(ordered) - bisect_left(ordered, key)
                active = path[-1]
                active["maximum_rank"] = max(rank, active["maximum_rank"])
                active["last_rank"] = rank
                active["same_depth_alternatives"] += int(not ours and depth == active["depth"])
                if ours:
                    active.update(expanded_at_seconds=seconds, expansion=consumed, rank_at_expansion=rank,
                                  profile_nanoseconds=profile,
                                  legal_children=sum(child.serial >= 0 or child.serial == -2 for child in children))
                    waiting = None
            remove(serial)
            true_arm = None
            if ours and variable >= 0:
                true_arm = int(values[variable] != pivot)
                if children[true_arm].serial != -3:
                    decisions.append((variable, pivot, true_arm))
                active.update(variable=variable, pivot=pivot, planted_arm=true_arm)
            if ours and terminal == 1:
                active["fate"] = "complete"
            if ours and terminal == -1:
                active["fate"] = "pruned by suffix legality"
            if variable >= 0:
                for arm, child in enumerate(children):
                    offer(child, depth + 1, arm == true_arm, seconds)
    if waiting is not None:
        assert native["status"] == "CAPPED"
        path[-1]["fate"] = "not reached by the budget"
    assert consumed == native["expanded"], (consumed, native["expanded"])
    path_input = directory / "path_input.txt"
    path_input.write_text("".join(" ".join(map(str, decision)) + "\n" for decision in decisions))
    verifier_output = directory / "offline"
    child = guard.child([verifier, packet, sites, verifier_output, values_path, path_input],
                        directory / "verifier", 40)
    run.check_child(child)
    assert child["returncode"] == 0
    checks = Path(str(verifier_output) + ".path.txt").read_text().splitlines()
    assert checks[0] == "root 1 1"
    assert len(checks) == 1 + len(decisions) or any("pruned" in row["fate"] for row in path)
    expected = [row for row in path[1:] if row.get("generated") or "pruned" in row["fate"]]
    assert len(checks[1:]) == len(expected)
    for row, line in zip(expected, checks[1:], strict=True):
        _, okay, compatible, suffix_bad, decided = line.split()
        row["offline_check"] = dict(propagates=okay == "1", compatible=compatible == "1",
                                    suffix_legal=suffix_bad == "0", suffix_letters=int(decided))
        if row["generated"] and (okay, compatible, suffix_bad) != ("1", "1", "0"):
            row["fate"] = "pruned by propagation or suffix legality"
        if row["generated"] and row["offline_check"]["compatible"]:
            assert row["suffix_letters"] == int(decided)
    means = {part: nanos / max(1, consumed) / 1e6 for part, nanos in totals.items()}
    dataset = directory / "planted_path.json"
    run.write(dataset, path)
    failure = next((row for row in path if "pruned" in row["fate"]), path[-1])
    fields = ("depth", "fate", "generated", "rank", "maximum_rank", "last_rank",
              "same_depth_alternatives", "suffix_letters", "seconds", "evicted_at_seconds")
    return dict(path=run.pin(dataset), offline_checks=len(checks),
                first_failure={key: failure[key] for key in fields if key in failure},
                maximum_generated_depth=max((row["depth"] for row in path if row["generated"]), default=-1),
                maximum_expanded_depth=max((row["depth"] for row in path if "expansion" in row), default=-1),
                suffix_letters=max((row.get("suffix_letters", 0) for row in path), default=0),
                mean_expansion_ms=sum(means.values()), exclusive_mean_ms=means,
                cap_before_next_arm=path[-1]["fate"] == "not reached by the budget" and not path[-1]["generated"],
                queued_at_cap=waiting is not None, nodes=consumed)


def trace_jobs(jobs, observer, *, decisions=True):
    """Run at most two children. Yield observations after every child has exited."""
    pending, active, completed, peaks = deque(jobs), [], [], {}
    try:
        while pending or active:
            while pending and len(active) < 2:
                label, directory, *variant = pending.popleft()
                binary = variant[0] if variant else observer
                packet, sites, readers = run.inputs(label, CAP, directory)
                command = [binary, packet, directory / "native.json", "--reader-layout", sites]
                if decisions:
                    command.append("--decision-trace")
                child = guard.start_child(command, directory, CAP + 3)
                active.append((label, child, readers))
            for item in active[:]:
                _, child, _ = item
                process, directory, started, _ = child
                rss = guard.rss(process.pid) if process.poll() is None else None
                if rss is not None:
                    peaks[directory] = max(peaks.get(directory, 0), rss)
                timed_out = run.awake() - started >= CAP + 3
                over_memory = rss is not None and rss >= 4 * guard.GIB
                if process.poll() is not None or timed_out or over_memory:
                    receipt = guard.wait_children([child])[directory]
                    receipt["sampled_peak_rss"] = max(receipt["sampled_peak_rss"], peaks.get(directory, 0))
                    run.write(directory / "child.json", receipt)
                    active.remove(item)
                    completed.append(item)
            if active:
                time.sleep(.25)
    finally:
        if active:
            guard.wait_children([child for _, child, _ in active])
    return completed


def classify(case, result, floor):
    if "pruned" in result["first_failure"]["fate"]:
        return "PRUNE"
    if result["first_failure"]["fate"] == "complete":
        return "COMPLETE"
    if result["first_failure"]["fate"] == "ranked out":
        return "ORDER"
    if case != run.FLOOR[1] and result["queued_at_cap"] and result["mean_expansion_ms"] >= 3 * floor:
        return "COST"
    if result["first_failure"].get("same_depth_alternatives", 0):
        return "ORDER"
    return "UNCLASSIFIED CAP"


def stage1():
    assert run.load(OUT / "STAGE0.json")["status"] == "PASS"
    guard.checkpoint("STAGE1_START")
    freeze()
    observer, compilation = build.build_observer()
    verifier = WORK / "build/keypath"
    offline = build.compile_cpp(ROOT / "scripts/fs1467_keypath.cpp", verifier,
                                verifier.parent / "keypath_build", "-I", verifier.parent)
    cases = {}
    for label, child, readers in trace_jobs([(case, WORK / "stage1" / case) for case in CASES], observer):
        cases[label] = run.summarize(label, CAP, child, readers, grade=False)
        cases[label]["trace"] = reconstruct(label, child[1], verifier, readers)
        run.write(WORK / "stage1_progress.json", cases)
    floor = cases[run.FLOOR[1]]["trace"]["mean_expansion_ms"]
    verdicts = {case: classify(case, row["trace"], floor) for case, row in cases.items()}
    status = "PRUNE" if "PRUNE" in verdicts.values() else "COMPLETE"
    guard.checkpoint("STAGE1", status=status, protocol=run.pin(PROTOCOL), cases=cases,
                     verdicts=verdicts, observer=compilation, offline_verifier=offline)


if __name__ == "__main__":
    run.setup()
    if sys.argv[1:] != ["stage1"]:
        raise SystemExit("usage: fs1467_trace.py stage1")
    stage1()
