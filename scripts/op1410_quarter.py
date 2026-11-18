"""Run the quarter-known development plants and their independently built null."""

import copy
from concurrent.futures import ThreadPoolExecutor
import os
from pathlib import Path
import random
import sys
from types import SimpleNamespace

from op1410_common import (
    BANKS_TOOL, G, OLD, R, ROOT, awake, bankread,
    bankwrite, budget_bank, check_pin, checkpoint, extract, known_prefixes, legal,
    native_input, pin, read, run, serialize, write,
)
from op1410_portfolio import DECODE_CAP, decode_case, flag_row, timed, verify_design

POOL_CAPS = (1200, 1200, 1200, 600, 600, 600)


def pool_worker(tag, index, seed):
    # The inherited wrapper reads frozen models and binaries and writes only
    # via these task-local paths. Each pool slot runs one active computation.
    import bp1400_build as inherited

    for variable in ("TMPDIR", "TEMP", "TMP"):
        os.environ[variable] = str(G / "tmp")
    for variable in ("CLANG_MODULE_CACHE_PATH", "XDG_CACHE_HOME"):
        os.environ[variable] = str(G / "cache")
    inherited.G = inherited.port.G = G
    inherited.R = inherited.port.R = R
    inherited.port.HARD_CAP = 14400
    inherited.checkpoint = checkpoint

    def clock(stage, **kwargs):
        elapsed = awake() - read(R / "START.json")["start_awake"]
        if elapsed >= 14400:
            raise TimeoutError(stage)
        return elapsed

    inherited.clock = clock
    inherited.pool_worker(tag, int(index), int(seed), ROOT / "generated/rb1388")


def build_bridge(tag, packet, pool):
    for name in ("expand", "condition"):
        link = G / name
        if not link.exists():
            link.symlink_to(OLD / name)
        assert link.resolve() == OLD / name
    namespace = dict(
        G=G, BP=BANKS_TOOL.parent, native_input=native_input,
        serialize=serialize, read=read, pin=pin, bankwrite=bankwrite, budget_bank=budget_bank,
        Path=Path, VARIANTS={"bridge": 120},
        port=SimpleNamespace(awake=awake, timed=run, bankread=bankread, legal=legal),
    )
    extract("bb1406_run.py", {"read_pools", "matching_condition", "rebuild_case"}, namespace)
    return namespace["rebuild_case"](tag, packet, pool, variants=("bridge",))


def prepare_null(design):
    spec = design["quarter"]
    assert spec["pool_caps"] == list(POOL_CAPS) and spec["null_parent"] == "Q25_EN"
    tag = "Q25_null"
    parent_path = check_pin(design["panel"][spec["null_parent"]]["packet"])
    parent = read(parent_path)
    context = dict(copy=copy, random=random)
    extract("fg1389_run.py", {"match_null"}, context)
    packet, attempts = context["match_null"](parent, spec["null_seed"])
    assert sum(len(text) for text, _ in known_prefixes(packet)) == 253
    assert known_prefixes(parent) == known_prefixes(packet)
    packet_path = G / "inputs" / f"{tag}.json"
    write(packet_path, packet)
    checkpoint("QUARTER_NULL_INPUT", packet=pin(packet_path), parent=pin(parent_path),
               shuffle_attempts=attempts)
    pool_receipts = []
    began = awake()
    with ThreadPoolExecutor(max_workers=2) as workers:
        for start in (0, 2, 4):
            jobs = []
            for i in (start, start + 1):
                label = f"POOL_{tag}_{i}"
                args = [sys.executable, "-B", __file__, "pool", tag, str(i), str(spec["pool_seeds"][i])]
                jobs.append(workers.submit(timed, args, label, POOL_CAPS[i] + 15))
            for i, job in zip((start, start + 1), jobs, strict=True):
                timings = job.result()
                info = read(R / f"POOL_{tag}_{i}.json")
                assert info["cap"] == POOL_CAPS[i] and info["seed"] == spec["pool_seeds"][i]
                assert info["seconds"] <= info["cap"]
                check_pin(info["output"])
                pool_receipts.append(dict(**info, timings=timings))
            checkpoint("QUARTER_NULL_POOL_PROGRESS", completed=len(pool_receipts),
                       seconds=awake() - began, restarts=pool_receipts)
    pool = G / "inputs" / f"{tag}.pool"
    keys = [read(check_pin(row["output"]))["key"] for row in pool_receipts]
    assert all(legal(key, packet["n"], packet["a"]) for key in keys)
    pool.write_text(" ".join(map(str, [len(keys)] + [v for key in keys for row in key["T"] for v in row]))
                    + "\n")
    build = build_bridge(tag, packet, pool)
    bridge = build["variants"]["bridge"]
    flags = flag_row(bridge["eligible_additions"])
    checkpoint("QUARTER_NULL_BUILD", build=build, packet=pin(packet_path), pool=pin(pool),
               restarts=pool_receipts, flags=flags)
    return packet, check_pin(bridge["bank"]), flags


def stage4():
    design, commit = verify_design()
    assert (R / "STAGE3.json").exists()
    started = checkpoint("STAGE4_BEGIN", status="CHECKING_TIME")
    quarter = design["quarter"]
    if started["remaining_awake_seconds"] < quarter["minimum_remaining_seconds"]:
        checkpoint("STAGE4", status="SKIPPED_TIME_LIMIT",
                   required_seconds=quarter["minimum_remaining_seconds"])
        return
    results = []
    saved_flags = read(R / "STAGE2.json")["cases"]
    for tag in quarter["cases"][:2]:
        row = design["panel"][tag]
        packet = read(check_pin(row["packet"]))
        assert sum(len(text) for text, _ in known_prefixes(packet)) == 253
        existing = R / f"CASE_{tag}.json"
        results.append(read(existing) if existing.exists() else decode_case(
            tag, packet, check_pin(row["bridge"]), saved_flags[tag]["flags"]))
    # Three waves of two frozen builder restarts, then one decode wave.
    remaining = 14400 - (awake() - read(R / "START.json")["start_awake"])
    reserve = sum(POOL_CAPS[::2]) + DECODE_CAP + 180
    if remaining < reserve:
        checkpoint("STAGE4", status="PARTIAL_TIME_LIMIT", cases=results, null="NOT_RUN",
                   null_full_budget_reservation_seconds=reserve)
        return
    packet, bridge, flags = prepare_null(design)
    results.append(decode_case("Q25_null", packet, bridge, flags))
    passed = all(item["success"] for item in results)
    checkpoint("STAGE4", status="PASS" if passed else "FAIL", cases=results,
               freeze_commit=commit, gate_credit=False)
    if passed:
        checkpoint("PIPELINE_V3", status="FROZEN_FOR_FUTURE_25_PERCENT_GATE",
                   design=pin(R / "DESIGN_FREEZE.json"), design_commit=commit,
                   stage4=pin(R / "STAGE4.json"), files=[*design["sources"], *design["runtime"],
                                                       design["binaries"], design["guard"]])
        (R / "LANE3_HANDOFF.md").write_text(
            "# Future sealed quarter-known gate\n\n"
            "Use PIPELINE_V3.json to reproduce the Bridge builder, two open-row beams, R0 and the "
            "worst-message guard. Freeze a fresh four-plant quarter-known protocol with matched nulls "
            "and the owner’s 98% plus equivalence rule before generation. Seal every output before "
            "revealing the plants and verify all nine messages under each returned legal key. "
            "This developmental run used only the saved plants and one matched null.\n"
        )


if __name__ == "__main__":
    if sys.argv[1] == "pool":
        pool_worker(*sys.argv[2:])
    else:
        assert sys.argv[1] == "stage4"
        stage4()
