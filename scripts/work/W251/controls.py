"""Exhaustive coupled controls and supplied physical placements."""

from collections import Counter
from contextlib import ExitStack
from itertools import combinations, permutations, product
import random

from membership import Formula, Glucose4, Minisat22, Membership, build_formula, replay_cnf
from origins import LiteralOrigins, literal_trace, physical_emit, prior, simultaneous
from blocks import BlockModel

TINY_LENGTHS = (7, 3)
TINY_OPTIONS = ((5, 3), (6, 3))


class ThreeOrbit:
    """Adapt the three-cycle control to the quartet model's minimum-length API."""
    def __init__(self, ticks):
        self.ticks = ticks
        self.sizes = tuple(len({tick % 3 for tick in demand}) for demand in ticks)

    def pair_min(self, labels):
        return exhaustive_width(self.ticks, labels, 3)

    def triple_min(self, labels):
        return exhaustive_width(self.ticks, labels, 3)

    def fits(self, labels, ceiling):
        if len(labels) != 4 or not 1 <= ceiling <= 3:
            raise ValueError("Unexpected three-cycle control query")
        # A three-cycle cannot contain four distinct origins.
        return None


class TinyMembership(Membership):
    def __init__(self, ticks, lengths, library, stack, deadline):
        BlockModel.__init__(self, ticks, lengths)
        self.native = [stack.enter_context(prior.placement.BitOrbit(ticks, 7, library)),
                       ThreeOrbit(ticks)]
        self.deadline = deadline
        self.bad_triples = []


def must_reject(action):
    try:
        action()
    except ValueError:
        return True
    raise ValueError("A corrupted control passed")


def exhaustive_width(ticks, members, period):
    placements = [[{(tick + shift) % period for tick in ticks[label]} for shift in range(period)]
                  for label in members]
    return min(len(set.union(*(options[origin]
                              for options, origin in zip(placements, (0, *tail), strict=True))))
               for tail in permutations(range(1, period), len(members) - 1))


def exhaustive_menu(ticks, lengths):
    widths = []
    for period in lengths:
        widths.append({members: exhaustive_width(ticks, members, period)
                       for arity in range(1, period + 1)
                       for members in combinations(range(len(ticks)), arity)})
    return widths


def exhaustive_members(ticks, lengths, ceilings, widths):
    states = {}
    labels = set(range(len(ticks)))
    for first in combinations(range(len(ticks)), lengths[0]):
        member = (first, tuple(sorted(labels.difference(first))))
        row = []
        for group, (members, period, ceiling) in enumerate(zip(member, lengths, ceilings, strict=True)):
            clock = Counter(residue for label in members for residue in {t % period for t in ticks[label]})
            smallest = 0 if max(clock.values()) > ceiling else next(
                (arity for arity in range(1, period + 1)
                 if any(widths[group][subset] > ceiling for subset in combinations(members, arity))),
                None)
            row.append(smallest)
        states[member] = row
    return states


def choose_fixture():
    for shift, filler in product(range(7), range(7)):
        ticks = [{0, 1}] * 4 + [{shift, (shift + 1) % 7}, {filler}, {3}, {4}, {5}, {6}]
        widths = exhaustive_menu(ticks, TINY_LENGTHS)
        states = exhaustive_members(ticks, TINY_LENGTHS, TINY_OPTIONS[0], widths)
        fixture = next((groups for groups, arities in states.items() if arities == [5, None]), None)
        if fixture is not None:
            return ticks, widths, fixture, [shift, filler]
    raise ValueError("Frozen fixture menu lacks a clock-legal quartet-pass/five-fail case")


def encoded_members(ticks, lengths, ceilings, states, literal, native, deadline):
    with ExitStack() as stack:
        model = TinyMembership(ticks, lengths, native, stack, deadline)
        model.complete_triples(ceilings)
        # The three-cycle has no four-member placement to test.
        model.complete_quartets(ceilings)
        keys = model.initial_rows(ceilings)
        formula = build_formula(model, keys, ceilings)
        engines = [stack.enter_context(LiteralOrigins(literal, ticks, period, ceiling))
                   for period, ceiling in zip(lengths, ceilings, strict=True)]
        valid_quartets = valid_fives = valid_global = 0
        membership_five_rows = []
        covers = {}
        for groups, statuses in states.items():
            prior.guard(deadline)
            quartet = all(bad is None or bad > 4 for bad in statuses)
            valid_quartets += quartet
            valid_fives += all(bad is None or bad > 5 for bad in statuses)
            valid_global += all(bad is None for bad in statuses)
            if quartet:
                for group, members in enumerate(groups):
                    for subset in combinations(members, 5):
                        if not engines[group].fits(subset):
                            key = (group, subset)
                            if key not in covers:
                                covers[key] = engines[group].cover(subset)
                                membership_five_rows.append(("quint", group, *subset))
        with Minisat22(bootstrap_with=formula.clauses) as solver:
            for groups, statuses in states.items():
                assumptions = [group * len(ticks) + label + 1
                               for group, members in enumerate(groups) for label in members]
                if solver.solve(assumptions=assumptions) != all(
                        bad is None or bad > 4 for bad in statuses):
                    raise ValueError("Tiny quartet projection disagrees with exhaustive membership enumeration")
            seed_size = len(formula.clauses)
            for row in membership_five_rows:
                formula.append_row(model.coefficients(row, ceilings))
            solver.append_formula(formula.clauses[seed_size:])
            for groups, statuses in states.items():
                assumptions = [group * len(ticks) + label + 1
                               for group, members in enumerate(groups) for label in members]
                if solver.solve(assumptions=assumptions) != all(
                        bad is None or bad > 5 for bad in statuses):
                    raise ValueError("Tiny five-label projection disagrees with exhaustive enumeration")
        for (group, subset), proof in covers.items():
            mutated = {**proof, "tuples": proof["tuples"] - 1}
            must_reject(lambda: engines[group].check_cover(subset, mutated))
    return {"ceilings": ceilings, "memberships": len(states), "quartet": valid_quartets,
            "five_label": valid_fives, "simultaneous": valid_global, "certified_cuts": len(covers)}


def supplied_placement(case, support_search, alternate, deadline):
    rng = random.Random(f"W251|placement|{case}")
    labels = list(range(10))
    rng.shuffle(labels)
    cycles = [labels[:7], labels[7:]]
    supports = [set(rng.sample(range(7), 6)), set(range(3))]
    trace = []
    for panel in range(3):
        labels_in_panel = []
        for tick in range(21 + case + panel):
            permitted = [label for cycle, allowed in zip(cycles, supports, strict=True)
                         for origin, label in enumerate(cycle) if (origin + tick) % len(cycle) in allowed]
            labels_in_panel.append(rng.choice(permitted))
        trace.append(labels_in_panel)
    ciphertext, use = physical_emit(cycles, trace, 10, (6, 3))
    ticks, decoded = literal_trace(ciphertext, 10, 11)
    if decoded != trace:
        raise ValueError("Supplied encrypted fixture changed its demanded labels")
    _, replay_counts = physical_emit(cycles, decoded, 10, (6, 3), ciphertext)
    if use != replay_counts:
        raise ValueError("Supplied fixture changed its read-site union")
    must_reject(lambda: physical_emit(cycles, decoded, 10, (use[0] - 1, use[1]), ciphertext))

    checks = []
    for cycle, used in zip(cycles, use, strict=True):
        chosen = tuple(sorted(cycle))
        series = [ticks[label] for label in chosen]
        minimum = exhaustive_width(ticks, chosen, len(cycle))
        if minimum > used or minimum < 1:
            raise ValueError("Brute-force control disagrees with supplied placement")
        for cap in (minimum - 1, minimum):
            a = simultaneous.exhaustive_supports(support_search, series, cap, min(5, prior.guard(deadline)))
            b = alternate(series, cap, min(5, prior.guard(deadline)))
            expected = "WITNESS" if cap == minimum else "EXHAUSTED"
            if a["status"] != expected or b["status"] != expected:
                raise ValueError("Support engines disagree with the exhaustive origin oracle")
        checks.append(minimum)
    return {"case": case, "events": sum(map(len, trace)), "supplied_sites": use,
            "exhaustive_minima": checks, "underbudget_mutation_rejected": True}


def qualify(literal, native, support_search, alternate, deadline):
    cardinalities = 0
    for count in range(1, 8):
        for cap in range(0, count + 1):
            for sign in (-1, 1):
                formula = Formula(count)
                formula.at_most([sign * x for x in range(1, count + 1)], cap)
                with Minisat22(bootstrap_with=formula.clauses) as solver:
                    for assignment in product((-1, 1), repeat=count):
                        query = [value * index for index, value in enumerate(assignment, 1)]
                        if solver.solve(assumptions=query) != (assignment.count(sign) <= cap):
                            raise ValueError("Sequential cardinality encoding disagrees with literal counts")
                        cardinalities += 1

    clauses = [[1, 2], [1, -2], [-1, 2], [-1, -2]]
    with Glucose4(bootstrap_with=clauses, with_proof=True) as solver:
        if solver.solve() is not False:
            raise ValueError("Tiny contradictory formula unexpectedly has a model")
        proof = solver.get_proof()
    closure = replay_cnf(clauses, proof, 2, deadline)
    closure["corruption_rejected"] = must_reject(lambda: replay_cnf(clauses, ["0"], 2, deadline))

    ticks, widths, member, menu_entry = choose_fixture()
    coupled = []
    cases = [("fixture", ticks, widths)]
    for index in range(4):
        rng = random.Random(f"W251|tiny|{index}")
        values = [set(rng.sample(range(7), rng.randint(1, 3))) for _ in range(10)]
        cases.append((index, values, exhaustive_menu(values, TINY_LENGTHS)))
    for name, ticks, widths in cases:
        for ceilings in TINY_OPTIONS:
            states = exhaustive_members(ticks, TINY_LENGTHS, ceilings, widths)
            row = encoded_members(ticks, TINY_LENGTHS, ceilings, states, literal, native, deadline)
            coupled.append({"case": name, **row})
    supplied = [supplied_placement(case, support_search, alternate, deadline) for case in range(4)]
    return {"cardinality_assignments": cardinalities, "closure": closure, "fixture_menu_entry": menu_entry,
            "quartet_pass_five_fail_members": member, "coupled": coupled, "supplied": supplied}
