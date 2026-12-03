"""Independent physical registration, clock, and certificate checks for W116."""

from collections import defaultdict


NAMES = ("east1", "west1", "east2", "west2", "east3", "west3", "east4", "west4", "east5")
SHORT = tuple(name[0].upper() + name[-1] for name in NAMES)


def physical_panels(messages):
    """Assign each raw eye to a triangle by its physical row and column residue."""
    panels = []
    for name in NAMES:
        message = messages[name]
        stream = message["rendered_stream"]
        assert stream[-1] == "5"
        rows = [list(map(int, row)) for row in stream[:-1].split("5")]
        assert rows == message["rows"] and len(rows) % 2 == 0
        cells = defaultdict(dict)
        for r, row in enumerate(rows):
            for col, digit in enumerate(row):
                assert digit in range(5)
                block, col_offset = divmod(col, 3)
                direction, digit_offset = (
                    ((0, 0), (0, 1), (1, 2)) if r % 2 == 0 else
                    ((0, 2), (1, 1), (1, 0))
                )[col_offset]
                cells[r // 2, block, direction][digit_offset] = (r, col, digit)
        labels = []
        for i, ((row_pair, _, direction), triangle) in enumerate(sorted(cells.items())):
            assert set(triangle) == {0, 1, 2}
            points = [triangle[j] for j in range(3)]
            digits = [digit for _, _, digit in points]
            label = int("".join(map(str, digits)), 5)
            assert message["trigrams"][i] == {
                "index": i, "row_pair": row_pair, "type": "down" if direction else "up",
                "coordinates": [[r, c] for r, c, _ in points], "digits": digits, "value": label,
            }
            labels.append(label)
        assert labels == message["values"]
        panels.append(tuple(labels))
    return tuple(panels)


def register(atlas):
    """Parse the public table by fields, reconstructing even repeated registrations."""
    registrations = defaultdict(list)
    widths = {}
    for line in atlas.splitlines():
        columns = [field.strip() for field in line.strip("|").split("|")]
        tag = columns[0]
        if len(tag) != 3 or tag[0] != "P" or not tag[1:].isdigit() or len(columns) != 9:
            continue
        spans = []
        starts = []
        for span in columns[1].split(" / "):
            name, bounds = span.split()
            start, end = map(int, bounds[1:-1].split(","))
            starts.append(start)
            spans.append([(SHORT.index(name), clock) for clock in range(start, end)])
        assert starts[1] - starts[0] == int(columns[2])
        assert len(spans[0]) == len(spans[1]) == int(columns[3])
        assert tag not in widths
        widths[tag] = int(columns[3])
        for a, b in zip(*spans):
            registrations[tuple(sorted((a, b)))].append((tag, a, b))
    assert tuple(widths) == tuple(f"P{i:02}" for i in range(1, 19))
    return dict(registrations), widths


def stepped_clock(length, offset):
    slot, into_block = divmod(offset, 5)
    settings = []
    for _ in range(length):
        settings.append(slot)
        into_block += 1
        if into_block == 5:
            slot = (slot + 1) % 3
            into_block = 0
    return tuple(settings)


def equation_inputs(pairs, bodies, clock, register_map, passes=None):
    """Key physical pairs by registry ID and recompute from cells, optionally one core group."""
    result = {}
    for i, pair in enumerate(pairs):
        a, b = pair[:2]
        sources = register_map[tuple(sorted((a, b)))]
        assert (a, b) == sources[0][1:] and list(pair[2]) == [tag for tag, _, _ in sources]
        if passes is not None and not any(tag in passes for tag, _, _ in sources):
            continue
        if clock[a[0]][a[1]] == clock[b[0]][b[1]]:
            result[i] = (bodies[a[0]][a[1]], bodies[b[0]][b[1]], b[1] - a[1])
    return result


def check_certificate(cert, equations, modulus=83):
    """Sum the signed clock increments from independent physical cells as integers."""
    node = cert["start"]
    total = 0
    for i, sign in cert["steps"]:
        a, b, delta = equations[i]
        assert sign in (1, -1)
        if sign < 0:
            a, b = b, a
        assert a == node
        total += sign * delta
        node = b
    assert node == cert["end"]
    if cert["kind"] == "CYCLE":
        assert node == cert["start"] and total % modulus != 0
    else:
        assert cert["kind"] == "COLLISION" and node != cert["start"] and total % modulus == 0
    return total


def replay_plant(source, emitted, inner, wheels, offset):
    """Rotate the three supplied decks cell by cell, with fresh resets for all bodies."""
    for tokens, expected in zip(source, emitted):
        decks = [list(deck) for deck in wheels]
        actual = []
        for tick, (symbol, setting) in enumerate(zip(tokens, stepped_clock(len(tokens), offset))):
            actual.append(decks[setting][inner[setting][symbol]])
            for deck in decks:
                deck.append(deck.pop(0))
            assert actual[tick] == expected[tick]
        assert tuple(actual) == expected
        assert all(a != b for a, b in zip(actual, actual[1:]))
