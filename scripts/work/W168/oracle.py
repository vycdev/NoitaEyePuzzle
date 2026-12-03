"""Measure four-crib visibility and the conditional cost of guessing unseen labels."""

import math
import time
from fractions import Fraction
from functools import lru_cache

from common import GENERATED, RESULTS, digest, dump, load, utc
from grade import replay_body


def occupancy_step(previous):
    # Each gap has 418 unmarked outcomes and 3 outcomes per reserve label.
    updated = [0] * 20
    for seen, mass in enumerate(previous):
        updated[seen] += (418 + 3 * seen) * mass
        if seen < 19:
            updated[seen + 1] += 3 * (19 - seen) * mass
    return updated


def inclusion_exclusion(gaps, distinct):
    either = sum((-1) ** (distinct - count) * math.comb(distinct, count) * (418 + 3 * count) ** gaps
                 for count in range(distinct + 1))
    return math.comb(19, distinct) * either


def exact_dose(gap_counts):
    tick = [1] + [0] * 19
    requested = set(gap_counts)
    minimum = None
    curve = {}
    gap = 0
    while minimum is None or gap < max(requested):
        gap += 1
        tick = occupancy_step(tick)
        if gap in requested or (minimum is None and 4 * sum(tick[16:]) >= 3 * 475 ** gap):
            denom = 475 ** gap
            assert sum(tick) == denom
            assert tick == [inclusion_exclusion(gap, count) for count in range(20)]
            probability = Fraction(sum(tick[16:]), denom)
            curve[gap] = float(probability)
            if minimum is None and probability >= Fraction(3, 4):
                minimum = gap
                assert 4 * sum(inclusion_exclusion(gap - 1, count) for count in range(16, 20)) < 3 * 475 ** (gap - 1)
    return minimum, curve


@lru_cache(maxsize=None)
def best_guess(visible_mutes, visible_ordinary):
    unseen_mutes = 19 - visible_mutes
    unseen_ordinary = 64 - visible_ordinary
    unseen = unseen_mutes + unseen_ordinary
    scores = []
    for guesses in range(unseen + 1):
        output_size = visible_mutes + guesses
        minimum_hits = max(0, 16 - visible_mutes, (4 * output_size + 4) // 5 - visible_mutes)
        total = math.comb(unseen, guesses)
        successes = sum(math.comb(unseen_mutes, hits) * math.comb(unseen_ordinary, guesses - hits)
                        for hits in range(max(minimum_hits, guesses - unseen_ordinary), min(guesses, unseen_mutes) + 1))
        true_completions = math.comb(unseen, unseen_mutes)
        verified = sum(math.comb(guesses, hits) * math.comb(unseen - guesses, unseen_mutes - hits)
                       for hits in range(max(0, unseen_mutes - (unseen - guesses)), min(guesses, unseen_mutes) + 1)
                       if visible_mutes + hits >= 16 and (visible_mutes + hits) * 5 >= output_size * 4)
        fraction = Fraction(successes, total)
        assert fraction == Fraction(verified, true_completions)
        scores.append((fraction, -guesses))
    probability, negative_guesses = max(scores)
    return float(probability), -negative_guesses


def main():
    start = utc()
    started = time.process_time()
    baseline_path = RESULTS / "primary.json"
    baseline = load(baseline_path)
    answers = load(GENERATED / "primary_answers.json")
    training = load(GENERATED / "primary_training.json")
    by_pair = {packet["pair"]: packet for packet in answers["pairs"]}
    row_by_id = {row["id"]: row for rows in baseline["rows"].values() for row in rows}
    results = {arm: [] for arm in baseline["rows"]}
    oracle_counts = {}
    exchanges = 0
    for record in training["packets"]:
        ident = record["id"]
        pair, arm = answers["ids"][ident]
        packet = by_pair[pair]
        reserve = set(packet["reserve"])
        seen_by_position = set()
        ordinary_by_position = set()
        chart = packet["chart"]
        visible_glyphs = set()
        gaps = 0
        for crib in record["cribs"]:
            body = packet["bodies"][crib["body"]]
            positions = set(body["positions"][arm])
            for i, label in enumerate(crib["glyphs"], crib["start"]):
                visible_glyphs.add(label)
                if i in positions:
                    ordinary_by_position.add(label)
                else:
                    seen_by_position.add(label)
            gaps += len(crib["text"]) - 1
        assert seen_by_position == reserve & visible_glyphs
        assert ordinary_by_position == visible_glyphs - reserve
        assert len(seen_by_position) == row_by_id[ident]["true_visible_reserves"]
        missing_ordinary = set(range(83)) - reserve - ordinary_by_position
        missing_reserve = reserve - seen_by_position
        if missing_ordinary and missing_reserve:
            left, right = min(missing_ordinary), min(missing_reserve)
            exchange = {left: right, right: left}
            swapped_reserve = (reserve - {right}) | {left}
            swapped_chart = {char: [exchange.get(glyph, glyph) for glyph in bank] for char, bank in chart.items()}
            assert swapped_reserve != reserve
            assert set(sum(swapped_chart.values(), [])) == set(range(83)) - swapped_reserve
            for crib in record["cribs"]:
                body = packet["bodies"][crib["body"]]
                marks = dict(body["markers"]["contextual" if arm == "contextual" else "insertion"])
                encoded_ordinary = []
                occurrences = {char: 0 for char in swapped_chart}
                for i, letter in enumerate(body["text"]):
                    ring = swapped_chart[letter]
                    encoded_ordinary.append(ring[occurrences[letter] % len(ring)])
                    occurrences[letter] += 1
                    if i in marks:
                        encoded_ordinary.append(exchange.get(marks[i], marks[i]))
                assert encoded_ordinary[crib["start"]:crib["stop"]] == crib["glyphs"]
            exchanges += 1
        oracle_mutes = 19 if not missing_ordinary else len(seen_by_position)
        guess_probability, guess_size = best_guess(len(seen_by_position), len(ordinary_by_position))
        counts = []
        lengths = []
        for body in packet["bodies"][4:]:
            cipher = body["glyphs"][arm]
            counts.append(sum(glyph in reserve for glyph in cipher))
            lengths.append(len(cipher))
            markers = replay_body(body, arm, chart, reserve, packet["context_tags"], packet["swaps"], True)
            if arm != "drift":
                assert counts[-1] == len(markers)
        density = sum(counts) / sum(lengths)
        target = 3 * (sum(lengths) - 4) / (28 * sum(lengths))
        oracle_counts[pair, arm] = counts, lengths
        results[arm].append({
            "pair": pair, "gaps": gaps, "seen_reserve": len(seen_by_position),
            "seen_ordinary": len(ordinary_by_position), "oracle_reserves": oracle_mutes,
            "guess_max_probability": guess_probability, "guess_size": guess_size,
            "density": density, "density_pass": abs(density - target) <= 0.04,
            "per_body_counts": counts,
        })
    for pair in by_pair:
        assert oracle_counts[pair, "insertion"] == oracle_counts[pair, "contextual"]
    gaps = {row["gaps"] for row in results["insertion"]}
    minimum, curve = exact_dose(gaps | {200, 250, 300, 350, 400, 450, 500})
    receipt = {
        "start": start, "end": utc(), "primary": digest(baseline_path), "cpu_seconds": time.process_time() - started,
        "exchanges": exchanges, "linked_equal_density_pairs": len(by_pair), "minimum_75pct_gaps": minimum,
        "occupancy_probabilities": curve, "arms": results,
    }
    dump(RESULTS / "oracle.json", receipt)
    print({key: value for key, value in receipt.items() if key != "arms"})


if __name__ == "__main__":
    main()
