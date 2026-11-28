"""Project step 1967 schedules onto clock-ordered, shared opening decisions."""
from functools import lru_cache
from itertools import product
from random import Random

from os1967_filter import Census, members


def opening_nodes(glyphs, ends):
    """Order by clock, then the first eligible body at that clock."""
    for clock in range(max(ends)):
        groups = {}
        for body, end in enumerate(ends):
            if clock < end:
                groups.setdefault(tuple(glyphs[body][:clock + 1]), []).append(body)
        yield from ((clock, tuple(bodies)) for bodies in groups.values())


def flags_at_cut(glyphs, nodes, masks, limit):
    """Reveal consecutive decisions through the last selected space, including ordinary cells."""
    flags = [[-1] * len(body) for body in glyphs]
    count = 0
    for clock, bodies in nodes:
        decision = (masks[bodies[0]] >> clock) & 1
        for body in bodies:
            assert (masks[body] >> clock) & 1 == decision
            flags[body][clock] = decision
        count += decision
        if count == limit:
            break
    return flags, count


def depth_of(flags):
    return max((clock + 1 for row in flags for clock, flag in enumerate(row) if flag >= 0),
               default=0)


def flag_masks(flags, depth):
    known = [0] * depth
    space = [0] * depth
    for body, row in enumerate(flags):
        for clock, flag in enumerate(row[:depth]):
            if flag >= 0:
                known[clock] |= 1 << body
                if flag:
                    space[clock] |= 1 << body
    return known, space


def cheapest_extension(census, flags):
    """Find the first ranked complete schedule that agrees with every supplied flag."""
    known, space = flag_masks(flags, census.k)

    @lru_cache(None)
    def best(state):
        clock, bodies = state[1:3]
        choices = []
        for selected, cost, children in census.edges(state):
            if (selected ^ space[clock]) & known[clock] & bodies:
                continue
            sub = tuple(best(child) for child in children)
            if all(item is not None for item in sub):
                choices.append((cost + sum(item[0] for item in sub), selected, sub))
        return min(choices, key=lambda choice: choice[0], default=None)

    root = best(census.roots[0])
    if root is None:
        return None
    masks = [0] * census.bodies

    def visit(state, item):
        cost, selected, sub = item
        clock = state[1]
        for body in members(selected):
            masks[body] |= 1 << clock
        for choice, edge_cost, children in census.edges(state):
            if choice == selected:
                assert cost == edge_cost + sum(child[0] for child in sub)
                for child, child_item in zip(children, sub, strict=True):
                    visit(child, child_item)
                return
        raise AssertionError("missing ranked transition")

    visit(census.roots[0], root)
    best.cache_clear()
    assert census.contains(masks)
    return masks


def matching_count_control(census, nodes, target, reject):
    """Take a prior-scored 1967 schedule with exactly the requested projected space count."""
    eligible = [0] * census.k
    for clock, bodies in nodes:
        eligible[clock] |= sum(1 << body for body in bodies)

    @lru_cache(None)
    def best(state):
        clock = state[1]
        winners = {}
        for selected, cost, children in census.edges(state):
            here = len({census.classes[clock][i] for i in members(selected & eligible[clock])})
            child_winners = [best(child) for child in children]
            for option in product(*(d.items() for d in child_winners)):
                count = here + sum(n for n, _ in option)
                if count > target:
                    continue
                score = cost + sum(val[0] for _, val in option)
                old = winners.get(count)
                if old is None or score < old[0]:
                    winners[count] = (score, selected, tuple((child, val) for child, (_, val)
                                                            in zip(children, option, strict=True)))
        return winners

    masks = [0] * census.bodies

    def visit(state, value):
        _, selected, branches = value
        for body in members(selected):
            masks[body] |= 1 << state[1]
        for child, sub in branches:
            visit(child, sub)

    root = census.roots[0]
    # Forcing a disagreement at one known cell guarantees a wrong matched-count draw.
    # Choose the cheapest of the legal alternatives at the first falsifiable space node.
    for clock, bodies in nodes:
        if reject[bodies[0]][clock] != 1:
            continue
        excluded = 1 << bodies[0]
        original_edges = census.edges

        @lru_cache(None)
        def filtered(state):
            return tuple(edge for edge in original_edges(state)
                         if state[1] != clock or not (edge[0] & excluded))

        census.edges = filtered
        try:
            winner = best(root).get(target)
            if winner is not None:
                visit(root, winner)
        finally:
            census.edges = original_edges
            best.cache_clear()
        if winner is not None:
            assert census.contains(masks)
            return masks
    raise ValueError("No wrong schedule with the required count in this prior")


def rank_oracle():
    """Check projected ranks and ties against literal enumeration on small legal sheets."""
    from wb2008_model import encode

    rng = Random(2017)
    costs = ((0, None), (1, 2), (2, 1), (1, 1), (None, 0))
    schedules_checked = positive = negative = 0
    for _ in range(20):
        move = list(range(11))
        deck = rng.sample(move, len(move))
        plain = [[rng.randrange(4), 4, rng.randrange(4), rng.randrange(4), 4, rng.randrange(4)]
                 for _ in range(3)]
        glyphs = encode(plain, deck, move, [0, 2, 4, 6, 8])
        census = Census(glyphs, costs, lambda: None)
        count = sum(census.coefficients(census.roots))
        schedules = [census.unrank(rank)[1] for rank in range(1, count + 1)]
        assert count
        for index in range(12):
            model = rng.choice(schedules)
            flags = [[-1 if rng.randrange(3) == 0 else (mask >> t) & 1
                      for t in range(census.k)] for mask in model]
            if index % 2:
                flags[0][0] = 1
            expected = next((masks for masks in schedules if all(
                flag < 0 or flag == ((mask >> t) & 1)
                for mask, row in zip(masks, flags, strict=True) for t, flag in enumerate(row)
            )), None)
            assert cheapest_extension(census, flags) == expected
            positive += expected is not None
            negative += expected is None
        schedules_checked += count
        census.clear()
    return dict(accepted_constraints=positive, rejected_constraints=negative,
                enumerated_schedules=schedules_checked, seed=2017)
