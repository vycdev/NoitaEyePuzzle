"""Independent W327 replay from text lines, rotating decks and pair projections."""

from argparse import ArgumentParser
from bisect import bisect_right
from collections import Counter, deque
from itertools import accumulate, combinations, cycle, pairwise
import math
from random import Random
from time import process_time
import unicodedata

import numpy as np

from bench import ALPHABET, ARMS, BULK, ENGLISH, LENGTHS, OBJECTIVES, RESULTS, SCALE
from bench import features, load, native, save, sha, utc

PAIRS = tuple(combinations(range(83), 2))


def clean_chars(lines):
    out = []
    for c in unicodedata.normalize("NFKD", " ".join(lines).lower()):
        if c in ("'", "’") or unicodedata.combining(c):
            continue
        if "a" <= c <= "z":
            out.append(c)
        elif out and out[-1] != " ":
            out.append(" ")
    return "".join(out).strip()


def source_runes():
    sections = []
    current = None
    for line in ENGLISH.read_text(encoding="utf-8").splitlines():
        if line == "GLOSSARY":
            break
        head, _, numeral = line.partition(" ")
        if head == "RUNE" and numeral.endswith(".") and set(numeral[:-1]) <= set("IVXL"):
            current = []
            sections.append(current)
        elif current is not None and line.strip():
            current.append(line)
    assert len(sections) == 50
    return [clean_chars(s[1:]) for s in sections]


def literal_key(widths, seed):
    rng = Random(seed)
    permutation = iter(rng.sample(range(83), 83))
    blocks = [[next(permutation) for _ in range(w)] for w in widths]
    phases = [rng.randrange(w) for w in widths]
    return blocks, phases


def deck_emit(src, pools, phases, alphabet=ALPHABET, clock=False):
    """Simulate physical turns and independently assert the inverse map."""
    decks = {letter: deque(pool) for letter, pool in zip(alphabet, pools, strict=True)}
    inverse = {x: letter for letter, pool in zip(alphabet, pools) for x in pool}
    for letter, phase in zip(alphabet, phases, strict=True):
        decks[letter].rotate(-phase)
    out = []
    for letter in src:
        out.append(decks[letter][0])
        if clock:
            for deck in decks.values():
                deck.rotate(-1)
        else:
            decks[letter].rotate(-1)
    assert "".join(inverse[x] for x in out) == src
    assert all(a != b for a, b in pairwise(out))
    return out


def literal_features(body, bins=32, with_equal=False):
    """Sort a literal projected position list for each pair independently."""
    projected_positions = [[] for _ in range(83)]
    for i, x in enumerate(body):
        projected_positions[x].append((i, x))
    histograms = np.zeros((len(PAIRS), bins), dtype=np.int64)
    equal = np.zeros((len(PAIRS), bins), dtype=np.int64) if with_equal else None
    marginals = np.empty(len(PAIRS), dtype=np.int16)
    for j, (a, b) in enumerate(PAIRS):
        loc_a, loc_b = projected_positions[a], projected_positions[b]
        low, high = sorted((min(len(loc_a), 12), min(len(loc_b), 12)))
        marginals[j] = sum(range(high + 1)) + low
        projection = sorted(loc_a + loc_b)
        for (t, x), (s, y) in pairwise(projection):
            col = min(s - t, bins) - 1
            if x != y:
                histograms[j, col] += 1
            elif with_equal:
                equal[j, col] += 1
    return (histograms, marginals, equal) if with_equal else (histograms, marginals)


def group_edges(pools):
    return {pair for p in pools for pair in combinations(sorted(p), 2)}


def literal_partitions(n, widths):
    """Generate restricted-growth partitions, accepting the requested size multiset."""
    groups = []
    target = sorted(widths)
    ceiling = target[-1]

    def assign(v):
        if v == n:
            if sorted(map(len, groups)) == target:
                yield tuple(tuple(group) for group in groups)
            return
        for group in groups:
            if len(group) < ceiling:
                group.append(v)
                yield from assign(v + 1)
                group.pop()
        if len(groups) < len(widths):
            groups.append([v])
            yield from assign(v + 1)
            groups.pop()

    return assign(0)


def objective(groups, table):
    return sum(table[pair] for group in groups for pair in combinations(sorted(group), 2))


def qualify():
    exact_decks = 0
    exhaust = 0
    cases = [(3, 3), (3, 4), (2, 3, 3), (1, 3, 4), (3, 3, 3), (2, 3, 4), (3, 3, 4), (3, 4, 4)]
    for i in range(96):
        widths = cases[i % len(cases)]
        pairs = tuple(combinations(range(sum(widths)), 2))
        rng = Random(3279000 + i)
        weights = [0 if i % 4 == 0 else rng.randint(-7, 7) for _ in pairs]
        table = dict(zip(pairs, weights))
        test = native(weights, widths, i, 5, "exact")
        exact_decks += 1
        scored = [(objective(groups, table), groups) for groups in literal_partitions(sum(widths), widths)]
        exhaust += len(scored)
        expected = min(scored, key=lambda x: (-x[0], x[1]))
        assert test["status"] == "complete" and test["alternatives"] == len(scored)
        assert (test["score"], tuple(map(tuple, test["groups"]))) == expected
        local = native(weights, widths, i, 5)
        assert local["status"] == "complete"
        assert objective(local["groups"], table) == local["score"] <= test["score"]

    rng = Random(3279900)
    checks = [
        [0, 0, 1, 1, 0], [1] + [4] * 40 + [2], [1, 2, 1, 2],
        [0] * 98, list(range(83)),
        *([rng.randrange(N) for _ in range(length)] for length, N in
          zip(cycle(LENGTHS), [2, 3, 7, 27, 83] * 12)),
    ]
    for row in checks:
        primary = features(row)
        literal = literal_features(row)
        assert all(np.array_equal(a, b) for a, b in zip(primary, literal))
    return {"tiny_cases": exact_decks, "exact_partitions": exhaust, "gap_control_bodies": len(checks)}


def calibration_replay(cal, runes):
    from hashlib import sha256

    alphabet = cal["alphabet"]
    early = Counter(c for r in runes[:16] for c in r)
    common = sorted(alphabet, key=lambda c: (-early[c], alphabet.index(c)))[:2]
    widths = [4 if c in common else 3 for c in alphabet]
    assert widths == cal["widths"] and dict(early) == cal["frequencies"]
    gap_sums = [np.zeros(32, dtype=np.int64), np.zeros(32, dtype=np.int64)]
    freq_sums = [Counter(), Counter()]
    event_count = 0
    for r, source in enumerate(runes[:16], 1):
        ids, phases = literal_key(widths, 3271000 + r)
        edges = group_edges(ids)
        classes = np.array([int(p in edges) for p in PAIRS], dtype=np.int8)
        row_bytes = bytearray()
        at = 0
        windows = 0
        for length in cycle(LENGTHS):
            if at + length > len(source):
                break
            block = deck_emit(source[at:at + length], ids, phases)
            row_bytes.extend((*block, 255))
            gaps, counts = literal_features(block)
            for s in range(2):
                use = classes == s
                gap_sums[s] += gaps[use].sum(axis=0)
                freq_sums[s].update(map(int, counts[use]))
            at += length
            windows += 1
        received = cal["runes"][r - 1]
        assert received == {"rune": r, "windows": windows, "used": at,
                            "discarded": len(source) - at, "cipher_sha256": sha256(row_bytes).hexdigest()}
        event_count += at
    counts_expected = {
        "gap": [s.tolist() for s in gap_sums],
        "marginal": [[s[i] for i in range(91)] for s in freq_sums],
    }
    assert counts_expected == cal["counts_other_then_same"]
    for k, banks in counts_expected.items():
        expected = [[(n + 1) / (sum(bank) + len(bank)) for n in bank] for bank in banks]
        assert expected == cal["probabilities_other_then_same"][k]
    return event_count


def draw_replay(i, runes, train, held, widths):
    pools, phases = literal_key(widths, 3273000 + i)
    assert [pools, phases] == [held["pools"], held["starts"]]
    local_skips = 0
    occupied = {}
    rename = Random(3274000 + i)
    origins = Random(3272000 + i)
    for panel, length in enumerate(LENGTHS):
        exclusive_ends = list(accumulate(len(r) - length + 1 for r in runes[16:]))
        while True:
            draw = origins.randrange(exclusive_ends[-1])
            r = bisect_right(exclusive_ends, draw)
            at = draw if r == 0 else draw - exclusive_ends[r - 1]
            sites = set(range(at, at + length))
            if not (sites & occupied.get(r, set())):
                break
            local_skips += 1
        occupied.setdefault(r, set()).update(sites)
        assert [r + 16, at, at + length] == held["coordinates"][panel]
        source = runes[r + 16][at:at + length]
        permutation = rename.sample(range(83), 83)
        physical = deck_emit(source, pools, phases)
        clock = deck_emit(source, pools, phases, clock=True)
        renamed = [permutation[c] for c in physical]
        assert all(a != b for a, b in pairwise(renamed))
        for arm, expected in zip(ARMS, (physical, renamed, clock)):
            row = train["arms"][arm][panel] if panel < 5 else held["arms"][arm][panel - 5]
            expected_pools = [[permutation[c] for c in b] for b in pools] if arm == "renamed" else pools
            assert expected == row and expected_pools == held["truth"][arm][panel]
    return local_skips


def training_weights(bodies, distributions):
    ratio = {k: [math.log(a / b) for a, b in zip(v[1], v[0])] for k, v in distributions.items()}
    parts = [literal_features(row) for row in bodies]
    gap_hist = sum(g for g, _ in parts)
    return {
        "gap": [round(SCALE * math.fsum(int(n) * w for n, w in zip(row, ratio["gap"])))
                for row in gap_hist],
        "marginal": [round(SCALE * math.fsum(ratio["marginal"][m[j]] for _, m in parts))
                     for j in range(len(PAIRS))],
    }


def audit_fit(train, held, selected, graded, distributions):
    if selected["status"] != "complete":
        assert graded["status"] == selected["status"]
        return 0
    cross_entropy = [[-math.log(p) for p in bank] for bank in distributions["gap"]]
    replayed_gaps = 0
    for arm in ARMS:
        flags = selected["selected"][arm]
        weights = training_weights(train["arms"][arm], distributions)
        for k in OBJECTIVES:
            partition = flags[k]["groups"]
            assert sorted(map(len, partition)) == [3] * 25 + [4, 4]
            assert sorted(c for b in partition for c in b) == list(range(83))
            assert objective(partition, dict(zip(PAIRS, weights[k]))) == flags[k]["score"]
        predictions = {k: group_edges(flags[k]["groups"]) for k in OBJECTIVES}
        counts = {k: Counter() for k in (*OBJECTIVES, "oracle", "all_different")}
        log_terms = {k: [Counter(), Counter()] for k in counts}
        for body, key in zip(held["arms"][arm], held["truth"][arm][5:], strict=True):
            features_here, _ = literal_features(body)
            assert np.array_equal(features_here, features(body)[0])
            actual = group_edges(key)
            observed = {p for p, bins in zip(PAIRS, features_here) if any(bins)}
            total = int(features_here.sum())
            replayed_gaps += total
            for k, prediction in {**predictions, "oracle": actual, "all_different": set()}.items():
                counts[k].update({
                    "gaps": total, "tp": len(prediction & actual),
                    "pred": len(prediction), "true": len(actual),
                    "tp_observed": len(prediction & actual & observed),
                    "pred_observed": len(prediction & observed),
                    "true_observed": len(actual & observed),
                })
                selected_pairs = np.array([p in prediction for p in PAIRS])
                for s in (False, True):
                    log_terms[k][int(s)].update(dict(enumerate(
                        features_here[selected_pairs == s].sum(axis=0).tolist()
                    )))
        for k, counter in counts.items():
            wanted = graded["metrics"][arm][k]
            assert all(wanted[field] == value for field, value in counter.items())
            nll = math.fsum(n * cross_entropy[s][g] for s in range(2) for g, n in log_terms[k][s].items())
            assert math.isclose(nll, wanted["nll"], rel_tol=1e-12)
            assert math.isclose(nll / counter["gaps"], wanted["loss"], rel_tol=1e-12)
            for suffix in ("", "_observed"):
                f1 = 2 * counter[f"tp{suffix}"] / (counter[f"pred{suffix}"] + counter[f"true{suffix}"])
                assert f1 == wanted["observed_f1" if suffix else "f1"]
    return replayed_gaps


def repeat_decision(rows, result):
    from statistics import median

    pass_plant = False
    flags_total = []
    for arm in ARMS:
        rows_in_arm = [row["metrics"][arm] for row in rows if row["status"] == "complete"]
        gap = median(row["gap"]["f1"] for row in rows_in_arm)
        ref = median(row["marginal"]["f1"] for row in rows_in_arm)
        wins = sum(row["gap"]["loss"] < row["marginal"]["loss"] for row in rows_in_arm)
        flags = sum(row["gap"]["loss"] < row["marginal"]["loss"]
                    and row["gap"]["f1"] - row["marginal"]["f1"] >= .10 for row in rows_in_arm)
        summary = result["summary"][arm]
        assert [len(rows_in_arm), gap - ref, wins, flags] == [
            summary["complete"], summary["delta_median_f1"], summary["lower_loss"], summary["flags"]]
        if arm == "visit":
            pass_plant = gap - ref >= .10 and wins >= 18
        else:
            flags_total.append(flags)
    assert result["threshold_met"] == (result["complete"] and pass_plant and max(flags_total) <= 2)


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("phase", choices=("qualify", "replay"))
    args = parser.parse_args()
    start = utc()
    cpu_start = process_time()
    if args.phase == "qualify":
        receipt = qualify()
    else:
        calibration = load(RESULTS / "calibration.json")
        assert calibration["source_sha256"] == sha(ENGLISH)
        runes = source_runes()
        calibration_cells = calibration_replay(calibration, runes)
        train_set = load(BULK / "train.json")
        truths = load(BULK / "held_and_truth.json")
        selected = load(RESULTS / "selection.json")["fit"]
        result = load(RESULTS / "main.json")
        cells = total_gaps = retries = cross_overlap = 0
        seen = set()
        for i, (train, truth, fit, graded) in enumerate(zip(
            train_set, truths, selected, result["graded"], strict=True
        )):
            assert i == train["index"] == truth["index"] == fit["index"] == graded["index"]
            retries += draw_replay(i, runes, train, truth, calibration["widths"])
            total_gaps += audit_fit(train, truth, fit, graded, calibration["probabilities_other_then_same"])
            for r, a, b in truth["coordinates"]:
                positions = {(r, t) for t in range(a, b)}
                cross_overlap += len(positions & seen)
                seen.update(positions)
            cells += sum(LENGTHS) * len(ARMS)
        repeat_decision(result["graded"], result)
        receipt = {"calibration_glyphs": calibration_cells, "test_glyphs": cells,
                   "held_gaps": total_gaps, "skipped_source_overlaps": retries,
                   "cumulative_test_overlapping_glyphs": cross_overlap, "audit_decision_agreement": True}
    receipt.update(utc_started=start, utc_finished=utc(), python_cpu_seconds=process_time() - cpu_start)
    save(RESULTS / f"{args.phase}.json", receipt)
    print(receipt, flush=True)


if __name__ == "__main__":
    main()
