#!/usr/bin/env python3
"""Independent source, physical and constraint replay for the Florentine screen."""

import csv
import hashlib
import io
import itertools
import json
import unicodedata
from pathlib import Path


ROOT = Path(__file__).resolve().parents[3]
JSON_INPUT = ROOT / "data/derived/messages.json"
NAMES = ("east1", "west1", "east2", "west2", "east3", "west3", "east4", "west4", "east5")


def source_tokens():
    def shorten(field):
        upper = unicodedata.normalize("NFC", field).upper()
        words = "".join(c if "A" <= c <= "Z" else " " for c in upper).split()
        tokens = []
        for word in words:
            if len(word) < 4:
                tokens.append(word)
            else:
                tokens.extend((word[0] + word[1], word[-2] + word[-1]))
        return tuple(tokens)

    texts = (ROOT / "notes/work/WORK_W014.md").read_text(encoding="utf-8").splitlines()
    rows = [line.strip("|").split("|")[1:] for line in texts
            if line.count("|") == 4 and line.startswith(("| 1 |", "| 2 |", "| 3 |"))]
    assert len(rows) == 3
    gathering = (ROOT / "notes/gather/GATHER_2266.md").read_text(encoding="utf-8").splitlines()
    fact, = (line for line in gathering if line.startswith("| F2266-54 |"))
    literals = [field.strip() for row in rows for field in row]
    assert all(f"*{field}*" in fact for field in literals)
    return tuple(zip(*(tuple(map(shorten, row)) for row in rows)))


def json_sha256():
    return hashlib.sha256(JSON_INPUT.read_bytes()).hexdigest()


def physical_eyes(raw):
    rows = list(csv.DictReader(io.StringIO(raw.decode("utf-8"))))
    csv_cells = {(r["message"], int(r["index"])): r for r in rows}
    assert len(csv_cells) == len(rows)
    entries = json.loads(JSON_INPUT.read_text(encoding="utf-8"))["messages"]
    out = []
    for name in NAMES:
        message = entries[name]
        physical = message["rows"]
        consumed = set()
        values = []
        assert len(physical) % 2 == 0
        for upper in range(0, len(physical), 2):
            lower = upper + 1
            across = max(len(physical[upper]), len(physical[lower]))
            for col in range(0, across, 3):
                group = (
                    ("up", ((upper, col), (upper, col + 1), (lower, col))),
                    ("down", ((lower, col + 2), (lower, col + 1), (upper, col + 2))),
                )
                for kind, coordinates in group:
                    present = [c < len(physical[r]) for r, c in coordinates]
                    if not any(present):
                        continue
                    assert all(present)
                    assert consumed.isdisjoint(coordinates)
                    consumed.update(coordinates)
                    digits = [physical[r][c] for r, c in coordinates]
                    text = "".join(map(str, digits))
                    value = int(text, base=5)
                    index = len(values)
                    observed = csv_cells.pop((name, index))
                    assert observed["digits_base5"] == text
                    assert int(observed["value"]) == value
                    assert int(observed["row_pair"]) == upper // 2 and observed["type"] == kind
                    triangle = message["trigrams"][index]
                    assert triangle["index"] == index and triangle["row_pair"] == upper // 2
                    assert triangle["type"] == kind and triangle["value"] == value
                    assert triangle["digits"] == digits
                    assert triangle["coordinates"] == [list(pair) for pair in coordinates]
                    values.append(value)
        assert len(consumed) == sum(map(len, physical))
        assert values == message["values"]
        assert values[1] == 66
        out.append(tuple(values[1:]))
    assert not csv_cells
    return tuple(out)


def relation_ok(pairs):
    """A relation is a partial bijection iff both projections are one-to-one."""
    return len(pairs) == len({t for t, _ in pairs}) == len({g for _, g in pairs})


def plant_fields(body, start, gap, head, tail, head_chart, tail_chart):
    ending = body[:-gap] if gap else body
    for form, cells, chart in ((head, body[start:start + len(head)], head_chart),
                               (tail, ending[-len(tail):], tail_chart)):
        inverse = {glyph: token for token, glyph in chart.items()}
        assert tuple(inverse[glyph] for glyph in cells) == form
    return len(head) + len(tail)


def verify(bodies, heads, tails, result):
    for (start, gap), report in zip(itertools.product((2, 5, 9, 20, 24), (0, 8)), result):
        assert (start, gap) == report["placement"]
        prefix = [{i: set(zip(form, body[start:][:len(form)])) for i, body in enumerate(bodies)}
                  for form in heads]
        suffix = [{i: set(zip(form, (body[:-gap] if gap else body)[-len(form):]))
                   for i, body in enumerate(bodies)} for form in tails]
        assert report["head_hits"] == tuple(sum(map(relation_ok, rank.values())) for rank in prefix)
        assert report["tail_hits"] == tuple(sum(map(relation_ok, rank.values())) for rank in suffix)
        prefixes = [{i: pairs for i, pairs in rank.items() if relation_ok(pairs)} for rank in prefix]
        trained = {}
        for a, b in itertools.product(*prefixes[:2]):
            if a == b:
                continue
            opened = prefixes[0][a] | prefixes[1][b]
            if relation_ok(opened):
                for c, pairs in prefixes[2].items():
                    if c != a and c != b and relation_ok(opened | pairs):
                        trained[a, b, c] = opened | pairs
        assert set(report["trained"]) == set(trained)

        known = set().union(*heads)
        for order, outcome in zip(itertools.permutations((0, 1, 2)), report["orders"]):
            locked = 0
            valid = {}
            for assignment, head in trained.items():
                lookups = dict(head)
                compatible = True
                for formula, b in zip(order, assignment):
                    end = len(bodies[b]) - gap
                    left = end - len(tails[formula])
                    correct = [t for j, t in enumerate(tails[formula])
                               if t in known and lookups[t] == bodies[b][left + j]]
                    count_known = sum(t in known for t in tails[formula])
                    compatible &= len(correct) == count_known
                    if formula != 1:
                        compatible &= len(correct) >= 3 and len(set(correct)) >= 2
                if compatible:
                    locked += 1
                    equations = head.union(*(suffix[formula][b] for formula, b in zip(order, assignment)))
                    if relation_ok(equations):
                        valid[assignment] = equations
            assert outcome["locked"] == locked
            assert set(outcome["witnesses"]) == set(valid)
            selected = outcome["packing"]
            used = set(itertools.chain.from_iterable(selected))
            assert len(used) == len(selected) * 3 and relation_ok(set().union(*(valid[a] for a in selected)))
            for larger in itertools.combinations(valid, len(selected) + 1) if len(selected) < 3 else ():
                used_more = set(itertools.chain.from_iterable(larger))
                assert len(used_more) < len(larger) * 3 or not relation_ok(set().union(*(valid[a] for a in larger)))
