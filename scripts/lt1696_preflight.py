"""Run the positive controls and commit the study freeze before any panel search."""

import sys

from cg1689_sat import LEVELS
from lt1696_packets import BASE, archived, assets, opened
from lt1696_runtime import (OLD, OUT, RANKER, ROOT, STOCK, TMP, awake, boundary, checkpoint,
                           child, external, pin, read, setup, success, verify, write)
from nj1606_prepare import cuts_for
from ss1686_moves import ITERATIONS, SMOOTH_SEED
from ss1686_run import seal

ARMS = ("P8", "R6", "CORE")
PROPOSAL_CAP = 600
ARM_CAP = 900
MIN_CORRECT = 1007
SEALED_MIN_REMAINING = 4800
DIAGNOSTIC_RESERVE = 1800
ARM_RESERVE = 90
PROPOSAL_RESERVE = 150
FILES = (
    "lt1696_runtime.py", "lt1696_packets.py", "lt1696_preflight.py", "lt1696_worker.py",
    "lt1696_checks.py", "lt1696_core.py", "lt1696_rank.cpp", "lt1696_run.py",
    "lt1696_sources.py",
)


def tiny(mode, end):
    output = TMP / f"{mode}.json"
    receipt = child("lt1696_worker.py", (mode, output), mode, min(240, end - awake()))
    success(receipt)
    result = read(output)
    assert result["status"] == "PASS"
    return result | {"timing": receipt}


def stage0():
    end = read(OUT / "STAGE0_START.json")["deadline_awake"]
    assert awake() < end
    inherited = assets()
    archives = archived()
    inputs = opened(archives, 899, end, matched=True)
    known = {}
    for tag, answer in inputs["answers"].items():
        output = TMP / f"{tag}.known.json"
        paths = [ROOT / inputs["inputs"][tag][field]["path"] for field in ("packet", "root")]
        receipt = child("lt1696_worker.py", ("known", output, *paths, ROOT / answer["path"]),
                        f"known-{tag}", min(180, end - awake()))
        success(receipt)
        row = read(output)
        assert row["planted_prefix_sat"] and row["changed_prefix_unsat"]
        assert row["single_supplied_cell_change_rejected"]
        known[tag] = row | dict(timing=receipt, supplied=899)
    toy = tiny("tiny-stock", end)
    assert awake() < end
    checkpoint("STAGE0", status="PASS", inherited=inherited, archives=archives, panel=inputs,
               known=known, tiny=toy)


def stage1():
    end = boundary("STAGE1")
    stage = read(OUT / "STAGE0.json")
    assert stage["status"] == "PASS"
    audit = tiny("tiny-core", end)
    source = ROOT / "scripts/lt1696_rank.cpp"
    original = (ROOT / "scripts/ss1686_round.cpp").read_text()
    assert source.read_text() == original.replace(
        "min<size_t>(8, choices.size())", "min<size_t>(128, choices.size())", 1)
    compilation = external(("clang++", "-O3", "-std=c++17", source, "-o", RANKER),
                           "build-rank128", min(60, end - awake()))
    success(compilation)
    checkpoint("STAGE1", status="PASS", fallback_tiny=audit, compilation=compilation, ranker=pin(RANKER))
    files = [ROOT / "scripts" / file for file in FILES]
    reference = [BASE, STOCK, OLD / "FREEZE.json", OLD / "SEALED37_INPUTS.json",
                 OLD / "SEALED37_DECISIONS.json", OLD / "SEALED37_SOURCES.json",
                 ROOT / "results/cubefinish31_1654_20261123/FREEZE.json",
                 ROOT / "results/core31_1689_20261123/FREEZE.json"]
    abspath_pysat = read(BASE)["sources"]["native_sat"]
    deps = [*stage["inherited"]["inherited_scripts"].values(), *stage["inherited"]["assets"],
            pin(RANKER), verify(abspath_pysat), *(pin(p) for p in files + reference)]
    deps += [pin(ROOT / "scripts" / name) for name in (
        "cg1689_sat.py", "lt1696_rank.cpp", "nj1606_common.py", "nj1606_prepare.py", "cr1413_common.py",
        "cr1413_prepare.py", "h43_1607_packets.py", "tq1283_search.cpp", "cw1656_worker.py",
        "ro1475_sources.py", "gp1581_sources.py")]
    protocol = dict(
        status="FROZEN_BEFORE_899_SEARCH",
        cards=37, alphabet=27, model="L1249", reader="floor(37 * letter / 27)",
        cuts={str(total): cuts_for(total) for total in (899, 930)},
        proposal=dict(seed=SMOOTH_SEED, iterations=ITERATIONS, seconds=PROPOSAL_CAP,
                      native_round="unchanged 1691 executable",
                      matched_pair="Compute once from the identical supplied prefixes; reuse only that proposal."),
        arms=dict(P8="Original eight most frequent variable rows, ties by letter index",
                  R6="Original at most six whole move row changes and unrestricted reset names",
                  CORE=dict(source="1689 guarded row cuts on the same L1249 stock and suffix formulas",
                            levels=[*LEVELS[:-1], "free"], ranking="same native score and tie order, expanded to 128",
                            widening="Only the active rows named by a failed assumption core. Empty core exhausts.")),
        frozen_arm_caps_seconds=dict.fromkeys(ARMS, ARM_CAP),
        schedules=dict(opened="One worker. All proposals, then P8 and R6 on all eight cases, then CORE on all eight. "
                              "Full arm ceilings where the study limit allows. Budget 1,800 seconds for the "
                              "conditional 930 diagnostic. With time short, reserve 150 seconds for each "
                              "outstanding proposal and 90 seconds for each outstanding arm.",
                       diagnostic_reserve_seconds=DIAGNOSTIC_RESERVE,
                       outstanding_arm_reserve_seconds=ARM_RESERVE,
                       outstanding_proposal_reserve_seconds=PROPOSAL_RESERVE,
                       opened_930="If 899 fails, run the same arms on the same four opened plants only, report-only.",
                       sealed="If 899 passes, build and commit two new English and two new Finnish matched pairs. "
                              "Search only if 4,800 awake seconds remain at the stage boundary; run only the first "
                              "passing arm in P8, R6, CORE order. Commit decisions before grading.",
                       deadline="12,600 measured awake seconds with the final 240 reserved for closeout."),
        gate=dict(per_arm="At least three of four plants each at >=1007/1027 and legal equivalent all-nine replay.",
                  per_shuffle="Every executed arm ends exhausted or capped without a replay; any legal replay fails.",
                  selection="First legal all-nine replay per arm; no choice based on answer.",
                  toy_only=True),
        stage0=pin(OUT / "STAGE0.json"), stage1=pin(OUT / "STAGE1.json"),
        dependencies={p["path"]: p for p in deps},
        source_seed=1696000000,
    )
    write(OUT / "FREEZE.json", protocol)
    receipts = [OUT / f"{name}.json" for name in (
        "START", "STAGE0_START", "STAGE0", "STAGE1_START", "STAGE1", "FREEZE")]
    revision = seal([*files, *receipts], "Freeze shorter 37-card puzzle prefixes and core-guided fallback")
    print("Freeze committed", revision, flush=True)


if __name__ == "__main__":
    setup()
    command = sys.argv[1]
    try:
        {"stage0": stage0, "stage1": stage1}[command]()
    except Exception as exc:
        checkpoint(command.upper(), status="STOPPED_PREFLIGHT", error=repr(exc))
        raise
