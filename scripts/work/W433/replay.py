"""Independent physical reconstruction and certificate verification."""

from collections import Counter, deque
from itertools import combinations
import json

from model import NodeLimit, values


def geometry(path, names):
    return json.loads(path.read_text(encoding="utf-8"))["messages"]


def read_physical(rows):
    """Place each pupil into a triangle and digit slot before reading any glyph."""
    triangles = []
    assert len(rows) % 2 == 0
    slots = {
        (0, 0): (0, 0), (0, 1): (0, 1), (0, 2): (1, 2),
        (1, 0): (0, 2), (1, 1): (1, 1), (1, 2): (1, 0),
    }
    for line in range(0, len(rows), 2):
        pairing = {}
        for r in range(line, line + 2):
            for col, digit in enumerate(rows[r]):
                side, place = slots[r - line, col % 3]
                triangle = pairing.setdefault(2 * (col // 3) + side, {})
                assert place not in triangle and digit in range(5)
                triangle[place] = ((r, col), digit)
        assert sorted(pairing) == list(range(len(pairing)))
        for number, tri in sorted(pairing.items()):
            assert set(tri) == {0, 1, 2}
            coordinates, digits = zip(*(tri[slot] for slot in range(3)))
            value = 0
            for digit in digits:
                value = value * 5 + digit
            triangles.append({
                "index": len(triangles),
                "row_pair": line // 2,
                "type": ["up", "down"][number % 2],
                "coordinates": [list(x) for x in coordinates],
                "digits": list(digits),
                "value": value,
            })
    assert len(triangles) * 3 == sum(map(len, rows))
    return triangles


def read_eyes(messages, names, csv_rows):
    physical = []
    for name in names:
        entry = messages[name]
        rows = [list(map(int, row)) for row in entry["rendered_stream"].split("5")[:-1]]
        assert rows == entry["rows"] and entry["rendered_stream"].endswith("5")
        triangles = read_physical(rows)
        assert triangles == entry["trigrams"]
        assert [tri["value"] for tri in triangles] == entry["values"]
        for left, right in zip(triangles, csv_rows[name]):
            assert (left["value"], left["row_pair"], left["type"], left["digits"]) == right
        assert len(triangles) == len(csv_rows[name])
        physical.append(triangles)
    return physical


def counted_support(packet, trim, p):
    counts = {}
    for body in packet:
        for i in range(1 + trim, len(body)):
            before, after = body[i - 1], body[i]
            difference = (after + p - before) % p
            counts.setdefault(difference, Counter())[before] += 1
    return counts


def direct_domains(counts, p, width):
    """Compute each allowed inverse by testing all named predecessor ranks."""
    return {d: {u for u in range(p) if all((s + u) % p < width for s in predecessors)}
            for d, predecessors in counts.items()}


def projections(domain, p):
    return domain, {d: {(d + p - u) % p for u in row} for d, row in domain.items()}


def check_matching(graph, match):
    assert set(match) <= set(graph)
    assert len(set(match.values())) == len(match)
    assert all(v in graph[d] for d, v in match.items())


def independent_matching(graph):
    """Find one shortest augmenting path at a time from all unmatched rows."""
    row_to_col = {}
    col_to_row = {}
    while True:
        queue = deque(d for d in sorted(graph) if d not in row_to_col)
        seen = set(queue)
        parent = {}
        while queue:
            row = queue.popleft()
            for v in sorted(graph[row]):
                if v in parent:
                    continue
                parent[v] = row
                if v not in col_to_row:
                    while True:
                        row = parent[v]
                        previous = row_to_col.get(row)
                        row_to_col[row] = v
                        col_to_row[v] = row
                        if previous is None:
                            break
                        v = previous
                    break
                next_row = col_to_row[v]
                if next_row not in seen:
                    seen.add(next_row)
                    queue.append(next_row)
            else:
                continue
            break
        else:
            return row_to_col


def check_minimum_hall(graph, proof, limit=1_000_000):
    rows = tuple(proof["rows"])
    union = set().union(*(graph[d] for d in rows))
    assert tuple(sorted(union)) == tuple(proof["neighbors"]) and len(union) < len(rows)
    checked = 0
    for k in range(1, len(rows) + 1):
        for other in combinations(sorted(graph), k):
            checked += 1
            if checked > limit:
                raise NodeLimit
            if len(set().union(*(graph[d] for d in other))) < k:
                assert other == rows
                return checked
    raise AssertionError("Hall proof not reproduced")


def check_inverse(domain, inverse, p):
    residues = set(range(p))
    assert len(inverse) == p and set(inverse) == residues
    assert {(d - u) % p for d, u in enumerate(inverse)} == residues
    assert all(inverse[d] in set(values(allowed)) for d, allowed in domain.items())


def packing_check(domain, p, limit=50_000):
    """Independent synthetic-only row branching, with resource pruning."""
    rows = {d: tuple(values(domain[d])) if d in domain else tuple(range(p)) for d in range(p)}
    selected = {}
    nodes = 0

    def visit(remaining, used_u, used_v):
        nonlocal nodes
        nodes += 1
        if nodes > limit:
            raise NodeLimit
        if not remaining:
            return True
        candidates = [
            (d, [(u, (d - u) % p) for u in rows[d]
                 if u not in used_u and (d - u) % p not in used_v])
            for d in remaining
        ]
        d, row = min(candidates, key=lambda x: (len(x[1]), x[0]))
        for u, v in row:
            selected[d] = u
            if visit(remaining - {d}, used_u | {u}, used_v | {v}):
                return True
            selected.pop(d)
        return False

    try:
        if visit(set(range(p)), set(), set()):
            result = [selected[d] for d in range(p)]
            check_inverse(domain, result, p)
            return "SAT", result, nodes
    except NodeLimit:
        return "UNKNOWN", None, limit
    return "UNSAT", None, nodes


def first_empty_event(packet, p, width, trim, selected=None):
    """Find the earliest prefix for which every candidate u is ruled out."""
    histories = {}
    for panel, body in enumerate(packet):
        for i in range(trim, len(body) - 1):
            s, t = body[i:i + 2]
            d = (t + p - s) % p
            if selected is not None and d != selected:
                continue
            history = histories.setdefault(d, [])
            if s in [row[2] for row in history]:
                continue
            history.append((panel, i, s, t))
            if not any(all((u + h[2]) % p < width for h in history) for u in range(p)):
                return d, history
    return None


def physical_edge(physical, edge, names):
    panel, i, s, t = edge
    prev, next_ = physical[panel][i + 1:i + 3]
    assert (prev["value"], next_["value"]) == (s, t)
    return {
        "panel": names[panel], "body_index": i, "from": s, "to": t,
        "from_coordinates": prev["coordinates"], "to_coordinates": next_["coordinates"],
        "from_digits": prev["digits"], "to_digits": next_["digits"],
    }


def check_full_table(theta, packet, schedules, width, p):
    """Build every state-by-letter cell, then encrypt chronologically."""
    assert set(theta) == set(range(p))
    all_letters = range(p)
    movement = [[(s + theta[(b - s) % p]) % p for b in all_letters] for s in range(p)]
    expected = set(range(p))
    assert all(set(row) == expected for row in movement)
    assert all(set(column) == expected for column in zip(*movement))
    inverse = [theta.index(d) for d in range(p)]
    assert len({(d - u) % p for d, u in enumerate(inverse)}) == p
    for seq, letters in zip(packet, schedules):
        assert len(seq) == len(letters) + 1
        replayed = [seq[0]]
        for b in letters:
            assert b in range(width)
            s = replayed[-1]
            t = movement[s][b]
            assert ((s + inverse[(t - s) % p]) % p) == b and s != t
            replayed.append(t)
        assert replayed == seq
    return inverse
