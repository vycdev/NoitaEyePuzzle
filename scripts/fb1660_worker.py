"""Run the pinned puzzle search programs with step-local paths and receipts."""

import json
from pathlib import Path
import sys
from unittest.mock import patch

from br1619_prefix import independent_positions, search as stock_search
import cb1654_worker as recursive
import cf1583_worker
from cl1466_engine import load_case
from cu1651_checks import PlainGlucose
from cu1651_worker import eager_pool, support
from fm1577_common import ROOT, awake, read, write
import lg1603_runtime as watchdog
from lg1603_worker import restrict
import sr1652_pool

WORK = ROOT / "generated/fallback770_1660"


def cube_search(packet_path, output, stop, started):
    trace = output.with_suffix(".refutations.jsonl")
    restrict([packet_path, output, output.with_suffix(".json.tmp"), trace])
    packet = read(packet_path)
    verified = None

    def publish(row):
        nonlocal verified
        key = row["certificate"]
        if key is not None and verified is None:
            proof = independent_positions(packet, key)
            verified = (proof, awake() - started)
        proof, seconds = verified or (None, None)
        write(output, row | dict(independent_replay=proof, first_verified_awake_seconds=seconds))

    partition, bounded, lookahead = recursive.partition, recursive.bounded, recursive.child_lookahead
    with trace.open("w", buffering=1) as stream:
        def record(kind, cube):
            stream.write(json.dumps([kind, cube], separators=(",", ":")) + "\n")

        def observed_partition(*args):
            survivors, dropped, probes = partition(*args)
            for cube in dropped:
                record("unit", cube)
            return survivors, dropped, probes

        def observed_bounded(solver, pool, cube, conflicts):
            result = bounded(solver, pool, cube, conflicts)
            if result is False:
                record("search", cube)
            return result

        def observed_lookahead(solver, pool, cube, guard):
            plan, consistent = lookahead(solver, pool, cube, guard)
            if not consistent:
                record("lookahead", cube)
            return plan, consistent

        with patch.multiple(recursive, partition=observed_partition, bounded=observed_bounded,
                            child_lookahead=observed_lookahead):
            recursive.search(packet, stop, publish)


def spot_check(packet_path, output, prior_output, trace, stop):
    restrict([packet_path, output, output.with_suffix(".json.tmp"), prior_output, trace])
    groups = read(prior_output)["groups"]
    records = [json.loads(line) for line in trace.read_text().splitlines()]
    # Sample the first, middle and last recorded refutation of each kind.
    sample = []
    for kind in ("unit", "search", "lookahead"):
        candidates = [cube for source, cube in records if source == kind]
        indices = sorted({0, len(candidates)//2, len(candidates)-1}) if candidates else []
        sample.extend((kind, candidates[i]) for i in indices)
    checks = []
    with PlainGlucose() as solver:
        pool = eager_pool(solver, read(packet_path))
        for group in groups:
            for row in group["split_variables"]:
                assert row["literal"] == support(pool, row["letter"], row["site"])
        for kind, cube in sample:
            if awake() >= stop - .4:
                break
            solver.conf_budget(2048)
            result = solver.solve_limited(assumptions=cube)
            assert result is not True, (kind, cube)
            checks.append(dict(kind=kind, cube=cube, status="UNSAT" if result is False else "CAP"))
            write(output, dict(sample_size=len(sample), checks=checks, sat=solver.accum_stats()))


def full_shuffle(packet, output, prefix, stop):
    restrict([packet, output, output.with_suffix(".json.tmp"), prefix])
    target, prior = read(packet), read(prefix)
    cf1583_worker.search("completion", target, load_case(packet), prior, stop,
                         publish=lambda row: write(output, row))


def pool_search(request, output, stop):
    sr1652_pool.WORK = WORK
    sr1652_pool.restrict([request, output, output.with_suffix(".json.tmp"), output.with_suffix(".hits"),
                          output.with_suffix(".counts"), WORK / "tmp/sweep.dylib",
                          WORK / "tmp/replay.dylib", sr1652_pool.HIST / "model_en.ngram.gz",
                          sr1652_pool.HIST / "model_fi.ngram.gz"])
    sr1652_pool.run(request, output, stop)


if __name__ == "__main__":
    mode, request, output, stop, budget, *other = sys.argv[1:]
    request, output, stop, budget = Path(request), Path(output), float(stop), float(budget)
    watchdog.WORK = WORK
    watchdog.configure_worker()
    if mode in ("A", "C"):
        glyphs = Path(other[0]) if other else None
        stock_search(output, stop, budget, request, glyphs)
    elif mode == "B":
        cube_search(request, output, stop, stop-budget)
    elif mode == "full-shuffle":
        full_shuffle(request, output, Path(other[0]), stop)
    elif mode == "spot-check":
        spot_check(request, output, Path(other[0]), Path(other[1]), stop)
    elif mode == "pool":
        pool_search(request, output, stop)
    else:
        raise ValueError(mode)
