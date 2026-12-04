"""Follow-up C. Exact fixed-key feasibility under both protected Euler locks."""

import itertools
import math
import time
from collections import Counter, defaultdict

from check import replay, verify_census, verify_plant
from clock import (
    BULK, OUT, controls, frame, frame_audit, gear, gear_audit, make_plant, rng_for,
    sampling, search, solve_ticket,
)
from geometry import schedule

BODY_SECONDS = 8
BODY_STATES = 200_000
DISTANCE = (frame.MUTABLE["euler48tail12"] + 3) // 4
REPORT = OUT / "tight_euler.json"
OFFERS = BULK / "tight_euler_solved.json"


class SearchCap(Exception):
    pass


def rank_options(original, allowed):
    options = [frozenset(ranks) for ranks in allowed]
    assert all(value in ranks for value, ranks in zip(original, options))
    options[0] = frozenset((original[0],))
    options[-1] = frozenset((original[-1],))
    return options


def relaxed_upper(original, options):
    """Longest position-legal walk when edge multiplicities may be reused."""
    outgoing = defaultdict(set)
    for left, right in zip(original, original[1:]):
        outgoing[left].add(right)
    upper = [None] * len(original)
    upper[-1] = {original[-1]: 0}
    for t in range(len(original) - 2, -1, -1):
        next_costs = upper[t + 1]
        scores = {}
        for here in options[t]:
            successors = outgoing[here] & next_costs.keys()
            if successors:
                scores[here] = max(next_costs[rank] + (rank != original[t + 1])
                                   for rank in successors)
        upper[t] = scores
    return upper


def mixed_radix(original, options, upper, state_cap=BODY_STATES, seconds=BODY_SECONDS):
    started = time.process_time()
    counts = Counter(zip(original, original[1:]))
    outgoing = defaultdict(list)
    field = 1
    all_edges = 0
    due_at = [0] * len(original)
    for (left, right), count in sorted(counts.items()):
        span = count.bit_length()
        field_mask = ((1 << span) - 1) * field
        outgoing[left].append((right, field, field_mask))
        all_edges += count * field
        last = max(t for t in range(1, len(original))
                   if left in options[t - 1] and right in options[t])
        due_at[last] |= field_mask
        field <<= span
    expired = list(itertools.accumulate(due_at, int.__or__))
    memo = {}
    trail = [original[0]]
    visits = 0
    best, witness = 0, tuple(original)

    def visit(t, remaining, changed):
        nonlocal visits, best, witness
        if t == len(original) - 1:
            if remaining:
                return 0, -1, ()
            if changed > best:
                best, witness = changed, tuple(trail)
            return 1, 0, ()
        here = trail[-1]
        state = (here, remaining)
        if state in memo:
            count, optimum, continuation = memo[state]
            if count and changed + optimum > best:
                best, witness = changed + optimum, (*trail, *continuation)
            return memo[state]
        visits += 1
        if visits > state_cap:
            raise SearchCap("state-cap")
        if visits % 128 == 0 and time.process_time() - started >= seconds:
            raise SearchCap("cpu-cap")
        count, optimum, continuation = 0, -1, ()
        if not remaining & expired[t]:
            for right, digit, mask in sorted(outgoing[here],
                                              key=lambda edge: (edge[0] == original[t + 1], edge[0])):
                if not remaining & mask or right not in upper[t + 1]:
                    continue
                moved = right != original[t + 1]
                trail.append(right)
                n, value, suffix = visit(t + 1, remaining - digit, changed + moved)
                trail.pop()
                count += n
                if n and moved + value > optimum:
                    optimum, continuation = moved + value, (right, *suffix)
        memo[state] = count, optimum, continuation
        return memo[state]

    status = "complete"
    count = None
    try:
        count, optimum, suffix = visit(0, all_edges, 0)
        assert count and optimum == best
        witness = (original[0], *suffix)
    except SearchCap as exc:
        status = str(exc)
    return {
        "status": status, "count": count, "max_moved_witness": best, "states": visits,
        "cpu_seconds": time.process_time() - started,
    }, witness


def reverse_layers(original, options, state_cap=BODY_STATES, seconds=BODY_SECONDS):
    began = time.process_time()
    counter = Counter(zip(original, original[1:]))
    edges = tuple(sorted(counter))
    remaining = tuple(counter[edge] for edge in edges)
    incoming = defaultdict(list)
    available = [[] for _ in original]
    for index, (left, right) in enumerate(edges):
        incoming[right].append((left, index))
        first = next((t for t in range(1, len(original))
                      if left in options[t - 1] and right in options[t]), None)
        if first is None:
            return {"status": "complete", "count": 0, "max_moved": -1, "states": 0,
                    "cpu_seconds": time.process_time() - began}, None
        available[first].append(index)
    overdue = [
        tuple(index for indices in available[t + 1:] for index in indices)
        for t in range(len(original))
    ]
    frontier = {(original[-1], remaining): (1, 0, bytes([original[-1]]))}
    visits = 1
    try:
        for t in range(len(original) - 2, -1, -1):
            next_layer = {}
            for (here, current), (count, highest, suffix) in frontier.items():
                for rank, index in incoming[here]:
                    if rank not in options[t] or not current[index]:
                        continue
                    target = current[:index] + (current[index] - 1,) + current[index + 1:]
                    if any(target[i] for i in overdue[t]):
                        continue
                    key = (rank, target)
                    new_best = highest + (rank != original[t])
                    prior = next_layer.get(key)
                    if prior is None:
                        next_layer[key] = count, new_best, bytes([rank]) + suffix
                        visits += 1
                    elif new_best > prior[1]:
                        next_layer[key] = count + prior[0], new_best, bytes([rank]) + suffix
                    else:
                        next_layer[key] = count + prior[0], prior[1], prior[2]
                    if visits > state_cap:
                        raise SearchCap("state-cap")
                if time.process_time() - began >= seconds:
                    raise SearchCap("cpu-cap")
            frontier = next_layer
            if not frontier:
                return {"status": "complete", "count": 0, "max_moved": -1, "states": visits,
                        "cpu_seconds": time.process_time() - began}, None
        assert len(frontier) == 1
        count, maximum, witness = frontier[(original[0], (0,) * len(edges))]
        return {"status": "complete", "count": count, "max_moved": maximum, "states": visits,
                "cpu_seconds": time.process_time() - began}, tuple(witness)
    except SearchCap as exc:
        return {"status": str(exc), "count": None, "max_moved": None, "states": visits,
                "cpu_seconds": time.process_time() - began}, None


def verify_trail(original, options, witness):
    assert witness[0] == original[0] and witness[-1] == original[-1]
    assert len(witness) == len(original)
    assert frame_audit.edge_counts(original) == frame_audit.edge_counts(witness)
    assert frame_audit.no_double(witness) and all(rank in allowed
                                                for rank, allowed in zip(witness, options))
    return sum(a != b for a, b in zip(original, witness))


def inspect_trail(original, allowed):
    options = rank_options(original, allowed)
    relaxed = relaxed_upper(original, options)
    upper = relaxed[0][original[0]]
    forward, f_witness = mixed_radix(original, options, relaxed)
    reverse, r_witness = reverse_layers(original, options)
    lower = verify_trail(original, options, f_witness)
    assert lower == forward["max_moved_witness"] and lower <= upper
    witness = f_witness
    if r_witness is not None:
        reverse_distance = verify_trail(original, options, r_witness)
        assert reverse_distance == reverse["max_moved"] and reverse_distance <= upper
        if reverse_distance > lower:
            lower, witness = reverse_distance, r_witness
    two_exact = forward["status"] == reverse["status"] == "complete"
    if two_exact:
        assert forward["count"] == reverse["count"] and forward["max_moved_witness"] == lower
        upper = lower
    return {
        "lower": lower, "upper": upper, "two_exact": two_exact,
        "forward": forward, "reverse": reverse,
    }, list(witness)


def tiny_oracle():
    rng = rng_for("tight-euler", "tiny")
    runs = 0
    for length in range(1, 9):
        classes = defaultdict(list)
        for word in itertools.product(range(3), repeat=length):
            if frame_audit.no_double(word):
                signature = (word[0], word[-1], tuple(sorted(frame_audit.edge_counts(word).items())))
                classes[signature].append(word)
        for family in classes.values():
            for word in family:
                for choice in range(4):
                    allowed = [set(range(3)) if not choice else
                               {value, *(v for v in range(3) if rng.random() < 0.5)}
                               for value in word]
                    comparable = [trail for trail in family if all(
                        rank in ranks for rank, ranks in zip(trail, allowed))]
                    optimum = max(sum(a != b for a, b in zip(word, peer)) for peer in comparable)
                    report, witness = inspect_trail(word, allowed)
                    assert report["two_exact"] and report["lower"] == report["upper"] == optimum
                    assert report["forward"]["count"] == len(comparable)
                    runs += 1
    return runs


def diagnostic_plants(books):
    dev = gear.read(BULK / "development_cases.json")
    plants = {ticket: case for ticket, case in dev.items() if case["kind"] == "plant"}
    used = {language: [tuple(window) for case in plants.values()
                      if case["language"] == language for window in case["windows"]]
            for language in gear.PALETTES}
    for language, edition in books.items():
        for ordinal in range(1, 5):
            ticket = f"C-{language}-{ordinal}"
            key = sampling.sample_key(rng_for("tight-euler", language, ordinal, "key"))
            try:
                case = make_plant(edition, gear.CALIBRATION, key,
                                  rng_for("tight-euler", language, ordinal, "source"), used[language])
            except sampling.Exhausted as exc:
                case = {"cipher": None, "key": key, "error": str(exc)}
            plants[ticket] = {"language": language, "runes": gear.CALIBRATION, **case}
    return dict(sorted(plants.items()))


def inspect_packet(case, tables, audit_tables, cutoffs):
    language, key = case["language"], case["key"]
    palette = gear.PALETTES[language]
    parent = case["cipher"]
    trial, reports = [], []
    for body in parent:
        shift = schedule(len(body) - 1, key)
        original = body[47:-11]
        allowed = [{(p + shift[i - 1]) % gear.MOD for p in palette}
                   for i in range(47, len(body) - 11)]
        raw_eligible = controls.alternative_exists(original)
        assert raw_eligible == frame_audit.alternate_by_root(original)
        report, witness = inspect_trail(original, allowed)
        reports.append({"raw_eligible": raw_eligible, **report})
        trial.append(body[:47] + witness + body[-11:])
    packet_lower = sum(r["lower"] for r in reports)
    packet_upper = sum(r["upper"] for r in reports)
    assert frame.hamming(parent, trial) == packet_lower
    text = gear_audit.inverse([body[1:] for body in trial], dict.fromkeys(key[1], key[0]))
    assert all(set(body) <= palette for body in text) and replay(text, key) == trial
    assert all(a[:48] == b[:48] and a[-12:] == b[-12:] and
               frame_audit.edge_counts(a) == frame_audit.edge_counts(b)
               for a, b in zip(parent, trial))
    exact_rigid = [name for name, r in zip(gear.BODIES, reports)
                   if r["raw_eligible"] and r["upper"] == 0]
    row = {
        "language": language, "key": key, "lower": packet_lower, "upper": packet_upper,
        "bodies": dict(zip(gear.BODIES, reports)), "raw_eligible": sum(r["raw_eligible"] for r in reports),
        "exact_bodies": sum(r["two_exact"] for r in reports), "forced_rigid_bodies": exact_rigid,
        "verified_trial_sha256": gear.digest(gear.dumps(trial)),
    }
    if all(r["two_exact"] for r in reports):
        row["compatible_trails_joint_movement"] = math.prod(
            r["forward"]["count"] - int(r["raw_eligible"]) for r in reports)
    if exact_rigid:
        row["status"] = "ineligible-under-key"
        return row, None
    if packet_upper < DISTANCE:
        row["status"] = "distance-impossible-under-key"
        return row, None
    if packet_lower < DISTANCE or any(r["raw_eligible"] and r["lower"] == 0 for r in reports):
        row["status"] = "unknown"
        return row, None
    assert frame_audit.check_null(parent, trial, "euler48tail12")["changed"] == packet_lower
    row["status"] = "qualifying-witness"
    result = solve_ticket(trial, tables, cutoffs)
    assert result["status"] == "complete"
    row["census"] = verify_census(trial, result, audit_tables, cutoffs, truth_key=key)
    row["offered"] = result["offer"] is not None
    return row, result


def main():
    began = gear.utc()
    cpu_start = time.process_time()
    tiny = tiny_oracle()
    books = gear_audit.independent_books()
    counts = gear_audit.independent_counts(books)
    tables, audit = search.models(counts), gear_audit.independent_scores(counts)
    cutoffs = gear.read(OUT / "freeze.json")["cutoffs"]
    plants = diagnostic_plants(books)
    used = {language: [] for language in gear.PALETTES}
    reports, solutions = {}, {}
    for ticket, case in plants.items():
        if case["cipher"] is None:
            reports[ticket] = {"status": "source-cap", "error": case["error"], "key": case["key"]}
        else:
            verify_plant(case, books, used)
            report, result = inspect_packet(case, tables, audit, cutoffs)
            reports[ticket] = report
            if result is not None:
                solutions[ticket] = result
        print(ticket, reports[ticket]["status"], reports[ticket].get("lower"),
              reports[ticket].get("upper"), flush=True)
    inputs_hash = gear.write(BULK / "tight_euler_cases.json", plants)
    solutions_hash = gear.write(OFFERS, {"rows": solutions})
    gear.write(REPORT, {
        "started": began, "finished": gear.utc(), "cpu_seconds": time.process_time() - cpu_start,
        "tiny_censuses": tiny, "per_direction_cpu_cap": BODY_SECONDS,
        "per_direction_state_cap": BODY_STATES, "required_distance": DISTANCE,
        "inputs_sha256": inputs_hash, "solver_outputs_sha256": solutions_hash, "rows": reports,
    })


if __name__ == "__main__":
    main()
