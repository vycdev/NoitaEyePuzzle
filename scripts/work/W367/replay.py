"""Independent finite-placement, source, roster and scoring replay for W367."""

from argparse import ArgumentParser
from bisect import bisect_right
from collections import Counter, defaultdict
from functools import lru_cache
import hashlib
from itertools import accumulate, cycle, pairwise, product
from math import comb, fsum, isclose
from random import Random
from statistics import median

from study import ARMS, BULK, FRAME, LANGUAGES, LENGTHS, MODES, N, PACKETS, PAIRS, RESULTS, SCALE, WIDTHS
from study import load, save, sha, total_cpu, utc
from opportunity import Opportunities

from audit import deck_emit, group_edges, literal_features, literal_key, source_runes
from conditional_audit import check_prefix, slip_replay
from transfer import finnish_replay

import numpy as np


@lru_cache(maxsize=None)
def run_compositions(length, a, b):
    """Count via alternating runs in the projection and weak compositions of blanks."""
    hist = [0] * 32
    if not min(a, b):
        used = max(a, b)
        placements = comb(length - used + 1, used) if length + 1 >= 2 * used else 0
        return placements, tuple(hist)
    marks = placements = 0
    events = a + b
    for aruns in range(1, a + 1):
        for bruns in range(max(1, aruns - 1), min(b, aruns + 1) + 1):
            cuts = aruns + bruns - 1
            words = comb(a - 1, aruns - 1) * comb(b - 1, bruns - 1) * (1 + (aruns == bruns))
            slack = length - events - (events - 1 - cuts)
            if slack < 0:
                continue
            tapes = words * comb(slack + events, events)
            placements += tapes
            marks += tapes * cuts
            for remaining in range(slack + 1):
                hist[min(slack - remaining, 31)] += words * cuts * comb(remaining + events - 1, events - 1)
    assert sum(hist) == marks
    return placements, tuple(hist)


def qualify(opp):
    total_tapes = total_marks = rows = 0
    for length in range(10):
        counts = Counter()
        observed = defaultdict(lambda: [0] * 32)
        for tape in product((0, 1, 2), repeat=length):
            if any(x == y != 0 for x, y in pairwise(tape)):
                continue
            key = tape.count(1), tape.count(2)
            counts[key] += 1
            positions = [(i, s) for i, s in enumerate(tape) if s]
            for (p, x), (q, y) in pairwise(positions):
                if x != y:
                    observed[key][q - p - 1] += 1
        for a in range((length + 1) // 2 + 1):
            for b in range((length + 1) // 2 + 1):
                exact = tuple(observed[a, b])
                placements = counts[a, b]
                assert placements == opp.placements[length][a, b]
                assert exact == opp.bins(length, a, b)
                assert (placements, exact) == run_compositions(length, a, b)
                total_tapes += placements
                total_marks += sum(exact)
                rows += 1
    # Explicit checks outside the exhaustive tape lengths, including the saturated bin.
    for length in LENGTHS:
        for a, b in ((1, 1), (2, 1), (3, 3), (6, 10), (15, 20), (1, (length + 1) // 2)):
            placements, exact = run_compositions(length, a, b)
            assert exact == opp.bins(length, a, b) == opp.bins(length, b, a)
            assert placements == opp.placements[length][a, b] == opp.placements[length][b, a]
        assert opp.bins(length, 1, 1) == tuple(2 * (length - g) for g in range(1, 32)) + (
            (length - 32) * (length - 31),)
    return {"exhaustive_tape_lengths": list(range(10)), "exhaustive_rows": rows,
            "exhaustive_legal_tapes": total_tapes, "exhaustive_marked_gaps": total_marks,
            "full_size_rows_checked": len(LENGTHS) * 6}


def literal(body):
    hist, count_bins, equal = literal_features(body, with_equal=True)
    populations = Counter(body)
    counts = [tuple(sorted((populations[a], populations[b]))) for a, b in PAIRS]
    return hist, count_bins, np.column_stack((equal.sum(axis=1), hist.sum(axis=1))), counts


def replay_calibration(cal, runes, alphabet, source):
    frequencies = Counter("".join(runes[:16]))
    priorities = sorted(alphabet, key=lambda a: (-frequencies[a], alphabet.index(a)))
    widths = [3 + (c in priorities[:2]) for c in alphabet]
    assert cal["widths"] == widths and sorted(widths) == list(WIDTHS)
    assert cal["frequencies"] == dict(frequencies) and cal["source_sha256"] == sha(source)
    assert alphabet == cal["alphabet"]
    counts = {name: np.zeros(np.shape(value), dtype=np.int64) for name, value in cal["counts"].items()}
    inventories = Counter()
    for r, text in enumerate(runes[:16], 1):
        pools, shifts = literal_key(widths, 3271000 + r)
        rng = Random(3276500 + r)
        edge_width = {edge: len(block) for block in pools for edge in group_edges([block])}
        status = np.array([edge_width.get(p, 0) for p in PAIRS])
        number = offset = changes = 0
        digest = hashlib.sha256()
        for size in cycle(LENGTHS):
            if offset + size > len(text):
                break
            src = text[offset:offset + size]
            clean = deck_emit(src, pools, shifts, alphabet)
            row, swaps = slip_replay(src, clean, alphabet, widths, rng)
            inventories[check_prefix(row, pools, src, alphabet, 2)] += 1
            hist, bins, kinds, _ = literal(row)
            for width in (0, 3, 4):
                for count_bin in np.unique(bins[status == width]):
                    cells = (status == width) & (bins == count_bin)
                    counts["marginal"][int(width != 0), count_bin] += cells.sum()
                    counts["order"][int(width != 0), count_bin] += kinds[cells].sum(axis=0)
                    series = "timing_different" if width == 0 else f"timing_same_{width}"
                    counts[series][count_bin] += hist[cells].sum(axis=0)
            digest.update(bytes([*row, 255]))
            offset += size
            number += 1
            changes += swaps
        assert cal["runes"][r - 1] == {"rune": r, "windows": number, "glyphs": offset, "slips": changes,
                                       "cipher_sha256": digest.hexdigest()}
    assert {k: v.tolist() for k, v in counts.items()} == cal["counts"]
    return dict(inventories)


def train_bank(cal):
    def normalized(numbers):
        inc = np.array(numbers, dtype=np.int64) + 1
        return inc / inc.sum(axis=-1, keepdims=True)

    counts = cal["counts"]
    freq, kinds, diff, three, four = [normalized(counts[k]) for k in (
        "marginal", "order", "timing_different", "timing_same_3", "timing_same_4")]
    return freq, kinds, diff, (75 * three + 12 * four) / 87


def replay_draw(language_index, train, held, runes, alphabet, widths, occupied):
    i = train["index"]
    assert train["marker"] == held["marker"] == FRAME and set(train["bodies"]) == set(ARMS)
    source_seed = int(f"367{language_index}0000") + 8 * i
    assert train["seed"] == source_seed + 4
    rng, swaps, rename = map(Random, (source_seed, source_seed + 2, source_seed + 3))
    pools, phases = literal_key(widths, source_seed + 1)
    assert pools == held["pools"] and phases == held["phases"]
    assert sorted(x for block in pools for x in block) == list(range(N))
    bodies = {k: [] for k in ARMS}
    swap_count = 0
    for j, size in enumerate(LENGTHS):
        starts = list(accumulate(max(0, len(r) - size + 1) for r in runes[16:]))
        for attempt in range(1, 10001):
            proposal = rng.randrange(starts[-1])
            r = 16 + bisect_right(starts, proposal)
            at = proposal - (starts[r - 17] if r > 16 else 0)
            sites = set(range(at, at + size))
            if not sites.intersection(occupied[r]):
                break
        else:
            raise AssertionError("source proposal cap")
        occupied[r].update(sites)
        src = runes[r][at:at + size]
        clean = deck_emit(src, pools, phases, alphabet)
        slipped, changes = slip_replay(src, clean, alphabet, widths, swaps)
        check_prefix(clean, pools, src, alphabet, 1)
        check_prefix(slipped, pools, src, alphabet, 2)
        clock = deck_emit(src, pools, phases, alphabet, clock=True)
        names = dict(enumerate(rename.sample(range(N), N)))
        renamed_pools = [[names[x] for x in pool] for pool in pools]
        expected = (slipped, clean, [names[x] for x in slipped], clock)
        assert held["coordinates"][j] == {"window": [r, at, at + size], "proposals": attempt, "slips": changes}
        swap_count += changes
        section = train if j < 5 else held
        t = j if j < 5 else j - 5
        for arm, body in zip(ARMS, expected, strict=True):
            assert section["bodies"][arm][t] == body
            assert held["truth"][arm][j] == (renamed_pools if arm == "panel" else pools)
            assert len(body) == size and all(a != b for a, b in pairwise(body))
            bodies[arm].extend(body)
    return swap_count, {k: len(set(v)) for k, v in bodies.items()}


@lru_cache(maxsize=None)
def independent_probability(length, a, b):
    _, hist = run_compositions(length, a, b)
    total = sum(hist)
    return np.array([value / total if total else 0. for value in hist])


def replay_parts(body, bank, opp, seen, ratios="opportunity"):
    freq, kinds, different, same = bank
    hist, bins, orders, counts = literal(body)
    for a, b in set(counts):
        key = len(body), a, b
        if key not in seen:
            placements, opportunities = run_compositions(*key)
            assert placements == opp.placements[len(body)][a, b]
            assert opportunities == opp.bins(*key)
            seen.add(key)
    active = np.flatnonzero(hist.sum(axis=1))
    q = np.stack([independent_probability(len(body), *counts[i]) for i in active])
    support = q > 0
    gap = hist[active]
    assert np.all(gap[~support] == 0)
    p = same[bins[active]] * support
    p /= p.sum(axis=1)[:, None]
    if ratios == "empirical":
        q = different[bins[active]] * support
        q /= q.sum(axis=1)[:, None]
    neg_same = np.zeros(len(PAIRS))
    neg_different = np.zeros(len(PAIRS))
    neg_same[active] = -np.sum(gap * np.log(np.where(support, p, 1.)), axis=1)
    neg_different[active] = -np.sum(gap * np.log(np.where(support, q, 1.)), axis=1)
    plain = np.log(freq[1, bins]) - np.log(freq[0, bins])
    plain += np.sum(orders * (np.log(kinds[1, bins]) - np.log(kinds[0, bins])), axis=1)
    return plain, neg_different, neg_same, hist


def replay_ticket_calculations(train, held, choices, grade, bank, opp, seen):
    totals = Counter()
    for arm in ARMS:
        groups = choices["picks"][arm]
        picked = {}
        for mode, fit in groups.items():
            roster = fit["groups"]
            assert [list(x) for x in sorted(tuple(sorted(b)) for b in roster)] == roster
            assert sorted(map(len, roster)) == list(WIDTHS)
            assert sorted(x for b in roster for x in b) == list(range(N))
            edges = group_edges(roster)
            assert len(edges) == 87
            picked[mode] = edges
        parts = [replay_parts(b, bank, opp, seen) for b in train["bodies"][arm]]
        sums = np.stack([p[0] for p in parts]).sum(axis=0)
        timing = np.stack([p[1] - p[2] for p in parts]).sum(axis=0)
        for mode, weights in zip(MODES, (sums, sums + timing), strict=True):
            score = sum(round(float(weights[j]) * SCALE) for j, p in enumerate(PAIRS) if p in picked[mode])
            assert score == groups[mode]["score"]
            totals["rosters"] += 1
        held_features = []
        for body, key in zip(held["bodies"][arm], held["truth"][arm][5:], strict=True):
            truth = group_edges(key)
            _, different, same, hist = replay_parts(body, bank, opp, seen)
            observed = {p for p, n in zip(PAIRS, hist.sum(axis=1), strict=True) if n}
            held_features.append((truth, different, same, observed, int(hist.sum())))
        for model in (*MODES, "all_different", "oracle"):
            metrics = Counter()
            losses = []
            for truth, different, same, observed, gaps in held_features:
                choice = truth if model == "oracle" else picked.get(model, set())
                metrics["tp"] += len(truth & choice)
                metrics["predicted"] += len(choice)
                metrics["true"] += len(truth)
                metrics["tp_observed"] += len(truth & choice & observed)
                metrics["predicted_observed"] += len(choice & observed)
                metrics["true_observed"] += len(truth & observed)
                metrics["gap_count"] += gaps
                losses.append(fsum(same[j] if p in choice else different[j] for j, p in enumerate(PAIRS)))
            actual = grade["metrics"][arm][model]
            assert all(actual[k] == v for k, v in metrics.items())
            assert actual["f1"] == 2 * metrics["tp"] / (metrics["predicted"] + metrics["true"])
            observed_mass = metrics["predicted_observed"] + metrics["true_observed"]
            assert actual["f1_observed"] == (2 * metrics["tp_observed"] / observed_mass if observed_mass else 0)
            assert isclose(actual["negative_log_sum"], fsum(losses), rel_tol=1e-12)
            assert isclose(actual["held_loss"], fsum(losses) / metrics["gap_count"], rel_tol=1e-12)
            if model == "order":
                totals["held_gaps"] += metrics["gap_count"]
        totals["training_bodies"] += len(parts)
    return totals


def check_decision(rows, summary):
    eligible = True
    for arm in ARMS:
        data = [r["metrics"][arm] for r in rows if r["status"] == "complete"]
        assert len(data) == summary["arms"][arm]["n"]
        if not data:
            eligible = False
            continue
        gain = median(r["timing"]["f1"] for r in data) - median(r["order"]["f1"] for r in data)
        wins = [r for r in data if r["timing"]["held_loss"] < r["order"]["held_loss"]]
        flags = sum(r["timing"]["f1"] - r["order"]["f1"] >= .10 for r in wins)
        assert (gain, len(wins), flags) == tuple(summary["arms"][arm][k] for k in (
            "median_gain", "lower_loss", "flags"))
        eligible &= len(data) == PACKETS
        if arm == "slipped":
            eligible &= gain >= .10 and len(wins) >= 18
        if arm in ("clock", "panel"):
            eligible &= flags <= 2
    assert bool(eligible) == summary["qualified"]


def full_audit(opp):
    cals = load(RESULTS / "calibration.json")
    prepared = load(RESULTS / "draw.json")["commitments"]
    assert prepared == {p.name: sha(p) for p in (RESULTS / "calibration.json", BULK / "training.json", BULK / "held.json")}
    selections = load(RESULTS / "selection.json")
    primary = load(RESULTS / "primary.json")
    assert selections["training_sha256"] == prepared["training.json"]
    assert primary["selection_sha256"] == sha(RESULTS / "selection.json")
    assert primary["held_sha256"] == prepared["held.json"]
    train, held = load(BULK / "training.json"), load(BULK / "held.json")
    seen = set()
    results = {}
    for li, (lang, (alphabet, source, parser)) in enumerate(LANGUAGES.items()):
        runes = (source_runes if li == 0 else finnish_replay)()
        assert runes == parser()
        cal = cals[lang]
        cal_prefix = replay_calibration(cal, runes, alphabet, source)
        bank = train_bank(cal)
        occupied = defaultdict(set)
        totals = Counter()
        inventories = {a: Counter() for a in ARMS}
        pairs = zip(train[lang], held[lang], selections["tickets"][lang], primary["rows"][lang], strict=True)
        for i, (tr, ho, sel, grade) in enumerate(pairs):
            assert i == tr["index"] == ho["index"] == sel["index"] == grade["index"]
            swaps, inventory = replay_draw(li, tr, ho, runes, alphabet, cal["widths"], occupied)
            totals["swapped_boundaries"] += swaps
            for arm, distinct in inventory.items():
                inventories[arm][distinct] += 1
            if grade["status"] == "complete":
                totals.update(replay_ticket_calculations(tr, ho, sel, grade, bank, opp, seen))
        check_decision(primary["rows"][lang], primary["summary"][lang])
        results[lang] = {"calibration_slip_prefix_spread": cal_prefix, "observed_labels": inventories,
                         "disjoint_source_cells": sum(map(len, occupied.values())), **totals}
    return {"full_size_denominator_keys_checked": len(seen), "by_language": results,
            "qualified": primary["qualified"]}


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("phase", choices=("qualify", "audit"))
    args = parser.parse_args()
    started, cpu = utc(), total_cpu()
    opp = Opportunities(max(LENGTHS))
    if args.phase == "qualify":
        payload = qualify(opp)
        path = RESULTS / "denominator_qualification.json"
    else:
        payload = full_audit(opp)
        path = RESULTS / "audit.json"
    save(path, {"utc_started": started, "utc_finished": utc(), "cpu_seconds": total_cpu() - cpu, **payload})
    print(path.name, round(total_cpu() - cpu, 4), flush=True)


if __name__ == "__main__":
    main()
