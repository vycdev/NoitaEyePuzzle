"""Rebuild physical digits and replay W179 with scalar exact arithmetic."""

import hashlib
import json
from collections import Counter
from fractions import Fraction
from itertools import combinations
from time import perf_counter

import numpy as np

from calibrate import ARMS, SEED, make_packet, make_support
from screen import (ATLAS, EYE_NULL_SEED, MESSAGES, NAMES, NICKNAMES, NULL_DRAWS,
                    OUT, ROOT, Geometry, dump, rotate, suffix_permutations)

AXES = ((0, 1), (0, 2), (1, 2))
GROUPS = (tuple(range(6)), tuple(range(6, 9)))


def physical():
    messages = json.loads(MESSAGES.read_text())["messages"]
    values, locations = [], []
    for name in NAMES:
        message = messages[name]
        stream = message["rendered_stream"]
        rows = [list(map(int, row)) for row in stream.rstrip("5").split("5")]
        assert rows == message["rows"]
        found, points = [], []
        for r in range(0, len(rows), 2):
            number, leftover = divmod(len(rows[r]) + len(rows[r + 1]), 3)
            assert not leftover
            for j in range(number):
                group, down = divmod(j, 2)
                l = 3 * group
                if down:
                    cells = ((r + 1, l + 2), (r + 1, l + 1), (r, l + 2))
                else:
                    cells = ((r, l), (r, l + 1), (r + 1, l))
                d = tuple(rows[y][x] for y, x in cells)
                points.append((cells, d))
                found.append(int("".join(map(str, d)), 5))
        assert found == message["values"]
        assert len(found) * 3 == len({p for cells, _ in points for p in cells})
        assert all([list(c) for c in cells] == t["coordinates"] and list(d) == t["digits"]
                   for (cells, d), t in zip(points, message["trigrams"]))
        values.append(found[1:])
        locations.append(points[1:])
    return values, locations


def intervals():
    masks = [set() for _ in NAMES]
    for line in ATLAS.read_text().splitlines():
        if not line.startswith("| P") or " / " not in line:
            continue
        _, _, endpoints, *_ = line.split("|")
        for endpoint in endpoints.split("/"):
            name, interval = endpoint.split()
            lo, hi = map(int, interval.strip("[)").split(","))
            masks[NICKNAMES.index(name)].update(range(lo, hi))
    assert sum(map(len, masks)) == 363
    return masks


def first_splits(values):
    return {(i, j): next(t for t, (a, b) in enumerate(zip(values[i], values[j])) if a != b)
            for i, j in combinations(range(len(values)), 2)}


def scalar_geometry(values, masks):
    depth = first_splits(values)
    cuts = [max(d for pair, d in depth.items() if i in pair) for i in range(len(values))]
    movable = [[t for t in range(d + 1, len(row)) if t not in masks[i]]
               for i, (d, row) in enumerate(zip(cuts, values))]
    retained = [[t for t in positions if t - 1 not in masks[i]]
                for i, positions in enumerate(movable)]
    opportunities = []
    for group in GROUPS:
        by_lag = []
        for lag in range(1, 9):
            pairs = []
            for i, j in combinations(group, 2):
                center = depth[i, j] + lag
                positions = range(center - 2, center + 2)
                if all(t < min(len(values[i]), len(values[j])) and t not in masks[i]
                       and t not in masks[j] for t in positions):
                    pairs.append((i, j, center))
            by_lag.append(pairs)
        opportunities.append(by_lag)
    return depth, movable, retained, opportunities


def mask_from_values(values):
    digits = [tuple(map(int, np.base_repr(value, 5).zfill(3))) for value in range(125)]
    return [[0] + [sum((before[axis] == after[axis]) << axis for axis in range(3))
                   for before, after in zip(digits_row, digits_row[1:])]
            for digits_row in ([digits[value] for value in row] for row in values)]


def scalar_score(bits, retained, opportunities):
    joint = [[int((1 << a | 1 << b) & t == (1 << a | 1 << b)) for t in range(8)]
             for a, b in AXES]
    concordances = []
    excesses = []
    contrasts = []
    for group, lag_pairs in zip(GROUPS, opportunities):
        joint_residuals = []
        for (a, b), joint_truth in zip(AXES, joint):
            residual = Fraction()
            for i in group:
                bins = Counter(bits[i][t] for t in retained[i])
                joint_n = sum(count * joint_truth[m] for m, count in bins.items())
                marg_a = sum(count for m, count in bins.items() if m & (1 << a))
                marg_b = sum(count for m, count in bins.items() if m & (1 << b))
                residual += joint_n - Fraction(marg_a * marg_b, len(retained[i]))
            joint_residuals.append(residual / sum(len(retained[i]) for i in group))
        excesses.append(joint_residuals)
        pair_concordances = []
        pair_contrasts = []
        for truth in joint:
            counts_by_lag = [
                [sum(truth[bits[i][center + k]] == truth[bits[j][center + k]]
                     for i, j, center in win)
                 for k in (-1, 0, 1)]
                for win in lag_pairs
            ]
            pair_concordances.append(counts_by_lag)
            pair_contrasts.append([
                Fraction(2 * mid - left - right, 2 * len(wins)) if wins else Fraction(2)
                for (left, mid, right), wins in zip(counts_by_lag, lag_pairs)
            ])
        concordances.append(pair_concordances)
        contrasts.append(pair_contrasts)
    pair, lag = min(((p, k) for p in range(3) for k in range(8)),
                    key=lambda pk: contrasts[0][pk[0]][pk[1]])
    trained = contrasts[0][pair][lag] < 0 and excesses[0][pair] > 0
    transferred = (len(opportunities[1][lag]) >= 2 and contrasts[1][pair][lag] < 0
                   and excesses[1][pair] > 0)
    return pair, lag, trained, transferred, concordances, contrasts, excesses


def agree(score, receipt, full=False):
    pair, lag, trained, held, concordances, contrasts, excesses = score
    assert receipt["pair"] == [a + 1 for a in AXES[pair]]
    assert receipt["lag"] == lag + 1
    assert [trained, held, trained and held] == [
        receipt["train_ok"], receipt["held_ok"], receipt["pre_tail_pass"]]
    for split in range(2):
        assert concordances[split][pair][lag] == receipt["concordance"][split]
        assert contrasts[split][pair][lag] == Fraction(*receipt["contrast"][split])
        assert excesses[split][pair] == Fraction(*receipt["excess"][split])
        if full:
            assert concordances[split] == receipt["all_concordance"][split]
            nums, den = receipt["all_excess"][split]
            assert [Fraction(v, den) for v in nums] == excesses[split]
    return contrasts[1][pair][lag], trained and held


def audit_selected_increments(values, locations, score, opportunities):
    pair, lag, _, _, concordance, _, _ = score
    a, b = AXES[pair]
    entries = []
    for split, windows in enumerate(opportunities):
        counts = [0, 0, 0]
        for i, j, center in windows[lag]:
            steps = []
            for offset in (-1, 0, 1):
                t = center + offset
                record = []
                for k in (i, j):
                    prev, now = locations[k][t - 1], locations[k][t]
                    hold = prev[1][a] == now[1][a] and prev[1][b] == now[1][b]
                    record.append({
                        "body": NICKNAMES[k], "raw_trigram_indices": (t, t + 1),
                        "base5_values": (values[k][t - 1], values[k][t]),
                        "selected_pupil_coordinates": [[prev[0][a], prev[0][b]],
                                                       [now[0][a], now[0][b]]],
                        "selected_pupil_orientations": [[prev[1][a], prev[1][b]],
                                                        [now[1][a], now[1][b]]],
                        "joint_hold": hold,
                    })
                same = record[0]["joint_hold"] == record[1]["joint_hold"]
                counts[offset + 1] += same
                steps.append({"lag": lag + 1 + offset, "concordant": same, "increments": record})
            entries.append({"split": split, "pair": (NICKNAMES[i], NICKNAMES[j]),
                            "first_mismatch": center - lag - 1, "steps": steps})
        assert counts == concordance[split][pair][lag]
    return entries


def audit_nulls(values, receipt, masks, design, observed):
    lengths = list(map(len, values))
    depth, movable, retained, opportunities = design
    matrix = np.zeros((len(values), max(lengths)), dtype=np.int16)
    for i, row in enumerate(values):
        matrix[i, :len(row)] = row
    m = np.zeros_like(matrix, dtype=bool)
    for i, positions in enumerate(masks):
        m[i, list(positions)] = True
    geom = Geometry(m)
    original = mask_from_values(values)
    bit_array = np.array([[(v >> j) & 1 for j in range(3)]
                          for row, n in zip(original, lengths)
                          for v in row + [0] * (max(lengths) - n)], dtype=bool)
    bit_array = bit_array.reshape(matrix.shape + (3,))
    s_seed, r_seed = np.random.SeedSequence(EYE_NULL_SEED).spawn(2)
    permutations, attempts = suffix_permutations(matrix, geom, np.random.default_rng(s_seed),
                                                 NULL_DRAWS)
    rotates, shifts = rotate(bit_array, geom, np.random.default_rng(r_seed), NULL_DRAWS)
    encoded = (rotates @ np.array([1, 2, 4])).tolist()
    orig_counts = [Counter(row) for row in values]
    fixed = [set(range(n)) - set(rows) for n, rows in zip(lengths, movable)]
    mobility = {"suffix": [], "rotation": []}
    nulls = {}
    obs_value, obs_ok = agree(observed, receipt)
    for arm in ("suffix", "rotation"):
        tally = Counter()
        for j, draw in enumerate(receipt["nulls"][arm]["draws"]):
            if arm == "suffix":
                vals = [row[:n].tolist() for row, n in zip(permutations[j], lengths)]
                assert orig_counts == [Counter(row) for row in vals]
                assert all(a != b for row in vals for a, b in zip(row, row[1:]))
                assert all(values[i][t] == vals[i][t] for i, cs in enumerate(fixed) for t in cs)
                assert depth == first_splits(vals)
                assert draw["attempts"] == attempts[j].tolist()
                bits = mask_from_values(vals)
                mobility[arm].append(sum(a != b for x, y in zip(vals, values) for a, b in zip(x, y)))
            else:
                bits = [row[:n] for row, n in zip(encoded[j], lengths)]
                for i, rows in enumerate(retained):
                    delta = int(shifts[j, i])
                    old = [original[i][t] for t in rows]
                    expected = original[i].copy()
                    for t, v in zip(rows, old[-delta:] + old[:-delta]):
                        expected[t] = v
                    assert bits[i] == expected
                assert draw["shifts"] == shifts[j].tolist()
                mobility[arm].append(sum(a != b for x, y in zip(bits, original) for a, b in zip(x, y)))
            score = scalar_score(bits, retained, opportunities)
            value, ok = agree(score, draw)
            tally["train"] += score[2]
            tally["eligible"] += ok
            tally["raw"] += value <= obs_value
            tally["exceed"] += (ok and value <= obs_value) if obs_ok else 1
        ref = receipt["nulls"][arm]
        assert [ref["train_pass"], ref["full_pre_tail_pass"], ref["raw_exceedances"],
                ref["exceedances"]] == [tally[k] for k in ("train", "eligible", "raw", "exceed")]
        assert ref["p"] == float(Fraction(tally["exceed"] + 1, NULL_DRAWS + 1))
        nulls[arm] = {"replay_draws": NULL_DRAWS, "min_changed": min(mobility[arm]),
                      "max_changed": max(mobility[arm]), "counts": dict(tally)}
    return nulls


def audit_calibration(design):
    _, _, retained, opportunities = design
    eyes = json.loads((OUT / "calibration.json").read_text())
    counts = Counter()
    for case in range(24):
        base = np.random.SeedSequence([SEED, case])
        support_seed, *seeds = base.spawn(1 + 2 * len(ARMS))
        labels, successors, sup_retry = make_support(support_seed)
        for index, arm in enumerate(ARMS):
            record = eyes["cases"][arm][case]
            pair = tuple(d - 1 for d in record["design_pair"])
            lag = record["design_lag"]
            carrier_seed = int(seeds[2 * index].generate_state(1, dtype=np.uint64)[0])
            assert carrier_seed == record["carrier_seed"]
            packet, retries = make_packet(labels, successors, carrier_seed, arm, pair, lag)
            assert (sup_retry, retries) == (record["support_attempts"], record["packet_attempts"])
            bits = mask_from_values([row[:n].tolist() for row, n in
                                     zip(packet, (98, 102, 117, 101, 136, 123, 118, 119, 113))])
            score = scalar_score(bits, retained, opportunities)
            agree(score, record)
            a, b = pair
            mask = 1 << a | 1 << b
            if arm == "autonomous_clock":
                for i, j in combinations(range(len(bits)), 2):
                    assert all((x & mask == mask) == (y & mask == mask)
                               for x, y in zip(bits[i], bits[j]))
            elif arm == "shared_hold":
                for split in range(2):
                    counts[f"planted_drop_split_{split}"] += (
                        score[5][split][AXES.index(pair)][lag - 1] < 0)
            counts[arm] += 1
    return dict(counts)


def main():
    start = perf_counter()
    receipt = json.loads((OUT / "eye.json").read_text())
    for path, digest in receipt["sha256"].items():
        assert hashlib.sha256((ROOT / path).read_bytes()).hexdigest() == digest
    values, locations = physical()
    masks = intervals()
    design = scalar_geometry(values, masks)
    _, _, retained, opportunities = design
    assert list(map(len, retained)) == receipt["excess_rows_by_body"]
    assert [list(map(len, wins)) for wins in opportunities] == receipt["opportunities_train_held"]
    score = scalar_score(mask_from_values(values), retained, opportunities)
    agree(score, receipt, full=True)
    entries = audit_selected_increments(values, locations, score, opportunities)
    details = {
        "physical_body_trigrams_checked": sum(map(len, values)),
        "first_splits_checked": len(design[0]),
        "contrasts_replayed": 48,
        "selected_pairs_replayed": len(entries),
        "selected_increments_replayed": 6 * len(entries),
        "calibration_replay": audit_calibration(design),
        "null_replay": audit_nulls(values, receipt, masks, design, score),
        "physical_lag_audit": entries,
        "seconds": perf_counter() - start,
    }
    dump("audit.json", details)
    print(json.dumps({key: value for key, value in details.items() if key != "physical_lag_audit"}))


if __name__ == "__main__":
    main()
