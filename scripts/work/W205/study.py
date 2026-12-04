#!/usr/bin/env python3
"""Freeze, prepare, seal, physically replay, then score W205 stress panels."""

import argparse
import hashlib
from pathlib import Path

from anchors import solve_window
from common import BOOK, ROOT, Budget, checked_load, file_pin, load, save, verified_menu
from datasets import DRAW_COUNT, ENDPOINTS, WITNESSES, prepare_historical, prepare_transfer, reference_cases
from physical import audit
from evaluate import aggregate, score_packet
from collections import Counter


HERE = Path(__file__).resolve().parent
BULK = ROOT / "generated/work_W205"
RESULTS = ROOT / "results/work/W205"
NOTE = ROOT / "notes/work/WORK_W205.md"
STAGES = ("freeze", "prepare", "solve", "replay", "score")
CAPS = {
    "history": {"prepare": 50, "solve": 75, "replay": 130, "score": 178},
    "transfer": {"prepare": 750, "solve": 950, "replay": 1780, "score": 1898},
}


def pins():
    w163, w122 = HERE.parent / "W163", HERE.parent / "W122"
    dependencies = [
        BOOK, WITNESSES, ENDPOINTS, RESULTS / "eligibility.json",
        *(HERE / name for name in ("anchors.py", "datasets.py", "eligibility.py", "physical.py", "evaluate.py", "study.py")),
        *(w163 / name for name in ("common.py", "packets.py", "census.py", "replay.py", "solve.py")),
        *(w122 / name for name in ("run.py", "model.py", "slots.py", "oracle.py")),
        *(ROOT / "scripts" / name for name in ("tier1_affine_rank_insertion.py", "tier1_insertion_crib_projection.py")),
    ]
    return {str(path.relative_to(ROOT)): file_pin(path) for path in dependencies}


def protocol():
    note = NOTE.read_text(encoding="utf-8")
    fixed = note.split("## Test as fixed before running\n", 1)[1].split("\n## What was run\n", 1)[0]
    return hashlib.sha256(fixed.encode()).hexdigest()


def freeze(kind, utc):
    setting = {"utc": utc, "kind": kind, "inputs": pins(), "protocol": protocol(), "caps": CAPS[kind],
               "transfer_draws": DRAW_COUNT, "planned_witness_cases": 8}
    save(BULK / f"{kind}-freeze.json", setting)


def budget_for(kind, stage, receipt=None):
    return Budget(used=0 if receipt is None else receipt["used_cpu_seconds"], limit=CAPS[kind][stage])


def time_fields(budget):
    return {"cpu_seconds": budget.elapsed, "used_cpu_seconds": budget.used + budget.elapsed,
            "wall_seconds": budget.wall}


def prepare(kind, utc):
    budget = budget_for(kind, "prepare")
    frozen_path = BULK / f"{kind}-freeze.json"
    frozen = load(frozen_path)
    if frozen["inputs"] != pins() or frozen["protocol"] != protocol():
        raise ValueError("Frozen dependency changed")
    menu = verified_menu("FI30")
    verse, choices, cases = reference_cases(load(WITNESSES), load(ENDPOINTS), menu)
    for case in cases:
        case["planted_index"] = menu.index(case["planted"])
    planned = [f"history:{i}" for i in range(len(cases))]
    panels = {}
    if kind == "history":
        packets, answers = prepare_historical(cases, menu, budget)
    else:
        packets, answers, panels = prepare_transfer(cases, verse, choices, menu, budget)
        planned = [f"transfer:{i}:{j}" for i in range(len(cases)) for j in range(DRAW_COUNT)]
    zero_probability = {f"transfer:{idx}:{i}" for idx, row in panels.items()
                        if not row["probability_ratio"][0] for i in range(DRAW_COUNT)}
    built = {row["id"] for row in packets}
    packets_path, answers_path = [BULK / f"{kind}-{label}.json.gz" for label in ("packets", "reveal")]
    save(packets_path, packets)
    save(answers_path, {"answers": answers, "design": cases})
    save(BULK / f"{kind}-prepare.json", {
        "utc": utc, "freeze": file_pin(frozen_path), "packets": file_pin(packets_path), "reveal": file_pin(answers_path),
        "planned": len(planned), "packets_built": len(packets), "conditional_design": panels,
        "zero_probability": sorted(zero_probability), "unknown": sorted(set(planned) - built - zero_probability),
        "schedule_count": len(menu), **time_fields(budget),
    })
    print(f"{kind}: prepared {len(packets)} packets in {budget.elapsed:.2f} CPU seconds", flush=True)


def solve(kind, utc):
    prepare_path = BULK / f"{kind}-prepare.json"
    prepared = load(prepare_path)
    budget = budget_for(kind, "solve", prepared)
    packets = checked_load(BULK / f"{kind}-packets.json.gz", prepared["packets"])
    menu = verified_menu("FI30")
    rows = {}
    for packet in packets:
        try:
            budget.check()
            fits = {index: dict(values) for index, values in packet["fits"]}
            rows[packet["id"]] = solve_window(packet["candidates"], packet["targets"], fits, menu, packet, budget)
        except TimeoutError:
            break
    result_path = BULK / f"{kind}-sealed.json.gz"
    save(result_path, rows)
    save(BULK / f"{kind}-solve.json", {
        "utc": utc, "prepare": file_pin(prepare_path), "seal": file_pin(result_path),
        "sealed": len(rows), "unknown": [p["id"] for p in packets if p["id"] not in rows], **time_fields(budget),
    })
    print(f"{kind}: sealed {len(rows)} packets in {budget.elapsed:.2f} CPU seconds", flush=True)


def replay(kind, utc):
    solve_path = BULK / f"{kind}-solve.json"
    sealed = load(solve_path)
    budget = budget_for(kind, "replay", sealed)
    prepared = checked_load(BULK / f"{kind}-prepare.json", sealed["prepare"])
    packets = checked_load(BULK / f"{kind}-packets.json.gz", prepared["packets"])
    rows = checked_load(BULK / f"{kind}-sealed.json.gz", sealed["seal"])
    menu = verified_menu("FI30")
    audited = []
    counts = Counter()
    for packet in packets:
        if packet["id"] not in rows:
            continue
        try:
            budget.check()
            audit(packet, rows[packet["id"]], menu, budget, counts)
            audited.append(packet["id"])
        except TimeoutError:
            break
        if len(audited) % 64 == 0:
            print(f"{kind}: independently replayed {len(audited)} packets", flush=True)
    save(BULK / f"{kind}-replay.json", {
        "utc": utc, "solve": file_pin(solve_path), "audited": audited, "independent_checks": dict(counts),
        "unknown": sorted(set(rows) - set(audited)), **time_fields(budget),
    })
    print(f"{kind}: audited {len(audited)} packets in {budget.elapsed:.2f} CPU seconds", flush=True)


def score(kind, utc):
    replay_path = BULK / f"{kind}-replay.json"
    audit_log = load(replay_path)
    budget = budget_for(kind, "score", audit_log)
    sealed = checked_load(BULK / f"{kind}-solve.json", audit_log["solve"])
    prepared = checked_load(BULK / f"{kind}-prepare.json", sealed["prepare"])
    frozen = checked_load(BULK / f"{kind}-freeze.json", prepared["freeze"])
    menu = verified_menu("FI30")
    packets = checked_load(BULK / f"{kind}-packets.json.gz", prepared["packets"])
    rows = checked_load(BULK / f"{kind}-sealed.json.gz", sealed["seal"])
    revealed = checked_load(BULK / f"{kind}-reveal.json.gz", prepared["reveal"])
    answers = {row["id"]: row for row in revealed["answers"]}
    audited = set(audit_log["audited"])
    scored = []
    for packet in packets:
        packet_id = packet["id"]
        if packet_id not in audited:
            continue
        answer = answers[packet_id]
        try:
            budget.check()
            scored.append(score_packet(packet, rows[packet_id], answer, revealed["design"][answer["case"]], menu, budget))
        except TimeoutError:
            break
    detail_path = BULK / f"{kind}-scored.json.gz"
    save(detail_path, scored)
    summary = {
        "utc": utc, "config": frozen, "prepare": prepared, "solve": sealed,
        "replay_sha256": file_pin(replay_path), "replay_checks": audit_log["independent_checks"],
        "replay_cpu_seconds": audit_log["cpu_seconds"], "replay_wall_seconds": audit_log["wall_seconds"],
        "scored": len(scored), "scored_pin": file_pin(detail_path),
        "unknown": sorted(set(prepared["unknown"]) | set(sealed["unknown"]) | set(audit_log["unknown"])
                          | (audited - {row["id"] for row in scored})),
        "by_case": aggregate(scored, revealed["design"]), **time_fields(budget),
    }
    if kind == "history":
        summary["cases"] = scored
    save(RESULTS / f"{kind}.json", summary)
    print(f"{kind}: scored {len(scored)} packets, aggregate {budget.used + budget.elapsed:.2f} CPU seconds",
          flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("kind", choices=tuple(CAPS))
    parser.add_argument("stage", choices=STAGES)
    parser.add_argument("--utc", required=True)
    args = parser.parse_args()
    globals()[args.stage](args.kind, args.utc)
