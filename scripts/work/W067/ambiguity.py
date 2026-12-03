"""Exhaustively certify nearby balanced alternatives to a supplied chart."""

import itertools
from collections import Counter
from time import perf_counter

import experiment as base


PERMUTATIONS = tuple(itertools.permutations(range(3)))


def radius_two(chart, sizes):
    results = set()
    for rename in PERMUTATIONS:
        mapped = [rename[c] for c in chart]
        deficit = tuple(size - mapped.count(c) for c, size in enumerate(sizes))
        if deficit == (0, 0, 0):
            results.add(base.canonical(mapped))
        effects = {}
        for src, dst in itertools.permutations(range(3), 2):
            effect = tuple(int(c == dst) - int(c == src) for c in range(3))
            effects[effect] = [
                (label, dst) for label, cls in enumerate(mapped) if cls == src
            ]
        for effect, first_edits in effects.items():
            if effect == deficit:
                for label, dst in first_edits:
                    changed = mapped.copy()
                    changed[label] = dst
                    results.add(base.canonical(changed))
            required = tuple(a - b for a, b in zip(deficit, effect))
            for (i, dst_i), (j, dst_j) in itertools.product(first_edits, effects.get(required, ())):
                if i >= j:
                    continue
                changed = mapped.copy()
                changed[i], changed[j] = dst_i, dst_j
                results.add(base.canonical(changed))
    return results


def distance(chart, expected):
    alternatives = [
        tuple(label for label, (a, b) in enumerate(zip(chart, expected)) if a != rename[b])
        for rename in PERMUTATIONS
    ]
    return min(alternatives, key=lambda changes: (len(changes), changes))


def tiny():
    cases = 0
    for sizes in ((2, 2, 1), (2, 2, 2), (3, 3, 1)):
        candidates = [
            chart for chart in itertools.product(range(3), repeat=sum(sizes))
            if tuple(chart.count(c) for c in range(3)) == sizes and chart == base.canonical(chart)
        ]
        stride = max(1, len(candidates) // 20)
        for expected in candidates[::stride]:
            raw = {chart for chart in candidates if len(distance(chart, expected)) <= 2}
            assert raw == radius_two(expected, sizes)
            cases += 1
    return cases


def triplet_labels(bodies, phase):
    return [[tuple(body[i:i + 3]) for i in range(phase, len(body) - 2, 3)] for body in bodies]


def recurrence(triplets, chart):
    for body in triplets:
        previous = None
        for i, j, k in body:
            a, b, c = chart[i], chart[j], chart[k]
            if a == b == c:
                return False
            if a != b and b != c and a != c:
                continue
            doubled = a if a in (b, c) else b
            if previous is not None and doubled != previous:
                return False
            previous = 3 + doubled - a - b - c
    return True


def prefix_identity(triplets, chart):
    for body in triplets:
        counts = [0, 0, 0]
        minima, maxima = counts.copy(), counts.copy()
        for t, triple in enumerate(body, start=1):
            for label in triple:
                counts[chart[label]] += 1
            for c, count in enumerate(counts):
                minima[c] = min(minima[c], count - t)
                maxima[c] = max(maxima[c], count - t)
        if any(hi - lo > 1 for hi, lo in zip(maxima, minima)) or sum(maxima) > 1:
            return False
    return True


def measure(prefix):
    training, holdout, answers = (
        base.load_json(base.GENERATED / f"{prefix}{name}.json")
        for name in ("training", "holdout", "answers")
    )
    rows = {}
    for packet, truth in answers.items():
        phase = truth["phase"]
        expected = base.canonical(truth["chart"])
        neighborhood = radius_two(expected, base.SIZES)
        train = triplet_labels(training[packet], phase)
        verify = triplet_labels(holdout[packet], phase)
        legal = sorted(chart for chart in neighborhood if recurrence(train, chart))
        receiving = Counter(itertools.chain.from_iterable(holdout[packet]))
        observed = Counter(itertools.chain.from_iterable(training[packet]))
        witnesses = []
        for chart in legal:
            assert base.valid(base.split_score(training[packet], phase, chart))
            assert prefix_identity(train, chart)
            score = base.split_score(holdout[packet], phase, chart)
            assert base.valid(score) == prefix_identity(verify, chart)
            changed = distance(chart, expected)
            witnesses.append({
                "chart": "".join(map(str, chart)),
                "distance": len(changed),
                "changes": [[label, observed[label], receiving[label]] for label in changed],
                "holdout": score, "pass": base.passes(score),
            })
        if truth["arm"] == "plant":
            assert expected in legal
        rows[packet] = {
            "arm": truth["arm"], "pair": truth["pair"], "phase": phase,
            "chart_count": len(neighborhood),
            "training_witnesses": len(witnesses),
            "different_charts": sum(row["distance"] > 0 for row in witnesses),
            "different_charts_failing_holdout": sum(row["distance"] > 0 and not row["pass"] for row in witnesses),
            "witnesses": witnesses,
        }
    return rows


def main():
    started, wall = base.utc(), perf_counter()
    validations = tiny()
    original, fresh = measure(""), measure("fresh_")
    counts = Counter()
    for packet in (*original.values(), *fresh.values()):
        arm = packet["arm"]
        counts[f"{arm}_comparisons"] += packet["chart_count"]
        counts[f"{arm}_training_witnesses"] += packet["training_witnesses"]
        counts[f"{arm}_packets_with_other_chart"] += packet["different_charts"] > 0
        counts[f"{arm}_packets_with_failed_alternate"] += packet["different_charts_failing_holdout"] > 0
    base.save_json(base.RESULTS / "ambiguity.json", {
        "started_utc": started, "ended_utc": base.utc(), "wall_seconds": perf_counter() - wall,
        "tiny_radius_checks": validations, "counts": dict(counts), "original": original, "fresh": fresh,
    })
    print(dict(counts), flush=True)


if __name__ == "__main__":
    main()
