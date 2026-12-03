"""Independent physical reading, coordinate traversal and witness checks."""

from collections import defaultdict


def read_rows(rows):
    seen = set()
    values = []
    assert len(rows) % 2 == 0
    for top in range(0, len(rows), 2):
        bottom = top + 1
        for column in range(0, max(len(rows[top]), len(rows[bottom])), 3):
            groups = (
                ((top, column), (top, column + 1), (bottom, column)),
                ((bottom, column + 2), (bottom, column + 1), (top, column + 2)),
            )
            for coordinates in groups:
                present = [point for point in coordinates if point[1] < len(rows[point[0]])]
                if not present:
                    continue
                assert len(present) == 3 and not seen.intersection(present)
                value = 0
                for row, col in present:
                    digit = rows[row][col]
                    assert 0 <= digit < 5
                    value = 5 * value + digit
                    seen.add((row, col))
                values.append(value)
    assert len(seen) == sum(map(len, rows))
    return tuple(values)


def clusters(graph):
    membership = [-1] * len(graph)
    for start in range(len(graph)):
        if membership[start] != -1:
            continue
        membership[start] = start
        pending = [start]
        while pending:
            vertex = pending.pop()
            for other in graph[vertex]:
                if membership[other] == -1:
                    membership[other] = start
                    pending.append(other)
    return tuple(membership)


def absolute_clusters(bodies, labels, width, schedule, phases):
    indices = {label: position * width for position, label in enumerate(labels)}
    graph = [[] for _ in range(len(labels) * width)]
    for body, phase in zip(bodies, phases):
        ruler = {}
        start = 0
        for clock, label in enumerate(body):
            base = indices[label]
            for coordinate in range(width):
                occurrence = base + coordinate
                other = ruler.setdefault(start + coordinate, occurrence)
                graph[other].append(occurrence)
                graph[occurrence].append(other)
            start += width - schedule[(phase + clock) % len(schedule)]
    return clusters(graph)


def independently_decide(labels, width, membership):
    words = [membership[start:start + width] for start in range(0, len(membership), width)]
    duplicate = any(a == b for i, a in enumerate(words) for b in words[:i])
    biggest = None
    if width == 5:
        counts = defaultdict(int)
        for a, b, _, d, e in words:
            counts[(a, b, d, e)] += 1
        biggest = max(counts.values())
    return duplicate, len(set(words)), biggest


def verify_certificate(bodies, labels, width, schedule, phases, selected, equations, kind):
    indices = {label: position * width for position, label in enumerate(labels)}
    graph = [[] for _ in range(len(labels) * width)]
    if kind == "overflow":
        assert width == 5 and len(set(selected)) == len(selected) == 31
        compare = (0, 1, 3, 4)
    else:
        assert kind == "duplicate" and len(set(selected)) == len(selected) == 2
        compare = range(width)
    for body_index, cell, length, offset in equations:
        assert 0 <= body_index < len(bodies)
        body = bodies[body_index]
        assert 0 <= cell < len(body) - 1
        assert length == schedule[(cell + phases[body_index]) % len(schedule)]
        assert 0 <= offset < length < width
        left = indices[body[cell]] + width - length + offset
        right = indices[body[cell + 1]] + offset
        graph[left].append(right)
        graph[right].append(left)
    membership = clusters(graph)
    for coordinate in compare:
        values = {membership[indices[label] + coordinate] for label in selected}
        assert len(values) == 1, (kind, selected, coordinate, values)
