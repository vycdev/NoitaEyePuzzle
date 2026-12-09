"""W441 exact equality-pattern selection in canonical body clocks."""

from collections import Counter, defaultdict
from dataclasses import dataclass

PANELS = ("E1", "W1", "E2", "W2", "E3", "W3", "E4", "W4", "E5")
LENGTHS = (98, 102, 117, 101, 136, 123, 118, 119, 113)
TRAIN = 20
HOLDOUT = 10
WIDTH = TRAIN + HOLDOUT
FIRST = 28
LAST = 65
RADIUS = 3
MIN_FORECASTS = 5
DEVELOPMENT = 6


@dataclass(frozen=True, order=True)
class Leg:
    reference: int
    start: int
    panel: int
    target: int


def signature(values):
    names = {}
    return tuple(names.setdefault(value, len(names)) for value in values)


def check_mask(leg, mask):
    return any(pos in mask[panel]
               for panel, start in ((leg.reference, leg.start), (leg.panel, leg.target))
               for pos in range(start + TRAIN, start + WIDTH))


def coverage(legs):
    return 1 + sum(panel < DEVELOPMENT for panel in legs), sum(panel >= DEVELOPMENT for panel in legs)


def summarize(anchors, stages, menu_size):
    selected = {}
    coverage_histogram = Counter()
    for anchor, legs in anchors.items():
        counts = coverage(legs)
        coverage_histogram[counts] += 1
        if counts[0] >= 4 and counts[1] >= 2:
            selected[anchor] = legs
    return {
        "menu_legs": menu_size,
        "score": len(selected),
        "stages": dict(stages),
        "coverage": [[*k, n] for k, n in sorted(coverage_histogram.items())],
    }, selected


def scan(body, mask, radius=RADIUS, minimum=MIN_FORECASTS, first=FIRST, last=LAST):
    """Compare only charts selected on training, retaining every in-menu start."""
    assert tuple(map(len, body)) == LENGTHS
    train_index = []
    for row in body:
        positions = defaultdict(list)
        for start in range(max(0, first - radius), min(last + radius, len(row) - WIDTH) + 1):
            positions[signature(row[start:start + TRAIN])].append(start)
        train_index.append(positions)

    all_anchors, clear_anchors = {}, {}
    totals, clear_totals = Counter(), Counter()
    all_exact, clear_exact, training_candidates = set(), set(), set()
    menu_size = 0
    for reference in range(DEVELOPMENT):
        row = body[reference]
        for start in range(first, min(last, len(row) - WIDTH) + 1):
            anchor = (reference, start)
            all_anchors[anchor], clear_anchors[anchor] = defaultdict(list), defaultdict(list)
            training = row[start:start + TRAIN]
            train_signature = signature(training)
            continuation = row[start + TRAIN:start + WIDTH]
            forecasts = tuple(i for i, g in enumerate(continuation) if g in training)

            # Freeze every neighbour start and its training chart before reading any target holdout.
            trained = []
            for panel, other in enumerate(body):
                if panel == reference:
                    continue
                lo, hi = max(0, start - radius), min(start + radius, len(other) - WIDTH)
                menu_size += max(hi - lo + 1, 0)
                for target in train_index[panel].get(train_signature, ()):
                    if lo <= target <= hi:
                        chart = dict(zip(training, other[target:target + TRAIN]))
                        leg = Leg(reference, start, panel, target)
                        trained.append((leg, chart, check_mask(leg, mask)))
                        training_candidates.add(leg)

            for leg, chart, masked in trained:
                totals["trained"] += 1
                if not masked:
                    clear_totals["trained"] += 1
                target_holdout = body[leg.panel][leg.target + TRAIN:leg.target + WIDTH]
                if len(forecasts) < minimum:
                    if extend(chart, continuation, target_holdout):
                        totals["exact_below_forecast_minimum"] += 1
                        if not masked:
                            clear_totals["exact_below_forecast_minimum"] += 1
                    continue
                totals["forecast_eligible"] += 1
                if not masked:
                    clear_totals["forecast_eligible"] += 1
                if any(chart[continuation[i]] != target_holdout[i] for i in forecasts):
                    continue
                totals["forecasts_pass"] += 1
                if not masked:
                    clear_totals["forecasts_pass"] += 1
                if not extend(chart, continuation, target_holdout):
                    continue
                totals["exact"] += 1
                all_exact.add(leg)
                all_anchors[anchor][leg.panel].append(leg.target)
                if not masked:
                    clear_totals["exact"] += 1
                    clear_exact.add(leg)
                    clear_anchors[anchor][leg.panel].append(leg.target)

    unmasked, selected = summarize(all_anchors, totals, menu_size)
    masked, masked_selected = summarize(clear_anchors, clear_totals, menu_size)
    return {
        "unmasked": unmasked, "masked": masked,
        "selected": selected, "masked_selected": masked_selected,
        "exact": all_exact, "masked_exact": clear_exact, "trained": training_candidates,
    }


def extend(chart, left, right):
    forward = chart.copy()
    reverse = {value: key for key, value in chart.items()}
    for a, b in zip(left, right):
        if forward.setdefault(a, b) != b or reverse.setdefault(b, a) != a:
            return False
    return True
