"""Reassemble physical Eye triangles and replay the wheel by step increments."""

from itertools import cycle


def physical_panels(messages, names):
    panels = {}
    for name in names:
        message = messages[name]
        rows = message["rows"]
        assert len(rows) % 2 == 0
        assert "5".join("".join(map(str, row)) for row in rows) + "5" == message["rendered_stream"]
        values = []
        for upper, lower in zip(rows[::2], rows[1::2]):
            triangles = {}
            for row, layout in (
                (upper, ((0, 0), (0, 1), (1, 2))),
                (lower, ((0, 2), (1, 1), (1, 0))),
            ):
                for col, digit in enumerate(row):
                    block, remainder = divmod(col, 3)
                    direction, place = layout[remainder]
                    assert 0 <= digit <= 4
                    triangle = triangles.setdefault((block, direction), {})
                    assert place not in triangle
                    triangle[place] = str(digit)
            for _, triangle in sorted(triangles.items()):
                assert set(triangle) == {0, 1, 2}
                values.append(int("".join(triangle[place] for place in range(3)), 5))
        assert values == message["values"]
        panels[name] = tuple(values)
    return panels


def wheel_steps(schedule, length):
    next_jump = {"jump": 32, "straight": None, "late": 33}[schedule]
    wheel = 0
    for t in range(length):
        if t:
            wheel += 11
        if t == next_jump:
            wheel += 8
            next_jump += 32
        wheel %= 83
        yield wheel


def encode(text, keyword, schedule, alphabet, chart, frame=None):
    wheel = wheel_steps(schedule, len(text))
    glyphs = () if frame is None else (frame,)
    return glyphs + tuple(
        chart[(alphabet.index(letter) + alphabet.index(key_letter) + offset) % 83]
        for letter, key_letter, offset in zip(text, cycle(keyword), wheel)
    )


def decode(framed, keyword, schedule, alphabet, chart):
    wheel = wheel_steps(schedule, len(framed) - 1)
    return "".join(
        alphabet[(chart.index(glyph) - alphabet.index(key_letter) - offset) % 83]
        for glyph, key_letter, offset in zip(framed[1:], cycle(keyword), wheel)
    )
