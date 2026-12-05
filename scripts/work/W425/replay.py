"""Independent source, geometry and equality checks for W425."""

import json
from importlib.util import module_from_spec, spec_from_file_location
from itertools import combinations
from pathlib import Path

W178_REPLAY = Path(__file__).resolve().parents[1] / "W178/independent.py"
spec = spec_from_file_location("w178_independent", W178_REPLAY)
w178 = module_from_spec(spec)
spec.loader.exec_module(w178)


def independent_sources():
    # Explicit readings of the only two marked characters in the frozen words.
    title = "πρωτομαίστωρ"
    companion = "αὐθεντία"
    marked = {"ί": ("ι", True), "ὐ": ("υ", False)}
    result = {}
    for arm in ("stripped", "accent"):
        encoded = []
        for word in (title, companion):
            letters = [marked.get(char, (char, False)) for char in word]
            flags = [bit if arm == "accent" else False for _, bit in letters]
            values = [(letter, bit) for (letter, _), bit in zip(letters, flags)]
            repeated = [False] + [x == y for x, y in zip(values, values[1:])]
            encoded.append(tuple((*value, repeat) for value, repeat in
                                 zip(values, repeated)))
        result[arm] = tuple(encoded)
    return result


def check_physical(json_path, csv_rows, panels):
    messages = json.loads(json_path.read_text(encoding="utf-8"))["messages"]
    physical = []
    for name in panels:
        message = messages[name]
        cells = tuple(w178.physical_cells(message["rows"]))
        assert [(i, *cell) for i, cell in enumerate(cells)] == csv_rows[name]
        assert [cell[-1] for cell in cells] == message["values"]
        assert [cell[0] for cell in cells] == [cell["row_pair"] for cell in message["trigrams"]]
        physical.append(cells)
    return tuple(physical)


def audit_layouts(physical, menu, normalized, first_row_pair=0):
    expected = {}
    for arm, (title, companion) in normalized.items():
        offsets = [i for i, token in enumerate(companion) if token in title]
        if len(offsets) < 3 or len({companion[i] for i in offsets}) < 2:
            continue
        for label in ((arm, "title-first", 1), (arm, "title-first", 2),
                      (arm, "honorific-first", 2)):
            _, order, ordinal = label
            locations = []
            for panel, body in enumerate(physical):
                row_numbers = [cell[0] for cell in body]
                candidate_pairs = [pair for pair in dict.fromkeys(row_numbers) if pair >= first_row_pair]
                title_pairs = [pair for pair in candidate_pairs
                               if row_numbers.count(pair) >= len(title)]
                if len(title_pairs) < ordinal:
                    continue
                title_pair = title_pairs[ordinal - 1]
                step = 1 if order == "title-first" else -1
                adjacent = [pair for pair in candidate_pairs
                            if (pair - title_pair) * step > 0 and
                            row_numbers.count(pair) >= len(companion)]
                if adjacent:
                    companion_pair = min(adjacent, key=lambda p: abs(p - title_pair))
                    locations.append((panel, row_numbers.index(title_pair),
                                      row_numbers.index(companion_pair)))
            expected[label] = tuple(combinations(locations, 2))
    assert expected == menu


def same_equalities(tokens, glyphs):
    assert len(tokens) == len(glyphs)
    return all(tokens.index(token) == glyphs.index(glyph)
               for token, glyph in zip(tokens, glyphs))


def independent_judge(normalized, title_glyphs, companion_glyphs):
    title, companion = normalized
    seen = title_glyphs[0] + title_glyphs[1]
    if not same_equalities(title * 2, seen):
        return False, False, False, 0
    offsets = [i for i, token in enumerate(companion) if token in title]
    agreements = all(
        spans[i] == title_glyphs[1][title.index(companion[i])]
        for spans in companion_glyphs for i in offsets
    )
    if not agreements:
        return True, False, False, 0
    tokens = title * 2 + companion * 2
    glyphs = seen + companion_glyphs[0] + companion_glyphs[1]
    if not same_equalities(tokens, glyphs):
        return True, True, False, 0
    count = len({companion[i] for i in offsets})
    return True, True, True, 2 * len(offsets) if count >= 2 and len(offsets) >= 3 else 0
