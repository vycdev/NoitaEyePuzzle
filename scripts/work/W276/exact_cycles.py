"""Run the frozen copy-displacement test with exact uniform legal geometry."""

import time
from collections import Counter, defaultdict
from itertools import permutations
from pathlib import Path
from fractions import Fraction

from copy_lags import ARMS, KINDS, LAGS, copy_at
from cycle_support import cycle_count, graph_bank, order_legal
from histogram import erase_clock
from model import BOOK, BULK, RESULTS, Capped, chart_rows, draw_windows, schedules, source_runes, true_period
from panel import encode, non_double, seeded, sha256
from rotation import transfer_score
from score import encoded, phase_contrast
from transfer_run import dump, read, save

NAMESPACE = "W276|lag|exact"
TARGET, SOURCE_CAP = 192, 320


def ranked_order(graphs, counts, rank):
    for (start, unused), support in counts:
        if rank >= support:
            rank -= support
            continue
        graph = graphs[start]
        first, *rest = [body for body in range(len(graph)) if body != unused]
        for path in permutations(rest):
            order = (unused, first, *path)
            if order_legal(graph, order):
                if rank == 0:
                    return start, order
                rank -= 1
        raise AssertionError("Cycle rank exceeds its block support")
    raise ValueError("Cycle rank exceeds the menu support")


def base_case(runes, index):
    shifts, phases, delta = schedules(NAMESPACE, index, doses=(0, 4, 8))
    charts = {kind: chart_rows(rows) for kind, rows in shifts.items()}
    pool = range(17, 34) if index % 24 < 12 else range(34, 51)
    source, windows = draw_windows(runes, NAMESPACE, index, charts, pool, "last_third")
    clean = {kind: [encode(body, chart) for body in source] for kind, chart in charts.items()}
    try:
        erased = erase_clock({"clean": clean["dose0"], "index": index, "period": 17, "copies": []}, NAMESPACE)
    except RuntimeError as error:
        raise Capped(str(error)) from error
    clean["histogram"] = erased["clean"]
    return {
        "index": index, "windows": windows, "source_portion": "last_third",
        "shifts": shifts, "phase_order": phases, "delta": delta,
        "fundamentals": {kind: true_period(rows) for kind, rows in shifts.items()},
        "histogram_attempts": erased["attempts"], "copy_lags": LAGS,
    }, source, charts, clean


def main():
    begun = time.perf_counter()
    here = Path(__file__).resolve().parent
    inputs = {path.name: sha256(path) for path in (
        BOOK, BULK / "exact_cycles_protocol.md", RESULTS / "transfer_calibration.json",
        *(here / name for name in ("exact_cycles.py", "model.py", "cycle_support.py", "rotation.py", "score.py")),
    )}
    cutoffs_a = read(RESULTS / "transfer_calibration.json")["cutoffs"]
    cutoff = Fraction(*cutoffs_a["rotation"])
    phase_cutoff = Fraction(*cutoffs_a["phase"])
    runes = source_runes()
    summaries = defaultdict(Counter)
    zero_support, caps = [], []
    accepted = attempted = 0
    bulk = BULK / "exact_cycles_hold.jsonl"
    path = BULK / "exact_cycles_cases.jsonl"
    with bulk.open("x", encoding="utf-8") as plants, path.open("x", encoding="utf-8") as rows:
        for index in range(SOURCE_CAP):
            attempted += 1
            try:
                case, source, charts, clean = base_case(runes, index)
            except Capped as limit:
                caps.append({"index": index, "reason": str(limit)})
                dump(plants, {"index": index, "source_cap": str(limit)})
                continue
            graphs, _ = graph_bank(clean, case["shifts"])
            blocks = [((start, unused), cycle_count(graph, unused))
                      for start, graph in enumerate(graphs) for unused in range(len(graph))]
            support = sum(count for _, count in blocks)
            case.update({"graphs": graphs, "support": support})
            if support == 0:
                zero_support.append(index)
                dump(plants, case)
                continue
            rank = seeded(NAMESPACE, index, "rank").randrange(support)
            start, order = ranked_order(graphs, blocks, rank)
            packets = {"independent": clean}
            for lag in LAGS:
                copied = copy_at(source, order, start, lag)
                deck = {kind: [encode(body, chart) for body in copied] for kind, chart in charts.items()}
                deck["histogram"] = copy_at(clean["histogram"], order, start, lag)
                assert all(non_double(body) for packet in deck.values() for body in packet)
                packets[f"lag{lag}"] = deck
            case.update({"start": start, "order": order, "rank": rank,
                         "packets": {kind: {arm: packets[arm][kind] for arm in ARMS} for kind in KINDS}})
            dump(plants, case)
            for kind, arms in case["packets"].items():
                for arm, packet in arms.items():
                    score, offset, phases = transfer_score(packet)
                    phase, _ = phase_contrast(packet)
                    call = score > cutoff
                    c = summaries[f"{kind}/{arm}"]
                    c.update({"n": 1, "calls": int(call), "phase_calls": int(phase > phase_cutoff)})
                    dump(rows, {"index": index, "kind": kind, "arm": arm, "call": call,
                                "rotation": encoded(score), "phase": encoded(phase), "offset": offset, "phases": phases})
            accepted += 1
            if accepted == TARGET:
                break

    qualification = {arm: accepted == TARGET and all(
        summaries[f"{kind}/{arm}"]["calls"] >= 144 if kind in ("dose4", "dose8")
        else summaries[f"{kind}/{arm}"]["calls"] <= 16 for kind in KINDS
    ) for arm in ARMS}
    save(RESULTS / "exact_cycles_holdout.json", {
        "namespace": NAMESPACE, "accepted": accepted, "attempted": attempted, "zero_support": zero_support,
        "source_caps": caps, "cutoff": encoded(cutoff), "phase_cutoff": encoded(phase_cutoff), "summary": summaries,
        "qualification": qualification, "inputs_sha256": inputs, "bulk_sha256": sha256(bulk),
        "cases_sha256": sha256(path), "seconds": time.perf_counter() - begun,
    })
    print(f"Exact copy-cycle qualification {qualification}; {accepted}/{attempted} source draws", flush=True)


if __name__ == "__main__":
    main()
