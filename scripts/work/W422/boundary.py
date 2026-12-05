"""Construct size-68 witnesses by pinning the four-component bucket charts."""

from collections import Counter, defaultdict
from itertools import combinations, product
from random import Random
import subprocess
from time import monotonic, process_time

from classify import (GENERATED, RESULTS, all_cpu, load, model, store, value,
                      words_from_audit)
from frontier_replay import link_set
from repair_audit import Independent, archive_eye
from smaller import read_forms


def keys(forms, cards):
    return sorted({v for card in cards for v in forms[card]})


def lift_buckets(small, factors, capacity, rng, warm):
    """Restore private glyphs after sampling the shared small coordinates."""
    q = factors[0]
    assert all(factor == q for factor in factors)
    width = len(factors)
    active, deferred, _ = model.peel(small, q)
    variables = keys(small, active)
    all_sites = tuple(product(range(q), repeat=width))
    load_at = Counter()
    sites = {}
    params = [dict() for _ in factors]
    for i, vector in enumerate(params):
        for v in variables:
            if warm is None:
                vector[v] = rng.randrange(q)
            else:
                vector[v] = warm[v][i]
    for card in active:
        g = tuple(value(small[card], vector, q) for vector in params)
        sites[card] = g
        load_at[card[0], g] += 1
        if load_at[card[0], g] > capacity:
            return None
    for card, variable in reversed(deferred):
        panel = card[0]
        at = min(load_at[panel, g] for g in all_sites)
        if at >= capacity:
            return None
        possible = [g for g in all_sites if load_at[panel, g] == at]
        g = possible[rng.randrange(len(possible))]
        inverse = pow(small[card][variable], -1, q)
        for i, vector in enumerate(params):
            previous = value(small[card], vector, q)
            updated = vector.get(variable, 0) + (g[i] - previous) * inverse
            vector[variable] = updated % q
        sites[card] = g
        load_at[panel, g] += 1
    assert sites == {card: tuple(value(form, vector, q) for vector in params)
                     for card, form in small.items()}
    return sites


def conditional_forms(forms, small_sites):
    tags = {card: ((card[0], small_sites[card]), card[1]) for card in forms}
    return {tags[card]: form for card, form in forms.items()}, tags


def complete_large(forms, small_sites, prime, preferred, local_cpu, exact_cpu, seed):
    tagged, tags = conditional_forms(forms, small_sites)
    active, deferred_cards, _ = model.peel(tagged, prime)
    count = defaultdict(set)
    for tag in active:
        expression = tuple(sorted(tagged[tag].items()))
        if expression in count[tag[0]]:
            return None, {"status": "FORCED_PAIR", "cpu": 0}
        count[tag[0]].add(expression)
    weights = model.constraint_forms(tagged, active, prime, weighted=True)
    core, deferred_variables = model.peel_constraints(sorted(weights), prime)
    variables = sorted({v for row in core for v, _ in row})
    indices = {v: i for i, v in enumerate(variables)}
    fixed, components = model.normalization(core, variables)
    scales = {root: pow(preferred[v], -1, prime) for root, v in fixed.items()
              if preferred.get(v, 0)}
    sample = [preferred[v] * scales.get(components[v], 1) % prime if v in preferred else -1
              for v in variables]
    lines = [f"{prime} {len(variables)} {len(core)} {len(fixed)}", " ".join(map(str, sample)),
             " ".join(str(indices[v]) for v in fixed.values())]
    for row in core:
        lines.append(" ".join([str(len(row)), str(weights[row]),
                               *(f"{indices[v]} {c}" for v, c in row)]))
    proc = subprocess.run([str(GENERATED / "complete_weighted"), str(local_cpu), str(exact_cpu), str(seed)],
                          input="\n".join(lines) + "\n", text=True, capture_output=True, check=True)
    summary, *records = proc.stdout.splitlines()
    status, _, nodes, best, cpu, weighted, *_ = summary.split()
    out = {"status": status, "core_pairs": len(core), "core_variables": len(variables),
           "cpu": float(cpu), "exact_nodes": int(nodes), "best_pairs": int(best),
           "weighted_cost": int(weighted)}
    if status != "FEASIBLE":
        return None, out
    parameters = dict(preferred)
    assignment = list(map(int, records[0].split()))
    assert len(assignment) == len(variables)
    parameters.update(zip(variables, assignment))
    for v, conditions in reversed(deferred_variables):
        forbidden = set()
        for row in conditions:
            expr = dict(row)
            coefficient = expr.pop(v)
            forbidden.add(-value(expr, parameters, prime) * pow(coefficient, -1, prime) % prime)
        if parameters.get(v, 0) in forbidden:
            parameters[v] = next(i for i in range(prime) if i not in forbidden)
    occupied = defaultdict(set)
    for tag in active:
        coordinate = value(tagged[tag], parameters, prime)
        assert coordinate not in occupied[tag[0]]
        occupied[tag[0]].add(coordinate)
    for tag, v in reversed(deferred_cards):
        coordinate = value(tagged[tag], parameters, prime)
        used = occupied[tag[0]]
        if coordinate in used:
            pos = next(i for i in range(prime) if i not in used)
            parameters[v] = (parameters.get(v, 0) + (pos - coordinate)
                             * pow(tagged[tag][v], -1, prime)) % prime
            coordinate = pos
        used.add(coordinate)
    coords = {card: value(tagged[tag], parameters, prime) for card, tag in tags.items()}
    assert len({(tag[0], coords[card]) for card, tag in tags.items()}) == len(forms)
    return coords, out


def stripe_add(first, second, factors, sign=1):
    return tuple((a + sign * b) % q for a, b, q in zip(first, second, factors))


def witness(audit, kept, coords, factors):
    labels = audit.labels(kept)
    groups = tuple(product(*(range(q) for q in factors)))
    zero = groups[0]
    shifts = {}
    for p, row in enumerate(audit.rows):
        for t in range(1, len(row)):
            delta = stripe_add(coords[p, row[t]], coords[p, row[t - 1]], factors, -1)
            assert shifts.setdefault(labels[p, t + 1], delta) == delta
    for p in range(len(audit.rows)):
        shifts.setdefault(labels[p, 1], zero)
    decks = []
    for p, row in enumerate(audit.rows):
        start = stripe_add(coords[p, row[0]], shifts[labels[p, 1]], factors, -1)
        occupied = {stripe_add(coords[p, glyph], start, factors, -1): glyph for glyph in set(row)}
        assert len(occupied) == len(set(row))
        unused = iter(sorted(audit.alphabet - set(row)))
        decks.append([occupied[g] if g in occupied else next(unused) for g in groups]
                     + [next(unused) for _ in range(len(audit.alphabet) - len(groups))])
    return {"factors": factors, "reset_decks": decks, "action_vectors": sorted(shifts.items())}


def replay(audit, kept, result):
    """Check explicit deck permutations and independently reconstruct inverse paths."""
    factors = result["factors"]
    sites = tuple(product(*(range(q) for q in factors)))
    ids = {site: i for i, site in enumerate(sites)}
    size = len(audit.alphabet)
    vectors = {label: tuple(vector) for label, vector in result["action_vectors"]}
    words = words_from_audit(audit, kept)
    assert set(vectors) == set().union(*words)
    maps = {v: tuple(ids[tuple((x + y) % q for x, y, q in zip(site, v, factors))]
                     for site in sites) + tuple(range(len(sites), size)) for v in set(vectors.values())}
    assert all(set(table) == set(range(size)) for table in maps.values())
    for a, b in combinations(maps.values(), 2):
        assert all(a[b[i]] == b[a[i]] for i in range(size))
    reach, todo = {0}, [0]
    while todo:
        i = todo.pop()
        for table in maps.values():
            j = table[i]
            if j not in reach:
                reach.add(j)
                todo.append(j)
    assert len(reach) == len(sites)
    deck_reads = inverse_reads = 0
    for row, word, reset in zip(audit.rows, words, result["reset_decks"]):
        assert set(reset) == audit.alphabet and len(reset) == size
        deck = reset
        inverse = {glyph: at for at, glyph in enumerate(reset)}
        for glyph, label in zip(row, word):
            perm = maps[vectors[label]]
            deck = [deck[i] for i in perm]
            assert deck[0] == glyph
            deck_reads += 1
            new_positions = {old: new for new, old in enumerate(perm)}
            inverse = {g: new_positions[old] for g, old in inverse.items()}
            assert inverse[glyph] == 0
            inverse_reads += 1
    for col in kept:
        assert len({vectors[words[p][t - 1]] for p, t in audit.columns[col]}) == 1
    return {"deck_reads": deck_reads, "inverse_reads": inverse_reads, "orbit": len(reach),
            "links": len(link_set(audit, set(audit.columns) - kept)), "maps": len(maps)}


def brute_large(forms, small, prime):
    variables = keys(forms, forms)
    for digits in product(range(prime), repeat=len(variables)):
        params = dict(zip(variables, digits))
        chart = {(p, small[p, g], value(form, params, prime)) for (p, g), form in forms.items()}
        if len(chart) == len(forms):
            return True
    return False


def qualify():
    forms = {(0, g): {v: 1 for v in range(1, g + 1)} for g in range(4)}
    small = {(0, g): (g // 2, g % 2) for g in range(4)}
    impossible = {(0, 0): {}, (0, 1): {}, (0, 2): {1: 1}, (0, 3): {2: 1}}
    same_small = {**small, (0, 1): (0, 0)}
    for prime in (3, 5):
        for trial, partition in ((forms, small), (forms, same_small), (impossible, same_small)):
            coords, report = complete_large(trial, partition, prime, {}, 0, .2, 42268)
            assert (coords is not None) == brute_large(trial, partition, prime)
            if coords is None:
                assert report["status"] == "FORCED_PAIR"
    factors = (2, 2, 3)
    sites = tuple(product(*(range(q) for q in factors)))
    row_a = tuple(range(12))
    row_b = tuple((5 * i + 1) % 12 for i in range(12))
    audit = Independent((row_a, row_b), {0: ((0, 2), (1, 2))}, ())
    trace = witness(audit, {0}, {(p, g): sites[t] for p, row in enumerate(audit.rows)
                                  for t, g in enumerate(row)}, factors)
    assert replay(audit, {0}, trace)["orbit"] == 12
    broken = {**trace, "reset_decks": [list(deck) for deck in trace["reset_decks"]]}
    broken["reset_decks"][0][0], broken["reset_decks"][0][1] = (
        broken["reset_decks"][0][1], broken["reset_decks"][0][0])
    try:
        replay(audit, {0}, broken)
    except AssertionError:
        pass
    else:
        raise AssertionError("corrupt smaller-orbit witness accepted")
    return {"exact_bucket_controls": 6, "product_decks": 2, "bad_read_rejected": True}


def run():
    start, wall_start = all_cpu(), monotonic()
    controls = qualify()
    frontier = load(RESULTS / "frontier.json")["combined_masks"]
    audit, _ = archive_eye()
    classified = load(RESULTS / "classification.json")["decisions"]
    old = {tuple(row["deletions"]): row for row in classified if row["status"] == "FEASIBLE"}
    output = {"controls": controls, "attempts": []}
    stop = start + 1450
    for index, mask in enumerate(frontier):
        if all_cpu() >= stop - 25:
            break
        kept = set(audit.columns) - set(mask)
        projected = {q: read_forms(audit, kept, q, process_time() + 10)[0] for q in (2, 4, 17)}
        cards = tuple(projected[17])
        source = min(old, key=lambda x: (len(set(x) ^ set(mask)), x))
        source_decks = old[source]["witness"]["reset_decks"]
        prior_coordinates = {}
        for p, (row, deck) in enumerate(zip(audit.rows, source_decks)):
            index_of = {glyph: t for t, glyph in enumerate(deck)}
            for g in set(row):
                prior_coordinates[p, g] = (index_of[g] - index_of[row[0]]) % 83
        for type_index, small_factors in enumerate(((4,), (2, 2))):
            seed = 42268000 + 1000 * index + 100 * type_index
            random = Random(seed)
            report = {"mask": mask, "factors": (*small_factors, 17), "seed": seed,
                      "source": source, "draws": 0, "counts": {}, "best_pair_violation": None,
                      "status": "UNKNOWN"}
            counts = Counter()
            small_q = small_factors[0]
            if type_index == 0:
                warm_small = {v: (prior_coordinates[card] % 4,) for v, card in enumerate(cards, 1)}
            else:
                warm_small = {v: divmod(prior_coordinates[card] % 4, 2)
                              for v, card in enumerate(cards, 1)}
            warm_large = {v: prior_coordinates[card] % 17 for v, card in enumerate(cards, 1)}
            balanced = 0
            began = all_cpu()
            for draw in range(1536):
                if balanced >= 48 or all_cpu() >= stop - 4:
                    break
                report["draws"] += 1
                bucket = lift_buckets(projected[small_q], small_factors, 17, random,
                                      warm_small if draw == 0 else None)
                if bucket is None:
                    counts["UNBALANCED"] += 1
                    continue
                balanced += 1
                positions, check = complete_large(projected[17], bucket, 17, warm_large, 1.5, .5,
                                                  seed + balanced - 1)
                counts[check["status"]] += 1
                best = check.get("best_pairs", 2 ** 31 - 1)
                if best < (report["best_pair_violation"] if report["best_pair_violation"] is not None
                           else 2 ** 31 - 1):
                    report["best_pair_violation"] = best
                if positions is not None:
                    coords = {card: (*bucket[card], positions[card]) for card in cards}
                    catalog = witness(audit, kept, coords, report["factors"])
                    report.update(status="FEASIBLE", witness=catalog, replay=replay(audit, kept, catalog))
                    break
            report.update(counts=counts, balanced=balanced, aggregate_cpu=all_cpu() - began)
            output["attempts"].append(report)
            output.update(aggregate_cpu=all_cpu() - start, wall_seconds=monotonic() - wall_start)
            store(RESULTS / "boundary.json", output)
            print(mask, report["factors"], report["status"], balanced, counts, flush=True)


if __name__ == "__main__":
    run()
