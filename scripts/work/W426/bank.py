"""Regular bipartite completion with explicit flow, cut and matching witnesses."""

from collections import deque


def allowed_rows(n, loopless):
    return [set(range(n)) - ({u} if loopless else set()) for u in range(n)]


def degree_vectors(rows):
    right = [0] * len(rows)
    for row in rows:
        for v in row:
            right[v] += 1
    return [len(row) for row in rows], right


class Network:
    def __init__(self, size):
        self.adjacency = [[] for _ in range(size)]
        self.target = []
        self.capacity = []

    def arc(self, source, target, capacity):
        edge = len(self.capacity)
        self.adjacency[source].append(edge)
        self.adjacency[target].append(edge + 1)
        self.target.extend((target, source))
        self.capacity.extend((capacity, 0))
        return edge

    def levels(self, source):
        levels = [-1] * len(self.adjacency)
        levels[source] = 0
        queue = deque([source])
        while queue:
            u = queue.popleft()
            for edge in self.adjacency[u]:
                v = self.target[edge]
                if self.capacity[edge] and levels[v] < 0:
                    levels[v] = levels[u] + 1
                    queue.append(v)
        return levels

    def flow(self, source, sink, target):
        total = 0
        while total < target:
            levels = self.levels(source)
            if levels[sink] < 0:
                break
            cursor = [0] * len(levels)

            def send(u, demand):
                if u == sink:
                    return demand
                edges = self.adjacency[u]
                while cursor[u] < len(edges):
                    edge = edges[cursor[u]]
                    v = self.target[edge]
                    if self.capacity[edge] and levels[v] == levels[u] + 1:
                        added = send(v, min(demand, self.capacity[edge]))
                        if added:
                            self.capacity[edge] -= added
                            self.capacity[edge ^ 1] += added
                            return added
                    cursor[u] += 1
                return 0

            while total < target:
                added = send(source, target - total)
                if not added:
                    break
                total += added
        return total


def complete(observed, allowed, k):
    """Return a completed graph or a certificate ruling out this size."""
    n = len(observed)
    for u, row in enumerate(observed):
        forbidden = row - allowed[u]
        if forbidden:
            return None, {"kind": "forbidden", "edge": [u, min(forbidden)], "k": k}
    left, right = degree_vectors(observed)
    for name, degrees in (("left", left), ("right", right)):
        for u, degree in enumerate(degrees):
            if degree > k:
                return None, {"kind": "degree", "side": name, "vertex": u,
                              "degree": degree, "k": k}
    ceiling = len(allowed[0])
    if k > ceiling:
        return None, {"kind": "ceiling", "allowed_degree": ceiling, "k": k}

    deficit = n * k - sum(left)
    if deficit == 0:
        return [row.copy() for row in observed], None

    source, sink = 2 * n, 2 * n + 1
    network = Network(sink + 1)
    missing = [[] for _ in range(n)]
    for u in range(n):
        network.arc(source, u, k - left[u])
        network.arc(n + u, sink, k - right[u])
        for v in sorted(allowed[u] - observed[u]):
            missing[u].append((v, network.arc(u, n + v, 1)))

    added = network.flow(source, sink, deficit)
    if added == deficit:
        completed = [row | {v for v, arc in options if not network.capacity[arc]}
                     for row, options in zip(observed, missing)]
        return completed, None

    levels = network.levels(source)
    source_left = [u for u in range(n) if levels[u] >= 0]
    source_right = [v for v in range(n) if levels[n + v] >= 0]
    return None, {"kind": "cut", "k": k, "source_left": source_left,
                  "source_right": source_right, "capacity": added, "deficit": deficit}


def minimum(observed, allowed):
    """Return the minimum factor and every failed candidate above the floor."""
    left, right = degree_vectors(observed)
    floor = max(*left, *right)
    failures = []
    for k in range(floor, len(allowed[0]) + 1):
        completed, failure = complete(observed, allowed, k)
        if completed is not None:
            return k, completed, failures
        failures.append(failure)
        if failure["kind"] == "forbidden":
            break
    return None, None, failures


def perfect_matching(options):
    """Find a perfect matching of a balanced bipartite graph by augmenting paths."""
    n = len(options)
    row_at = [-1] * n

    def augment(u, seen):
        for v in options[u]:
            if v in seen:
                continue
            seen.add(v)
            if row_at[v] < 0 or augment(row_at[v], seen):
                row_at[v] = u
                return True
        return False

    for u in range(n):
        if not augment(u, set()):
            raise ValueError("graph has no perfect matching")
    image = [-1] * n
    for v, u in enumerate(row_at):
        image[u] = v
    return image


def decompose(regular):
    remaining = [row.copy() for row in regular]
    bank = []
    for _ in range(len(remaining[0])):
        move = perfect_matching([sorted(row) for row in remaining])
        bank.append(move)
        for u, v in enumerate(move):
            remaining[u].remove(v)
    return bank


def extend(regular, bank, allowed, k):
    """Retain the existing rows, appending matchings from the regular complement."""
    complement = [options - used for options, used in zip(allowed, regular)]
    extended = bank.copy()
    while len(extended) < k:
        move = perfect_matching([sorted(row) for row in complement])
        extended.append(move)
        for u, v in enumerate(move):
            complement[u].remove(v)
    return extended
