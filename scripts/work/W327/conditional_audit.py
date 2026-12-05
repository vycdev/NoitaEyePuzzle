"""Independent replay for W327's cycle-slip and timing ablation."""

from argparse import ArgumentParser
from bisect import bisect_right
from collections import Counter
import hashlib
from itertools import accumulate, cycle, pairwise
from math import fsum, isclose, log
from random import Random
from statistics import median
from time import process_time

import numpy as np

from audit import deck_emit, group_edges, literal_features, literal_key, source_runes
from bench import ALPHABET, BULK, ENGLISH, LENGTHS, PAIRS, RESULTS, SCALE, load, save, sha, utc
from conditional import ARMS, OBJECTIVES, REFERENCES, forecast_features


def slip_replay(src, clean, alphabet, widths, rng):
    altered = clean.copy()
    changes = 0
    for letter, width in zip(alphabet, widths, strict=True):
        sites = [i for i, c in enumerate(src) if c == letter]
        # Check that planned swaps use distinct sites on neighboring cycles.
        for left, right in zip(sites[width - 1::width], sites[width::width]):
            if rng.randrange(4) == 0:
                assert altered[left] == clean[left] and altered[right] == clean[right]
                altered[left] = clean[right]
                altered[right] = clean[left]
                changes += 1
    assert Counter(altered) == Counter(clean) and all(a != b for a, b in pairwise(altered))
    return altered, changes


def check_prefix(body, pools, source, alphabet, allowed):
    slot = {g: (p, s) for p, block in enumerate(pools) for s, g in enumerate(block)}
    prefix = [[0] * len(p) for p in pools]
    peak = 0
    for glyph, letter in zip(body, source, strict=True):
        p, s = slot[glyph]
        assert alphabet[p] == letter
        count = prefix[p]
        count[s] += 1
        peak = max(peak, max(count) - min(count))
    assert peak <= allowed
    return peak


def literal(body):
    gaps, bins, equal = literal_features(body, with_equal=True)
    order = np.column_stack((equal.sum(axis=1), gaps.sum(axis=1)))
    original = forecast_features(body)
    assert all(np.array_equal(a, b) for a, b in zip(original, (bins, order, gaps), strict=True))
    return bins, order, gaps


def verify_calibration(cal, runes, alphabet):
    widths = cal["widths"]
    text_counts = Counter(c for rune in runes[:16] for c in rune)
    largest = sorted(alphabet, key=lambda a: (-text_counts[a], alphabet.index(a)))[:2]
    assert dict(text_counts) == cal["frequencies"]
    assert widths == [4 if c in largest else 3 for c in alphabet]
    marginal = np.zeros((2, 91), dtype=np.int64)
    kinds = np.zeros((2, 91, 2), dtype=np.int64)
    timing = np.zeros((2, 91, 32), dtype=np.int64)
    peaks = Counter()
    for r, source in enumerate(runes[:16], 1):
        ids, starts = literal_key(widths, 3271000 + r)
        rng = Random(3276500 + r)
        truth = group_edges(ids)
        positive = np.array([p in truth for p in PAIRS])
        number = offset = changes = 0
        digest = hashlib.sha256()
        for length in cycle(LENGTHS):
            if offset + length > len(source):
                break
            block = source[offset:offset + length]
            clean = deck_emit(block, ids, starts, alphabet)
            slip, swaps = slip_replay(block, clean, alphabet, widths, rng)
            peaks[check_prefix(slip, ids, block, alphabet, 2)] += 1
            digest.update(bytes([*slip, 255]))
            bins, order, gaps = literal(slip)
            for s in (False, True):
                selected = positive == s
                frequency = bins[selected]
                for b in np.unique(frequency):
                    copies = selected & (bins == b)
                    marginal[int(s), b] += int(copies.sum())
                    kinds[int(s), b] += order[copies].sum(axis=0)
                    timing[int(s), b] += gaps[copies].sum(axis=0)
            number += 1
            offset += length
            changes += swaps
        assert cal["runes"][r - 1] == {"rune": r, "windows": number, "glyphs": offset,
                                       "slips": changes, "cipher_sha256": digest.hexdigest()}
    assert cal["counts"] == {"marginal": marginal.tolist(), "order": kinds.tolist(), "timing": timing.tolist()}
    return peaks


def replay_draw(i, runes, alphabet, widths, training, hold, occupied):
    seeds = [3276000 + i + t * 100 for t in range(5)]
    source_rng, swap_rng, rename_rng, shuffle_rng = map(Random, [seeds[s] for s in (0, 2, 3, 4)])
    pools, phases = literal_key(widths, seeds[1])
    assert [pools, phases] == [hold["pools"], hold["starts"]]
    peaks = Counter()
    for j, length in enumerate(LENGTHS):
        ends = list(accumulate(len(r) - length + 1 for r in runes[16:]))
        for source_proposals in range(1, 10_001):
            draw = source_rng.randrange(ends[-1])
            r = bisect_right(ends, draw)
            at = draw if r == 0 else draw - ends[r - 1]
            sites = set(range(at, at + length))
            if not (sites & occupied.get(r + 16, set())):
                break
        else:
            raise AssertionError("independent source proposal cap")
        occupied.setdefault(r + 16, set()).update(sites)
        src = runes[r + 16][at:at + length]
        clean = deck_emit(src, pools, phases, alphabet)
        slipped, changes = slip_replay(src, clean, alphabet, widths, swap_rng)
        peaks[check_prefix(slipped, pools, src, alphabet, 2)] += 1
        peaks[f"clean_lead_{check_prefix(clean, pools, src, alphabet, 1)}"] += 1
        permutation = rename_rng.sample(range(83), 83)
        renamed = [permutation[c] for c in slipped]
        for proposals in range(1, 10_001):
            shuffled = sorted(slipped)
            shuffle_rng.shuffle(shuffled)
            if len(shuffled) == 1 or sum(x == y for x, y in pairwise(shuffled)) == 0:
                break
        else:
            raise AssertionError("independent shuffle proposal cap")
        assert Counter(clean) == Counter(slipped) == Counter(shuffled)
        assert hold["coordinates"][j] == {"window": [r + 16, at, at + length],
                                           "window_draws": source_proposals,
                                           "shuffle_draws": proposals, "slips": changes}
        for arm, expected in zip(ARMS, (slipped, clean, renamed, shuffled), strict=True):
            actual = training["bodies"][arm][j] if j < 5 else hold["bodies"][arm][j - 5]
            assert expected == actual
            expected_pools = [[permutation[c] for c in p] for p in pools] if arm == "renamed" else pools
            assert expected_pools == hold["truth"][arm][j]
    return peaks


def score_audit(train, selected, probs):
    llr = {k: np.log(v[1] / v[0]) for k, v in probs.items()}
    blocks = [literal(body) for body in train]
    values = {}
    for j, objective in enumerate(OBJECTIVES):
        groups = selected[objective]["groups"]
        assert sorted(map(len, groups)) == [3] * 25 + [4, 4]
        assert sorted(c for group in groups for c in group) == list(range(83))
        edges = group_edges(groups)
        total = 0
        for edge_id, edge in enumerate(PAIRS):
            if edge not in edges:
                continue
            terms = []
            for marginal, order, gap in blocks:
                b = marginal[edge_id]
                terms.append(float(llr["marginal"][b]))
                if j >= 1:
                    terms.extend(int(number) * weight for number, weight in zip(order[edge_id], llr["order"][b]))
                if j >= 2:
                    terms.extend(int(number) * weight for number, weight in zip(gap[edge_id], llr["timing"][b]))
            total += round(fsum(terms) * SCALE)
        assert total == selected[objective]["score"]
        values[objective] = edges
    return values, len(blocks)


def held_audit(held, truth, predictions, results, probabilities):
    by_model = {obj: Counter() for obj in results}
    tally = {obj: np.zeros((2, 91, 32), dtype=np.int64) for obj in results}
    total = 0
    for row, key in zip(held, truth, strict=True):
        bins, _, gaps = literal(row)
        actual = group_edges(key)
        observed = {p for p, hist in zip(PAIRS, gaps) if hist.any()}
        total += int(gaps.sum())
        for model, chosen in {**predictions, "oracle": actual, "all_different": set()}.items():
            counts = by_model[model]
            counts["tp"] += len(actual & chosen)
            counts["tp_observed"] += len(actual & chosen & observed)
            counts["pred_observed"] += len(chosen & observed)
            counts["true_observed"] += len(actual & observed)
            uses_same = np.array([p in chosen for p in PAIRS])
            np.add.at(tally[model][0], bins[~uses_same], gaps[~uses_same])
            np.add.at(tally[model][1], bins[uses_same], gaps[uses_same])
    for model, counts in by_model.items():
        expected = results[model]
        assert all(expected[k] == v for k, v in counts.items())
        assert expected["gaps"] == total
        assert expected["f1"] == counts["tp"] / (348 if model != "all_different" else 174)
        loss_sum = fsum(-int(n) * log(float(p)) for n, p in zip(tally[model].ravel(), probabilities.ravel()) if n)
        assert isclose(expected["loss_sum"], loss_sum, rel_tol=1e-12)
        assert isclose(expected["conditional_loss"], loss_sum / total, rel_tol=1e-12)
    return total


def decisions(out):
    for candidate, reference in REFERENCES.items():
        scores = {}
        for arm in ARMS:
            records = [r["metrics"][arm] for r in out["rows"] if r["status"] == "complete"]
            gap = [r[candidate]["f1"] for r in records]
            freq = [r[reference]["f1"] for r in records]
            wins = [r[candidate]["conditional_loss"] < r[reference]["conditional_loss"] for r in records]
            flags = sum(win and g - f >= .10 for g, f, win in zip(gap, freq, wins))
            scores[arm] = {"n": len(gap), "f1_difference": median(gap) - median(freq),
                           "lower_loss": sum(wins), "flags": flags}
            assert all(out["summary"][candidate][arm][k] == v for k, v in scores[arm].items())
        s = scores["slipped"]
        assert out["threshold_met"][candidate] == (
            all(v["n"] == 24 for v in scores.values()) and s["f1_difference"] >= .10 and s["lower_loss"] >= 18
            and scores["renamed"]["flags"] <= 2 and scores["shuffled"]["flags"] <= 2)


def replay(suffix, runes, alphabet, source_path, use_main=True):
    started = utc()
    cpu_start = process_time()
    cal = load(RESULTS / f"{suffix}_calibration.json")
    assert cal["source_sha256"] == sha(source_path)
    peaks = verify_calibration(cal, runes, alphabet)
    probabilities = {}
    for k, groups in cal["counts"].items():
        row = np.array(groups) + 1
        probabilities[k] = row / row.sum(axis=-1, keepdims=True)
    sources = {}
    if use_main:
        for main in load(BULK / "held_and_truth.json"):
            for r, at, stop in main["coordinates"]:
                sources.setdefault(r, set()).update(range(at, stop))
    train = load(BULK / f"{suffix}_train.json")
    hold = load(BULK / f"{suffix}_held.json")
    selection = load(RESULTS / f"{suffix}_selection.json")["selection"]
    graded = load(RESULTS / f"{suffix}_graded.json")
    test_peaks = Counter()
    counted = checked_training = 0
    for i, (tr, ho, fit, result) in enumerate(zip(train, hold, selection, graded["rows"], strict=True)):
        assert i == tr["index"] == ho["index"] == fit["index"] == result["index"]
        test_peaks.update(replay_draw(i, runes, alphabet, cal["widths"], tr, ho, sources))
        assert fit["status"] == result["status"]
        if fit["status"] != "complete":
            continue
        assert (fit["picks"]["clean"]["marginal"]["groups"] == fit["picks"]["slipped"]["marginal"]["groups"]
                == fit["picks"]["shuffled"]["marginal"]["groups"])
        for arm in ARMS:
            predicted, n_train = score_audit(tr["bodies"][arm], fit["picks"][arm], probabilities)
            checked_training += n_train
            counted += held_audit(ho["bodies"][arm], ho["truth"][arm][5:], predicted,
                                  result["metrics"][arm], probabilities["timing"])
    decisions(graded)
    report = {"utc_started": started, "utc_finished": utc(), "calibration_prefix_peaks": dict(peaks),
              "test_prefix_peaks": dict(test_peaks), "training_bodies_checked": checked_training,
              "held_gaps_checked": counted, "cpu_seconds": process_time() - cpu_start}
    save(RESULTS / f"{suffix}_replay.json", report)
    print(report, flush=True)


if __name__ == "__main__":
    parser = ArgumentParser(description=__doc__)
    parser.parse_args()
    replay("conditional", source_runes(), ALPHABET, ENGLISH)
