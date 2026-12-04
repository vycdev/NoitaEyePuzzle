"""Exhaustive five-card audit for shared and separate-reset forecasts."""

import itertools
from collections import Counter

from solver import BatchQueries, engine, fast, fixtures, oracle, separate_forecast, shared_forecast
from forecast import brute_plaintext, exhaustive_wire
from run import consensus

SEEDS = range(294800, 294824)


def audit_queries(queries, legal, rng, stats):
    sizes = [len(row) for row in queries.following]
    cells = sum(sizes)
    alternatives = [tuple(itertools.chain.from_iterable(rows)) for rows in legal]
    reference = rng.choice(alternatives) if alternatives else tuple(rng.randrange(queries.readers) for _ in range(cells))
    menu = [None, bytes(reference), bytes([255] * cells)]
    for cell in range(cells):
        menu.append(bytes(reference[j] if j == cell else 255 for j in range(cells)))
    for _ in range(3):
        target = set(rng.sample(range(cells), rng.randint(2, cells)))
        menu.append(bytes(p if j in target else 255 for j, p in enumerate(reference)))
    for ref, route in itertools.product(menu, (0, 1)):
        expected = any(ref is None or any(p != 255 and p != q for p, q in zip(ref, candidate))
                       for candidate in alternatives)
        actual, _ = queries.route(ref, None, 25_000, route)
        assert actual == expected
        stats["direct_disjunction_checks"] += 1
        stats["direct_multi_target_checks"] += ref is not None and sum(p != 255 for p in ref) > 1
    for route in (0, 1):
        actual, _ = queries.route(bytes(reference), None, 0, route)
        assert actual == -1
        stats["forced_cap_checks"] += 1


def run_toys():
    size, readers, width = 5, 3, 4
    settings = oracle.menu(size, readers)
    keys = list(itertools.permutations(range(size)))
    stats = Counter()
    for seed in SEEDS:
        rng = fixtures.stream(seed, "batch-toy")

        def opening():
            head = (rng.randrange(readers), rng.randrange(readers))
            return tuple(head + (fork, rng.randrange(readers)) for fork in rng.sample(range(readers), readers))

        bank = []
        while len(bank) < 4:
            proposal = opening()
            if proposal not in bank:
                bank.append(proposal)
        if seed % 2:
            crib = opening()
            while crib in bank:
                crib = opening()
        else:
            crib = rng.choice(bank)
        bodies = [row + tuple(rng.randrange(readers) for _ in range(8)) for row in crib]
        schedule, deck = rng.choice(settings), list(rng.choice(keys))
        wire = [fixtures.reencrypt(row, deck, schedule) for row in bodies]
        clone, maps = fixtures.anchored(seed, wire, size, [2] * readers)
        for i, body in enumerate(bodies):
            assert oracle.trace(body, deck, schedule)[0] == wire[i]
            assert oracle.trace(body, [maps[i][g] for g in deck], schedule)[0] == clone[i]
        separate_checks = []
        fast_queries = fast.FastQueries(size, readers)
        for observed in (wire, clone):
            prior_batch = prior_single = None
            for horizon in (8, 12):
                first = [row[:width] for row in observed]
                following = [row[width:horizon] for row in observed]
                exact, fits = exhaustive_wire(bank, first, following, settings, keys, readers, stats)
                batch = shared_forecast(bank, first, following, settings, fits["shared"], size, readers, prior_batch)
                single = shared_forecast(bank, first, following, settings, fits["shared"], size, readers, prior_single, legacy=True)
                separate = separate_forecast(bank, first, following, settings, fits["separate"], fast_queries)
                assert batch["forecast"] == single["forecast"] == exact["shared"]["forecast"]
                assert separate["forecast"] == exact["separate"]["forecast"]
                assert [(r["member"], r["schedule_index"], r["state"]) for r in separate["memberships"]] == [
                    (r["member"], r["schedule_index"], r["state"]) for r in exact["separate"]["memberships"]
                ]
                assert len(batch["memberships"]) == len(single["memberships"]) == len(exact["shared"]["memberships"])
                for b, s, e in zip(batch["memberships"], single["memberships"], exact["shared"]["memberships"]):
                    for field in ("member", "schedule_index", "state", "rows"):
                        assert b.get(field) == s.get(field) == e.get(field)
                    cribs, setting = bank[b["member"]], settings[b["schedule_index"]]
                    ragged = [row[:len(row) - i] for i, row in enumerate(following)]
                    for selected, future in ((following, False), (ragged, True)):
                        legal = []
                        for full_key in keys:
                            rows = [brute_plaintext(part, head + extra, full_key, setting, readers)
                                    for part, head, extra in zip(cribs, first, selected)]
                            if all(row is not None for row in rows):
                                legal.append(rows)
                        instance = BatchQueries(cribs, first, selected, setting, size, readers, future)
                        audit_queries(instance, legal, rng, stats)
                        if future:
                            certificate = instance.certificate(None)
                            assert (certificate["state"] == "feasible") == bool(legal)
                            if legal:
                                assert certificate["rows"] == [consensus([(rows[i],) for rows in legal], len(row), 1)[0]
                                                               for i, row in enumerate(selected)]
                            stats["ragged_membership_checks"] += 1
                    stats["paired_common_memberships"] += 1
                separate_checks.append((fits["separate"], separate["forecast"]))
                prior_batch, prior_single = batch, single
                stats["bank_forecast_comparisons"] += 2
        assert separate_checks[:2] == separate_checks[2:]
        stats["paired_clone_checks"] += 1
        stats["packets"] += 1
    return stats
