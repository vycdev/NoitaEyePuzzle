"""Canonical physical-to-W438 framing and a separate inverse row layout."""
import csv
from itertools import chain, pairwise

from corpus import NAMES, ROOT, triangles
from ft1578_runtime import pin, read
from source import LENGTHS, check_frame

MESSAGES = ROOT / 'data/derived/messages.json'
TRIGRAMS = ROOT / 'data/derived/trigrams.csv'
ORDER = ('E1', 'W1', 'E2', 'W2', 'E3', 'W3', 'E4', 'W4', 'E5')


def digits(value):
    high, rest = divmod(value, 25)
    middle, low = divmod(rest, 5)
    assert 0 <= high < 5
    return high, middle, low


def inverse_panel(values, row_lengths):
    """Expand alternating up/down cells into the two physical rows they span."""
    values = iter(values)
    rows = []
    assert len(row_lengths) % 2 == 0
    for top_count, bottom_count in zip(row_lengths[::2], row_lengths[1::2], strict=True):
        assert (top_count + bottom_count) % 3 == 0
        pairs, partial = divmod((top_count + bottom_count) // 3, 2)
        top, bottom = [], []
        for _ in range(pairs):
            a, b, c = digits(next(values))
            d, e, f = digits(next(values))
            top.extend((a, b, f))
            bottom.extend((c, e, d))
        if partial:
            a, b, c = digits(next(values))
            top.extend((a, b))
            bottom.append(c)
        assert len(top) == top_count and len(bottom) == bottom_count
        rows.extend((top, bottom))
    assert next(values, None) is None
    return rows


def frame_controls():
    # Complete group plus partial up-cell, followed by another row pair.
    physical = [[0, 1, 2, 3, 4], [4, 3, 2, 1], [4, 0, 3], [1, 2, 0]]
    expected = [9, 67, 96, 101, 13]
    trigrams = triangles(physical)
    assert [row['value'] for row in trigrams] == expected
    assert inverse_panel(expected, list(map(len, physical))) == physical
    return len(expected)


def load_panels():
    messages = read(MESSAGES)['messages']
    assert set(messages) == set(NAMES)
    csv_rows = {name: [] for name in NAMES}
    with TRIGRAMS.open(newline='', encoding='utf-8') as stream:
        for record in csv.DictReader(stream):
            csv_rows[record['message']].append(record)

    glyphs = []
    details = []
    for index, (name, label) in enumerate(zip(NAMES, ORDER, strict=True)):
        message = messages[name]
        assert index == message['engine_id']
        physical = message['rows']
        shape = list(map(len, physical))
        assert all(value in range(5) for value in chain.from_iterable(physical))
        assert message['rendered_stream'] == ''.join(''.join(map(str, row)) + '5' for row in physical)
        rebuilt = triangles(physical)
        assert message['trigrams'] == rebuilt
        values = [row['value'] for row in rebuilt]
        assert values == message['values']
        numeric = csv_rows[name]
        for calc, reference in zip(rebuilt, numeric, strict=True):
            for field in ('index', 'row_pair', 'value'):
                assert calc[field] == int(reference[field])
            assert calc['type'] == reference['type']
            assert calc['digits'] == list(digits(int(reference['value'])))
            assert reference['digits_base5'] == ''.join(map(str, calc['digits']))
        metadata, *body = values
        # The inverse route starts with the CSV and restores the original first cell.
        csv_metadata, *csv_body = [int(row['value']) for row in numeric]
        assert csv_metadata == metadata and csv_body == body
        assert inverse_panel([metadata, *csv_body], shape) == physical
        assert len(body) == LENGTHS[index]
        glyphs.append(body)
        details.append(dict(panel=label, metadata=metadata, raw=len(values), body=len(body),
                            leading=body[0], later_66=body[1:].count(66), physical_rows=len(shape),
                            physical_eyes=sum(shape)))

    assert check_frame(glyphs) == sum(row['later_66'] for row in details)
    palette = set(chain.from_iterable(glyphs))
    assert palette == set(range(83))
    return glyphs, messages, dict(carriers=[pin(MESSAGES), pin(TRIGRAMS)], panels=details,
                                  raw_cells=sum(row['raw'] for row in details),
                                  body_cells=sum(LENGTHS), palette=len(palette),
                                  adjacent_doubles=sum(a == b for body in glyphs for a, b in pairwise(body)))
