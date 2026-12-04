"""One-cell held-out faults that preserve all atlas-window equality patterns."""

from collections import defaultdict
from itertools import combinations
import random
import time
from unittest.mock import patch

import replay as audit
import periodic as primary

FIELD = 83


def fresh_stream(purpose, index):
    return random.Random(f"W290|hold-fault-v1|{purpose}|{index}")


def choose_fault(bodies, train, held, period):
    _, fit = primary.prepare(train, period, primary.ZERO)
    assert not fit.residuals
    windows = defaultdict(list)
    for _, endpoints in primary.atlas_rows():
        for panel, start, stop in endpoints:
            fragment = bodies[panel][start:stop]
            for at in range(start, stop):
                windows[(panel, at)].append(fragment)
    candidates = set()
    for (a, b, _), (pair, _, _) in zip(primary.phase_edges(held, period, primary.ZERO), held):
        if {a, b}.issubset(fit.seen) and fit.component[a] == fit.component[b]:
            candidates.update(pair[:2])
    for panel, at in sorted(candidates):
        body = bodies[panel]
        rank = body[at]
        containing = windows[(panel, at)]
        if any(fragment.count(rank) != 1 for fragment in containing):
            continue
        unavailable = {glyph for fragment in containing for glyph in fragment}
        unavailable.update(body[max(0, at-1):at+2])
        replacement = next((value for value in range(FIELD) if value not in unavailable), None)
        if replacement is not None:
            return (panel, at), rank, replacement
    return None


def independently_choose(bodies, raw, held, train, period):
    solver, seen, _, failures = audit.check_system(train, period, audit.ZERO)
    assert not failures
    candidates = set()
    for entry in held:
        left, right, _ = audit.equation(entry, period, audit.ZERO)
        remainder, _ = solver.reduce(audit.coefficients(left, right), 0)
        if not remainder and left in seen and right in seen:
            candidates.update(entry[0][:2])
    for cell in sorted(candidates):
        panel, at = cell
        rank = bodies[panel][at]
        allowed = set(range(FIELD)) - set(bodies[panel][max(0, at-1):at+2])
        for aligned in raw.values():
            for side in zip(*aligned):
                if cell not in side:
                    continue
                labels = [bodies[row][pos] for row, pos in side]
                if labels.count(rank) > 1:
                    allowed.clear()
                allowed.difference_update(labels)
        if allowed:
            return cell, rank, min(allowed)
    return None


def introduce(bodies, choice):
    (panel, at), old, new = choice
    changed = list(bodies)
    body = changed[panel]
    assert body[at] == old
    changed[panel] = body[:at] + (new,) + body[at + 1:]
    return tuple(changed)


def physical_stress(intact, faulty, raw, registered, training, period, mask, choice):
    changed, old, new = choice
    assert old != new
    assert [((panel, at), a, b) for panel, (good, bad) in enumerate(zip(intact, faulty))
            for at, (a, b) in enumerate(zip(good, bad)) if a != b] == [(changed, old, new)]
    assert all(all(a != b for a, b in zip(body, body[1:])) for body in faulty)
    assert all(changed not in pair[:2] for pair in training)

    for aligned in raw.values():
        for window in zip(*aligned):
            before = [intact[p][at] for p, at in window]
            after = [faulty[p][at] for p, at in window]
            assert all((before[i] == before[j]) == (after[i] == after[j])
                       for i, j in combinations(range(len(window)), 2))
    changes = []
    for i, (left, right, provenance) in enumerate(registered):
        a, t = left
        b, u = right
        expected = (mask[u % period] - mask[t % period]) % FIELD
        assert (intact[b][u] - intact[a][t]) % FIELD == expected
        observed = (faulty[b][u] - faulty[a][t]) % FIELD
        assert (observed != expected) == (changed in (left, right))
        if observed != expected:
            changes.append([i, provenance, expected, observed])
    return changes


def run():
    began = time.monotonic()
    (train_pairs, held_pairs, pooled), _ = primary.geometry()
    raw, train_check, held_check, pool_check = audit.layouts()
    cases = []
    with patch.object(primary, "seed", fresh_stream), patch.object(audit, "random_stream", fresh_stream):
        for case in range(24):
            frames, receipt = primary.synthetic(pooled, case)
            period = receipt["period"]
            intact = frames["plant"]
            independently_rebuilt = audit.regenerate(pool_check, case, audit.canonical(receipt))["plant"]
            assert intact == independently_rebuilt
            main_train = primary.observe(intact, train_pairs)
            main_held = primary.observe(intact, held_pairs)
            replay_train = audit.observations(independently_rebuilt, train_check)
            replay_held = audit.observations(independently_rebuilt, held_check)
            choice = choose_fault(intact, main_train, main_held, period)
            assert choice is not None
            assert choice == independently_choose(independently_rebuilt, raw, replay_held, replay_train, period)
            corrupted = introduce(intact, choice)
            changes = physical_stress(intact, corrupted, raw, held_check, train_check,
                                      period, receipt["mask"], choice)
            nulls = primary.null_vectors(case)
            outcomes = {}
            for state, frame in (("aligned", intact), ("corrupted", corrupted)):
                held = primary.observe(frame, held_pairs)
                observed = primary.select(main_train, held)
                reference = primary.compare_null(observed, main_train, held, nulls)
                audit_held = audit.observations(frame, held_check)
                assert audit.observations(frame, train_check) == replay_train
                independent = audit.evaluate(replay_train, audit_held, audit.ZERO)
                assert independent == audit.canonical(observed)
                audit.null_replay(replay_train, audit_held, case, independent,
                                  audit.canonical(reference), primary.digest(nulls))
                outcomes[state] = {"observed": observed, "null": reference}
            before = outcomes["aligned"]
            after = outcomes["corrupted"]
            assert before["observed"]["selected"] == period and before["null"]["lead"]
            assert after["observed"]["selected"] is None and not after["null"]["lead"]
            tested = after["observed"]["periods"][period]["hold"]
            assert tested["predicted"] - tested["agreed"] == len(changes) > 0
            cases.append({"case": case, **receipt, "fault": choice, "observed_misses": changes,
                          "selector": outcomes})
    primary.save("hold_fault", {
        "elapsed_seconds": time.monotonic() - began, "finished": primary.utc(), "cases": cases,
        "true_period_leads": 24, "corrupted_leads": 0, "null_draws": 24 * 2 * primary.NULL_DRAWS,
    })
    print("All 24 controls lost their lead after one held-only rank changed.")
    print("Held errors per case:", [len(case["observed_misses"]) for case in cases])


if __name__ == "__main__":
    run()
