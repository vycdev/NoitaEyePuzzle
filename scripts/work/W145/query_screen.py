"""Score exact candidate-chart overlaps and choose an additional transition before reveal."""

from collections import Counter
from hashlib import sha256
from time import process_time

from screen import JOIN_LIMITS, decision
from settings import GENERATED, chart_rows, corrected_chart, digest, menu, read_json, write_json

CPU_LIMIT = 270
TRAIN_CPU = 90


def compact(result):
    return {k: v for k, v in result.items() if k not in ("nodes", "components")}


def score_window(trials):
    possible = [sum(t["status"] != "UNSAT" for t in options) for options in zip(*trials)]
    return [max(possible), -possible.count(1), sum(n * (n - 1) // 2 for n in possible)]


def run(public):
    start = process_time()
    packets = public["packets"]
    output, counts = {}, Counter()
    for label, packet in sorted(packets.items()):
        p = len(packet["chart"])
        trials = menu(packet)
        training = [
            compact(decision(chart_rows(packet["windows"], corrected_chart(packet["chart"], correction)),
                             p, start + TRAIN_CPU, JOIN_LIMITS))
            for correction in trials
        ]
        output[label] = {"menu": trials, "training": training}
    for label, report in output.items():
        packet = packets[label]
        p = len(packet["chart"])
        sat = [i for i, t in enumerate(report["training"]) if t["status"] == "SAT"]
        unknown = sum(t["status"] == "UNKNOWN" for t in report["training"])
        counts["training_candidates"] += len(report["training"])
        counts["training_unknown"] += unknown
        if not (2 <= len(sat) <= 8) or unknown:
            report["eligible"] = False
            continue
        report["eligible"] = True
        counts["eligible"] += 1
        windows = packet["windows"]
        grids = [[] for _ in windows]
        for i in sat:
            chart = corrected_chart(packet["chart"], report["menu"][i])
            rows = chart_rows(windows, chart)
            for w, window in enumerate(windows):
                reset = chart[window["glyphs"][-1]]
                next_name = window["names"][len(window["glyphs"]) - 1]
                proposals = [
                    compact(decision(rows + ((reset, next_name, chart[g]),), p, start + CPU_LIMIT, JOIN_LIMITS))
                    for g in range(p)
                ]
                grids[w].append(proposals)
                counts.update(t["status"] for t in proposals)
        scores = [score_window(grid) for grid in grids]
        winner = min(range(len(windows)), key=lambda index: (scores[index], index))
        report.update(chart_indices=sat, queries=grids, scores=scores, selected=winner)
    return {"public_sha256": digest(public), "packets": output,
            "counts": dict(counts), "cpu_seconds": process_time() - start}


def main():
    public = read_json(GENERATED / "query_public.json")
    result = run(public)
    path = GENERATED / "query_seal.json"
    write_json(path, result)
    print(f"{result['counts']} in {result['cpu_seconds']:.3f} CPU s")
    print(f"sealed query {sha256(path.read_bytes()).hexdigest()}")


if __name__ == "__main__":
    main()
