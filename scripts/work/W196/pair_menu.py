"""Recheck the trained dictionaries with a maximum-menu transition control."""

from collections import Counter, defaultdict
from fractions import Fraction
import json
from random import Random
from time import perf_counter

from screen import (
    EYE_NULL_SEED, HOLD, NULL_DRAWS, OUTPUT, ROOT, digest, hypergeom_tail,
    opportunities, read_eyes, shuffled_suffix, write_receipt,
)


TRANSITION_SEED = 196213603
CAP = 100_000
BULK = ROOT / "generated/work_W196"


def transition_sampler(body):
    successors = defaultdict(list)
    for left, right in zip(body[25:-2], body[26:-1]):
        successors[left].append(right)
    return tuple((glyph, successors[glyph]) for glyph in sorted(successors))


def transition_draw(body, sampler, rng):
    edge_count = len(body) - 27
    for attempt in range(1, CAP + 1):
        remaining = {glyph: list(targets) for glyph, targets in sampler}
        for targets in remaining.values():
            rng.shuffle(targets)
        path = [body[25]]
        for _ in range(edge_count):
            targets = remaining.get(path[-1])
            if not targets:
                break
            path.append(targets.pop())
        if len(path) == edge_count + 1 and path[-1] == body[-2]:
            return (*body[:25], *path, body[-1]), attempt
    raise TimeoutError("Transition-null panel reached the frozen rejection cap")


def dictionaries(menu):
    grouped = defaultdict(set)
    for marker, pair, _, _ in menu:
        grouped[marker].add(tuple(pair))
    return dict(sorted(grouped.items()))


def dictionary_scores(packet, candidates):
    all_markers, all_pairs, joint = Counter(), Counter(), Counter()
    opportunities_total = 0
    for panel in HOLD:
        for marker, pair in opportunities(packet[panel]):
            all_markers[marker] += 1
            all_pairs[pair] += 1
            joint[marker, pair] += 1
            opportunities_total += 1
    scores = []
    for marker, dictionary in candidates.items():
        hits = sum(joint[marker, pair] for pair in dictionary)
        avail = sum(all_pairs[pair] for pair in dictionary)
        n = all_markers[marker]
        rest = opportunities_total - n
        other_hits = avail - hits
        tail = (
            Fraction(*hypergeom_tail(hits, n, other_hits, rest))
            if hits * rest > other_hits * n else Fraction(1)
        )
        maximum = min(avail, n)
        best_case = Fraction(*hypergeom_tail(maximum, n, avail - maximum, rest))
        scores.append((marker, hits, n, other_hits, rest, tail, best_case))
    return scores


def observed_records(scores):
    return [
        {"marker": m, "marker_hits": h, "marker_opportunities": n, "other_hits": v,
         "other_opportunities": w, "tail": [tail.numerator, tail.denominator],
         "best_case": [ceiling.numerator, ceiling.denominator]}
        for m, h, n, v, w, tail, ceiling in scores
    ]


def null_trials(bodies, candidates, name, observed_minimum):
    BULK.mkdir(parents=True, exist_ok=True)
    path = BULK / f"{name}_null.jsonl"
    seed = EYE_NULL_SEED if name == "suffix" else TRANSITION_SEED
    rng = Random(seed)
    samplers = {panel: transition_sampler(bodies[panel]) for panel in HOLD}
    null_minima = Counter()
    retry_totals = Counter()
    max_attempts = 0
    with path.open("w") as stream:
        for draw in range(NULL_DRAWS):
            packet = {}
            for panel in HOLD:
                if name == "suffix":
                    packet[panel], attempts = shuffled_suffix(bodies[panel], rng)
                else:
                    packet[panel], attempts = transition_draw(bodies[panel], samplers[panel], rng)
                retry_totals[panel] += attempts
                max_attempts = max(max_attempts, attempts)
            scores = dictionary_scores(packet, candidates)
            statistic = min(row[-2] for row in scores)
            null_minima[statistic] += 1
            stream.write(json.dumps({"draw": draw, "bodies": packet}, separators=(",", ":")) + "\n")
    at_least = sum(count for stat, count in null_minima.items() if stat <= observed_minimum)
    return {
        "tail": [1 + at_least, NULL_DRAWS + 1],
        "minima": [[stat.numerator, stat.denominator, count] for stat, count in sorted(null_minima.items())],
        "total_draw_attempts": retry_totals,
        "max_draw_attempts": max_attempts,
        "bulk": {"path": str(path.relative_to(ROOT)), "bytes": path.stat().st_size, "sha256": digest(path)},
    }


def main():
    begun = perf_counter()
    primary = json.loads((OUTPUT / "eye.json").read_text())
    bodies, _ = read_eyes()
    candidates = dictionaries(primary["training"]["menu"])
    observed = dictionary_scores(bodies, candidates)
    lowest = min(row[-2] for row in observed)
    receipt = {
        "dictionaries": len(candidates),
        "menu_pairs": sum(map(len, candidates.values())),
        "minimum_tail": [lowest.numerator, lowest.denominator],
        "minimizers": [row[0] for row in observed if row[-2] == lowest and lowest < 1],
        "dictionaries_with_fisher_power": sum(row[-1] <= Fraction(1, 20) for row in observed),
        "dictionaries_with_pair_opportunities": sum(row[1] + row[3] > 0 for row in observed),
        "available_pairs": sorted(
            {pair for p in HOLD for _, pair in opportunities(bodies[p])}
            & set().union(*candidates.values())
        ),
        "observed": observed_records(observed),
    }
    try:
        receipt["suffix"] = null_trials(bodies, candidates, "suffix", lowest)
        receipt["transition"] = null_trials(bodies, candidates, "transition", lowest)
    except TimeoutError as error:
        receipt["unknown"] = str(error)
    if "unknown" not in receipt:
        receipt["lead"] = all(20 * receipt[mode]["tail"][0] <= receipt[mode]["tail"][1]
                              for mode in ("suffix", "transition"))
    write_receipt("pair_menu.json", receipt)
    print(json.dumps({key: value for key, value in receipt.items() if key not in ("observed", "suffix", "transition")}))
    print(json.dumps({
        mode: {k: v for k, v in receipt[mode].items() if k != "minima"}
        for mode in ("suffix", "transition") if mode in receipt
    }))
    print(f"{perf_counter() - begun:.3f} seconds")


if __name__ == "__main__":
    main()
