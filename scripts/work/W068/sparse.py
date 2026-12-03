"""Locate the first certified width-five escape with a sparse double tick."""

from itertools import product
import json
import random
import time

from periodic import largest_boundary, search
from replay import absolute_clusters
from screen import SEED, read_input, save, utc

CAP_SECONDS = 120


def options(body, period):
    tails = [0] * period
    heads = [0] * period
    for clock, (a, b) in enumerate(zip(body, body[1:])):
        phase = period - 1 - (clock % period)
        tails[phase] |= 1 << a
        heads[phase] |= 1 << b
    return tuple(zip(tails, heads))


def support_search(bodies, period, alphabet, cap_seconds):
    """Monotone branch-and-bound on the number of labels in both roles."""
    deadline = time.perf_counter() + cap_seconds
    body_order = sorted(range(len(bodies)), key=lambda index: -len(bodies[index]))
    supports = [options(bodies[index], period) for index in body_order]
    visited = 0
    monotonic_rejects = 0
    expired = False

    def visit(phases, tails, heads):
        nonlocal visited, monotonic_rejects, expired
        visited += 1
        if visited % 1024 == 1 and time.perf_counter() >= deadline:
            expired = True
        if expired:
            return None
        if bin(tails & heads).count("1") > alphabet:
            monotonic_rejects += period ** (len(bodies) - len(phases))
            return None
        if len(phases) == len(bodies):
            return phases
        ordered = sorted(enumerate(supports[len(phases)]),
                         key=lambda item: bin((tails | item[1][0]) & (heads | item[1][1])).count("1"))
        for phase, (more_tails, more_heads) in ordered:
            result = visit(phases + (phase,), tails | more_tails, heads | more_heads)
            if result is not None or expired:
                return result
        return None

    answer = visit((), 0, 0)
    if answer is not None:
        phases = [0] * len(bodies)
        for index, phase in zip(body_order, answer):
            phases[index] = phase
    else:
        phases = None
        if not expired:
            assert monotonic_rejects == period ** len(bodies)
    return {"phases": phases, "visited_prefixes": visited, "capped": expired,
            "sufficient_condition_rejects": monotonic_rejects}


def physical_roles(bodies, period, phases):
    before, after = set(), set()
    double_edges = 0
    for body, phase in zip(bodies, phases):
        offset = (period - 1 - phase) % period
        for position in range(offset, len(body) - 1, period):
            before.add(body[position])
            after.add(body[position + 1])
            double_edges += 1
    return before, after, double_edges


def check_constructed_book(labels, before, after, alphabet):
    """Generate and validate the construction on synthetic label sets only."""
    pools = {}
    for incoming, outgoing in product((False, True), repeat=2):
        left = (0,) if incoming else range(1, alphabet)
        right = (0,) if outgoing else range(1, alphabet)
        pools[incoming, outgoing] = iter(product(left, range(alphabet), right))
    book = {label: (0, *next(pools[label in after, label in before]), 0) for label in labels}
    assert len(set(book.values())) == len(labels)
    for a, b in product(labels, repeat=2):
        assert book[a][-1:] == book[b][:1]
        if a in before and b in after:
            assert book[a][-2:] == book[b][:2]


def controls():
    rng = random.Random(SEED + 8)
    replayed = 0
    positives = 0
    for _ in range(48):
        k, period = rng.randrange(3, 6), rng.randrange(2, 6)
        labels = tuple(range(rng.randrange(k, k * (k - 1) + 1)))
        bodies = [tuple(rng.choice(labels) for _ in range(rng.randrange(4, 17))) for _ in range(3)]
        result = support_search(bodies, period, k, float("inf"))
        exact = False
        for phase in product(range(period), repeat=len(bodies)):
            a, b, _ = physical_roles(bodies, period, phase)
            if len(a & b) <= k:
                exact = True
                check_constructed_book(labels, a, b, k)
            replayed += 1
        assert (result["phases"] is not None) == exact
        positives += exact
    return {"seed": SEED + 8, "tiny_packets": 48, "literal_phase_tuples": replayed, "positive_packets": positives}


def main():
    start = utc()
    clock = time.perf_counter()
    control_report = controls()
    print(json.dumps(control_report), flush=True)
    numeric, physical = read_input()
    trials = []
    for period in range(7, 13):
        s = time.perf_counter()
        report = support_search(numeric, period, 30, CAP_SECONDS)
        report["period"] = period
        report["phase_menu"] = period ** len(numeric)
        report["support_seconds"] = time.perf_counter() - s
        schedule = (1,) * (period - 1) + (2,)
        if report["phases"] is not None:
            phases = report["phases"]
            before, after, edges = physical_roles(physical, period, phases)
            one = 0
            two = 0
            for body, phase in zip(numeric, phases):
                tails, heads = options(body, period)[phase]
                one |= tails
                two |= heads
            assert before == {label for label in range(83) if one & (1 << label)}
            assert after == {label for label in range(83) if two & (1 << label)}
            both = len(before & after)
            vector = absolute_clusters(physical, tuple(range(83)), 5, schedule, phases)
            assert both <= 30 and largest_boundary(vector, 5) <= 30
            report["certificate"] = {"double_edges": edges, "tail_labels": len(before), "head_labels": len(after),
                                     "both_roles": both, "neither_role": 83 - len(before | after),
                                     "largest_forced_boundary": largest_boundary(vector, 5)}
        else:
            report["necessary_condition"] = search(numeric, physical, tuple(range(83)), schedule, 30, CAP_SECONDS)
        trials.append(report)
        print(json.dumps(report, sort_keys=True), flush=True)
        if report["phases"] is not None:
            break
    save("sparse.json", {"start_utc": start, "end_utc": utc(), "wall_seconds": time.perf_counter() - clock,
                         "cap_seconds_per_arm": CAP_SECONDS, "controls": control_report, "trials": trials})


if __name__ == "__main__":
    main()
