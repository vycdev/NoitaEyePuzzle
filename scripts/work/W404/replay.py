"""Independent physical and equality-relation checks for W404."""

from collections import Counter, defaultdict
from itertools import product
import json
from pathlib import Path
from string import ascii_uppercase
import sys


ROOT = Path(__file__).resolve().parents[3]
JSON_PATH = ROOT / "data/derived/messages.json"
sys.path.insert(0, str(ROOT / "scripts"))
from corpus import NAMES, triangles


LITERAL_HEAD = "PRESENTSITSCOMPLIMENTSTOTHEMINISTRY"
LITERAL_TAILS = {
    "linked": "ASSURINGTHEMINISTRYOFITSHIGHESTCONSIDERATION",
    "crossed": "TOOURGREATANDGOODFRIEND",
}
TERMINALS = {"linked": "CONSIDERATION", "crossed": "ANDGOODFRIEND"}


def rebuild_rows(sequence, row_lengths):
    """Place base-5 digits in physical rows without using stored coordinates."""
    rows = [[None] * width for width in row_lengths]
    wire = iter(sequence)
    for pair in range(0, len(rows), 2):
        upper, lower = rows[pair : pair + 2]
        eyes = len(upper) + len(lower)
        assert eyes % 3 == 0
        for trigram in range(eyes // 3):
            a, rest = divmod(next(wire), 25)
            b, c = divmod(rest, 5)
            left = 3 * (trigram // 2)
            if trigram % 2 == 0:
                upper[left], upper[left + 1], lower[left] = a, b, c
            else:
                lower[left + 2], lower[left + 1], upper[left + 2] = a, b, c
        assert None not in upper and None not in lower
    assert next(wire, None) is None
    return rows


def audit_carriers(csv_records, packet):
    physical = json.loads(JSON_PATH.read_text(encoding="utf-8"))["messages"]
    row_lengths = []
    assert tuple(physical) == tuple(NAMES) == tuple(csv_records)
    for name, panel in zip(NAMES, packet):
        saved = physical[name]
        rows = saved["rows"]
        derived = triangles(rows)
        assert derived == saved["trigrams"]
        assert tuple(t["value"] for t in derived) == tuple(saved["values"]) == panel.glyphs
        assert [
            (t["index"], t["row_pair"], t["type"], "".join(map(str, t["digits"])), t["value"])
            for t in derived
        ] == csv_records[name], name
        assert "".join("".join(map(str, row)) + "5" for row in rows) == saved["rendered_stream"]
        assert [(g["row"], g["col"], g["x2"], g["orientation"]) for g in saved["glyphs"]] == [
            (r, c, 2 * c + r % 2, pupil) for r, row in enumerate(rows) for c, pupil in enumerate(row)
        ]
        widths = tuple(map(len, rows))
        assert rebuild_rows(panel.glyphs, widths) == rows
        assert tuple(sum(widths[:i]) // 3 for i in range(0, len(widths), 2)) == panel.pair_starts
        row_lengths.append(widths)
    return tuple(row_lengths)


def audit_menu(packet, menu):
    expected = set()
    for panel, source in enumerate(packet):
        for arm, before_last, second_pair in product(LITERAL_TAILS, (0, 1), (0, 1)):
            head = source.pair_starts[1] if second_pair else 2
            stop = source.pair_starts[-1] if before_last else len(source.glyphs)
            start = stop - len(LITERAL_TAILS[arm])
            if set(range(head, head + len(LITERAL_HEAD))).isdisjoint(range(start, stop)):
                assert 0 < head < start < stop <= len(source.glyphs)
                expected.add((panel, second_pair * 2 + before_last, arm, head, start, stop))
    actual = {(r.panel, r.anchor, r.arm, r.head, r.start, r.end) for r in menu}
    assert expected == actual and len(actual) == len(menu)
    return len(actual)


def evaluate(head_glyphs, tail_glyphs, arm):
    """Group indices by ciphertext equality, then compare their literal letters."""
    tail = LITERAL_TAILS[arm]
    assert tail.endswith(TERMINALS[arm])
    head_groups = defaultdict(list)
    tail_groups = defaultdict(list)
    for index, glyph in enumerate(head_glyphs):
        head_groups[glyph].append(index)
    for index, glyph in enumerate(tail_glyphs):
        tail_groups[glyph].append(index)
    forecast = tuple(sorted(index for glyph in head_groups.keys() & tail_groups.keys() for index in tail_groups[glyph]))
    terminal = tuple(index for index in forecast if index >= len(tail) - len(TERMINALS[arm]))

    if any(len({LITERAL_HEAD[i] for i in group}) != 1 for group in head_groups.values()):
        return "head_conflict", forecast, terminal, (), False
    correct = tuple(i for i in forecast if all(LITERAL_HEAD[j] == tail[i] for j in head_groups[tail_glyphs[i]]))
    if not terminal or len(forecast) < 10:
        return "too_few_forecasts", forecast, terminal, correct, False
    if len(correct) < len(forecast):
        return "wrong_forecast", forecast, terminal, correct, False
    if any(len({tail[i] for i in group}) > 1 for group in tail_groups.values()):
        return "new_glyph_conflict", forecast, terminal, correct, False

    letters = LITERAL_HEAD + tail
    glyphs = head_glyphs + tail_glyphs
    distinct_cells = {(letter, glyph) for letter, glyph in zip(letters, glyphs)}
    injective = len(distinct_cells) == len(set(letters))
    return "hit", forecast, terminal, correct, injective


def verify_witness(head, tail, arm, chart):
    text = LITERAL_HEAD + LITERAL_TAILS[arm]
    glyphs = head + tail
    assert "".join(chart[glyph] for glyph in glyphs) == text
    homophones = defaultdict(list)
    for glyph, letter in sorted(chart.items()):
        homophones[letter].append(glyph)
    ordinals = tuple(homophones[letter].index(glyph) for letter, glyph in zip(text, glyphs))
    assert tuple(homophones[letter][i] for letter, i in zip(text, ordinals)) == glyphs


def audit_injective(primary):
    name = ascii_uppercase.index
    head = tuple(map(name, LITERAL_HEAD))
    for arm, text in LITERAL_TAILS.items():
        tail = tuple(map(name, text))
        actual = primary(head, tail, text)
        expected = evaluate(head, tail, arm)
        assert expected[0] == actual.stage == "hit" and expected[-1] and actual.injective
        assert any(a == b for a, b in zip(tail, tail[1:])), arm
        assert (actual.forecast, actual.terminal, actual.correct) == expected[1:4]


def verify_plant(packet, declared, keys, row_lengths):
    for index, (panel, (tokens, charts), widths) in enumerate(zip(packet, keys, row_lengths)):
        assert tuple(chart[letter][alias] for (letter, alias), chart in zip(tokens, charts)) == panel.glyphs
        assert panel.glyphs[1] == 66 and all(a != b for a, b in zip(panel.glyphs, panel.glyphs[1:]))
        rows = rebuild_rows(panel.glyphs, widths)
        assert tuple(t["value"] for t in triangles(rows)) == panel.glyphs
        for row in declared:
            if row.panel == index:
                letters = "".join(letter for letter, _ in tokens)
                assert letters[row.head : row.head + len(LITERAL_HEAD)] == LITERAL_HEAD
                assert letters[row.start : row.end] == LITERAL_TAILS[row.arm]
                local_chart = charts[row.start]
                preimages = {g: c for c, bank in local_chart.items() for g in bank}
                assert "".join(preimages[g] for g in panel.glyphs[row.start : row.end]) == LITERAL_TAILS[row.arm]


def verify_shuffle(original, shuffled, menu, blocks):
    for i, (a, b, spans) in enumerate(zip(original, shuffled, blocks)):
        movable = {j for first, last in spans for j in range(first, last)}
        assert a.pair_starts == b.pair_starts and len(a.glyphs) == len(b.glyphs)
        assert all(g == h or j in movable for j, (g, h) in enumerate(zip(a.glyphs, b.glyphs)))
        assert all(g != h for g, h in zip(b.glyphs, b.glyphs[1:]))
        for row in menu:
            if row.panel == i:
                assert a.glyphs[row.head : row.head + len(LITERAL_HEAD)] == b.glyphs[row.head : row.head + len(LITERAL_HEAD)]
                assert Counter(a.glyphs[row.start : row.end]) == Counter(b.glyphs[row.start : row.end])
