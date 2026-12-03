"""Exact same-reader implication at a specified finite permutation degree."""

from collections import Counter
from time import perf_counter


class SearchLimit(Exception):
    """The search did not exhaust its declared node or clock budget."""


class Budget:
    def __init__(self, nodes, deadline):
        self.nodes = 0
        self.limit = nodes
        self.deadline = deadline

    def charge(self):
        if self.nodes >= self.limit or (self.nodes % 128 == 0 and perf_counter() >= self.deadline):
            raise SearchLimit
        self.nodes += 1


def complete_key(tables):
    actions = []
    for label in range(4):
        destinations = tables[label][:]
        available = iter(i for i, back in enumerate(tables[~label]) if back == -1)
        actions.append(tuple(next(available) if slot == -1 else slot for slot in destinations))
    return tuple(actions)


def paths_from_constraints(positive, negative):
    """Make a graph whose vertices are forced prefix-identification classes."""
    index = {(): 0}
    edges = set()
    for word in (*positive, *negative):
        left = 0
        for offset, label in enumerate(word, 1):
            right = index.setdefault(word[:offset], len(index))
            edges.add((left, label, right))
            edges.add((right, ~label, left))
            left = right

    classes = list(range(len(index)))

    def identify(old, new):
        keep, discard = sorted((old, new))
        for vertex, color in enumerate(classes):
            if color == discard:
                classes[vertex] = keep

    for word in positive:
        identify(0, classes[index[word]])

    while True:
        transition = {}
        conflict = None
        for left, label, right in edges:
            target = classes[right]
            previous = transition.setdefault((classes[left], label), target)
            if previous != target:
                conflict = previous, target
                break
        if conflict is None:
            break
        identify(*conflict)

    states = {vertex: i for i, vertex in enumerate(sorted(set(classes)))}
    blocked = {states[classes[index[word]]] for word in negative}
    neighbors = [[] for _ in states]
    for (left, label), right in sorted(transition.items()):
        neighbors[states[left]].append((label, states[right]))
    return neighbors, blocked


def graph_quotient(positive, negative, degree, budget):
    """Embed the forced graph in a permutation table, allowing vertex collisions."""
    neighbors, blocked = paths_from_constraints(positive, negative)
    budget.charge()
    if 0 in blocked:
        return None

    images = [-1] * len(neighbors)
    tables = [[-1] * degree for _ in range(8)]
    filled = [0] * 8

    def install(vertex, site):
        changes = []
        consistent = True
        images[vertex] = site
        for label, other_vertex in neighbors[vertex]:
            other = images[other_vertex]
            if other < 0:
                continue
            forward = tables[label][site]
            backward = tables[~label][other]
            if forward == other and backward == site:
                continue
            if forward != -1 or backward != -1:
                consistent = False
                break
            tables[label][site] = other
            tables[~label][other] = site
            filled[label] |= 1 << site
            filled[~label] |= 1 << other
            changes.append((label, site, other))
        return changes, consistent

    def uninstall(vertex, changes):
        for label, site, other in reversed(changes):
            tables[label][site] = tables[~label][other] = -1
            filled[label] ^= 1 << site
            filled[~label] ^= 1 << other
        images[vertex] = -1

    def search(remaining, used):
        budget.charge()
        if not remaining:
            return complete_key(tables)

        # Remaining labels are symmetric until an edge first reaches a new site.
        available = (1 << min(used + 1, degree)) - 1
        best = None
        vertex = None
        domain = 0
        for candidate in remaining:
            possible = available & ~1 if candidate in blocked else available
            resolved = 0
            for label, end in neighbors[candidate]:
                if images[end] < 0:
                    continue
                resolved += 1
                source_image = tables[~label][images[end]]
                if source_image < 0:
                    possible &= ~filled[label]
                else:
                    possible &= 1 << source_image
            if not resolved:
                continue
            if not possible:
                return None
            priority = (bin(possible).count("1"), -resolved, -len(neighbors[candidate]), candidate)
            if best is None or priority < best:
                best = priority
                vertex = candidate
                domain = possible
        assert vertex is not None, "every nonempty remainder has an edge to the connected assigned set"

        others = [candidate for candidate in remaining if candidate != vertex]
        while domain:
            choice = domain & -domain
            domain ^= choice
            site = choice.bit_length() - 1
            changes, consistent = install(vertex, site)
            if consistent:
                result = search(others, max(used, site + 1))
                if result is not None:
                    return result
            uninstall(vertex, changes)
        return None

    _, consistent = install(0, 0)
    assert consistent
    return search(list(range(1, len(neighbors))), 1)


def trace_search(positive, negative, degree, budget):
    """Independent enumeration using only direct word traces."""
    facts = tuple((word, True) for word in positive) + tuple((word, False) for word in negative)
    tables = [[-1] * degree for _ in range(8)]

    def search(used):
        budget.charge()
        pending = Counter()
        requirements = {}
        allowed = (1 << min(used + 1, degree)) - 1
        for word, must_return in facts:
            site = 0
            for offset, label in enumerate(word, 1):
                destination = tables[label][site]
                if destination < 0:
                    edge = label, site
                    pending[edge] += 1
                    if offset == len(word):
                        requirement = 1 if must_return else allowed & ~1
                        requirements[edge] = requirements.get(edge, allowed) & requirement
                    break
                site = destination
            else:
                if (site == 0) != must_return:
                    return None
        if not pending:
            return complete_key(tables)

        best = None
        selected = None
        possible = None
        for label, site in pending:
            choices = [target for target in range(min(used + 1, degree))
                       if tables[~label][target] < 0
                       and requirements.get((label, site), allowed) & (1 << target)]
            if not choices:
                return None
            priority = (len(choices), -pending[(label, site)], label, site)
            if best is None or priority < best:
                best = priority
                selected = label, site
                possible = choices

        label, site = selected
        for target in possible:
            tables[label][site] = target
            tables[~label][target] = site
            result = search(max(used, target + 1))
            if result is not None:
                return result
            tables[label][site] = tables[~label][target] = -1
        return None

    return search(1)


def solve(method, positive, negative, degree, nodes, deadline):
    budget = Budget(nodes, deadline)
    try:
        witness = method(positive, negative, degree, budget)
    except SearchLimit:
        return "UNKNOWN", None, budget.nodes
    if witness is None:
        return "UNSAT", None, budget.nodes
    return "SAT", witness, budget.nodes
