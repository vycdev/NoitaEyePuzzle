"""Exhaustive tiny comparisons and known-chart full geometry controls."""

from collections import defaultdict
from copy import deepcopy
from itertools import combinations, permutations, product
from random import Random
from time import process_time

from bank import (CAP, LENGTHS, PRIME, SEED, Columns, Independent, chart_seed, check_clique,
                  conflict_graph, independent_projection, literal_witness, pair_certificate,
                  projected, value)
from branch import search, verify
from replay import grouped_replay


def literal_counts(rows, words, prime):
    """Enumerate actual reset decks and walk the card at the read position."""
    panels = []
    for row, word in zip(rows, words):
        samples = set()
        for reset in permutations(range(prime)):
            deck = reset
            shifts = {}
            for glyph, action in zip(row, word):
                delta = deck.index(glyph)
                if shifts.setdefault(action, delta) != delta:
                    break
                deck = deck[delta:] + deck[:delta]
            else:
                samples.add(tuple(sorted(shifts.items())))
        panels.append(samples)
    census = set()
    for choices in product(*panels):
        combined = {}
        if all(combined.setdefault(action, d) == d for choice in choices for action, d in choice):
            census.add(len(set(combined.values())))
    return census


def form_counts(glyphs, actions, prime):
    variables = sorted({i for row in (*glyphs.values(), *actions.values()) for i in row})
    census = set()
    for coordinates in product(range(prime), repeat=len(variables)):
        parameters = dict(zip(variables, coordinates))
        visited = {(card[0], value(row, parameters, prime)) for card, row in glyphs.items()}
        if len(visited) == len(glyphs):
            census.add(len({value(row, parameters, prime) for row in actions.values()}))
    return census


def rejects(action):
    try:
        action()
    except (AssertionError, KeyError, ValueError):
        return
    raise AssertionError("corrupted certificate accepted")


def tiny_controls():
    rng = Random(SEED)
    checked = []
    tie_examples = {}
    corruption = False
    for prime in (3, 5):
        for draw in range(512):
            rows = tuple(tuple(rng.randrange(3) for _ in range(rng.randrange(3, 7))) for _ in range(2))
            if any(len(set(row)) == 1 for row in rows):
                continue
            cells = [(p, t) for p, row in enumerate(rows) for t in range(1, len(row) + 1)]
            pairs = rng.sample(list(combinations(cells, 2)), rng.randrange(1, 5))
            columns = dict(enumerate(pairs))
            audit = Independent(rows, columns, ())
            menu = Columns(rows, columns, ())
            all_kept = set(columns)
            before = all_kept - {max(columns)}
            words = [menu.partition(kept) for kept in (before, all_kept)]
            counts = [literal_counts(rows, word, prime) for word in words]
            assert counts[1] <= counts[0]
            kind = None
            if counts[0] and not counts[1]:
                kind = "infeasible"
            elif counts[1] and min(counts[0]) < min(counts[1]):
                kind = "rising"
            elif counts[1]:
                kind = "same"
            new_example = kind is not None and kind not in tie_examples
            if sum(record["prime"] == prime for record in checked) >= 12 and not new_example:
                if len(tie_examples) == 3:
                    break
                continue
            if new_example:
                tie_examples[kind] = {"prime": prime, "draw": draw, "rows": rows, "ties": pairs,
                                      "counts": [sorted(c) for c in counts]}
            trial = {"prime": prime, "draw": draw, "counts": [sorted(c) for c in counts],
                     "decisions": 0, "verified_nodes": 0}
            for kept, expected in zip((before, all_kept), counts):
                deadline = process_time() + 10
                projection = projected(menu, kept, prime, deadline)
                _, glyphs, actions, _, _ = projection
                _, independent_glyphs, independent_actions = independent_projection(
                    menu, audit, kept, prime, projection, deadline)
                assert form_counts(glyphs, actions, prime) == expected
                for cap in range(1, prime + 1):
                    actual = search(glyphs, actions, prime, cap, {}, deadline)
                    if any(n <= cap for n in expected):
                        assert actual["status"] == "FEASIBLE"
                        params = actual["parameters"]
                        assert len({value(r, params, prime) for r in actions.values()}) in expected
                        assert len({(p, value(r, params, prime)) for (p, _), r in glyphs.items()}) == len(glyphs)
                    else:
                        assert actual["status"] == "EXHAUSTED"
                        trial["verified_nodes"] += verify(actual["proof"], independent_glyphs,
                                                          independent_actions, prime, cap, deadline)
                        if not corruption:
                            damaged = deepcopy(actual["proof"])
                            if damaged[0] == "collision":
                                damaged[1] = damaged[2]
                            else:
                                damaged[-1].pop()
                            rejects(lambda: verify(damaged, independent_glyphs, independent_actions,
                                                   prime, cap, deadline))
                            corruption = True
                    trial["decisions"] += 1
            checked.append(trial)
    assert len(tie_examples) == 3 and corruption
    assert all(sum(case["prime"] == prime for case in checked) >= 12 for prime in (3, 5))
    return {"cases": checked, "extra_tie_examples": tie_examples, "damaged_branch_rejected": corruption}


def plant(rng, size):
    scale = rng.randrange(1, PRIME)
    if size == 1:
        palette = [1]
    else:
        magnitudes = [1, 2] + rng.sample(list(range(4, 42)), size // 2 - 2)
        palette = [sign * d for d in magnitudes for sign in (-1, 1)]
        if size % 2:
            palette.append(3)
    rng.shuffle(palette)
    departures = []
    motif = [1]
    for d in palette:
        departures.append(len(motif) + 1)
        motif.append(d)
        if d == 3:
            motif += [-1, -2]
        elif size != 1:
            motif.append(-d)
    assert len(motif) <= LENGTHS[4]
    alphabet = tuple(range(PRIME))
    decks = [rng.sample(alphabet, PRIME) for _ in LENGTHS]
    by_move = defaultdict(list)
    rows = []
    for p, (length, deck) in enumerate(zip(LENGTHS, decks)):
        if p == 4:
            history = motif[:]
        elif p == 8:
            history = [1] * PRIME
        else:
            history = []
        history += rng.choices(palette, k=length - len(history))
        row = []
        site = 0
        for t, d in enumerate(history, 1):
            step = d * scale % PRIME
            by_move[step].append((p, t))
            site = (site + step) % PRIME
            row.append(deck[site])
        rows.append(tuple(row))
    columns = dict(enumerate(by_move.values()))
    audit = Independent(tuple(rows), columns, ())
    kept = set(columns)
    labels = audit.labels(kept)
    scalars = sorted((labels[cells[0]], d) for d, cells in by_move.items())
    witness = {"orbit_size": PRIME, "action_scalars": scalars, "reset_decks": decks}
    return audit, {"deletions": [], "witness": witness}, departures


def full_controls():
    rng = Random(SEED)
    results = []
    for ordinal, size in enumerate((1, 16, 26, 29) * 2 + (30, 31, 40, 50) * 2):
        audit, witness_record, departures = plant(rng, size)
        kept = set(audit.columns)
        menu = Columns(audit.rows, audit.columns, ())
        witness = witness_record["witness"]
        replay = grouped_replay(audit, witness_record)
        assert replay["deck_reads"] == 1027 and replay["reachable_orbit_size"] == PRIME
        assert replay["distinct_physical_maps"] == size
        deadline = process_time() + 25
        primary = projected(menu, kept, PRIME, deadline)
        words, glyphs, actions, _, _ = primary
        _, ig, ia = independent_projection(menu, audit, kept, PRIME, primary, deadline)
        seed = chart_seed(menu, witness, actions, PRIME)
        rebuilt = literal_witness(audit.rows, words, glyphs, actions, seed, PRIME, tuple(sorted(audit.alphabet)))
        assert grouped_replay(audit, {"deletions": [], "witness": rebuilt}) == replay
        report = {"ordinal": ordinal, "repertoire": size, "reads": replay["deck_reads"],
                  "orbit": replay["reachable_orbit_size"]}
        if size <= CAP:
            decision = search(glyphs, actions, PRIME, CAP, seed, deadline)
            assert decision["status"] == "FEASIBLE" and decision["nodes"] == 1
            report["status"] = decision["status"]
        else:
            chosen = sorted(words[4][t - 1] for t in departures)
            assert len(set(chosen)) == size
            positions = {g: i for i, g in enumerate(witness["reset_decks"][4])}
            old_sites = [positions[audit.rows[4][t - 2]] for t in departures]
            new_sites = [positions[audit.rows[4][t - 1]] for t in departures]
            assert len(set(old_sites)) == 1 and len(set(new_sites)) == size
            _, _, separations = conflict_graph(glyphs, actions, PRIME)
            proof = pair_certificate(chosen, glyphs, actions, separations, PRIME)
            report["certified_pairs"] = check_clique(chosen, proof, ig, ia, PRIME)
            report["status"] = "EXCLUDED"
            if ordinal == 8:
                damaged = deepcopy(proof)
                a, b, x, y, _ = damaged[0]
                damaged[0] = (a, b, x, y, 0)
                rejects(lambda: check_clique(chosen, damaged, ig, ia, PRIME))
                report["damaged_clique_rejected"] = True
        if ordinal == 0:
            damaged = deepcopy(witness_record)
            a, d = damaged["witness"]["action_scalars"][0]
            damaged["witness"]["action_scalars"][0] = a, (d + 1) % PRIME
            rejects(lambda: grouped_replay(audit, damaged))
            report["damaged_shift_rejected"] = True
        results.append(report)
    return results


def qualify():
    return {"seed": SEED, "tiny": tiny_controls(), "full_size": full_controls()}
