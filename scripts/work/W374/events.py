"""Exact chart constraints from the relative classes of successive imperfect triplets."""

from itertools import combinations

from onehot import ANCHOR, LABELS, one_hot
from late_replay import transition


def encode_events(rows, labels=LABELS, anchor=ANCHOR):
    colors = {g: tuple(range(3 * i + 1, 3 * i + 4)) for i, g in enumerate(labels)}
    top = 3 * len(colors)
    clauses = [clause for bits in colors.values() for clause in one_hot(bits)]
    clauses.extend(tuple(colors[g][c] for g in labels) for c in range(3))
    clauses.extend(((colors[anchor][0],), (top + 1,)))
    top += 1
    always = top
    equality = {}

    def same(a, b):
        nonlocal top
        if a == b:
            return always
        key = tuple(sorted((a, b)))
        if key not in equality:
            top += 1
            q = top
            equality[key] = q
            for x, y in zip(colors[key[0]], colors[key[1]], strict=True):
                clauses.extend(((-q, -x, y), (-q, x, -y), (q, -x, -y)))
        return equality[key]

    for row in rows.values():
        trace = []
        for _, triple in row:
            pairs = [(same(triple[a], triple[b]), triple[a], triple[3 - a - b])
                     for a, b in combinations(range(3), 2)]
            flags = [pair[0] for pair in pairs]
            top += 1
            imperfect = top
            clauses.append((-imperfect, *flags))
            clauses.extend((-flag, imperfect) for flag in flags)
            clauses.extend((-a, -b) for a, b in combinations(flags, 2))
            trace.append((imperfect, pairs))
        for i, (_, earlier) in enumerate(trace):
            middle = []
            for later_is_imperfect, later in trace[i + 1:]:
                # These guards are false exactly for consecutive imperfect
                # triplets whose doubled pairs are the nominated pairs.
                for left, old_double, old_single in earlier:
                    for right, new_double, _ in later:
                        guard = (*middle, -left, -right)
                        clauses.append((*guard, -same(old_double, new_double)))
                        clauses.append((*guard, -same(old_single, new_double)))
                middle.append(later_is_imperfect)
    clauses = [tuple(dict.fromkeys(clause)) for clause in clauses]
    return list(dict.fromkeys(clauses)), top, colors, rows


def events_base(physical, labels=LABELS, anchor=ANCHOR):
    clauses, top, *_ = encode_events(physical, labels, anchor)
    return clauses, top


def replay_event_model(model, colors, rows):
    """Recover an entrance and every boundary state by deterministic traversal."""
    positives = {v for v in model if v > 0}
    chart = {}
    for g, flags in colors.items():
        color, = (c for c, v in enumerate(flags) if v in positives)
        chart[g] = color
    histories = {}
    for key, row in rows.items():
        for start in range(3):
            path = [start]
            for _, triple in row:
                after = transition(triple, chart, path[-1])
                if after is None:
                    break
                path.append(after)
            else:
                histories[key] = path
                break
        else:
            raise ValueError(f"event model has no legal entrance for {key}")
    return {"chart": chart, "states": histories}
