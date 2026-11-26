"""Count masked same-clock glyph agreements in the Noita puzzle."""

from itertools import product
import numpy as np

DRAWS = 9999
ALPHA = 0.01
OFFSETS = tuple(s for s in range(-30, 31) if s)
MAX_K = 30


class ShiftDesign:
    """A fixed-exposure cyclic alignment reference, with both endpoints masked."""

    def __init__(self, geometry, k, shift_seed):
        self.k = k
        self.pairs = geometry["frame"]["opening_pairs"]
        self.lengths = geometry["frame"]["lengths"]
        self.masks = [set(row) for row in geometry["masks"]]
        self.unshifted = []
        self.positions = []
        self.shifts = []
        self.options = []
        choices = np.random.default_rng(shift_seed).random((len(self.pairs), DRAWS))
        for m, (i, j, d) in enumerate(self.pairs):
            first = d + 1
            stop = min(first + k, self.lengths[i], self.lengths[j])
            nominal = [p for p in range(first, stop) if p not in self.masks[i] | self.masks[j]]
            self.unshifted.append(np.array(nominal, dtype=np.intp))
            alignments, options = [], []
            for flip, s in product((False, True), OFFSETS):
                fixed, moving = (j, i) if flip else (i, j)
                period = self.lengths[moving] - first
                assert period > max(OFFSETS)
                compared = []
                for p in range(first, stop):
                    q = first + (p - first + s) % period
                    if p not in self.masks[fixed] and q not in self.masks[moving]:
                        compared.append((q, p) if flip else (p, q))
                if len(compared) >= len(nominal):
                    alignments.append(compared[:len(nominal)])
                    options.append((flip, s))
            assert alignments
            shape = (len(alignments), len(nominal), 2)
            self.positions.append(np.array(alignments, dtype=np.intp).reshape(shape))
            self.options.append(options)
            self.shifts.append((choices[m] * len(alignments)).astype(np.uint8))

    def null(self, packet, *, audit=False):
        arrays = [np.asarray(row, dtype=np.int16) for row in packet]
        null = np.zeros(DRAWS, dtype=np.int16)
        for (i, j, _), positions, draw in zip(self.pairs, self.positions, self.shifts, strict=True):
            choices = (arrays[i][positions[:, :, 0]] == arrays[j][positions[:, :, 1]]).sum(
                axis=1, dtype=np.int16)
            null += choices[draw]
        if audit:
            for r in (0, 1, 17, DRAWS - 1):
                total = 0
                for m, (i, j, depth) in enumerate(self.pairs):
                    flip, shift = self.options[m][int(self.shifts[m][r])]
                    total += self.recount_pair(packet, i, j, depth, flip, shift,
                                               len(self.unshifted[m]))
                assert total == null[r], (r, total, null[r])
        return null

    def recount_pair(self, packet, i, j, depth, flip, shift, count):
        if not count:
            return 0
        hits = matches = 0
        left, right = (j, i) if flip else (i, j)
        for p in range(depth + 1, min(depth + 1 + self.k, len(packet[i]), len(packet[j]))):
            q = depth + 1 + (p - depth - 1 + shift) % (len(packet[right]) - depth - 1)
            if p in self.masks[left] or q in self.masks[right]:
                continue
            hits += packet[left][p] == packet[right][q]
            matches += 1
            if matches == count:
                return hits
        raise AssertionError("Insufficient shifted opportunities in the scalar recount")

    @property
    def opportunities(self):
        return sum(map(len, self.unshifted))

    def score(self, packet, count, *, audit=False):
        if audit:
            independent = sum(packet[i][p] == packet[j][p]
                              for (i, j, _), positions in zip(self.pairs, self.unshifted, strict=True)
                              for p in positions)
            assert independent == count
        null = self.null(packet, audit=audit)
        exceedances = int(np.count_nonzero(null >= count))
        # 99 shifted draws at or above the threshold are permitted (plus one).
        critical = int(np.partition(null, DRAWS - 100)[DRAWS - 100]) + 1
        tail = (1 + exceedances) / (1 + DRAWS)
        assert (tail <= ALPHA) == (count >= critical)
        return dict(count=count, exceedances=exceedances, tail=tail, null_mean=float(null.mean()),
                    critical_count=critical, null_histogram=np.bincount(null).tolist())


def aligned(packet, geometry, source=None, *, include_cells=False, trusted_last=()):
    """Read each legal same-clock pair once and keep peak-window and late cells auditable."""
    matches = [0] * MAX_K
    false_matches = [0] * MAX_K
    unknown_matches = [0] * MAX_K
    possible = [0] * MAX_K
    pair_records = []
    masks = [set(row) for row in geometry["masks"]]
    for i, j, d in geometry["frame"]["opening_pairs"]:
        masked = masks[i] | masks[j]
        opportunities, offsets, cells, errors, unknowns = [], [], [], [], []
        for p in range(d+1, min(len(packet[i]), len(packet[j]))):
            if p in masked:
                continue
            o = p - d
            opportunities.append(o)
            if o <= MAX_K:
                possible[o-1] += 1
            if packet[i][p] == packet[j][p]:
                offsets.append(o)
                if o <= MAX_K:
                    matches[o-1] += 1
                if include_cells:
                    cells.append([p, packet[i][p], o])
                if source is not None:
                    if trusted_last and (p >= trusted_last[i] or p >= trusted_last[j]):
                        unknowns.append(o)
                        if o <= MAX_K:
                            unknown_matches[o-1] += 1
                    elif source[i][p] != source[j][p]:
                        errors.append(o)
                        if o <= MAX_K:
                            false_matches[o-1] += 1
        row = dict(pair=[i, j], depth=d, opportunities=opportunities, match_offsets=offsets)
        if include_cells:
            row["cells"] = cells
        if source is not None:
            row.update(false_offsets=errors, unknown_offsets=unknowns)
        pair_records.append(row)
    return dict(matches=matches, possible=possible, false_matches=false_matches,
                unknown_matches=unknown_matches, pairs=pair_records)


def error_counts(rows, k):
    matches = sum(sum(o <= k for o in row["match_offsets"]) for row in rows)
    unknown = sum(sum(o <= k for o in row["unknown_offsets"]) for row in rows)
    wrong = sum(sum(o <= k for o in row["false_offsets"]) for row in rows)
    return dict(matches=matches, unlabelled=unknown, wrong=wrong)
