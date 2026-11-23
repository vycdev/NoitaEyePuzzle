"""Canonicalize legal pull rows while preserving every supplied read."""

from functools import lru_cache
from itertools import chain, combinations

from pc1675_profile import footprints, observation_bounds
from sc1409_replay_sat import FALSE, TRUE, members

PATTERNS = {
    3: ((1, 2, 0), (2, 0, 1)),
    4: ((1, 0, 3, 2), (2, 3, 0, 1), (3, 2, 1, 0)),
}


def legal_domains(n, readers, letter, domains):
    """Convert stock old-slot domains to unadvanced legal pull values."""
    full = (1 << n) - 1
    bank = set(readers)
    source = (readers[letter] - 1) % n
    masks = []
    for site, domain in enumerate(domains):
        mask = (domain >> 1) | ((domain & 1) << (n - 1))
        if letter == 0:
            mask &= 1 << site
        if site in bank:
            mask &= full ^ (1 << source)
        masks.append(mask)
    return tuple(masks)


def row_options(masks):
    """Generate exactly the permitted identity, triangles and double swaps."""
    n = len(masks)
    if not all(masks):
        return
    diagonal = [1 << x for x in range(n)]
    required = tuple(i for i, m in enumerate(masks) if not (m & diagonal[i]))
    if not required:
        yield ()
    # A prescribed nonidentity arc requires both its endpoints to move.
    required = tuple(sorted(set(required) | {next(members(masks[i])) for i in required
                                             if masks[i].bit_count() == 1}))
    if any(masks[i] == diagonal[i] for i in required):
        return
    extra = [i for i, m in enumerate(masks) if m != diagonal[i] and i not in required]
    for width, orders in PATTERNS.items():
        missing = width - len(required)
        if not 0 <= missing <= len(extra):
            continue
        for tail in combinations(extra, missing):
            sites = tuple(sorted(required + tail))
            for order in orders:
                selected = tuple(sites[i] for i in order)
                if all(masks[i] & diagonal[j] for i, j in zip(sites, selected, strict=True)):
                    yield tuple(zip(sites, selected, strict=True))


def dense(n, changes):
    row = list(range(n))
    for site, old in changes:
        row[site] = old
    return row


def priority(site, old):
    return old + 1 if site != old else 0


def either(formula, literals):
    """A literal equivalent to the disjunction, with constant folding."""
    terms = list(dict.fromkeys(literals))
    values = set(terms)
    if TRUE in values or any(-term in values for term in terms):
        return TRUE
    terms = [lit for lit in terms if lit != FALSE]
    if not terms:
        return FALSE
    if len(terms) == 1:
        return terms[0]
    result = formula.fresh()
    formula.add(-result, *terms)
    for lit in terms:
        formula.add(result, -lit)
    return result


def both(formula, *literals):
    return -either(formula, (-lit for lit in literals))


def observed_literals(pool, x, visits, root):
    """A destination is observed iff its glyph occurs in a future read."""
    low, high = observation_bounds(pool.case, root, visits)
    live = []
    for site in range(pool.n):
        bit = 1 << site
        if low & bit:
            live.append(TRUE)
        elif not high & bit:
            live.append(FALSE)
        else:
            tests = []
            for edge, index, glyphs, _known in visits:
                deck = pool.decks[edge]
                domain = root["root_domains"][(pool.a + index) * pool.n + site]
                yes, no = domain & glyphs, domain & ~glyphs
                target = yes if yes.bit_count() <= no.bit_count() else no
                sign = 1 if target == yes else -1
                if deck.permutation is not None:
                    choices = deck.permutation.forward[deck.slots[site]]
                    tests.append(sign * either(pool.formula, (choices.get(g, FALSE) for g in members(target))))
                    continue
                bits = deck.bits(site)
                matches = (both(pool.formula, *(bit if glyph & (1 << offset) else -bit
                                                for offset, bit in enumerate(bits)))
                           for glyph in members(target))
                tests.append(sign * either(pool.formula, matches))
            live.append(either(pool.formula, tests))
    return live


def row_diagram(n, options, guard):
    """Build a reduced ordered diagram of the legal rows from sparse options."""
    nodes, ids = [], {}
    calls = 0

    def node(site, edges):
        key = (site, edges)
        if key not in ids:
            ids[key] = len(nodes)
            nodes.append(key)
        return ids[key]

    def build(site, rows):
        nonlocal calls
        calls += 1
        if calls % 4096 == 0:
            guard()
        if site == n:
            assert rows == [()]
            return -1
        if len(rows) == 1:
            row = dict(rows[0])
            child = -1
            for i in reversed(range(site, n)):
                child = node(i, ((row.get(i, i), child),))
            return child
        branches = {}
        for tail in rows:
            if tail and tail[0][0] == site:
                branches.setdefault(tail[0][1], []).append(tail[1:])
            else:
                branches.setdefault(site, []).append(tail)
        edges = tuple((value, build(site + 1, branches[value]))
                      for value in sorted(branches, key=lambda value: priority(site, value)))
        return node(site, edges)

    top = build(0, options)
    return top, nodes


def canonical_row(pool, x, live, masks, guard):
    """Keep the first legal row matching all observed pull entries."""
    n, f = pool.n, pool.formula
    arc = [{(old - 1) % n: lit for old, lit in choices.items()}
           for choices in pool.moves[x].inverse]
    if all(lit == FALSE for lit in live):
        # For an unused row every legal completion is in the same class.
        # Identity comes first when legal; otherwise compare the legal rows.
        options = row_options(masks)
        chosen = next(options, None)
        if chosen is None:
            f.add()
            return dict(kind="no_legal_row")
        if chosen:
            order = lambda row: tuple(priority(i, value) for i, value in enumerate(dense(n, row)))
            chosen = min(chain((chosen,), options), key=order)
        for i, value in enumerate(dense(n, chosen)):
            f.add(arc[i][value])
        return dict(kind="unused")
    if all(lit == TRUE for lit in live):
        return dict(kind="fully_observed")

    options = []
    for index, row in enumerate(row_options(masks)):
        if index % 4096 == 0:
            guard()
        options.append(row)
    if not options:
        f.add()
        return dict(kind="no_legal_row")
    top, nodes = row_diagram(n, options, guard)
    feasible = {-1: TRUE}
    branches = []
    compatible = {}

    def matches(site, value):
        if (site, value) not in compatible:
            compatible[site, value] = either(f, (-live[site], arc[site][value]))
        return compatible[site, value]

    for index, (site, edges) in enumerate(nodes):
        if index % 4096 == 0:
            guard()
        terms = [both(f, matches(site, val), feasible[child]) for val, child in edges]
        branches.append(terms)
        feasible[index] = either(f, terms)

    # A path is active only when selected by the original one-hot row. Share
    # activations at merged nodes. When the site is observed, at most one
    # branch can match and the priority implication is redundant.
    active = {top: TRUE}
    for index in reversed(range(len(nodes))):
        if index % 4096 == 0:
            guard()
        site, edges = nodes[index]
        seen = FALSE
        for (value, child), possible in zip(edges, branches[index], strict=True):
            raw = arc[site][value]
            if live[site] != TRUE:
                f.add(-active[index], -raw, -seen)
                seen = either(f, (seen, possible))
            if child >= 0:
                if child not in active:
                    active[child] = f.fresh()
                if len(edges) == 1:
                    f.add(-active[index], active[child])
                else:
                    f.add(-active[index], -raw, active[child])
    return dict(kind="diagram", options=len(options), nodes=len(nodes),
                guaranteed=live.count(TRUE), impossible=live.count(FALSE))


def add_classes(pool, root, guard=lambda: None):
    if pool.names is None:
        return []
    visits = footprints(pool.case)
    result = []
    with pool.formula.section("prefix_classes"):
        for x, cells in enumerate(visits):
            guard()
            if all(len(choices) == 1 for choices in pool.moves[x].inverse):
                result.append(dict(letter=x, kind="fixed_row"))
                continue
            n = pool.n
            masks = legal_domains(n, pool.readers, x, root["root_domains"][x*n:(x+1)*n])
            live = observed_literals(pool, x, cells, root)
            result.append(dict(letter=x, **canonical_row(pool, x, live, masks, guard)))
    return result
