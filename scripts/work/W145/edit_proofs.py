"""Small signed-equation witnesses that restrict the site of a single crib edit."""

from collections import defaultdict


def forest_path(forest, rows, first, last):
    """Return equations (row IDs) oriented from the first name to the last."""
    states = [(first, [])]
    seen = {first}
    while states:
        name, path = states.pop()
        if name == last:
            return path
        for i, j in forest[name]:
            neighbor = rows[j][1]
            if neighbor not in seen:
                states.append((neighbor, [*path, (i, j)]))
                seen.add(neighbor)
    raise AssertionError("the two names were claimed to be connected")


def certificates(rows, p):
    """Return a short list of contradictions and intersect their row supports."""
    names = {name for _, name, _ in rows}
    parent = {name: name for name in names}
    weights = dict.fromkeys(names, 0)
    forest = defaultdict(list)
    anchors = {}
    possible = set(range(len(rows)))
    witnesses = []

    def relation(name):
        link = parent[name]
        if link == name:
            return name, 0
        top, span = relation(link)
        weights[name] = (weights[name] + span) % p
        parent[name] = top
        return top, weights[name]

    def narrow(kind, first, last, conflict):
        path = forest_path(forest, rows, first, last)
        involved = {index for edge in path for index in edge}
        if kind != "rank":
            involved.update(conflict)
        next_possible = possible & involved
        if not witnesses or next_possible != possible:
            witnesses.append({"kind": kind, "endpoints": conflict, "equations": path})
            possible.intersection_update(involved)

    for j, (s, name, t) in enumerate(rows):
        increment = (t - s) % p
        i = anchors.setdefault(increment, j)
        if i == j:
            continue
        old_start, old_name, _ = rows[i]
        root_a, a = relation(old_name)
        root_b, b = relation(name)
        relative = (s - old_start + a - b) % p
        if root_a == root_b:
            if relative:
                narrow("increment", old_name, name, (i, j))
                if not possible:
                    return witnesses, []
        else:
            parent[root_b] = root_a
            weights[root_b] = relative
            forest[old_name].append((i, j))
            forest[name].append((j, i))

    letter_slots = {}
    for name in sorted(names):
        root, offset = relation(name)
        old_name = letter_slots.setdefault((root, offset), name)
        if old_name != name:
            narrow("rank", old_name, name, (old_name, name))
            if not possible:
                return witnesses, []

    slots = {"difference": {}, "reduced": {}}
    for j in anchors.values():
        s, name, t = rows[j]
        root, offset = relation(name)
        for kind, value in (("difference", (offset - s) % p), ("reduced", (t - offset) % p)):
            i = slots[kind].setdefault((root, value), j)
            if i != j:
                narrow(kind, rows[i][1], name, (i, j))
                if not possible:
                    return witnesses, []

    return witnesses, sorted(possible)


def verify_proof(rows, p, proof):
    """Derive a contradiction directly from the stored occurrence pairs."""
    kind = proof["kind"]
    first, last = proof["endpoints"]
    if kind == "rank":
        assert first != last
        origin, goal = first, last
        support = set()
    else:
        left, right = rows[first], rows[last]
        origin, goal = left[1], right[1]
        support = {first, last}
    current = origin
    residue = 0
    for i, j in proof["equations"]:
        a, b = rows[i], rows[j]
        assert a[1] == current and (a[2] - a[0]) % p == (b[2] - b[0]) % p
        residue = (residue + b[0] - a[0]) % p
        current = b[1]
        support.update((i, j))
    assert current == goal
    if kind == "rank":
        assert residue == 0
    elif kind == "increment":
        assert (right[2] - right[0]) % p == (left[2] - left[0]) % p
        assert residue != (right[0] - left[0]) % p
    else:
        assert (right[2] - right[0]) % p != (left[2] - left[0]) % p
        slot = 0 if kind == "difference" else 2
        assert kind in ("difference", "reduced") and residue == (right[slot] - left[slot]) % p
    assert support
    return support
