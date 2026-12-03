"""Direct indexing and physical-input checks for the W170 literal trial."""

import json
from functools import lru_cache
from string import ascii_uppercase

SIZE = 83
PRINTED_PINS = '1100111101001111001010010101101'
PINS = PRINTED_PINS[:-1]
LETTERS = ascii_uppercase + 'ÅÄÖ '
ALPHABET = LETTERS + ''.join(
    char for char in map(chr, range(33, 127)) if char not in ascii_uppercase
)[:SIZE - len(LETTERS)]


@lru_cache(maxsize=4)
def chart_pair(glyphs):
    pair = []
    for keyword in ('HIISIANVIL', 'SUMMONPORTAL'):
        prefix = [ALPHABET.find(letter) for i, letter in enumerate(keyword) if letter not in keyword[:i]]
        pair.append(tuple(glyphs[i] for i in prefix + sorted(set(range(SIZE)) - set(prefix))))
    return tuple(pair)


def pin(t, frame, origin, extra=0):
    start = frame if origin == 'frame' else 0
    return int(PINS[(t + start + extra) % len(PINS)])


def encode(plaintext, frame, setting, glyphs):
    origin, assignment, step = setting
    charts = chart_pair(glyphs)
    body = []
    for t, letter in enumerate(plaintext):
        chart = charts[pin(t, frame, origin) ^ assignment]
        body.append(chart[(ALPHABET.index(letter) + step * t) % SIZE])
    return [frame] + body


def predicted_arrow(source_glyph, ta, tb, frame_a, frame_b, setting, glyphs, extra=0):
    origin, assignment, step = setting
    charts = chart_pair(glyphs)
    pin_a, pin_b = pin(ta, frame_a, origin, extra), pin(tb, frame_b, origin, extra)
    chart_a, chart_b = charts[pin_a ^ assignment], charts[pin_b ^ assignment]
    target = chart_b[(chart_a.index(source_glyph) + step * (tb - ta)) % SIZE]
    return pin_a, pin_b, target


def physical_streams(path, names, triangles):
    messages = json.loads(path.read_text(encoding='utf-8'))['messages']
    assert tuple(messages) == tuple(names.values())
    streams = {}
    for short, name in names.items():
        msg = messages[name]
        rows = msg['rows']
        assert ''.join(''.join(map(str, row)) + '5' for row in rows) == msg['rendered_stream']
        rebuilt = triangles(rows)
        assert rebuilt == msg['trigrams']
        values = [entry['value'] for entry in rebuilt]
        assert values == msg['values']
        streams[short] = values
    return streams
