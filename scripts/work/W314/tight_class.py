"""Follow-up D. Check key-conditioned tight control support across the entire menu."""

import itertools
import signal
import time
from collections import Counter, defaultdict
from functools import lru_cache

from check import replay, verify_census, verify_frame
from clock import (
    BULK, OUT, controls, frame, frame_audit, gear, gear_audit, rng_for, search, solve_ticket,
)
from geometry import schedule
from tight_euler import (
    BODY_SECONDS, BODY_STATES, DISTANCE, SearchCap, inspect_trail, relaxed_upper, reverse_layers,
    verify_trail,
)

TOTAL_SECONDS = 600


class AggregateCap(Exception):
    pass


def expire(_signal, _frame):
    raise AggregateCap


def locked_keys(packet):
    verify_frame(packet)
    normalized = [set() for _ in range(gear.PERIOD)]
    bins = [[] for _ in range(gear.PERIOD)]
    for body in packet:
        for t, rank in enumerate(body[1:]):
            if 48 <= t + 1 < len(body) - 12:
                continue
            normalized[t % gear.PERIOD].add((rank - gear.BASE[t % gear.HALF]) % gear.MOD)
        for i, (rank, (bank, phase, shift)) in enumerate(
            zip(body[1:], gear_audit.clock(len(body) - 1)), 1
        ):
            if i < 48 or i >= len(body) - 12:
                bins[bank * gear.HALF + phase].append((rank, shift))
    results = {}
    for language, palette in gear.PALETTES.items():
        all_shifts = [sum(1 << ((rank - letter) % gear.MOD) for letter in palette)
                      for rank in range(gear.MOD)]
        domains = [(1 << gear.MOD) - 1] * gear.PERIOD
        for phase, ranks in enumerate(normalized):
            for rank in ranks:
                domains[phase] &= all_shifts[rank]
        bounds = search.phase_masks(domains)
        allowed = {(delta, phases) for delta in range(1, gear.MOD)
                   for phases, mask in gear.SUBSETS if search.permitted(mask, delta, bounds)}
        independent = gear_audit.independent_census(bins, palette, exhaustive=True)
        assert allowed == independent
        results[language] = sorted(allowed)
    return results


def remaining_search(original, options):
    """Enumerate possible outgoing edges, preserving explicit counts in each state."""
    started = time.process_time()
    edge_counts = Counter(zip(original, original[1:]))
    edges = tuple(sorted(edge_counts))
    uses = tuple(edge_counts[edge] for edge in edges)
    outgoing = defaultdict(list)
    for index, (left, right) in enumerate(edges):
        outgoing[left].append((right, index))
    visited = 0
    best, verified = -1, None
    path = [original[0]]

    @lru_cache(maxsize=None)
    def visit(t, here, counts):
        nonlocal visited, best, verified
        visited += 1
        if visited > BODY_STATES:
            raise SearchCap("state-cap")
        if visited % 128 == 0 and time.process_time() - started >= BODY_SECONDS:
            raise SearchCap("cpu-cap")
        if t == len(original) - 1:
            if here != original[-1] or any(counts):
                return 0, -1, ()
            distance = sum(a != b for a, b in zip(original, path))
            if distance > best:
                best, verified = distance, tuple(path)
            return 1, 0, ()
        ways, optimum, continuation = 0, -1, ()
        for rank, index in outgoing[here]:
            if not counts[index] or rank not in options[t + 1]:
                continue
            updated = counts[:index] + (counts[index] - 1,) + counts[index + 1:]
            path.append(rank)
            n, score, suffix = visit(t + 1, rank, updated)
            path.pop()
            ways += n
            moved = int(rank != original[t + 1])
            if n and moved + score > optimum:
                optimum, continuation = moved + score, (rank, *suffix)
        return ways, optimum, continuation

    status = "complete"
    number = None
    try:
        number, optimum, continuation = visit(0, original[0], uses)
        best = optimum
        verified = (original[0], *continuation) if number else None
    except SearchCap as exc:
        status = str(exc)
    finally:
        visit.cache_clear()
    return {
        "status": status, "count": number, "max_moved": best, "states": visited,
        "cpu_seconds": time.process_time() - started,
    }, verified


def incompatible(original, options):
    assert original[0] in options[0] and original[-1] in options[-1]
    clipped = list(options)
    clipped[0], clipped[-1] = {original[0]}, {original[-1]}
    upper = relaxed_upper(original, clipped)[0].get(original[0], -1)
    if upper == -1:
        return {"lower": -1, "upper": -1, "reason": "no-directed-walk"}, None
    forward, f_witness = remaining_search(original, clipped)
    reverse, r_witness = reverse_layers(original, clipped)
    if forward["status"] == reverse["status"] == "complete":
        assert forward["count"] == reverse["count"] and forward["max_moved"] == reverse["max_moved"]
        upper = forward["max_moved"]
    reach = [(verify_trail(original, clipped, path), path) for path in (f_witness, r_witness)
             if path is not None]
    lower, witness = max(reach, default=(-1, None))
    assert lower <= upper
    return {"lower": lower, "upper": upper, "forward": forward, "reverse": reverse}, witness


def tiny_oracle():
    rng = rng_for("tight-class", "tiny")
    runs, negative = 0, 0
    for length in range(3, 9):
        classes = defaultdict(list)
        for word in itertools.product(range(3), repeat=length):
            if frame_audit.no_double(word):
                signature = (word[0], word[-1], tuple(sorted(frame_audit.edge_counts(word).items())))
                classes[signature].append(word)
        for family in classes.values():
            for word in family:
                for _ in range(3):
                    allowed = [{word[0]}, *(
                        {rank for rank in range(3) if rng.random() < 0.63}
                        for _ in range(length - 2)
                    ), {word[-1]}]
                    if all(rank in row for rank, row in zip(word, allowed)):
                        continue
                    legal = [trail for trail in family if all(
                        rank in row for rank, row in zip(trail, allowed))]
                    maximum = max((sum(a != b for a, b in zip(word, answer)) for answer in legal),
                                  default=-1)
                    result, witness = incompatible(word, allowed)
                    assert result["lower"] == result["upper"] == maximum
                    if "forward" in result:
                        assert result["forward"]["count"] == result["reverse"]["count"] == len(legal)
                    negative += not legal
                    runs += 1
    return {"tests": runs, "no_compatible_trail": negative}


def key_result(parent, key, language, eligible):
    palette = gear.PALETTES[language]
    receipts = {}
    trial = []
    for name, body, raw_eligible in zip(gear.BODIES, parent, eligible):
        adjustment = schedule(len(body) - 1, key)
        original = body[47:-11]
        allowed = [{(p + adjustment[i - 1]) % gear.MOD for p in palette}
                   for i in range(47, len(body) - 11)]
        compatible = all(rank in domain for rank, domain in zip(original, allowed))
        report, witness = (inspect_trail(original, allowed) if compatible
                           else incompatible(original, allowed))
        certificates = {"raw_eligible": raw_eligible, "original_compatible": compatible, **report}
        receipts[name] = certificates
        if report["upper"] < int(raw_eligible):
            return {"status": "certified-body-obstruction", "body": name, "bodies": receipts}, None
        trial.append(None if witness is None else body[:47] + list(witness) + body[-11:])
    upper = sum(row["upper"] for row in receipts.values())
    row = {"upper": upper, "bodies": receipts}
    if upper < DISTANCE:
        return {"status": "certified-distance-obstruction", **row}, None
    if any(v["lower"] < int(v["raw_eligible"]) for v in receipts.values()):
        return {"status": "unknown", **row}, None
    distance = frame.hamming(parent, trial)
    if distance < DISTANCE:
        return {"status": "unknown", "lower": distance, **row}, None
    assert frame_audit.check_null(parent, trial, "euler48tail12")["changed"] == distance
    text = gear_audit.inverse([body[1:] for body in trial], dict.fromkeys(key[1], key[0]))
    assert all(set(body) <= palette for body in text) and replay(text, key) == trial
    return {"status": "witness", "lower": distance, **row}, trial


def inspect(case, tables, audit, cutoffs):
    parent = case["cipher"]
    menus = locked_keys(parent)
    raw_eligible = []
    for body in parent:
        original = body[47:-11]
        verdict = frame_audit.alternate_by_root(original)
        assert verdict == controls.alternative_exists(original)
        raw_eligible.append(verdict)
    identified, solved = {}, {}
    for language, keys in menus.items():
        for d, phases in keys:
            key = [d, list(phases)]
            label = f"{language}-{d}-" + "-".join(map(str, phases))
            row, witness = key_result(parent, key, language, raw_eligible)
            identified[label] = {"key": key, "language": language, **row}
            if witness is not None:
                result = solve_ticket(witness, tables, cutoffs)
                assert result["status"] == "complete"
                identified[label]["full_census"] = verify_census(witness, result, audit, cutoffs)
                solved[label] = result
    assert any(case["key"] == [d, list(phases)]
               for d, phases in menus[case["language"]])
    status = "excluded-on-menu"
    if solved:
        status = "witness"
    elif any(row["status"] == "unknown" for row in identified.values()):
        status = "unknown"
    return {"language": case["language"], "status": status,
            "locked_palette_counts": {lang: len(keys) for lang, keys in menus.items()},
            "checked": identified}, solved


def main():
    began = gear.utc()
    cpu_start = time.process_time()
    counts = gear_audit.independent_counts(gear_audit.independent_books())
    tables, audit = search.models(counts), gear_audit.independent_scores(counts)
    cutoffs = gear.read(OUT / "freeze.json")["cutoffs"]
    cases = gear.read(BULK / "tight_euler_cases.json")
    status = "complete"
    tiny, rows, selected = {}, {}, {}
    prior = signal.signal(signal.SIGPROF, expire)
    try:
        signal.setitimer(signal.ITIMER_PROF, TOTAL_SECONDS)
        tiny = tiny_oracle()
        for ticket, case in sorted(cases.items()):
            if case["cipher"] is None:
                rows[ticket] = {"status": "source-cap"}
                continue
            rows[ticket], answers = inspect(case, tables, audit, cutoffs)
            selected.update({f"{ticket}:{label}": row for label, row in answers.items()})
            print(ticket, rows[ticket]["status"], rows[ticket]["locked_palette_counts"], flush=True)
    except AggregateCap:
        status = "aggregate-cap"
    finally:
        signal.setitimer(signal.ITIMER_PROF, 0)
        signal.signal(signal.SIGPROF, prior)
    gear.write(OUT / "tight_class.json", {
        "started": began, "finished": gear.utc(), "cpu_seconds": time.process_time() - cpu_start,
        "aggregate_cap": TOTAL_SECONDS, "status": status, "tiny": tiny, "rows": rows,
        "solution_sha256": gear.write(BULK / "tight_class_solved.json", {"rows": selected}),
    })


if __name__ == "__main__":
    main()
