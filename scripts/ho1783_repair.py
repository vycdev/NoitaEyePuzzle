"""Exact local repair around the opened 1,006-glyph practice proposal."""
from collections import Counter, defaultdict
from itertools import combinations
from time import process_time

from jl1778_data import used_counts
from jl1778_legal import legal
from jl1778_outer import complete
from jl1778_signal import Residual, legal_replacements

N = 83
SUPPORT = 12
RELEASED_ROWS = 4
TRACE_DEPTH = 12


def route_evidence(packet, sites, reset, rows):
    scores = defaultdict(Counter)
    misses = 0
    for letters, cipher in zip(packet["crib"], packet["ciphertext"], strict=True):
        deck = reset
        for clock, (letter, glyph) in enumerate(zip(letters, cipher, strict=True)):
            read = sites[letter]
            if deck[read] != glyph:
                misses += 1
                selected, wanted = read, deck.index(glyph)
                for depth, update in enumerate(reversed(letters[max(0, clock - TRACE_DEPTH):clock]), 1):
                    row = rows[update]
                    if update:
                        for site in (selected, wanted, row[selected], row[wanted]):
                            scores[update][site] += TRACE_DEPTH + 1 - depth
                    selected, wanted = (row[selected] + 1) % N, (row[wanted] + 1) % N
            deck = [deck[(old + 1) % N] for old in rows[letter]]
    return misses, scores


def local_rows(support):
    """Every legal row acting only on the given support, in local coordinates."""
    size = len(support)
    identity = tuple(range(size))
    yield identity
    for a, b, c in combinations(identity, 3):
        for b, c in ((b, c), (c, b)):
            row = list(identity)
            row[a], row[b], row[c] = b, c, a
            yield tuple(row)
    for a, b, c, d in combinations(identity, 4):
        for b, c, d in ((b, c, d), (c, b, d), (d, b, c)):
            row = list(identity)
            row[a], row[b], row[c], row[d] = b, a, d, c
            yield tuple(row)


def repair(data, seconds):
    from ortools.sat.python import cp_model

    start = process_time()
    packet, original = (data[k] for k in ("packet", "archive"))
    reset, rows, original_sites = (original[k] for k in ("reset", "moves", "sites"))
    assert all(legal(row, x, N, "L1249") for x, row in enumerate(rows))
    misses, evidence = route_evidence(packet, original_sites, reset, rows)
    assert misses == 21
    banks = [original_sites]
    observed = sorted(used_counts(packet))
    observed_sites = [original_sites[x] for x in observed]
    residual = Residual(packet)
    for index, x in enumerate(observed):
        for site in legal_replacements(observed_sites, index):
            if site == original_sites[x]:
                continue
            partial = dict(zip(observed, observed_sites, strict=True)) | {x: site}
            candidate = complete(partial, packet["a"])
            if residual.score(candidate)[0] == 0:
                banks.append(candidate)
    # Give the four rows most implicated by short backward traces a new sparse
    # move on their strongest local coordinates, retaining their archived support.
    changed_rows = sorted(evidence, key=lambda x: (-sum(evidence[x].values()), x))[:RELEASED_ROWS]
    supports = {}
    for x in changed_rows:
        old = [i for i, dest in enumerate(rows[x]) if i != dest]
        suggested = sorted(range(N), key=lambda i: (-evidence[x][i], i))
        supports[x] = sorted((old + [i for i in suggested if i not in old])[:SUPPORT])

    model = cp_model.CpModel()
    select = model.new_int_var(0, len(banks) - 1, "bank")
    hint = data["best_ranked_bank"]
    aimed = next((i for i, bank in enumerate(banks) if all(bank[x] == hint[x] for x in observed)), 0)
    model.add_hint(select, aimed)
    q = [model.new_int_var(0, N - 1, f"q{r}") for r in range(N)]
    model.add_all_different(q)
    for variable, name in zip(q, reset, strict=True):
        model.add_hint(variable, name)

    move, read_indices, positions = {}, {}, {}
    for x, support in supports.items():
        size = len(support)
        move[x] = [model.new_int_var(0, size - 1, f"row{x}_{r}") for r in support]
        model.add_allowed_assignments(move[x], list(local_rows(support)))
        for r, variable in zip(support, move[x], strict=True):
            model.add_hint(variable, support.index(rows[x][r]))
    for x in observed:
        possible = sorted({bank[x] for bank in banks})
        positions[x] = possible
        if len(possible) > 1:
            index = model.new_int_var(0, len(possible) - 1, f"read{x}")
            model.add_element(select, [possible.index(bank[x]) for bank in banks], index)
            read_indices[x] = index

    decks = {(): q}
    variable_states = 0
    for text, cipher in zip(packet["crib"], packet["ciphertext"], strict=True):
        history = ()
        for clock, (x, glyph) in enumerate(zip(text, cipher, strict=True)):
            deck = decks[history]
            if x in read_indices:
                model.add_element(read_indices[x], [deck[r] for r in positions[x]], glyph)
            else:
                model.add(deck[positions[x][0]] == glyph)
            following = history + (x,)
            if clock + 1 < len(text) and following not in decks:
                if x not in move:
                    decks[following] = [deck[(source + 1) % N] for source in rows[x]]
                else:
                    support = supports[x]
                    before = [deck[(source + 1) % N] for source in support]
                    next_deck = deck[1:] + deck[:1]
                    for target, index in zip(support, move[x], strict=True):
                        after = model.new_int_var(0, N - 1, "")
                        model.add_element(index, before, after)
                        next_deck[target] = after
                        variable_states += 1
                    decks[following] = next_deck
            history = following

    solver = cp_model.CpSolver()
    solver.parameters.num_workers = 1
    solver.parameters.random_seed = 1783
    solver.parameters.max_time_in_seconds = max(0.01, seconds - (process_time() - start) - 1)
    verdict = solver.solve(model)
    result = dict(status=solver.status_name(verdict), banks=len(banks), released_rows=changed_rows,
                  reader_choice="Original or any hard-compatible single used-site replacement. "
                                "Unused sites are completed to maintain non-adjacency.",
                  fixed_outside_supports=True, supports=supports, states=len(decks),
                  variable_states=variable_states, conflicts=solver.num_conflicts,
                  branches=solver.num_branches, solver_wall_seconds=solver.wall_time)
    if verdict in (cp_model.OPTIMAL, cp_model.FEASIBLE):
        found_rows = [row.copy() for row in rows]
        for x, support in supports.items():
            for r, variable in zip(support, move[x], strict=True):
                found_rows[x][r] = support[solver.value(variable)]
        result.update(status="CERTIFIED", sites=banks[solver.value(select)],
                      key=dict(q=[solver.value(x) for x in q], T=found_rows, plaintext=packet["crib"]))
    return result
