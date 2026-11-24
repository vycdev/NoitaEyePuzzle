"""Split the two fitted components of the archived EN0 proposal."""

from dataclasses import replace
from pathlib import Path
import sys
import time
from unittest.mock import patch

from ft1578_runtime import ROOT, awake, environment, pin, read
from ji1728_precheck import ARCHIVE, OLD, OUT, WORK, checked, checkpoint
import sh1723_run as frozen
from sh1723_guarded_worker import check_limit
from sh1727_panel import footprint

STARTS = (1, 5, 10, 13)
CAP = 420


def worker(packet, root, output, answer, fixed, index, limit):
    check_limit(limit)
    import numpy as np
    import he1699_engine
    import ms1705_worker
    import ms1705_moves
    import wt1694_solver
    from hl1720_worker import proposal

    he1699_engine.ASSETS = ms1705_worker.ASSETS = ARCHIVE / "assets"
    load = wt1694_solver.stock.load_case
    warm = ms1705_moves.warm_start
    key = read(answer)

    def fixed_rows(path):
        case = load(path)
        return replace(case, moves=dict(enumerate(key["T"]))) if fixed == "rows" else case

    def fixed_names(case, p, domains, spec, scope):
        moves, names, unknown, pmask, qmask, meta, bridge = warm(case, p, domains, spec, scope)
        if fixed == "names":
            names = np.eye(case.n)[key["q"]].T
            assert np.all(qmask[names.astype(bool)])
            qmask = names
        return moves, names, unknown, pmask, qmask, meta, bridge

    with patch.object(wt1694_solver.stock, "load_case", fixed_rows), \
         patch.object(ms1705_moves, "warm_start", fixed_names):
        proposal(packet, root, frozen.SCHEDULE, output, index, CAP, False)


def diagnostics(packet, guess, truth):
    from ss1686_moves import prefix_hits

    used = {x for body in truth["plaintext"] for x in body[:-1] if x}
    supplied = {x for body in packet["crib"] for x, nxt in zip(body, body[1:])
                if x and nxt is not None}
    return dict(hits=prefix_hits(packet, guess),
                wrong_rows=sum(guess["T"][x] != truth["T"][x] for x in used), used_rows=len(used),
                wrong_supplied_rows=sum(guess["T"][x] != truth["T"][x] for x in supplied),
                supplied_rows=len(supplied), wrong_names=sum(x != y for x, y in zip(guess["q"], truth["q"], strict=True)),
                absent_rows=sum(truth["T"][x] not in guess["rankings"][x] for x in used))


def opening(packet, key):
    from collections import Counter

    cribs = [b[:b.index(None)] if None in b else b for b in packet["crib"]]
    seats = packet["sites"]
    anchored = {(seats[x] + i) % packet["n"] for body in cribs for i, x in enumerate(body)
                if not any(body[:i])}
    paths = set()
    early_cards = set()
    for body, ct in zip(cribs, packet["ciphertext"], strict=True):
        for i, x in enumerate(body[:12]):
            paths.add(tuple(body[:i + 1]))
            early_cards.add(ct[i])
    supplied = {x for body in cribs for x in body}
    all_labels = {x for body in key["plaintext"] for x in body}
    frequency = Counter(x for body in cribs for x in body)
    return dict(supplied_opening_letters=sum(bool(b) for b in cribs),
                distinct_start_reader_seats=len({seats[b[0]] for b in cribs}),
                exactly_pinned_reset_slots=len(anchored), early_12_unique_plain_paths=len(paths),
                early_12_distinct_glyphs=len(early_cards),
                seats_first_touched_only_in_hidden=len(all_labels - supplied),
                seats_never_touched=packet["a"] - len(all_labels),
                supplied_letters_by_reader=[frequency[x] for x in range(packet["a"])])


def run():
    import ctypes
    from subprocess import Popen

    assert read(OUT / "STAGE0.json")["status"] == "PASS"
    end = read(OUT / "START.json")["start_awake"] + 14400 - 480
    checkpoint("STAGE1_START", status="RUNNING", fixed_components=["names", "rows"],
               starts=STARTS, cpu_s_per_start=CAP, deadline_awake=end)
    intake = read(OLD / "SEALED_INPUTS.json")
    pairs = {x: {k: checked(v) for k, v in pair.items()} for x, pair in intake["inputs"].items()
             if not x.endswith("-shuffle")}
    answers = {x: checked(pin(ARCHIVE / "evaluator" / f"{x}.answer.json"))
               for x in pairs}
    for tag, answer in answers.items():
        assert pin(answer) == intake["evaluator_commitments"][tag]
    data, truth = read(pairs["en0"]["packet"]), read(answers["en0"])
    features = {tag: opening(read(pairs[tag]["packet"]), read(answers[tag])) for tag in pairs}

    class OracleWorker(frozen.Worker):
        def __init__(self, phase, index):
            self.fixed = phase
            self.index = index
            self.output = WORK / f"oracle-{phase}-{index:02}.json"
            self.log = self.output.with_suffix(".log")
            self.started = awake()
            self.cap = CAP
            self.usage = (ctypes.c_uint64 * 64)()
            self.footprint = 0
            limit = 3 << 30
            args = [ARCHIVE / "assets/sh1723_footprint", limit, CAP, sys.executable, "-B",
                    Path(__file__).resolve(), "worker", *pairs["en0"].values(), self.output,
                    answers["en0"], phase, index, limit]
            with self.log.open("w") as stream:
                self.child = Popen(list(map(str, args)), stdout=stream, stderr=stream)

    results = []
    pending = [(part, index) for index in STARTS for part in ("names", "rows")]
    active = []
    try:
        while active or pending:
            while pending and len(active) < 2 and awake() + 2 * CAP < end:
                active.append(OracleWorker(*pending.pop(0)))
            if not active:
                break
            for child in active[:]:
                child.footprint = max(child.footprint, footprint(child.child.pid, child.usage))
                row = child.poll(awake() >= end)
                if row is None:
                    continue
                active.remove(child)
                row.update(fixed=child.fixed, index=child.index, footprint_bytes=child.footprint)
                if row["status"] == "FINISHED":
                    stats = diagnostics(data, read(child.output), truth)
                    assert stats["wrong_names" if child.fixed == "names" else "wrong_rows"] == 0
                    row.update(stats, proposal=pin(child.output))
                results.append(row)
                checkpoint("STAGE1_PROGRESS", status="RUNNING", starts=results, opening=features)
                if row["status"] == "ERROR":
                    print(child.log.read_text(), flush=True)
            if active:
                time.sleep(.5)
    finally:
        for child in active:
            child.poll(True)
    checkpoint("STAGE1", status="COMPLETE" if len(results) == 8 and all(
               r["status"] in {"FINISHED", "CPU_CAP"} for r in results) else "INCOMPLETE",
               starts=results, opening=features, worker_cpu_s=sum(row["cpu_seconds"] for row in results))


if __name__ == "__main__":
    if sys.argv[1:] == ["run"]:
        environment(WORK / "tmp")
        run()
    else:
        packet, root, output, answer, fixed, index, limit = sys.argv[2:]
        worker(*map(Path, (packet, root, output, answer)), fixed, int(index), int(limit))
