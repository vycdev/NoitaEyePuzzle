"""Frozen answer-free priority for releasing L1249 proposal rows."""

from collections import Counter
from fractions import Fraction


def rank(packet, starts, diagnostics, fallback_events):
    """Weigh start disagreement and unresolved ciphertext-path conflicts."""
    order = sorted(starts, key=lambda start: (-start["hits"], start["loss"], start["index"]))
    winner = order[0]["rows"]
    weights = [Fraction(1, i + 1) for i in range(1, len(order))]
    denominator = sum(weights)
    disagreement = [sum(w for w, start in zip(weights, order[1:], strict=True)
                        if start["rows"][x] != row) / denominator for x, row in enumerate(winner)]
    # Only the conflict sets proved against the winner. A row's contribution
    # shrinks after another selected row already covers the same conflict.
    cores = {frozenset(c) for c in diagnostics.get("cores", []) if c}
    cores.update(frozenset(c) for event in fallback_events if event["arm"] == "prefix-cores"
                 for c in event["cores"] if c)
    cores = sorted(cores, key=lambda c: (len(c), sorted(c)))
    exposed = Counter(x for line in packet["crib"] for x in line if x is not None)
    conflicts = diagnostics.get("root_conflicting_cells", {})
    remaining = set(range(packet["a"])) - {x for x, _ in packet["moves"]}
    rows = []
    while remaining:
        def features(x):
            hard = conflicts.get(str(x), 0)
            soft = sum(Fraction(1, len(core)) for core in cores if x in core)
            return hard, soft, disagreement[x]

        def priority(x):
            hard, soft, uncertain = features(x)
            return -hard, -(soft + 2 * uncertain), exposed[x], x

        x = min(remaining, key=priority)
        hard, soft, uncertain = features(x)
        rows.append(dict(row=x, root_conflicting_cells=hard, uncovered_core_weight=str(soft),
                         weighted_start_disagreement=str(uncertain), supplied_occurrences=exposed[x]))
        remaining.remove(x)
        cores = [core for core in cores if x not in core]
    rows.extend(dict(row=x, fixed=True) for x, _ in sorted(packet["moves"]))
    return rows
