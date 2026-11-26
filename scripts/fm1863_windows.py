"""Apply a frozen exact equality census to puzzle body windows."""
from collections import Counter

from fm1863_census import encode

NAMES = ("east1", "west1", "east2", "west2", "east3", "west3", "east4", "west4", "east5")
SHORT = ("E1", "W1", "E2", "W2", "E3", "W3", "E4", "W4", "E5")


def cores_from(table):
    return {int(width): frozenset(row["minimal"]) for width, row in table.items()
            if row["minimal"]}


def measure(bodies, width, cores, certificates=False):
    """Count all windows and count shared prefixes once at each clock."""
    raw_total = kept_total = raw_violations = kept_violations = 0
    first_window = first_core = shortest_core = None
    by_message = {}
    for i, body in enumerate(bodies):
        cap = len(body) - width + 1
        assert cap > 0
        cut = max((next((t for t, (a, b) in enumerate(zip(body, prev)) if a != b),
                        min(len(body), len(prev))) for prev in bodies[:i]), default=0)
        first_kept = max(0, cut - width + 1)
        hits = {}
        for span, words in sorted(cores.items()):
            for start in range(len(body) - span + 1):
                word = encode(body[start:start + span])
                if word not in words:
                    continue
                core = (start, span, word)
                for left in range(max(0, start + span - width), min(start + 1, cap)):
                    hits.setdefault(left, []).append(core)
        kept = [left for left in sorted(hits) if left >= first_kept]
        # Independent enclosing-window lookup, traversing the loops in the
        # opposite order and comparing every reported raw violation.
        if cores:
            direct = {}
            for left in range(cap):
                symbols = body[left:left + width]
                for span, words in cores.items():
                    for start in range(width - span + 1):
                        # Relabel by sorted first occurrence, independently
                        # of the primary streaming rank construction.
                        block = symbols[start:start + span]
                        keys = sorted(set(block), key=block.index)
                        word = "".join(format(keys.index(g), "x") for g in block)
                        if word in words:
                            direct.setdefault(left, []).append((left + start, span, word))
            assert {p: set(c) for p, c in hits.items()} == {p: set(c) for p, c in direct.items()}
        by_message[SHORT[i]] = dict(windows=cap, distinct_opening_windows=cap - first_kept,
                                    raw_violations=len(hits), distinct_violations=len(kept))
        raw_total += cap
        kept_total += cap - first_kept
        raw_violations += len(hits)
        kept_violations += len(kept)
        if not certificates or not kept:
            continue
        if first_window is None:
            left = kept[0]
            first_window = dict(message=SHORT[i], positions=[left + 1, left + width],
                                pattern=encode(body[left:left + width]))
            start, span, word = min(hits[left])
            first_window["core"] = dict(positions=[start + 1, start + span], pattern=word)
        visible = {(start, span, word) for left in kept for start, span, word in hits[left]}
        if first_core is None:
            start, span, word = min(visible)
            first_core = dict(message=SHORT[i], positions=[start + 1, start + span], pattern=word)
        start, span, word = min(visible, key=lambda c: (c[1], c[0], c[2]))
        if shortest_core is None or span < len(shortest_core["pattern"]):
            shortest_core = dict(message=SHORT[i], positions=[start + 1, start + span], pattern=word)
    return dict(raw_windows=raw_total, distinct_opening_windows=kept_total,
                raw_violations=raw_violations, violating_windows=kept_violations,
                first_window=first_window, first_minimal_core=first_core,
                shortest_minimal_core=shortest_core, by_message=by_message)


def leave_one_out(bodies, width):
    """Count distinct observed equality classes and their support by body."""
    pattern_counts = [Counter(encode(body[t:t + width]) for t in range(len(body) - width + 1))
                      for body in bodies]
    total = sum(pattern_counts, Counter())
    return dict(
        equality_classes=len(total),
        per_holdout={SHORT[i]: dict(
            training_distinct_patterns=len(total - held), held_out_distinct_patterns=len(held),
            held_out_patterns_absent_from_training=len(set(held) - set(total - held)),
        ) for i, held in enumerate(pattern_counts)},
    )
