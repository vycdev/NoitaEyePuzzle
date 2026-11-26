"""Cluster-preserving glyph references for Noita opening forks."""

from hashlib import sha256

import numpy as np
from scipy.special import logsumexp

from fd1847_stat import ALPHA, DRAWS, aligned
from fd1848_setup import seed

K = 24
CARD_COUNT = 83
CANDIDATES = ("branch_permute_pairs", "branch_rotate_pairs", "branch_permute_cells")
BINS = ((1, 6), (7, 12), (13, 18), (19, 24))
AUDIT_DRAWS = (0, 1, 17, DRAWS - 1)


def bins(profile):
    return [sum(profile[start-1:stop]) for start, stop in BINS]


def score(observed, draws):
    exceedances = int(np.count_nonzero(draws >= observed))
    threshold = int(np.partition(draws, DRAWS - 100)[DRAWS - 100]) + 1
    tail = (exceedances + 1)/(DRAWS + 1)
    assert (observed >= threshold) == (tail <= ALPHA)
    return dict(count=int(observed), exceedances=exceedances, tail=tail,
                critical_count=threshold, null_mean=float(draws.mean()),
                null_histogram=np.bincount(draws).tolist())


class ClusterDesign:
    """Apply the same relabeling to all comparisons incident to a fork child."""

    def __init__(self, geometry):
        frame = geometry["frame"]
        tree = {depth: children for depth, children in frame["opening_tree"]}
        mask = [set(m) for m in geometry["masks"]]
        lengths = frame["lengths"]
        self.nodes = []
        self.n = sum(lengths)
        self.body_start = np.cumsum([0, *lengths[:-1]])
        self.edges = []
        all_permutations, all_rotations = sha256(), sha256()
        for depth, children in tree.items():
            by_body = {msg: child for child, group in enumerate(children) for msg in group}
            edges = [(i, j, p) for i, j, d in frame["opening_pairs"] if d == depth
                     for p in range(d+1, d+K+1)
                     if p < min(lengths[i], lengths[j]) and p not in mask[i] | mask[j]]
            representatives = [group[0] for group in children]
            perms = []
            for child in range(len(children)):
                rng = np.random.default_rng(seed(f"null/permutation/{depth}/{child}"))
                tail = np.broadcast_to(np.arange(1, CARD_COUNT, dtype=np.uint8),
                                       (DRAWS, CARD_COUNT-1))
                values = np.column_stack((np.zeros(DRAWS, dtype=np.uint8), rng.permuted(tail, axis=1)))
                assert np.array_equal(np.sort(values, axis=1), np.broadcast_to(np.arange(CARD_COUNT), values.shape))
                perms.append(values)
                all_permutations.update(values.tobytes())
            rng = np.random.default_rng(seed(f"null/rotation/{depth}"))
            deck = np.broadcast_to(np.arange(CARD_COUNT, dtype=np.uint8), (DRAWS, CARD_COUNT))
            rotations = rng.permuted(deck, axis=1)[:, :len(children)].copy()
            assert np.all(np.diff(np.sort(rotations, axis=1), axis=1) > 0)
            all_rotations.update(rotations.tobytes())
            i, j, p = np.array(edges).T
            left_child = np.array([by_body[x] for x in i])
            right_child = np.array([by_body[x] for x in j])
            assert np.all(left_child != right_child)
            offsets = (self.body_start[i]+p, self.body_start[j]+p)
            self.edges.extend((int(a), int(b), int(c), depth) for a, b, c in edges)
            self.nodes.append((depth, children, representatives, edges, left_child, right_child,
                               offsets, np.stack(perms), rotations))
        assert len(self.edges) == 765
        self.design_receipt = dict(k=K, draws=DRAWS, pairs=len(self.edges),
                                   possible_endpoints=len({(i, p) for a, b, p, _ in self.edges for i in (a, b)}),
                                   permutation_plan_sha256=all_permutations.hexdigest(),
                                   rotation_plan_sha256=all_rotations.hexdigest())

    def evaluate(self, packet, candidates=CANDIDATES):
        need_perms = any(c != CANDIDATES[1] for c in candidates)
        need_rotations = CANDIDATES[1] in candidates
        need_cells = CANDIDATES[2] in candidates
        flat = np.concatenate(packet).astype(np.int16)
        packet_scores = {c: np.zeros(DRAWS, dtype=np.int16) for c in candidates}
        cell_marks = np.zeros((self.n, DRAWS), dtype=bool) if need_cells else None
        observed = [edge for edge in self.edges if packet[edge[0]][edge[2]] == packet[edge[1]][edge[2]]]
        n_cells = len({(i, p) for a, b, p, _ in observed for i in (a, b)})
        for depth, children, reps, edges, left_child, right_child, offsets, perms, rotations in self.nodes:
            anchors = np.array([packet[i][depth] for i in reps], dtype=np.int16)
            assert len(set(anchors)) == len(reps)
            assert all(packet[i][depth] == anchor for group, anchor in zip(children, anchors, strict=True)
                       for i in group)
            inverse_labels = [(flat[offset]-anchors[child]) % CARD_COUNT
                              for child, offset in zip((left_child, right_child), offsets, strict=True)]
            if need_perms:
                # Orient advanced indexing as edge x draw to keep draw reductions contiguous.
                left, right = [((perms[child, :, values].astype(np.int16) + anchors[child, None])
                                % CARD_COUNT) for child, values in
                               zip((left_child, right_child), inverse_labels, strict=True)]
                equal = left == right
                if CANDIDATES[0] in candidates:
                    packet_scores[CANDIDATES[0]] += equal.sum(axis=0, dtype=np.int16)
                if need_cells:
                    for a, b, mark in zip(*offsets, equal, strict=True):
                        cell_marks[a] |= mark
                        cell_marks[b] |= mark
            if need_rotations:
                left, right = [(rotations[:, child].T + values[:, None]) % CARD_COUNT
                               for child, values in zip((left_child, right_child), inverse_labels, strict=True)]
                packet_scores[CANDIDATES[1]] += (left == right).sum(axis=0, dtype=np.int16)
        if need_cells:
            packet_scores[CANDIDATES[2]] = cell_marks.sum(axis=0, dtype=np.int16)
        for draw in AUDIT_DRAWS:
            recount = self.recount(packet, draw, need_perms, need_rotations)
            assert all(packet_scores[c][draw] == recount[c] for c in candidates), draw
        count_by_candidate = {c: n_cells if c == CANDIDATES[2] else len(observed) for c in candidates}
        return {c: score(count_by_candidate[c], packet_scores[c]) for c in candidates}

    def recount(self, packet, draw, need_perms, need_rotations):
        counts = dict.fromkeys(CANDIDATES, 0)
        participating = set()
        for depth, children, reps, edges, _, _, _, perms, rotations in self.nodes:
            offsets = {msg: (child, packet[reps[child]][depth])
                       for child, group in enumerate(children) for msg in group}
            for i, j, p in edges:
                a, anchor_a = offsets[i]
                b, anchor_b = offsets[j]
                x, y = (packet[i][p]-anchor_a) % CARD_COUNT, (packet[j][p]-anchor_b) % CARD_COUNT
                if need_perms:
                    l = (int(perms[a, draw, x]) + anchor_a) % CARD_COUNT
                    r = (int(perms[b, draw, y]) + anchor_b) % CARD_COUNT
                    if l == r:
                        counts[CANDIDATES[0]] += 1
                        participating.update(((i, p), (j, p)))
                if need_rotations:
                    l = (x + int(rotations[draw, a])) % CARD_COUNT
                    r = (y + int(rotations[draw, b])) % CARD_COUNT
                    counts[CANDIDATES[1]] += l == r
        counts[CANDIDATES[2]] = len(participating)
        return counts

    def profile(self, packet, geometry, source=None, *, frame_labels=0, include_cells=False):
        trusted = [len(row) - bool(frame_labels) for row in packet]
        result = aligned(packet, geometry, source, trusted_last=trusted, include_cells=include_cells)
        assert sum(result["matches"][:K]) == sum(packet[i][p] == packet[j][p] for i, j, p, _ in self.edges)
        return result


def likelihood(records, x):
    """Joint predictive density of the four dependent offset counts."""
    laws = ("L1249", "W4", "W6", "W8", "C0nd")
    langs = ("en", "fi")
    profiles = {(lang, law): np.asarray([r["bins"] for r in records
                                        if r["lang"] == lang and r["law"] == law], dtype=float)
                for lang in langs for law in laws}
    residuals = np.concatenate([val-val.mean(axis=0) for val in profiles.values()])
    covariance = ((residuals.T @ residuals) / (len(residuals)-len(profiles))
                  + 4*np.eye(len(BINS)))
    inverse = np.linalg.inv(covariance)
    unnormalized = {lang: {} for lang in langs}
    details = {lang: {} for lang in langs}
    for (lang, law), val in profiles.items():
        delta = np.asarray(x)-val
        squared = np.einsum("ij,jk,ik->i", delta, inverse, delta)
        unnormalized[lang][law] = float(logsumexp(-0.5*squared)-np.log(len(val)))
        details[lang][law] = dict(nearest_mahalanobis=float(np.sqrt(squared.min())),
                                  mean_bins=val.mean(axis=0).tolist(), n=len(val))
    unnormalized["equal_language_mix"] = {
        law: float(logsumexp([unnormalized[lang][law] for lang in langs])-np.log(len(langs)))
        for law in laws}
    log_ratios = {lang: {law: logs[law]-logs["C0nd"] for law in laws}
                  for lang, logs in unnormalized.items()}
    return dict(profile=x, covariance=covariance.tolist(), strata=details,
                log_likelihood_ratios_vs_free=log_ratios,
                likelihood_ratios_vs_free={lang: {law: float(np.exp(value)) for law, value in rr.items()}
                                           for lang, rr in log_ratios.items()})
