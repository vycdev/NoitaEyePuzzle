"""Self-contained check of the W831 free-start certificate, Python 3.

Requires only the public trigrams CSV. Windows use raw c including c0.
No bar, common prefix, earlier timing or particular initial deck assumed.
"""
import csv
import itertools

P = 2147483647
LEFT, RIGHT = 64, 96
COPIES = (("west1", 64, "east2", 74, 19),
          ("east3", 67, "east5", 77, 20),
          ("west4", 72, "east5", 70, 21))


def read_panels():
    labels = {}
    with open("data/derived/trigrams.csv", newline="") as stream:
        for row in csv.DictReader(stream):
            x = int(row["digits_base5"], 5)
            assert x == int(row["value"]) and 0 <= x < 83
            labels[row["message"], int(row["index"])] = x
    assert len(labels) == 1036
    return labels


def shuffles(stop, frame, inverse):
    # Q starts from identity every clock, including clocks on which no
    # block starts. Index the permutation and raw states by raw position.
    undo = {}
    ends = {}
    state = 234899046 * pow(16807, stop, P) % P
    for c in range(frame, RIGHT + 1):
        q = list(range(83))
        states = []
        for i in range(82, 0, -1):
            state = (state * 16807) % P
            states.append(state)
            r, rem = divmod(i * state, P)
            j = r + int(2 * rem > P)
            q[i], q[j] = q[j], q[i]
        ends[c] = states[0], states[-1]
        undo[c] = q if inverse else [q.index(i) for i in range(83)]
    return undo, ends


def projections(labels, undo):
    # An equal slot at both ends of an even-offset copy induces one
    # bijection. Every pair of columns must agree on equality. Check a
    # comparison when its earliest covering start has been assigned.
    tests = {c: [] for c in range(LEFT, RIGHT + 1)}
    for p, a, q, b, n in COPIES:
        assert (a - b) % 2 == 0
        for i, j in itertools.combinations(range(n), 2):
            tests[min(a, b) + i].append(((p, a + i), (p, a + j),
                                         (q, b + i), (q, b + j)))
    active = {}

    def card(location):
        return undo[active[location[1]]][labels[location]]

    def visit(s, end):
        # Extend right-to-left. Assign the last observed fragment first.
        for c in range(end - 1, max(s, LEFT) - 1, -1):
            active[c] = s
            for u, v, w, x in tests[c]:
                if (card(u) == card(v)) != (card(w) == card(x)):
                    return
        if s <= LEFT:
            yield sorted({active[c] for c in range(LEFT, RIGHT + 1)})
        else:
            for length in range(2, 17):
                yield from visit(s - length, s)

    for final in range(RIGHT - 15, RIGHT + 1):
        yield from visit(final, RIGHT + 1)


def conflict(starts, ends, j, rounded, q):
    def index(s):
        x = ends[s][j]
        return ((q - 1) * x + P // 2) // P if rounded else q * x // P

    table = {}
    for u, v in zip(starts, starts[1:]):
        if table.setdefault(index(u), v - u) != v - u:
            return "interior"
    final = starts[-1]
    if final + table.get(index(final), 16) <= RIGHT:
        return "exit"
    return None


def verify():
    labels = read_panels()
    sizes = []
    interior = exits = 0
    for stop, frame, inverse in itertools.product((9, 82, 83), (1, 3), (0, 1)):
        undo, ends = shuffles(stop, frame, inverse)
        paths = list(projections(labels, undo))
        sizes.append(len(paths))
        assert len(paths) == len(set(map(tuple, paths)))
        for starts in paths:
            for rule in itertools.product((0, 1), (False, True), (4, 5, 6)):
                reason = conflict(starts, ends, *rule)
                assert reason, (stop, frame, inverse, rule)
                interior += reason == "interior"
                exits += reason == "exit"
    assert sizes == [117, 16, 10, 24, 0, 6, 0, 0, 0, 316, 64, 2]
    assert interior + exits == 12 * sum(sizes)
    return dict(projections=sizes, interior=interior, exit=exits, passes=0)


if __name__ == "__main__":
    print(verify())
