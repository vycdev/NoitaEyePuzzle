"""Independent physical decoder and first-occurrence replay for W366."""

import json
import sys
from itertools import permutations

from formulas import (CHUNKS, JSON, LITERALS, ROOT, Cell, Plan, Span, no_doubles)


def load_physical():
    sys.path.insert(0, str(ROOT / "scripts"))
    from corpus import NAMES, triangles

    messages = json.loads(JSON.read_text(encoding="utf-8"))["messages"]
    physical, coordinates = [], []
    for panel in NAMES:
        message = messages[panel]
        rebuilt = triangles(message["rows"])
        assert rebuilt == message["trigrams"]
        assert [cell["value"] for cell in rebuilt] == message["values"]
        physical.append(tuple(Cell(cell["row_pair"], cell["type"], tuple(cell["digits"]),
                                   cell["value"]) for cell in rebuilt))
        coordinates.append(tuple(cell["coordinates"] for cell in rebuilt))
    return tuple(physical), tuple(coordinates)


def body_values(raw):
    return tuple(tuple(25 * a + 5 * b + c for _, _, (a, b, c), _ in panel)[1:]
                 for panel in raw)


def plans(raw):
    starts = []
    for panel in raw:
        # Raw cell r opens the new pair, and its body index is r - 1.
        first_by_pair = {cell.row_pair: i for i, cell in reversed(tuple(enumerate(panel)))}
        start = min(index - 1 for index in first_by_pair.values() if index > 25)
        starts.append(start)
    for frame in (0, 1):
        for mode in (0, 1):
            for order in permutations((0, 1, 2)):
                for end in ((0, 2), (2, 0)):
                    if (order.index(0) < order.index(2)) != (end[0] == 0):
                        continue
                    panels = (0, 2, 4, 1, 3, 5, 6, 7)
                    spans = tuple(Span(panel, (1, starts[panel])[frame], formula)
                                  for panel, formula in zip(panels, order + order + end))
                    yield Plan(frame, mode, order, spans)


def signature(sequence):
    first = {}
    return tuple(first.setdefault(item, i) for i, item in enumerate(sequence))


def first_conflict(plain, coded):
    for i, (plain_rep, coded_rep) in enumerate(zip(signature(plain), signature(coded))):
        if coded[plain_rep] != coded[i]:
            return "split", plain_rep, i
        if plain[coded_rep] != plain[i]:
            return "merge", coded_rep, i
    return None


def evaluate(bodies, plan):
    sources = CHUNKS if plan.mode else LITERALS
    train_text = tuple(token for span in plan.spans[:3] for token in sources[span.formula])
    train_code = tuple(bodies[span.panel][i] for span in plan.spans[:3]
                       for i in range(span.start, span.start + len(sources[span.formula])))
    conflict = first_conflict(train_text, train_code)
    chart = None
    forecasts = []
    if conflict is None:
        assert signature(train_text) == signature(train_code)
        chart = {token: train_code[train_text.index(token)] for token in train_text}
        for span in plan.spans[3:]:
            source = sources[span.formula]
            for anchor in ("BI", "SHMAKH"):
                if plan.mode:
                    indexes = (source.index(anchor),) if anchor in source else ()
                else:
                    i = source.find(anchor)
                    indexes = range(i, i + len(anchor)) if i >= 0 else ()
                for i in indexes:
                    prediction = train_code[train_text.index(source[i])]
                    forecasts.append((span.panel, span.start + i, anchor, source[i], prediction))
    forecasts = tuple(row + (bodies[row[0]][row[1]],) for row in forecasts)
    local = []
    all_text, all_code = [], []
    for span in plan.spans:
        source = sources[span.formula]
        coded = tuple(bodies[span.panel][span.start + j] for j in range(len(source)))
        local.append(first_conflict(source, coded))
        all_text.extend(source)
        all_code.extend(coded)
    exact = signature(all_text) == signature(all_code)
    if exact:
        by_rep = signature(all_text)
        assert tuple(train_code[rep] for rep in by_rep) == tuple(all_code)
        assert chart is not None
    return {"chart": chart, "train_conflict": conflict, "local": tuple(local),
            "forecasts": forecasts, "anchor_correct": sum(row[-1] == row[-2] for row in forecasts),
            "exact": exact}


def verify_shuffle(original, shuffled):
    for previous, candidate in zip(original, shuffled):
        assert previous[0] == candidate[0] == 66
        assert sorted(previous) == sorted(candidate)
        assert no_doubles(candidate)
