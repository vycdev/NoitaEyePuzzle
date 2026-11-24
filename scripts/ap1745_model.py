"""Label-free copy graph features and a fixed, regularized position ranker."""

import math

import numpy as np
from scipy.optimize import minimize
from scipy.sparse import csr_matrix
from scipy.sparse.csgraph import connected_components
from scipy.special import logsumexp, softmax

from ap1745_inputs import CARDS, paired_cells, sequences

N = len(CARDS)
SLOTS = np.arange(N)
READERS = SLOTS[np.isin(SLOTS, [N * i // 27 for i in range(27)])]
NEAR = np.isin(SLOTS, READERS)  # Distance <1 slot to a reader.
RIDGE = 0.006
FIRST = ("count", *(f"first_{i}" for i in range(9)), "first_any")
SHAPE = ("unique_out", "unique_in", "window_out", "window_in", "cell_out", "cell_in",
         "self_windows", "self_cells", "weak_size", "strong_size",
         "nontrivial_cycle_windows", "largest_window_cycle", "path_windows",
         "largest_window_path", "path_starts", "path_ends", "path_interiors",
         "out_time_min", "in_time_min", "out_time_mean", "in_time_mean",
         *(f"out_time_bin_{i}" for i in range(8)), *(f"in_time_bin_{i}" for i in range(8)))
BASE_SLOT = ("first_pure_advance_evidence", "body_opening_at_reader")
ARROW_SLOT = ("out_pure_advance_evidence", "in_pure_advance_evidence",
              "neighbours_shifted_first_evidence")


def first_features(cipher):
    counts = np.zeros(N)
    first = np.full((N, len(cipher)), 137)
    for body_id, body in enumerate(cipher):
        for t, g in enumerate(body):
            counts[g] += 1
            first[g, body_id] = min(first[g, body_id], t)
    return first, np.log1p(np.column_stack((counts, first, first.min(axis=1))))


def phase_evidence(times):
    """Each row is the weighted, centered reader agreement under straight advance."""
    times = np.asarray(times, dtype=int)
    compatible = NEAR[(SLOTS - times[..., None]) % N]
    weight = np.where(times < 137, np.exp(-times / 24.0), 0.0)
    return (weight[..., None] * (compatible - NEAR.mean())).sum(axis=-2)


def shape_in_window(arrows):
    """Per-card path and cycle contributions from one partial bijection."""
    outgoing = dict(arrows)
    incoming = set(outgoing.values())
    assert len(arrows) == len(outgoing) == len(incoming)
    path_length, cycle_length = np.zeros((2, N))
    starts, ends, interiors = np.zeros((3, N))
    visited = set()
    for root in outgoing.keys() - incoming:
        path = [root]
        while path[-1] in outgoing:
            path.append(outgoing[path[-1]])
        starts[path[0]], ends[path[-1]] = 1, 1
        interiors[path[1:-1]] = 1
        path_length[path] = len(path) - 1
        visited.update(path)
    for root in outgoing.keys() - visited:
        if root in visited:
            continue
        cycle = [root]
        while outgoing[cycle[-1]] != root:
            cycle.append(outgoing[cycle[-1]])
        if len(cycle) > 1:
            cycle_length[cycle] = len(cycle)
        visited.update(cycle)
    return path_length, cycle_length, starts, ends, interiors


def graph_features(cipher, windows, first_evidence, markers=None):
    ordered = sequences(cipher, windows)
    adjacency = np.zeros((N, N), dtype=bool)
    out_times, in_times = [[[] for _ in CARDS] for _ in range(2)]
    window_out, window_in, self_windows, self_cells = np.zeros((4, N))
    shifted = np.zeros((N, N))
    shift_weights = np.zeros(N)
    paths, cycles, starts, ends, interiors = [], [], [], [], []
    for w, pairs in zip(windows, ordered, strict=True):
        distinct = set(pairs)
        for a, b in sorted(distinct):
            adjacency[a, b] = True
            window_out[a] += 1
            window_in[b] += 1
            if a == b:
                self_windows[a] += 1
            else:
                delta = w["t"] - w["s"]
                weight = math.exp(-max(w["s"], w["t"]) / 48.0)
                shifted[a] += weight * first_evidence[b, (SLOTS + delta) % N]
                shifted[b] += weight * first_evidence[a, (SLOTS - delta) % N]
                shift_weights[a] += weight
                shift_weights[b] += weight
        for ((_, s), (_, t)), (a, b) in zip(paired_cells(w), pairs, strict=True):
            out_times[a].append(s)
            in_times[b].append(t)
            if a == b:
                self_cells[a] += 1
        path, cycle, start, end, interior = shape_in_window(distinct)
        paths.append(path)
        cycles.append(cycle)
        starts.append(start)
        ends.append(end)
        interiors.append(interior)

    graph = csr_matrix(adjacency)
    weak, strong = (connected_components(graph, directed=True, connection=mode)[1]
                    for mode in ("weak", "strong"))
    timing_bins = []
    degrees = []
    min_time = []
    mean_time = []
    timed_evidence = []
    for times in (out_times, in_times):
        degrees.append([len(t) for t in times])
        min_time.append([min(t, default=137) for t in times])
        mean_time.append([sum(t) / len(t) if t else 137 for t in times])
        timing_bins.append(np.array([np.bincount(np.asarray(t, dtype=int) // 17, minlength=8) for t in times]))
        timed_evidence.append(np.array([phase_evidence(t) / max(len(t), 1) for t in times]))
    if markers is not None:
        # A synthetic graph-feature intervention used only for the power ladder.
        for g, tag in enumerate(markers):
            if tag is not None:
                timing_bins[0][g, tag] += 32
    unary = np.column_stack((adjacency.sum(axis=1), adjacency.sum(axis=0), window_out, window_in,
                             *degrees, self_windows, self_cells, np.bincount(weak)[weak],
                             np.bincount(strong)[strong], np.count_nonzero(cycles, axis=0),
                             np.max(cycles, axis=0), np.count_nonzero(paths, axis=0),
                             np.max(paths, axis=0), np.sum(starts, axis=0), np.sum(ends, axis=0),
                             np.sum(interiors, axis=0), min_time[0], min_time[1], mean_time[0],
                             mean_time[1], *timing_bins))
    relative = np.stack((*timed_evidence, shifted / np.maximum(1, shift_weights[:, None])), axis=2)
    assert unary.shape == (N, len(SHAPE)) and relative.shape == (N, N, len(ARROW_SLOT))
    return np.log1p(unary), relative


def features(cipher, windows, markers=None):
    first, baseline = first_features(cipher)
    advance = phase_evidence(first)
    opening = (first.min(axis=1)[:, None] == 0) * NEAR[None, :]
    slot_base = np.stack((advance, opening), axis=2)
    unary, relative = graph_features(cipher, windows, advance, markers)
    return (baseline, slot_base), (np.column_stack((baseline, unary)), np.concatenate((slot_base, relative), axis=2))


def fit(x, relative, truth):
    """One multinomial logit, with shared weights for candidate-specific features."""
    mean, scale = x.mean(axis=0), x.std(axis=0)
    scale[scale < 1e-9] = 1.0
    relative_scale = relative.std(axis=(0, 1))
    relative_scale[relative_scale < 1e-9] = 1.0
    z = np.column_stack((np.ones(len(x)), (x - mean) / scale))
    h = relative / relative_scale
    rows = np.arange(len(z))
    size = z.shape[1] * N

    def loss(weights):
        w, v = weights[:size].reshape(-1, N), weights[size:]
        scores = z @ w + h @ v
        norm = logsumexp(scores, axis=1)
        error = np.exp(scores - norm[:, None])
        error[rows, truth] -= 1
        reg = RIDGE * (weights @ weights) / 2
        grad = np.concatenate(((z.T @ error).ravel(), np.einsum("rs,rsf->f", error, h))) / len(z)
        return (norm - scores[rows, truth]).mean() + reg, grad + RIDGE * weights

    result = minimize(loss, np.zeros(size + h.shape[-1]), jac=True, method="L-BFGS-B",
                      options={"maxiter": 250, "ftol": 1e-10, "gtol": 1e-7, "maxcor": 10})
    if not result.success:
        raise ValueError(f"Frozen optimizer did not converge: {result.message}")
    return dict(mean=mean.tolist(), scale=scale.tolist(), relative_scale=relative_scale.tolist(),
                unary=result.x[:size].reshape(-1, N).tolist(), relative=result.x[size:].tolist(),
                iterations=result.nit, objective=float(result.fun))


def predict(model, batch):
    x, relative = batch
    z = np.column_stack((np.ones(len(x)), (x - model["mean"]) / model["scale"]))
    return z @ model["unary"] + (relative / model["relative_scale"]) @ model["relative"]


def grade(scores, truth):
    """Equal scores get expected log-rank and expected coverage over tie orders."""
    actual = np.asarray(truth, dtype=int)
    rounded = np.round(scores, 10)
    reference = rounded[np.arange(N), actual][:, None]
    ahead = (rounded > reference).sum(axis=1)
    equal = (rounded == reference).sum(axis=1)
    cumulative = np.r_[0.0, np.log(np.arange(1, N + 1)).cumsum()]
    expected_log_rank = (cumulative[ahead + equal] - cumulative[ahead]) / equal
    top10 = np.clip((10 - ahead) / equal, 0, 1)
    near_scores = softmax(scores, axis=1)[:, NEAR].sum(axis=1)
    near_truth = NEAR[actual]
    contrasts = near_scores[near_truth, None] - near_scores[~near_truth]
    return dict(mean_log_rank=float(expected_log_rank.mean()),
                mean_rank=float((ahead + (equal + 1) / 2).mean()), top10=float(top10.mean()),
                near_auc=float(((contrasts > 0) + 0.5 * (contrasts == 0)).mean()),
                near_brier=float(((near_scores - near_truth) ** 2).mean()))
