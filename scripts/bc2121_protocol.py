"""Input pins, clocks, and the fixed design of the branch-local P37 study."""

from hashlib import file_digest
import json
from pathlib import Path
import shutil
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
LANE1 = ROOT.with_name("NoitaEyePuzzle")
LANE2 = ROOT.with_name("NoitaEyePuzzle-lane2")
OUT = ROOT / "results/branchcrib_2121_20261130"
GEN = OUT / "generated"
P37_FREEZE = LANE2 / "results/w4proof_2110_20261130/P37_FREEZE.json"
BRANCH_FREEZE = ROOT / "results/sharedreturn_2120_20261130/FREEZE.json"
READER_BUILD = LANE1 / "results/cribgate_2100_20261129/generated/build"
LABELS = ("EN1", "FI1", "EN2", "FI2")
SIZES = list(range(8, 17))
MASTER = "bc2121-v1/2026-11-30/independent-pairs"
RESERVE = 300


def awake():
    return time.clock_gettime(time.CLOCK_UPTIME_RAW)


def read(path):
    return json.loads(path.read_text())


def write(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(".tmp")
    tmp.write_text(json.dumps(data, sort_keys=True, indent=2, allow_nan=False) + "\n")
    tmp.replace(path)


def pin(path):
    with path.open("rb") as stream:
        digest = file_digest(stream, "sha256").hexdigest()
    return dict(path=str(path.relative_to(ROOT) if path.is_relative_to(ROOT) else path),
                bytes=path.stat().st_size, sha256=digest)


def verify(spec, base=ROOT):
    path = base / spec["path"]
    current = pin(path)
    if any(current[k] != spec[k] for k in ("bytes", "sha256")):
        raise ValueError(f"Pin mismatch for {path}")
    return current


def checkpoint(name, **fields):
    from datetime import datetime, timezone

    start = read(OUT / "START.json")
    now = awake()
    record = dict(utc=datetime.now(timezone.utc).isoformat(timespec="milliseconds"),
                  awake_s=round(now - start["start_awake"], 3), awake_clock=now,
                  free_disk_bytes=shutil.disk_usage(OUT).free, **fields)
    write(OUT / f"{name}.json", record)
    print(name, fields.get("status", ""), record["awake_s"], flush=True)
    return record


def deadline():
    start = read(OUT / "START.json")
    return start["start_awake"] + start["hard_awake_seconds"] - RESERVE


def check(end):
    if awake() >= end:
        raise TimeoutError("Awake-time cap with closeout reserve")


def import_lane2():
    sys.dont_write_bytecode = True
    sys.path.insert(0, str(LANE2 / "scripts"))


def freeze():
    target = OUT / "FREEZE.json"
    if target.exists():
        raise FileExistsError(target)
    p37, branch = read(P37_FREEZE), read(BRANCH_FREEZE)
    prereg = read(LANE2 / verify(p37["prereg"], LANE2)["path"])
    assert p37["entry"] == "wp2110_pipeline.solve_packet"
    assert p37["reader"]["cap_cpu_s"] == 2400
    assert p37["proof"]["sizes"] == SIZES
    sources = [verify(spec, LANE2) for spec in p37["sources"]]
    branch_code = [verify(spec) for spec in branch["code"]
                   if Path(spec["path"]).name in {"sr2120_model.py", "sp2119_model.py"}]
    assert len(branch_code) == 2
    builds = [verify(spec, LANE2) for spec in prereg["builds"][:2]]
    for spec in p37["portable_reader_builds"]:
        builds.append(verify(spec, LANE1))
    builds.append(verify(p37["rule"]["portfolio_backend"]))
    geometry = verify(p37["geometry"], LANE2)
    books = p37["books"]
    for book in books.values():
        book["file"] = verify(book["file"], LANE2)
    plan = dict(
        status="FROZEN_BEFORE_DRAW_AND_ENGINE", labels=LABELS, master_seed=MASTER,
        seed_rule="P37 size/source/key domains under the new bc2121-v1 root. "
                  "Branch-map seed uses sr2120-v1 under that root and pair label.",
        draw="P37 archived public books and frozen lexical/key recipe, fresh streams. "
             "Four independent uniform sizes 8..16. No result-based resampling.",
        arms="One reset deck versus the step 2120 conditional child completions. "
             "The same plaintext, reset, read sites and move are used in both arms.",
        crib="Nine 30-cell prefixes, canonical equality classes with literal space token 26.",
        cutoff="Clock indices are zero-based. A body’s paired prefix ends at its first "
               "cross-arm mismatch. Also report the root split and each leaf's final split.",
        p37_freeze=pin(P37_FREEZE), branch_freeze=pin(BRANCH_FREEZE), engine_sources=sources,
        generator_sources=branch_code, native_builds=builds, geometry=geometry, books=books,
        reader_plan=verify(p37["reader"]["plan"]), reader=p37["reader"],
        proof=dict(p37["proof"], cap_cpu_s=1200),
        harness=[pin(ROOT / "scripts" / f"bc2121_{name}.py")
                 for name in ("protocol", "plants", "run")],
        resource=dict(workers=2, stage1_awake_s=9000, stage2_awake_s=1800,
                      child_memory_bytes=5 << 30, launch_disk_floor_bytes=6 << 30,
                      closeout_reserve_awake_s=RESERVE),
        cohort_order="Finish and seal the four shared-deck twins before scoring the baseline. "
                     "Run branch-local only if the baseline passes. Seal each arm before grading.",
        baseline="At least 3 of 4 first reader witnesses match at least 1007/1027 and "
                 "independently replay all nine bodies under a legal key. Match names by "
                 "crib anchoring, then one truth-assisted assignment of unused names as in P37.",
        proof_schedule="Branch-local only after reader key miss. Use the unchanged "
                       "P37 8..16 proportional and rolling allocation with 1200 CPU s total. "
                       "No planted size is passed to either tier.",
        outcomes={
            "KEY": "Any reader or proof-tier legal shared key replays the complete sheet "
                   "and all crib cells. Record agreement and recovered size.",
            "KEYLESS": "No KEY was found and LRAT checked at the planted size. Record all "
                       "other checked and open sizes. Reader refutations alone do not count.",
            "CAPPED/OPEN": "No legal key or checked proof at the planted size. Record all sizes "
                           "and stopping phases, including awake caps."},
        reading="Baseline below 3/4 = UNRESOLVED and stop. Otherwise >=3/4 branch-local "
                "KEYLESS at true size = JOINT TEST; >=3/4 branch-local KEY = TOLERANT; "
                "all other combinations = UNRESOLVED.",
        stage2=dict(condition="JOINT TEST only", true_cut_cpu_s=600, wrong_cut_cpu_s=30,
                    wrongs_per_sheet=3,
                    variant="Use variable prefixes ending before the first paired mismatch. "
                            "Use the frozen native proof tier directly because solve_packet and "
                            "the reader witness verifier require nine full 30-cell prefixes.",
                    schedule="Blind ascending 8..16; split total CPU equally over remaining "
                             "sizes and stop at the first legal full-sheet witness.",
                    wrong_selection="First three source-ordered 980 A27_real/A30_real bank "
                                    "rows distinct from all four full true patterns. Cut and "
                                    "recanonicalize; record any aliases of true or other wrongs.",
                    bank=p37["job_price"]["bank_order"]["file"],
                    refutation="All nine sizes must have independently checked proofs. "
                               "Report true-size verdicts separately."))
    checkpoint("FREEZE", **plan)
    return read(target)
