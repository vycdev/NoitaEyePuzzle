"""Literal replay of the exact projected-order timing calibration and fit."""

from argparse import ArgumentParser
from collections import Counter, defaultdict
from functools import lru_cache
from itertools import accumulate, cycle, pairwise, product
from math import fsum, isclose
from random import Random
from statistics import median

import numpy as np

from projected_order import ALL_ARMS, STRATA, conditional_counts
from replay import check_prefix, deck_emit, finnish_replay, group_edges, literal, literal_key
from replay import replay_draw, slip_replay, source_runes, train_bank
from study import ARMS, BULK, LANGUAGES, LENGTHS, MODES, PACKETS, PAIRS, RESULTS, SCALE
from study import load, save, sha, total_cpu, utc


def fill_completions():
    # Unmarked gaps fill absolute space, one gap at a time. Each step is a prefix sum.
    ways = [(1,) + (0,) * max(LENGTHS)]
    for _ in range(max(LENGTHS) + 1):
        ways.append(tuple(accumulate(ways[-1])))
    return ways


WAYS = fill_completions()


@lru_cache(maxsize=None)
def compare_conditional(length, events, equal):
    slots = length - events - equal
    counts = [0] * 32
    for after, completions in enumerate(WAYS[events][:slots + 1]):
        original_distance = slots - after + 1
        counts[min(original_distance, 32) - 1] += completions
    assert tuple(counts) == conditional_counts(length, events, equal)
    assert sum(counts) == WAYS[events + 1][slots]
    return np.array([count / sum(counts) for count in counts])


def tiny():
    words = occurrences = raw_tapes = 0
    for length in range(2, 10):
        histograms = defaultdict(lambda: [0] * 32)
        for tape in product((0, 1, 2), repeat=length):
            if any(x == y != 0 for x, y in pairwise(tape)):
                continue
            raw_tapes += 1
            positions = [t for t, name in enumerate(tape) if name]
            projection = tuple(tape[t] for t in positions)
            for i, (a, b) in enumerate(pairwise(projection)):
                if a != b:
                    histograms[projection, i][positions[i + 1] - positions[i] - 1] += 1
        for (projection, i), hist in histograms.items():
            assert projection[i] != projection[i + 1]
            m = len(projection)
            equal = sum(a == b for a, b in pairwise(projection))
            assert tuple(hist) == conditional_counts(length, m, equal)
            compare_conditional(length, m, equal)
            words += 1
            occurrences += sum(hist)
    return {"exhaustive_tape_lengths": list(range(2, 10)), "legal_tapes": raw_tapes,
            "projection_edge_cases": words, "marked_gaps": occurrences}


def body_data(body, seen):
    hist, bins, kinds, _ = literal(body)
    active = np.flatnonzero(hist.sum(axis=1))
    keys = [(len(body), int(same + cross + 1), int(same)) for same, cross in kinds[active]]
    seen.update(keys)
    q = np.stack([compare_conditional(*key) for key in keys])
    assert not hist[active][q == 0].any()
    return hist, bins, kinds, active, q


def verify_exposure_sum(expected, original, terms):
    original = np.asarray(original)
    # Positive contributions may be accumulated one pair at a time or in body sums.
    # Count both routes' worst-case addition errors, plus rounding of contributions.
    eps = np.finfo(np.float64).eps
    steps = (terms[:, :, None] + 64) * eps
    limit = (2 * steps / (1 - steps)) * np.maximum(expected, original) + 1e-10
    difference = np.abs(expected - original)
    assert np.all(difference <= limit), (float(difference.max()), float((difference / limit).max()))
    return {"max_absolute": float(difference.max()),
            "max_relative": float((difference / np.maximum(expected, 1.)).max())}


def replay_exposure(runes, alphabet, calibration, residual, seen):
    observed = np.zeros_like(residual["hits"], dtype=np.int64)
    expected = np.zeros_like(residual["exposures"], dtype=np.float64)
    terms = np.zeros(expected.shape[:2], dtype=np.int64)
    bodies = 0
    for i, rune in enumerate(runes[:16], 1):
        widths = calibration["widths"]
        roster, phases = literal_key(widths, 3271000 + i)
        status = {edge: len(block) for block in roster for edge in group_edges([block])}
        sections = np.array([status.get(edge, 0) for edge in PAIRS])
        swap = Random(3276500 + i)
        consumed = 0
        for length in cycle(LENGTHS):
            if consumed + length > len(rune):
                break
            src = rune[consumed:consumed + length]
            clean = deck_emit(src, roster, phases, alphabet)
            slipped, _ = slip_replay(src, clean, alphabet, widths, swap)
            check_prefix(slipped, roster, src, alphabet, 2)
            hist, bins, kinds, active, q = body_data(slipped, seen)
            expect = q * kinds[active, 1, None]
            for j, tag in enumerate(STRATA):
                marked = sections[active] == tag
                for b in np.unique(bins[active[marked]]):
                    rows = marked & (bins[active] == b)
                    observed[j, b] += hist[active[rows]].sum(axis=0)
                    expected[j, b] += expect[rows].sum(axis=0)
                    terms[j, b] += int(rows.sum())
            consumed += length
            bodies += 1
    assert bodies == residual["bodies"]
    assert observed.tolist() == residual["hits"]
    error = verify_exposure_sum(expected, residual["exposures"], terms)
    return (observed + 1) / (expected + 1), error


def replay_null(lang_index, tr, ho):
    initial = int(f"367{lang_index + 2}0000") + 8 * tr["index"] + 5
    rng = Random(initial)
    attempts = []
    for record in (tr, ho):
        for old, actual in zip(record["bodies"]["slipped"], record["bodies"]["multiset"], strict=True):
            for attempt in range(1, 10001):
                symbols = sorted(old)
                rng.shuffle(symbols)
                if sum(x == y for x, y in pairwise(symbols)) == 0:
                    break
            else:
                raise AssertionError("independent shuffle cap")
            attempts.append(attempt)
            assert symbols == actual and Counter(old) == Counter(symbols)
    assert attempts == ho["multiset_attempts"] and ho["truth"]["multiset"] == ho["truth"]["slipped"]
    return sum(attempts), max(attempts)


def independent_predictions(body, base, residual, seen):
    freq, order, _, _ = base
    hist, bins, kinds, active, opportunities = body_data(body, seen)
    support = opportunities > 0
    laws = []
    for tilt in residual:
        shape = opportunities * tilt[bins[active]]
        laws.append(shape / shape.sum(axis=1)[:, None])
    same = (75 * laws[1] + 12 * laws[2]) / 87
    selected_hist = hist[active]
    equal_loss = np.zeros(len(PAIRS))
    unequal_loss = np.zeros(len(PAIRS))
    equal_loss[active] = -np.sum(selected_hist * np.log(np.where(support, same, 1.)), axis=1)
    unequal_loss[active] = -np.sum(selected_hist * np.log(np.where(support, laws[0], 1.)), axis=1)
    weight = np.log(freq[1, bins]) - np.log(freq[0, bins])
    weight += np.sum(kinds * (np.log(order[1, bins]) - np.log(order[0, bins])), axis=1)
    return weight, unequal_loss, equal_loss, int(hist.sum())


def replay_ticket(tr, ho, selection, grades, base, residual, seen):
    tally = Counter()
    for arm in ALL_ARMS:
        candidates = selection["picks"][arm]
        parts = [independent_predictions(body, base, residual, seen) for body in tr["bodies"][arm]]
        plain = sum(p[0] for p in parts)
        timed = plain + sum(p[1] - p[2] for p in parts)
        predicted = {"all_different": set()}
        for mode, weights in zip(MODES, (plain, timed), strict=True):
            roster = candidates[mode]["groups"]
            assert sorted(map(len, roster)) == [3] * 25 + [4, 4]
            assert sorted(x for block in roster for x in block) == list(range(83))
            edges = group_edges(roster)
            assert sum(round(float(w) * SCALE) for edge, w in zip(PAIRS, weights, strict=True) if edge in edges) == candidates[mode]["score"]
            predicted[mode] = edges
            tally["rosters"] += 1
        overlap = Counter()
        losses = defaultdict(list)
        gaps = 0
        for body, truth in zip(ho["bodies"][arm], ho["truth"][arm][5:], strict=True):
            key = group_edges(truth)
            _, nll_diff, nll_same, size = independent_predictions(body, base, residual, seen)
            gaps += size
            for mode, edges in {**predicted, "oracle": key}.items():
                overlap[mode] += len(key & edges)
                losses[mode].append(fsum(nll_same[i] if p in edges else nll_diff[i] for i, p in enumerate(PAIRS)))
        assert gaps == grades["arms"][arm]["events"]
        tally["held_gaps"] += gaps
        for mode, loss in losses.items():
            row = grades["arms"][arm]["models"][mode]
            assert row["tp"] == overlap[mode] and row["f1"] == overlap[mode] / 348
            assert isclose(row["loss"], fsum(loss) / gaps, rel_tol=1e-12)
    return tally


def check_summaries(rows, summaries):
    qualified = True
    for arm in ALL_ARMS:
        valid = [r["arms"][arm]["models"] for r in rows if r["status"] == "complete"]
        assert summaries["arms"][arm]["n"] == len(valid)
        qualified &= len(valid) == PACKETS
        if not valid:
            continue
        gain = median(row["timing"]["f1"] for row in valid) - median(row["order"]["f1"] for row in valid)
        wins = [row for row in valid if row["timing"]["loss"] < row["order"]["loss"]]
        flags = sum(row["timing"]["f1"] - row["order"]["f1"] >= .10 for row in wins)
        assert (gain, len(wins), flags) == tuple(summaries["arms"][arm][k] for k in ("f1_gain", "lower_loss", "flags"))
        if arm == "slipped":
            qualified &= gain >= .10 and len(wins) >= 18
        if arm in ("panel", "clock", "multiset"):
            qualified &= flags <= 2
    assert qualified == summaries["qualified"]


def audit():
    hashes = load(RESULTS / "projected_draw.json")["commitments"]
    inputs = (RESULTS / "projected_calibration.json", BULK / "projected_training.json", BULK / "projected_held.json")
    assert hashes == {p.name: sha(p) for p in inputs}
    residuals, train, held = map(load, inputs)
    choice_file = RESULTS / "projected_selection.json"
    choices = load(choice_file)["tickets"]
    graded = load(RESULTS / "projected_grade.json")
    assert graded["selection_sha256"] == sha(choice_file)
    cals = load(RESULTS / "calibration.json")
    original = load(BULK / "held.json")
    seen = set()
    stats = {}
    for li, (lang, (alphabet, _, parser)) in enumerate(LANGUAGES.items()):
        runes = (source_runes if li == 0 else finnish_replay)()
        assert runes == parser()
        bank = train_bank(cals[lang])
        multipliers, exposure_error = replay_exposure(runes, alphabet, cals[lang], residuals[lang], seen)
        occupied = defaultdict(set)
        for packet in original[lang]:
            for row in packet["coordinates"]:
                rune, start, stop = row["window"]
                occupied[rune].update(range(start, stop))
        tally = Counter()
        for tr, ho, sel, grade in zip(train[lang], held[lang], choices[lang], graded["rows"][lang], strict=True):
            assert tr["index"] == ho["index"] == sel["index"] == grade["index"]
            assert sel["status"] == grade["status"]
            attempts, highest = replay_null(li, tr, ho)
            tally["null_shuffle_draws"] += attempts
            tally["largest_null_shuffle_draw_count"] = max(tally["largest_null_shuffle_draw_count"], highest)
            natural_train = {**tr, "bodies": {a: tr["bodies"][a] for a in ARMS}}
            swaps, _ = replay_draw(li + 2, natural_train, ho, runes, alphabet, cals[lang]["widths"], occupied)
            tally["swapped_boundaries"] += swaps
            if sel["status"] == "complete":
                tally.update(replay_ticket(tr, ho, sel, grade, bank, multipliers, seen))
        check_summaries(graded["rows"][lang], graded["summary"][lang])
        stats[lang] = {**tally, "expected_gap_sum_rounding": exposure_error}
    return {"conditional_opportunity_keys_checked": len(seen), "languages": stats}


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("phase", choices=("qualify", "audit"))
    phase = parser.parse_args().phase
    started, cpu = utc(), total_cpu()
    if phase == "qualify":
        payload = tiny()
        path = RESULTS / "projected_qualification.json"
    else:
        payload = audit()
        path = RESULTS / "projected_audit.json"
    save(path, {"utc_started": started, "utc_finished": utc(), "cpu_seconds": total_cpu() - cpu, **payload})
    print(path.name, round(total_cpu() - cpu, 4), flush=True)


if __name__ == "__main__":
    main()
