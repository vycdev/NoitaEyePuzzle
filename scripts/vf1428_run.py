"""Timed exact W4 practice replay and value-decision diagnostic."""
import math
import sys

import bl1427_run as harness
from lb1394_common import GIB, ROOT, load, pin, rows, verify_pin, write
from ro1421_trace import log_rows
from vf1428_build import materialize

WORK = ROOT / "generated/vf1428"
OUT = ROOT / "results/valuefirst_1428_20261118"
BL = ROOT / "results/w4blind_1427_20261118"
CASES = harness.CASES
STALLED = harness.STALLED
COMPARISONS = harness.COMPARISONS
harness.WORK = WORK
harness.OUT = OUT


def initialize():
    start = OUT / "START.json"
    if not start.exists():
        write(start, dict(start_utc="2026-11-18T17:31:36Z", start_awake=546011.832006458,
                          initial_free_gib_floor=90, hard_awake_seconds=14400,
                          awake_clock="macOS monotonic / CLOCK_UPTIME_RAW",
                          worker_limit=2, rss_limit_bytes=4*GIB, min_free_bytes=6*GIB))
    harness.initialize()


def historical(name):
    path = BL / f"{name}.json"
    assert harness.git_bytes("db382e4d3", path) == path.read_bytes(), path
    return load(path)


def walk_wave(cases, binary, value=False):
    jobs = []
    cap = 600 if value else 180
    for case in cases:
        tag = f"{'value' if value else 'base'}_{case}"
        packet = harness.make_case(case, tag, cap, track=True)
        legacy = ROOT / "generated/bl1427/inputs" / f"walk_D0_{case}.txt"
        head, body = packet.read_bytes().split(b"\n", 1)
        old_head, old_body = legacy.read_bytes().split(b"\n", 1)
        assert body == old_body and head.split()[:3] + head.split()[4:] == (
            old_head.split()[:3] + old_head.split()[4:]), case
        flags = ("--vf",) if value else ()
        jobs.append(harness.job(tag, binary, packet, cap, "--bl-walk", "--ro-diagnose", *flags))
    harness.run(jobs)
    seals = {tag: harness.seal(tag) for tag, _, _ in jobs}
    harness.checkpoint(f"WAVE_{jobs[0][0]}_SEALED", files=seals)
    return {case: (tag, harness.walk_record(tag, case, seals[tag]))
            for case, (tag, _, _) in zip(cases, jobs, strict=True)}


def summarize(record):
    return {key: record[key] for key in ("blind_length", "blind_branching", "certificate_depth",
                                          "blind_binary_splits", "exact_characters")} | {
        "rank_product": math.prod(row["rank"] for row in record["depths"]),
        "ranks_gt_one": [row["rank"] for row in record["depths"] if row["rank"] > 1],
        "files": record["files"],
    }


def stage0():
    harness.before("STAGE0_BEGIN", 1200)
    harness.stage0()
    replay = load(OUT / "STAGE0.json")
    old_replay = historical("STAGE0")
    assert replay["prefix"] == old_replay["prefix"]
    for field in ("baseline_source", "v1_source"):
        assert replay[field]["sha256"] == old_replay[field]["sha256"]
    source = WORK / "decision.cpp"
    source.write_text(harness.materialize((WORK / "ordered.cpp").read_text()))
    reference = historical("STAGE1_BASELINE")
    verify_pin(reference["source"], source)
    binary = harness.compile_native("decision", source, "-lcompression")
    baseline = {}
    for cases in (STALLED, COMPARISONS):
        for case, (tag, record) in walk_wave(cases, binary).items():
            expected = historical(f"WALK_D0_{case}")
            for key, value in reference["baseline"][case].items():
                assert record[key] == value, f"{case} {key}: {record[key]} differs from {value}"
            assert record["depths"] == expected["depths"], f"{case} full path differs"
            baseline[case] = summarize(record)
            write(WORK / "outputs" / f"{tag}_walk.json", record)
    harness.checkpoint("STAGE0_BASELINE", status="PASS", cases=baseline, source=pin(source),
                       binary=pin(binary), prefix=replay["prefix"])


def freeze_walk():
    harness.before("STAGE1_FREEZE_START")
    baseline = load(OUT / "STAGE0_BASELINE.json")
    assert baseline["status"] == "PASS"
    verify_pin(baseline["source"])
    source = WORK / "value.cpp"
    source.write_text(materialize((WORK / "decision.cpp").read_text()))
    binary = harness.compile_native("value", source, "-lcompression")
    harness.checkpoint(
        "WALK_RULE", status="FROZEN_BEFORE_VALUE_WALKS", baseline=pin(OUT / "STAGE0_BASELINE.json"),
        code=[pin(ROOT / "scripts" / name) for name in
              ("vf1428_build.py", "vf1428_value.h", "vf1428_run.py")],
        source=pin(source), binary=pin(binary), walk_seconds=600,
        metric="Multiply the one-based planted child rank at every depth through the terminal node. "
               "Use the same existing queue comparator for both solvers over accepted siblings, "
               "including deterministic ordinal ranks in ties (earlier enqueue first). Step 1427's "
               "published first-reveal child-count product is retained separately and is not a full-path "
               "rank product. For value decisions, also record raw R2 and surviving R2 order ranks.",
        selection="Compare full-path rank products on all four cases. Require at most one hundredth "
                  "of each fi0 and en1 baseline, and no increase on en0 or fi1. A capped or invalid "
                  "walk cannot pass.",
        choices="Extend the first unfinished message in packet order by one hidden letter. Each "
                "child forces the observed card's inverse deck cell to its letter's reader position, "
                "activates the appropriate composition, and propagates. Close singleton reader domains "
                "across all messages. Rank by frozen R2 conditional S given up to four contiguous "
                "left neighbours already determined at the node, with ties in alphabet order. "
                "The queue retains its existing score-plus-progress comparator.",
        group_order=[list(STALLED), list(COMPARISONS)])


def walk_details(tag, record):
    decisions, reveals = {}, {}
    for kind, *fields in log_rows(harness.result(tag, "order.tsv")):
        if kind == "V" and int(fields[-1]):
            depth, body, offset, letter, raw, accepted = map(int, fields[:6])
            assert depth not in decisions and accepted > 0
            decisions[depth] = dict(body=body, offset=offset, letter=letter, r2_rank=raw,
                                    accepted_r2_rank=accepted, r2_score=float(fields[6]))
        elif kind == "H":
            depth, body, offset = map(int, fields)
            reveals.setdefault(depth, []).append([body, offset])
    moves_since_reveal = names_since_reveal = moves_total = names_total = 0
    expanded = {row["depth"]: row for row in rows(harness.result(tag, "expansions.jsonl"))}
    value_ranks, reveal_rows = [], []
    depth_rows = record["depths"]
    for row, child in zip(depth_rows, depth_rows[1:]):
        depth = row["depth"]
        if depth in decisions:
            value_ranks.append(dict(depth=depth, queue_rank=child["rank"],
                                    siblings=child["siblings"], **decisions[depth]))
        else:
            split = expanded[depth]
            if split["letter"] < 27:
                moves_since_reveal += 1
                moves_total += 1
            else:
                names_since_reveal += 1
                names_total += 1
        gain = child["hidden"] - row["hidden"]
        if gain:
            assert gain == len(reveals[depth+1])
            reveal_rows.append(dict(depth=depth+1, positions=reveals[depth+1],
                                    move_splits_since_prior=moves_since_reveal,
                                    name_splits_since_prior=names_since_reveal))
            moves_since_reveal = names_since_reveal = 0
    assert depth_rows[-1]["hidden"] == 516
    return dict(value_decisions=value_ranks, reveals=reveal_rows, root_reveals=depth_rows[0]["hidden"],
                move_splits=moves_total, name_splits=names_total,
                move_splits_after_last_reveal=moves_since_reveal,
                name_splits_after_last_reveal=names_since_reveal)


def stage1():
    harness.before("STAGE1_START", 1260)
    rule = harness.local_and_remote(OUT / "WALK_RULE.json")
    for spec in (rule["baseline"], rule["source"], rule["binary"], *rule["code"]):
        verify_pin(spec)
    binary = ROOT / rule["binary"]["path"]
    baseline = load(OUT / "STAGE0_BASELINE.json")["cases"]
    candidate = {}
    for cases in rule["group_order"]:
        for case, (tag, record) in walk_wave(cases, binary, value=True).items():
            details = walk_details(tag, record)
            write(WORK / "outputs" / f"{tag}_walk.json", record | details)
            row = summarize(record) | details
            row["full_path"] = pin(WORK / "outputs" / f"{tag}_walk.json")
            candidate[case] = harness.checkpoint(f"WALK_{case}", **row)
    passes = {case: candidate[case]["rank_product"] * (100 if case in STALLED else 1)
              <= baseline[case]["rank_product"] for case in CASES}
    harness.checkpoint("STAGE1", status="GO" if all(passes.values()) else "STOP_WALK_RULE",
                       cases={case: {"passes": passes[case], "baseline": baseline[case]["rank_product"],
                                     "value_first": candidate[case]["rank_product"],
                                     "receipt": pin(OUT / f"WALK_{case}.json")} for case in CASES},
                       rule=pin(OUT / "WALK_RULE.json"))


if __name__ == "__main__":
    initialize()
    stage = sys.argv[1]
    try:
        globals()[stage]()
    except Exception as exc:
        harness.checkpoint(f"BLOCKER_{stage}", detail=f"{type(exc).__name__}: {exc}")
        raise
