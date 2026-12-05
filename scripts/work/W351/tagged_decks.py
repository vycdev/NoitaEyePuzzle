"""Independent initial decks with globally shared commuting physical moves."""

import argparse
from collections import defaultdict
from itertools import chain, combinations
from math import gcd
from random import Random
import resource
from time import process_time

from screen import RECIPES, graph_inputs, save
from split_start import (
    BudgetReached, build_field, build_integers, checkpoint, collisions, integer_proofs,
    literal_prefix, transitions,
)
from replay_reset import replay_decks


def tagged_data(rows):
    tagged = tuple(tuple((p, glyph) for glyph in row) for p, row in enumerate(rows))
    return tagged, tuple(sorted(set().union(*tagged)))


def projected_forms(system, cards, rows):
    index = {card: col for col, card in enumerate(cards, 1)}
    for p, row in enumerate(rows):
        system.insert({index[p, row[0]]: 1})
    return {card: system.reduce({col: 1})[0] for card, col in index.items()}


def peel(forms, modulus):
    support = defaultdict(set)
    for card, form in forms.items():
        for coefficient in form:
            support[coefficient].add(card)
    active = set(forms)
    deferred = []
    pending = {coefficient for coefficient, cards in support.items() if len(cards) == 1}
    while pending:
        coefficient = min(pending)
        pending.remove(coefficient)
        if len(support[coefficient]) != 1:
            continue
        card = next(iter(support[coefficient]))
        if gcd(forms[card][coefficient], modulus) != 1:
            continue
        active.remove(card)
        deferred.append((card, coefficient))
        for other in forms[card]:
            support[other].remove(card)
            if len(support[other]) == 1:
                pending.add(other)
    return sorted(active), deferred, {coefficient: cards for coefficient, cards in support.items() if cards}


def value(form, parameters, prime):
    return sum(c * parameters.get(i, 0) for i, c in form.items()) % prime


def solve_projected(forms, cards, prime, random_seed, deadline, preferred=None, dfs_seconds=5):
    active, deferred, support = peel(forms, prime)
    roots = {d: defaultdict(list) for d in range(1, prime)}
    for d, solutions in roots.items():
        for value_at in range(prime):
            solutions[d * value_at % prime].append(value_at)
    indices = {card: i for i, card in enumerate(active)}
    grouped = defaultdict(list)
    for card in active:
        grouped[card[0]].append(card)
    differences = {}
    influence = defaultdict(list)
    for group in grouped.values():
        for a, b in combinations(group, 2):
            pair = indices[a], indices[b]
            keys = forms[a].keys() | forms[b].keys()
            delta = {i: d for i in keys if (d := (forms[a].get(i, 0) - forms[b].get(i, 0)) % prime)}
            if not delta:
                return None, {"equal_projected_coordinates": [a, b]}
            differences[pair] = delta
            for i, d in delta.items():
                influence[i].append((*pair, d))
    ordering = sorted(support, key=lambda i: (len(influence[i]), i))
    index_by_coef = {coef: index for index, coef in enumerate(ordering)}
    constraints = defaultdict(list)
    for delta in differences.values():
        last = max(delta, key=index_by_coef.__getitem__)
        constraints[last].append((delta[last], tuple((i, c) for i, c in delta.items() if i != last)))
    stats = {"active_glyphs": len(active), "peeled_glyphs": len(deferred),
             "active_coefficients": len(ordering), "active_pairs": len(differences),
             "dfs_nodes": 0, "local_restarts": 0, "local_steps": 0}
    assignment = {}
    search_deadline = min(deadline, process_time() + dfs_seconds)

    def visit(depth):
        stats["dfs_nodes"] += 1
        if stats["dfs_nodes"] % 32 == 1:
            checkpoint(search_deadline)
        if depth == len(ordering):
            return assignment.copy()
        col = ordering[depth]
        forbidden = set()
        for slope, constraint in constraints[col]:
            rhs = -sum(assignment[i] * c for i, c in constraint) % prime
            forbidden.update(roots[slope].get(rhs, ()))
        order = range(prime)
        if preferred is not None and col in preferred:
            first = preferred[col]
            order = chain((first,), (v for v in range(prime) if v != first))
        for v in order:
            if v not in forbidden:
                assignment[col] = v
                found = visit(depth + 1)
                if found is not None:
                    return found
        return None

    try:
        parameters = visit(0)
        if parameters is None:
            return None, {**stats, "dfs_exhausted": True}
    except BudgetReached:
        stats["dfs_capped"] = True
        parameters = None
    if parameters is None:
        rng = Random(random_seed)
        effects = {i: [(indices[card], forms[card][i]) for card in sorted(support[i])] for i in ordering}
        for restart in range(32):
            checkpoint(deadline)
            stats["local_restarts"] = restart + 1
            if restart == 0 and preferred is not None:
                sampled = {i: preferred.get(i, 0) for i in ordering}
            else:
                sampled = {i: rng.randrange(prime) for i in ordering}
            coordinates = [value(forms[card], sampled, prime) for card in active]
            for step in range(4000):
                stats["local_steps"] += 1
                if step % 16 == 0:
                    checkpoint(deadline)
                buckets = defaultdict(list)
                for i, card in enumerate(active):
                    buckets[card[0], coordinates[i]].append(i)
                conflicts = [pair for group in buckets.values() for pair in combinations(group, 2)]
                if not conflicts:
                    parameters = sampled
                    break
                candidates = sorted(differences[rng.choice(conflicts)])
                proposals = []
                for i in rng.sample(candidates, min(3, len(candidates))):
                    costs = [0] * prime
                    for a, b, slope in influence[i]:
                        rhs = (coordinates[b] - coordinates[a]) % prime
                        for delta in roots[slope].get(rhs, ()):
                            costs[delta] += 1
                    least = min(costs[1:])
                    delta = rng.choice([d for d in range(1, prime) if costs[d] == least])
                    proposals.append((least - costs[0], i, delta))
                _, i, delta = rng.choice(proposals) if rng.random() < .02 else min(proposals)
                sampled[i] = (sampled[i] + delta) % prime
                for j, slope in effects[i]:
                    coordinates[j] = (coordinates[j] + slope * delta) % prime
            if parameters is not None:
                break
    if parameters is None:
        return None, stats
    occupied = defaultdict(set)
    for card in active:
        p = card[0]
        coordinate = value(forms[card], parameters, prime)
        assert coordinate not in occupied[p]
        occupied[p].add(coordinate)
    for card, i in reversed(deferred):
        desired = next(x for x in range(prime) if x not in occupied[card[0]])
        current = value(forms[card], parameters, prime)
        change = (desired - current) * pow(forms[card][i], -1, prime)
        parameters[i] = (parameters.get(i, 0) + change) % prime
        occupied[card[0]].add(desired)
    coordinates = {card: value(forms[card], parameters, prime) for card in cards}
    assert len({(p, coordinates[p, g]) for p, g in cards}) == len(cards)
    return coordinates, stats


def make_witness(words, rows, coords, orbit, alphabet):
    shifts = {}
    for p, (word, row) in enumerate(zip(words, rows)):
        for t in range(1, len(row)):
            shift = (coords[p, row[t]] - coords[p, row[t - 1]]) % orbit
            assert shifts.setdefault(word[t], shift) == shift
    for word in words:
        shifts.setdefault(word[0], 0)
    decks = []
    for p, (word, row) in enumerate(zip(words, rows)):
        start = (coords[p, row[0]] - shifts[word[0]]) % orbit
        used = {(coords[p, g] - start) % orbit: g for g in set(row)}
        assert len(used) == len(set(row))
        unused = iter(sorted(set(alphabet) - set(used.values())))
        decks.append(tuple(used[i] if i in used else next(unused) for i in range(len(alphabet))))
    return {"orbit_size": orbit, "reset_decks": decks, "action_scalars": sorted(shifts.items())}


def verify_physical(witness, words, rows, alphabet):
    orbit = witness["orbit_size"]
    shifts = dict(witness["action_scalars"])
    decks = witness["reset_decks"]
    n = len(alphabet)
    assert 1 <= orbit <= n and len(decks) == len(rows)
    assert all(len(deck) == n and set(deck) == set(alphabet) for deck in decks)
    assert shifts.keys() == set().union(*words) and all(0 <= shift < orbit for shift in shifts.values())
    tables = {a: tuple((s + shift) % orbit if s < orbit else s for s in range(n))
              for a, shift in shifts.items()}
    perms = set(tables.values())
    assert all(set(table) == set(range(n)) for table in perms)
    assert all(all(a[b[x]] == b[a[x]] for x in range(n)) for a, b in combinations(perms, 2))
    reached = {0}
    queue = [0]
    while queue:
        site = queue.pop()
        for permutation in perms:
            following = permutation[site]
            if following not in reached:
                reached.add(following)
                queue.append(following)
    hits = reverse_steps = 0
    for word, row, reset in zip(words, rows, decks):
        deck = reset
        for t, (a, observed) in enumerate(zip(word, row), 1):
            deck = tuple(deck[i] for i in tables[a])
            assert deck[0] == observed
            site = 0
            for b in reversed(word[:t]):
                site = tables[b][site]
                reverse_steps += 1
            assert reset[site] == observed
            hits += 1
    # W286 follows the inverse maps of the cards and tests their position at the top.
    glyph_ids = dict(zip(alphabet, range(n)))
    renumbered = {a: i for i, a in enumerate(sorted(shifts))}
    replay = {renumbered[a]: table for a, table in tables.items()}
    for p, deck in enumerate(decks):
        replay[len(shifts) + p] = tuple(glyph_ids[g] for g in deck)
    moved_cards = replay_decks(tuple(tuple(renumbered[a] for a in word) for word in words),
                              rows, tuple(range(len(rows))), replay, glyph_ids, 0, len(shifts))
    assert moved_cards == hits
    return {"deck_reads": hits, "inverse_card_position_reads": moved_cards,
            "reverse_action_steps": reverse_steps, "distinct_physical_maps": len(perms),
            "reachable_orbit_size": len(reached)}


def decide_tagged(words, rows, other_words, other_rows, prime, alphabet, seed, deadline,
                  run_integer=True, warm_decks=None, dfs_seconds=5):
    tagged, cards = tagged_data(rows)
    tagged_other, other_cards = tagged_data(other_rows)
    assert cards == other_cards
    result = {"status": "UNKNOWN", "full_orbit_order": prime,
              "minimum_orbit_size": max(len(set(row)) for row in rows),
              "tested_pairs": sum(len(set(row)) * (len(set(row)) - 1) // 2 for row in rows)}
    try:
        generators, refs = transitions(words, rows, cards, retag=True)
        field = build_field(generators, prime, deadline)
        prefix, action_rank, start_rank = literal_prefix(other_words, tagged_other, cards, prime, deadline)
        assert len(prefix.pivots) == action_rank + start_rank + len(field.pivots)

        def contains(query):
            residual, proof = field.reduce(query)
            return not residual, proof

        field_pairs, result["field"] = collisions(cards, refs, contains, prime, other_words, other_rows,
                                                   deadline, retag=True)
        result["field"]["rank"] = len(field.pivots)
        alternative = {card: prefix.reduce({i: 1})[0] for i, card in enumerate(cards, 1)}
        assert field_pairs == {(a, b) for a, b in combinations(cards, 2)
                               if a[0] == b[0] and alternative[a] == alternative[b]}
        if field_pairs:
            result["status"] = "FULL_ORBIT_COLLISION"
        if run_integer:
            lattice = build_integers(generators, deadline)
            integer_pairs, result["integers"] = integer_proofs(lattice, cards, refs, other_words,
                                                              other_rows, deadline, retag=True)
            assert integer_pairs <= field_pairs
            if integer_pairs:
                result["status"] = "INTEGER_COLLISION"
        if not field_pairs:
            forms = projected_forms(field, cards, rows)
            preferred = None
            if warm_decks is not None:
                gauge = [warm_decks[p].index(row[0]) for p, row in enumerate(rows)]
                preferred = {i: (warm_decks[p].index(glyph) - gauge[p]) % prime
                             for i, (p, glyph) in enumerate(cards, 1)}
            coords, result["completion"] = solve_projected(forms, cards, prime, seed, deadline, preferred, dfs_seconds)
            if coords is not None:
                witness = make_witness(words, rows, coords, prime, alphabet)
                result["replay"] = verify_physical(witness, other_words, other_rows, alphabet)
                result.update(status="FEASIBLE", witness=witness)
    except BudgetReached:
        result["capped"] = True
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("controls", *RECIPES))
    parser.add_argument("scope", nargs="?", choices=("all", "anchor"))
    args = parser.parse_args()
    started = process_time()
    if args.stage == "controls":
        from tagged_controls import controls

        data = controls()
        data["cpu_seconds"] = process_time() - started
        save("tagged_controls", data)
        print({k: v for k, v in data.items() if k != "full_size"})
        print("Full-size controls", [x["status"] for x in data["full_size"]])
        return
    assert args.scope is not None
    resource.setrlimit(resource.RLIMIT_CPU, (160, 160))
    words, rows, other_words, other_rows, graph = graph_inputs(args.stage, args.scope)
    seed = 35120 + 2 * list(RECIPES).index(args.stage) + int(args.scope == "anchor")
    result = decide_tagged(words, rows, other_words, other_rows, 83, tuple(sorted(set().union(*rows))),
                           seed, started + 155)
    result.update(catalogue=args.stage, scope=args.scope, seed=seed, checked_links=graph["direct_links"],
                  replayed_link_incidences=graph["incidences"], cpu_seconds=process_time() - started)
    save(f"{args.stage}_{args.scope}_tagged", result)
    print(args.stage, args.scope, result["status"], result["cpu_seconds"],
          {d: result[d]["forced_pairs"] for d in ("field", "integers") if d in result},
          result.get("completion", {}))


if __name__ == "__main__":
    main()
