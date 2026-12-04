"""Independent first-occurrence oracle and physical coordinate reconstruction."""

import csv
import json
from itertools import combinations, product
from string import ascii_uppercase

from screen import Evaluation, Local, Pair, ROOT, Training


CSV_NAMES = ("east1", "west1", "east2", "west2", "east3", "west3", "east4", "west4", "east5")


def physical_triangles(rows):
    used = set()
    for top in range(0, len(rows), 2):
        bottom = top + 1
        for x in range(max(len(rows[top]), len(rows[bottom]))):
            if x % 3 == 0:
                coords = ((top, x), (top, x + 1), (bottom, x))
                face = "up"
            elif x % 3 == 2:
                coords = ((bottom, x), (bottom, x - 1), (top, x))
                face = "down"
            else:
                continue
            present = tuple((row, col) for row, col in coords if col < len(rows[row]))
            if not present:
                continue
            assert present == coords
            assert used.isdisjoint(coords)
            used.update(coords)
            digits = "".join(str(rows[row][col]) for row, col in coords)
            yield (top // 2, face, digits, int(digits, 5), coords)
    assert len(used) == sum(map(len, rows))


def read_physical():
    directory = ROOT / "data/derived"
    messages = json.loads((directory / "messages.json").read_text())["messages"]
    indexed = {name: {} for name in CSV_NAMES}
    with (directory / "trigrams.csv").open(newline="") as handle:
        for record in csv.DictReader(handle):
            panel = indexed[record["message"]]
            index = int(record["index"])
            assert index not in panel
            panel[index] = (int(record["row_pair"]), record["type"], record["digits_base5"],
                            int(record["value"]))
    for name in CSV_NAMES:
        assert sorted(indexed[name]) == list(range(len(indexed[name])))
    physical = tuple(tuple(physical_triangles(messages[name]["rows"])) for name in CSV_NAMES)
    for name, triangles in zip(CSV_NAMES, physical):
        assert tuple(triangle[:4] for triangle in triangles) == tuple(
            indexed[name][i] for i in range(len(indexed[name]))
        )
    raw = tuple(tuple(indexed[name][i][3] for i in range(len(indexed[name]))) for name in CSV_NAMES)
    return raw, physical


def signature(items):
    first = {}
    return tuple(first.setdefault(item, i) for i, item in enumerate(items))


def compare(source_first, glyph_first, glyphs, framed):
    """At the first differing index, distinguish split and merged classes."""
    for i, (left, right, glyph) in enumerate(zip(source_first, glyph_first, glyphs)):
        if framed and glyph == 66:
            return i, (i, i, "reserved")
        if left != right:
            return (i, (left, i, "forward")) if left < i else (i, (right, i, "inverse"))
    return len(glyphs), ()


def oracle_predictions(word, train_word, train_glyphs, observed, begin, keep_spaces):
    predicted = []
    for i in range(begin, len(word)):
        letter = word[i]
        j = train_word.find(letter)
        if j != -1 and (keep_spaces or letter in ascii_uppercase):
            predicted.append((i, letter, train_glyphs[j], observed[i]))
    return tuple(predicted)


def evaluate(raw, forms, arm):
    raw_start = 2 if arm.start else 1
    framed = raw_start == 2
    forms = tuple(word if arm.spaces else "".join(word.split(" ")) for word in forms)
    local, training, pairs = {}, {}, {}
    for panel, raw_values in enumerate(raw):
        assert raw_values[1] == 66
        for form, word in enumerate(forms):
            indices = range(raw_start, raw_start + len(word))
            glyphs = tuple(raw_values[i] for i in indices)
            length, conflict = compare(signature(word), signature(glyphs), glyphs, framed)
            local[panel, form] = Local(glyphs, length, conflict)
            if panel < 6:
                cut = len(word) - (len(word) + 2) // 3
                if conflict and length < cut:
                    training[panel, form] = Training(cut, None, ())
                else:
                    prefix = word[:cut]
                    bindings = tuple((letter, glyphs[prefix.index(letter)]) for letter in sorted(set(prefix)))
                    tail = oracle_predictions(word, prefix, glyphs, glyphs, cut, keep_spaces=True)
                    training[panel, form] = Training(cut, bindings, tail)

    card = {(a, b): next((i for i, (x, y) in enumerate(zip(forms[a], forms[b])) if x != y),
                        min(len(forms[a]), len(forms[b]))) for a, b in product(range(4), repeat=2)}
    for (first, left), train in training.items():
        left_local = local[first, left]
        prefix = "" if train.bindings is None else forms[left][:train.cut]
        for second in range(6, 9):
            for right in range(4):
                if left == right:
                    continue
                right_local = local[second, right]
                common = card[left, right]
                predictions = oracle_predictions(forms[right], prefix, left_local.glyphs,
                                                 right_local.glyphs, common, keep_spaces=False)
                exact = False
                if left_local.exact and right_local.exact:
                    source = forms[left] + forms[right]
                    glyphs = left_local.glyphs + right_local.glyphs
                    representatives = signature(source)
                    exact = representatives == signature(glyphs)
                    if exact:
                        assert tuple(glyphs[i] for i in representatives) == glyphs
                        assert "".join(source[i] for i in signature(glyphs)) == source
                        assert all((glyphs[i] == glyphs[j]) == (source[i] == source[j])
                                   for i, j in combinations(range(len(glyphs)), 2))
                pairs[first, left, second, right] = Pair(common, predictions, exact)
    return Evaluation(local, training, pairs)
