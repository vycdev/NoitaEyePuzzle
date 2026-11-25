"""Run the frozen proposals and readers on answer-separated practice packets."""
from collections import deque
import os
from pathlib import Path
from time import sleep

from hw1772_runtime import (OUT, RESERVE, ROOT, STARTS, V4W, WIDTH, WORK,
                            Worker, awake, begin, checked, checkpoint, configure, confirm_pushed,
                            frozen, pin, read, remaining, write)
from ji1728_run import choose, proposal_row
from s83_1739_calibrate import check_work, matches

TERMINAL = {"LEGAL_KEY", "REPLAY", "PROVED_KEYLESS", "BASE_ROOT_UNSAT", "UNSAT"}


def file(tag, kind):
    return WORK / "solve" / f"{tag}.{kind}"


def checked_worker(timing):
    if timing["status"] == "ERROR" or not timing["footprint_confirmed"]:
        log = ROOT / timing["log"]["path"]
        raise RuntimeError(f"Worker failed at {log.relative_to(ROOT)}\n{log.read_text()[-3600:]}")
    return timing


def root(tag, law, packet):
    path = WORK / "inputs" / f"{tag}.{law}.root.json"
    timing = checked_worker(frozen.wait(Worker(tag + "-root", "root", 100, (law, packet, path)),
                                        awake() + remaining() - RESERVE))
    assert timing["status"] == "FINISHED", timing
    state = read(path)
    assert state["root_complete"]
    return path, dict(timing=timing, root=pin(path), status=state["status"])


def run_jobs(jobs):
    """Multiplex frozen single-threaded work through two worker slots."""
    active = {}
    pending = deque(jobs)
    try:
        while pending or active:
            if remaining() <= RESERVE and not active:
                raise TimeoutError("Practice work reached the hard awake closeout reserve")
            for _ in range(len(pending)):
                if len(active) == 2 or remaining() <= RESERVE:
                    break
                tag, launch, collect = pending.popleft()
                child = launch()
                if child is None:
                    pending.append((tag, launch, collect))
                else:
                    active[tag] = child, collect
            if pending and not active and remaining() > RESERVE:
                raise RuntimeError("No ready proposal dependency")
            for tag, (child, collect) in list(active.items()):
                timing = child.poll()
                if timing is None:
                    continue
                del active[tag]
                collect(checked_worker(timing))
            if active or pending:
                sleep(.25)
    finally:
        for child, _ in active.values():
            child.poll(True)


def propose(cases):
    """Run 19 fixed starts per case. The continuation waits for its own start 17."""
    rows = {tag: {int(index): row for index, row in (read(file(tag, "starts.json")) or {}).items()}
            for tag in cases}
    schedule = read(frozen.SCHEDULE)["starts"]
    for group in rows.values():
        for row in group.values():
            check_work(row, schedule)
            checked(row["soft"])

    def item(tag, index):
        law, packet, domains = cases[tag]
        output = file(f"{tag}-start{index:02d}", "json")

        def launch():
            base = ()
            if index == 18:
                row = rows[tag].get(17)
                if row is None:
                    return None
                base = checked(row["proposal"]), checked(row["soft"])
            return Worker(output.stem, "proposal", None, (law, packet, domains, output, index, *base))

        def collect(timing):
            row = proposal_row(packet, output, index, timing)
            if timing["status"] == "SESSION_LIMIT":
                raise TimeoutError(f"Proposal deadline reached at {tag} start {index}")
            assert timing["status"] == "FINISHED", (tag, index, timing["status"])
            trace = output.with_suffix(".trace.json")
            if trace.exists():
                row["trace"] = pin(trace)
            check_work(row, schedule)
            rows[tag][index] = row
            write(file(tag, "starts.json"), rows[tag])
            print(tag, "start", index, "hits", row["hits"], "CPU", timing["cpu_seconds"], flush=True)

        return (tag, index), launch, collect

    run_jobs([item(tag, index) for index in STARTS for tag in cases if index not in rows[tag]])
    return {tag: dict(selected=choose(group.values()), starts=len(group),
                      cpu_seconds=sum(row["timing"]["cpu_seconds"] for row in group.values()),
                      work_receipt=pin(file(tag, "starts.json"))) for tag, group in rows.items()}


def read_panels(cases):
    """Keep the four frozen phases and their shared CPU budget for each packet."""
    from nj1606_common import replay as narrow_replay
    from sc1409_replay_io import text_hash
    from w83_1758_common import replay as wide_replay

    active, results = {}, {}
    waiting = deque(cases)
    state = {tag: dict(phase=0, trials=[],
                       proposal=checked(selection["proposal"]), soft=checked(selection["soft"]))
             for tag, (_, _, _, selection) in cases.items()}

    def launch(tag):
        law, packet, domains, _ = cases[tag]
        row = state[tag]
        phase, cap = frozen.PHASE_CAPS[row["phase"]]
        cap = min(cap, frozen.READ_CPU - sum(t["timing"]["cpu_seconds"] for t in row["trials"]))
        if cap <= .05:
            return None
        output = file(tag, phase + ".json")
        horizon = awake() + min(2 * cap, remaining() - RESERVE)
        child = Worker(output.stem, phase, cap,
                       (law, packet, domains, row["proposal"], row["soft"], output, horizon, os.getpid()))
        return child, phase, output

    def finish(tag, status, witness=None, replay=None):
        row = state[tag]
        results[tag] = dict(status=status, witness=witness, replay=replay, trials=row["trials"],
                            read_cpu_seconds=sum(t["timing"]["cpu_seconds"] for t in row["trials"]))
        write(file(tag, "decision.json"), results[tag])

    try:
        while waiting or active:
            while waiting and len(active) < 2 and remaining() > RESERVE:
                tag = waiting.popleft()
                job = launch(tag)
                if job is None:
                    finish(tag, "TIME_CAP")
                else:
                    active[tag] = job
            if not active:
                if waiting:
                    raise TimeoutError("Reader deadline reached before all cases finished")
                break
            for tag, (child, phase, output) in list(active.items()):
                timing = child.poll()
                if timing is None:
                    continue
                del active[tag]
                checked_worker(timing)
                if timing["status"] == "SESSION_LIMIT":
                    raise TimeoutError(f"Reader deadline reached at {tag} {phase}")
                raw = read(output) or {}
                status = raw.get("status")
                if timing["status"] != "FINISHED" and status not in TERMINAL:
                    status = timing["status"]
                if not status or status == "ERROR":
                    raise RuntimeError(f"Missing reader status for {tag} {phase}")
                row = state[tag]
                trial = dict(phase=phase, status=status, timing=timing,
                             output=pin(output) if output.exists() else None)
                row["trials"].append(trial)
                print(tag, phase, status, timing["cpu_seconds"], flush=True)
                if status in {"LEGAL_KEY", "REPLAY"}:
                    key = raw["key"] if status == "LEGAL_KEY" else raw["certificate"]["witness"]
                    law, packet, _, _ = cases[tag]
                    packet = read(packet)
                    replay = wide_replay(packet, key, 4) if law == "B" else narrow_replay(packet, key, "L1249")
                    path = file(tag, "witness.json")
                    write(path, key)
                    finish(tag, "CERTIFIED", pin(path), replay | dict(text_sha256=text_hash(key["plaintext"])))
                elif status in TERMINAL:
                    finish(tag, "PROVED_KEYLESS")
                elif phase == "engine":
                    finish(tag, "MEMORY_CAP" if status == "MEMORY_CAP" else "TIME_CAP")
                else:
                    if phase == "v2" and status in {"IMPROVED", "UNCHANGED"}:
                        row["proposal"] = output.with_suffix(".proposal.json")
                        trial["reranked"] = pin(row["proposal"])
                    row["phase"] += 1
                    waiting.appendleft(tag)
                write(file(tag, "trials.json"), row["trials"])
            if active:
                sleep(.25)
    finally:
        for child, _, _ in active.values():
            child.poll(True)
    return results


def control():
    from ds1484_packets import encrypt
    from nj1606_common import LENGTHS
    from random import Random
    from w83_1758_common import A, N, READERS, generator, legal_row, replay

    assert confirm_pushed(OUT / "PASS_RULE.json")
    seeds = dict(key=1772000001, text=1772000002, negatives=1772000003)
    draw = generator(READERS)
    key = draw(seeds["key"], 4)
    rand = Random(seeds["text"])
    text = [[rand.randrange(A) for _ in range(size)] for size in LENGTHS]
    key["plaintext"] = text
    case = dict(n=N, a=A, sites=READERS, names=[], moves=[[0, key["T"][0]]],
                ciphertext=encrypt(text, key["q"], key["T"], READERS), crib=text)
    round_trip = replay(case, key, 4)
    rejected, rand = {}, Random(seeds["negatives"])
    for width in range(5, 9):
        rejected[width] = 0
        while rejected[width] < 250:
            rows = draw(rand.getrandbits(64), width)["T"]
            for x, row in enumerate(rows[1:], 1):
                assert sum(i != old for i, old in enumerate(row)) == width
                assert legal_row(row, x, READERS, N, width) and not legal_row(row, x, READERS, N, 4)
                rejected[width] += 1
                if rejected[width] == 250:
                    break
    path = WORK / "inputs" / "known-w4.packet.json"
    answer = WORK / "evaluator" / "known-w4.answer.json"
    write(path, case)
    write(answer, key)
    checkpoint("ROUND_TRIP", status="PASS", seeds=seeds, replay=round_trip, rejected=rejected,
               packet=pin(path), witness=pin(answer))


def stage0():
    from w83_1758_common import grade

    begin("STAGE0_REGRESSION")
    control()
    regression = read(V4W / "SEALED_INPUTS.json")["inputs"]["en0"]
    selected = read(V4W / "PROPOSALS_en0.json")["selection"]
    opened = read(WIDTH / "INPUT_w4-fi.json")
    narrow_pair = checked(regression["proposal_packet"]), checked(regression["root"])
    wide_pair = checked(opened["packet"]), checked(opened["root"])
    groups = propose({"v4w-en0": ("A", *narrow_pair), "w4-full": ("B", *wide_pair)})
    narrow = groups["v4w-en0"]["selected"]
    comparison = matches(narrow, selected)
    assert comparison["passes"] and narrow["index"] == selected["index"] and narrow["loss"] == selected["loss"], comparison
    readback = read_panels({"w4-full": ("B", *wide_pair, groups["w4-full"]["selected"])})["w4-full"]
    assert readback["status"] == "CERTIFIED", readback
    grade_row = grade(read(wide_pair[0]), read(checked(readback["witness"])),
                      read(checked(opened["evaluator_commitment"])), 4)
    assert grade_row["correct"] == 1027
    return checkpoint("STAGE0", status="PASS", round_trip=pin(OUT / "ROUND_TRIP.json"),
                      pinned=pin(OUT / "PINS.json"), narrow_comparison=comparison,
                      proposals=groups, whole_text=grade_row, readback=readback)


if __name__ == "__main__":
    import sys

    configure()
    assert sys.argv[1:] == ["stage0"]
    try:
        stage0()
    except Exception as error:
        checkpoint("STAGE0", status="FAILED", reason=repr(error))
        raise
