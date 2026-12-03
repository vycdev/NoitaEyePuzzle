"""Use triplet-window count variance to propose balanced chart witnesses."""

import argparse
from collections import Counter
from pathlib import Path
from time import perf_counter

import numpy as np
from scipy.linalg import null_space
from scipy.optimize import linear_sum_assignment

import experiment as base


WIDTHS = (2, 3, 5)
INTERVALS = (1, 2, 4, 8, 16)
N = sum(base.SIZES)


def gram(bodies, phase):
    prefixes = []
    for body in bodies:
        width = ((len(body) - phase) // 3) * 3
        columns = np.asarray(body[phase:phase + width]).reshape(-1, 3)
        indicators = np.eye(N)[columns].sum(axis=1)
        prefixes.append(np.vstack([np.zeros((1, N)), indicators.cumsum(axis=0)]))
    result = np.zeros((N, N))
    for length in INTERVALS:
        rows = np.concatenate([p[length:] - p[:-length] for p in prefixes])
        rows -= 3 * length / N
        result += (rows.T @ rows) / (length * len(rows))
    return result / len(INTERVALS)


def cluster(embedding, rng):
    points = embedding[rng.choice(N, 3, replace=False)]
    slots = np.repeat(np.arange(3), base.SIZES)
    last = None
    for _ in range(32):
        distance = ((embedding[:, None, :] - points[None, :, :]) ** 2).sum(axis=2)
        rows, assigned = linear_sum_assignment(distance[:, slots])
        assert np.array_equal(rows, np.arange(N))
        chart = slots[assigned]
        if last is not None and np.array_equal(chart, last):
            break
        points = np.asarray([embedding[chart == c].mean(axis=0) for c in range(3)])
        last = chart
    return chart


def objective(q, chart):
    membership = np.eye(3)[chart]
    return float((membership * (q @ membership)).sum())


def swap_matrix(q, chart, totals):
    same = totals[np.arange(N), chart]
    cross = totals[:, chart]
    diag = np.diag(q)
    return 2 * (
        cross + cross.T - same[:, None] - same[None, :]
        + diag[:, None] + diag[None, :] - 2 * q
    )


def descend(q, start):
    chart = start.copy()
    totals = q @ np.eye(3)[chart]
    initial = objective(q, chart)
    estimate = initial
    for _ in range(100):
        delta = swap_matrix(q, chart, totals)
        delta[chart[:, None] == chart[None, :]] = np.inf
        i, j = np.unravel_index(delta.argmin(), delta.shape)
        if delta[i, j] >= -1e-12:
            break
        a, b = chart[i], chart[j]
        estimate += float(delta[i, j])
        move = q[:, i] - q[:, j]
        totals[:, a] -= move
        totals[:, b] += move
        chart[i], chart[j] = b, a
    assert abs(estimate - objective(q, chart)) < 1e-9
    return chart


def delta_check():
    rng = np.random.default_rng(67069)
    maximum_error = 0.0
    for _ in range(32):
        random_rows = rng.normal(size=(64, N))
        q = random_rows.T @ random_rows
        chart = rng.permutation(np.repeat(np.arange(3), base.SIZES))
        counts = q @ np.eye(3)[chart]
        delta = swap_matrix(q, chart, counts)
        base_loss = objective(q, chart)
        for i, j in rng.integers(0, N, size=(16, 2)):
            changed = chart.copy()
            changed[i], changed[j] = changed[j], changed[i]
            expected = 0.0 if chart[i] == chart[j] else float(delta[i, j])
            error = abs(objective(q, changed) - base_loss - expected)
            maximum_error = max(maximum_error, error)
            assert error < 1e-9
    return {"objective_delta_checks": 512, "maximum_objective_delta_error": maximum_error}


def phase_menu(bodies, phase, serial, basis):
    q = gram(bodies, phase)
    eigenvalues, vectors = np.linalg.eigh(basis.T @ q @ basis)
    candidates = {}
    for width in WIDTHS:
        embedding = basis @ vectors[:, :width]
        rng = np.random.default_rng(67069000 + 1000 * serial + 10 * phase + width)
        for _ in range(16):
            initial = cluster(embedding, rng)
            for chart in (initial, descend(q, initial)):
                key = base.canonical(tuple(map(int, chart)))
                if key not in candidates:
                    summary = base.split_score(bodies, phase, key)
                    candidates[key] = (objective(q, chart), base.valid(summary))
    verified = [chart for chart, (_, valid) in candidates.items() if valid]
    chosen = min(verified) if verified else None
    return {
        "phase": phase, "unique_candidates": len(candidates), "verified_candidates": len(verified),
        "lowest_eigenvalues": eigenvalues[:5].tolist(), "best_verified_chart": chosen,
    }, [["".join(map(str, key)), loss] for key, (loss, _) in candidates.items()]


def select():
    started, wall = base.utc(), perf_counter()
    source = base.GENERATED / "fresh_training.json"
    training = base.load_json(source)
    assert len(training) == 16
    assert all(tuple(map(len, bodies)) == base.LENGTHS[:6] for bodies in training.values())
    basis = null_space(np.ones((1, N)))
    receipts, banks = {}, {}
    for packet, bodies in training.items():
        menu = [phase_menu(bodies, phase, int(packet[1:]), basis) for phase in range(3)]
        receipts[packet], banks[packet] = list(map(list, zip(*menu)))
    bank = base.GENERATED / "spectral_candidates.json"
    base.save_json(bank, banks)
    path = base.RESULTS / "spectral_selection.json"
    base.save_json(path, {
        "started_utc": started, "sealed_utc": base.utc(), "wall_seconds": perf_counter() - wall,
        "opened_input": "fresh_training.json", "training_sha256": base.digest(source),
        "candidate_sha256": base.digest(bank), "candidate_bytes": bank.stat().st_size,
        "prediction": base.PREDICTION, "delta_replay": delta_check(), "packets": receipts,
        "source_sha256": base.digest(Path(__file__)),
    })
    base.save_json(base.RESULTS / "spectral_seal.json",
                   {"selection_sha256": base.digest(path), "sealed_utc": base.utc()})
    print(f"Sealed {len(receipts)} finite spectral selections", flush=True)


def grade():
    path = base.RESULTS / "spectral_selection.json"
    seal = base.load_json(base.RESULTS / "spectral_seal.json")
    assert seal["selection_sha256"] == base.digest(path)
    selection = base.load_json(path)
    assert selection["prediction"] == base.PREDICTION
    bank_path = base.GENERATED / "spectral_candidates.json"
    assert selection["candidate_sha256"] == base.digest(bank_path)
    assert selection["candidate_bytes"] == bank_path.stat().st_size
    banks = base.load_json(bank_path)
    assert selection["training_sha256"] == base.digest(base.GENERATED / "fresh_training.json")
    training, holdout, answers, reset = (
        base.load_json(base.GENERATED / f"fresh_{name}.json")
        for name in ("training", "holdout", "answers", "reset")
    )
    counts, records = Counter(), {}
    for packet, menu in selection["packets"].items():
        truth = answers[packet]
        chart, phase, arm = truth["chart"], truth["phase"], truth["arm"]
        keys = [[tuple(map(int, key)) for key, _ in phase_bank] for phase_bank in banks[packet]]
        for phase_menu, candidates in zip(menu, keys):
            p = phase_menu["phase"]
            verified = [key for key in candidates if base.valid(base.split_score(training[packet], p, key))]
            assert len(verified) == phase_menu["verified_candidates"]
            assert (list(min(verified)) if verified else None) == phase_menu["best_verified_chart"]
        q = gram(training[packet], phase)
        losses = [score for _, score in banks[packet][phase]]
        true_loss = objective(q, chart)
        similarity = lambda key: max(
            sum(a == b for a, b in zip(key, chart)),
            sum(a == (1 - b if b < 2 else b) for a, b in zip(key, chart)),
        )
        picked = next((p for p in menu if p["best_verified_chart"] is not None), None)
        row = {
            "pair": truth["pair"], "arm": arm, "true_phase": phase,
            "true_chart_loss": true_loss, "best_candidate_loss_at_true_phase": min(losses),
            "candidate_losses_below_true_chart": sum(loss < true_loss - 1e-12 for loss in losses),
            "best_candidate_agreement_at_true_phase": max(map(similarity, keys[phase])),
            "candidate_phase": None, "pass": False,
        }
        counts[f"{arm}_candidate"] += picked is not None
        if picked:
            p, key = picked["phase"], picked["best_verified_chart"]
            row.update(candidate_phase=p, holdout=base.split_score(holdout[packet], p, key))
            row["pass"] = base.passes(row["holdout"])
            if packet in reset:
                row["reset_holdout"] = base.split_score(reset[packet]["holdout"], p, key)
                counts["reset_pass"] += base.passes(row["reset_holdout"])
        counts[f"{arm}_pass"] += row["pass"]
        records[packet] = row
    qualified = counts["plant_pass"] >= 7 and max(counts["null_pass"], counts["reset_pass"]) <= 1
    base.save_json(base.RESULTS / "spectral_grade.json", {
        "graded_utc": base.utc(), "qualified_finite_menu": qualified,
        "counts": dict(counts), "packets": records,
    })
    print(dict(counts), flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("command", choices=("select", "grade"))
    {"select": select, "grade": grade}[parser.parse_args().command]()
