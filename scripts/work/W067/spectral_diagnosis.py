"""Replay the clean candidate bank at a supplied phase and inspect near misses."""

from collections import Counter
from time import perf_counter

import numpy as np
from scipy.linalg import null_space

import ambiguity
import experiment as base
import spectral


def main():
    started, wall = base.utc(), perf_counter()
    dataset = "stress_disjoint"
    training = base.load_json(base.GENERATED / f"{dataset}_training.json")
    answers = base.load_json(base.GENERATED / f"{dataset}_answers.json")
    ablation = base.load_json(base.RESULTS / "spectral_ablation_grade.json")["packets"]["6_multiscale"]
    basis = null_space(np.ones((1, spectral.N)))
    rows = {}
    for packet, answer in answers.items():
        bodies = training[packet]
        phase = answer["phase"]
        truth = base.canonical(answer["chart"])
        receipt, bank = spectral.phase_menu(bodies, phase, int(packet[1:]), basis)
        choices = [(loss, tuple(map(int, key))) for key, loss in bank]
        best_loss, best_chart = min(choices)
        distance = min(len(ambiguity.distance(chart, truth)) for _, chart in choices)
        q = spectral.gram(bodies, phase)
        truth_loss = spectral.objective(q, np.asarray(truth))
        neighborhood = ambiguity.radius_two(best_chart, base.SIZES)
        windows = ambiguity.triplet_labels(bodies, phase)
        legal = [chart for chart in neighborhood if ambiguity.recurrence(windows, chart)]
        for chart in legal:
            assert base.valid(base.split_score(bodies, phase, chart))
            assert ambiguity.prefix_identity(windows, chart)
        exact_in_bank = any(chart == truth for _, chart in choices)
        assert exact_in_bank == ablation[packet]["generating_chart_in_menu"]
        rows[packet] = {
            "arm": answer["arm"], "pair": answer["pair"], "supplied_phase": phase,
            "finite_menu_had_witness": bool(receipt["verified_candidates"]),
            "finite_menu_had_true_chart": exact_in_bank, "nearest_chart_distance": distance,
            "lowest_loss_chart_distance": len(ambiguity.distance(best_chart, truth)),
            "lowest_loss_chart": best_chart, "lowest_gram_loss": best_loss, "true_chart_gram_loss": truth_loss,
            "radius_two_size": len(neighborhood), "radius_two_witnesses": len(legal),
            "recovered_in_neighborhood": truth in legal,
        }
    counts = Counter()
    for row in rows.values():
        counts[f"{row['arm']}_neighbor_chart"] += row["radius_two_witnesses"] > 0
        counts[f"{row['arm']}_neighbor_true_chart"] += row["recovered_in_neighborhood"]
    base.save_json(base.RESULTS / "spectral_diagnosis.json", {
        "started_utc": started, "ended_utc": base.utc(), "wall_seconds": perf_counter() - wall,
        "counts": dict(counts), "packets": rows,
    })
    print(dict(counts), flush=True)


if __name__ == "__main__":
    main()
