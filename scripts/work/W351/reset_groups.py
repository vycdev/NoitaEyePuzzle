"""Find how few initial decks can satisfy a compatible repaired catalogue."""

import argparse
from collections import Counter, defaultdict
from itertools import permutations
import json
import resource
from time import process_time

from screen import RECIPES, RESULTS, graph_inputs, save
from split_start import BudgetReached, build_field, build_integers, checkpoint, integer_form, original_terms
from tagged_decks import solve_projected, verify_physical


def ordered_partitions(count):
    def extend(prefix, groups):
        if len(prefix) == count:
            yield prefix
        else:
            for label in range(groups + 1):
                yield from extend((*prefix, label), max(groups, label + 1))

    return sorted(extend((), 0), key=lambda pattern: (max(pattern), pattern))


def independent_partitions(count):
    """Enumerate actual blocks by choosing subsets containing the first remaining panel."""
    def partition(remaining):
        if not remaining:
            yield ()
        else:
            first = remaining & -remaining
            optional = remaining - first
            subset = optional
            while True:
                block = first | subset
                for other in partition(remaining ^ block):
                    yield (block, *other)
                if subset == 0:
                    break
                subset = (subset - 1) & optional

    for blocks in partition((1 << count) - 1):
        labels = [None] * count
        for group, block in enumerate(blocks):
            for p in range(count):
                if (block >> p) & 1:
                    labels[p] = group
        yield tuple(labels)


def joins(count, bundles):
    current = list(range(count))
    for bundle in bundles:
        found = {current[p] for p in bundle}
        root = min(found)
        current = [root if old in found else old for old in current]
    renumber = {}
    return tuple(renumber.setdefault(label, len(renumber)) for label in current)


def grouped_rows(words, rows, labels):
    cards = tuple(sorted({(labels[p], g) for p, row in enumerate(rows) for g in row}))
    indices = {card: i for i, card in enumerate(cards, 1)}
    generators, refs = [], []
    representative = {}
    for p, (word, row) in enumerate(zip(words, rows)):
        previous = 0
        for t, (a, glyph) in enumerate(zip(word, row), 1):
            current = indices[labels[p], glyph]
            q, u, old_previous, old_current = representative.setdefault(a, (p, t, previous, current))
            if (previous, current) != (old_previous, old_current):
                weights = Counter((current, old_previous))
                weights.subtract((previous, old_current))
                generators.append({i: value for i, value in weights.items() if i and value})
                refs.append(((p, t), (q, u)))
            previous = current
    return cards, generators, refs


def replay(proof, words, rows, labels):
    """Original literal prefix coefficients under a declared grouping."""
    balance = Counter()
    cells = set()
    for p, t, coefficient in proof["terms"]:
        assert (p, t) not in cells and 0 <= p < len(words) and 1 <= t <= len(words[p]) and coefficient
        cells.add((p, t))
        balance["glyph", labels[p], rows[p][t - 1]] += coefficient
        for action, count in Counter(words[p][:t]).items():
            balance["action", action] -= coefficient * count
    (p, a), (q, b) = proof["cards"]
    assert a != b and labels[p] == labels[q]
    balance["glyph", labels[p], a] -= 1
    balance["glyph", labels[q], b] += 1
    assert not any(balance.values())
    return len(cells)


def core(terms, pair, rows, labels):
    weights = Counter()
    for p, t, value in terms:
        weights[p, rows[p][t - 1]] += value
    panel_terms = defaultdict(list)
    for (p, glyph), value in weights.items():
        if value:
            panel_terms[labels[p], glyph].append(p)
    representatives = [min(panel_terms[g]) for g in pair]
    bundles = list(panel_terms.values()) + [representatives]
    proof = {"cards": [[p, glyph] for p, (_, glyph) in zip(representatives, pair)], "terms": terms}
    return {"partition": joins(len(rows), bundles), "proof": proof}


def obstruction(cards, generators, refs, words, rows, labels, deadline):
    system = build_integers(generators, deadline)
    pivots = sorted(system.basis.items(), reverse=True)
    by_group = defaultdict(dict)
    for i, card in enumerate(cards, 1):
        checkpoint(deadline)
        form = integer_form(i, pivots)
        known = by_group[card[0]]
        if form in known:
            previous = known[form]
            assert previous < i
            valid, lineage = system.reduce({previous: 1, i: -1}, with_proof=True)
            assert valid
            terms = original_terms(lineage, refs, None)
            return core(terms, (cards[previous - 1], card), rows, labels)
        known[form] = i
    return None


def coarsens(pattern, required):
    mapping = {}
    return all(mapping.setdefault(a, b) == b for a, b in zip(required, pattern))


def keeps_pairs(partition, pairs):
    return all(partition[i] == partition[j] for i, j in pairs)


def completion(cards, generators, words, rows, other_words, other_rows, labels, modulus, alphabet, seed,
               deadline, warm_decks=None, dfs_seconds=5):
    field = build_field(generators, modulus, deadline)
    forms = {card: field.reduce({i: 1})[0] for i, card in enumerate(cards, 1)}
    preferred = None
    if warm_decks is not None:
        observed_first = {}
        for p, row in enumerate(rows):
            for glyph in row:
                observed_first.setdefault((labels[p], glyph), p)
        preferred = {i: warm_decks[observed_first[card]].index(card[1])
                     for i, card in enumerate(cards, 1)}
    coords, statistics = solve_projected(forms, cards, modulus, seed, deadline, preferred, dfs_seconds)
    if coords is None:
        return None
    d = {}
    for p, (word, row) in enumerate(zip(words, rows)):
        previous = 0
        for a, glyph in zip(word, row):
            coordinate = coords[labels[p], glyph]
            shift = (coordinate - previous) % modulus
            assert d.setdefault(a, shift) == shift
            previous = coordinate
    observed = defaultdict(dict)
    for (label, glyph), coordinate in coords.items():
        assert coordinate not in observed[label]
        observed[label][coordinate] = glyph
    decks = {}
    for label, used in observed.items():
        free = iter(sorted(set(alphabet) - set(used.values())))
        decks[label] = tuple(used[i] if i in used else next(free) for i in range(len(alphabet)))
    witness = {"reset_decks": [decks[group] for group in labels], "action_scalars": sorted(d.items()),
               "orbit_size": modulus}
    verified = verify_physical(witness, other_words, other_rows, alphabet)
    assert len(set(decks.values())) <= max(labels) + 1
    return {"witness": witness, "replay": verified, "solver": statistics}


def screen(words, rows, other_words, other_rows, prime, alphabet, base_seed, deadline, max_trials=650):
    started = process_time()
    partitions = ordered_partitions(len(rows))
    by_count = Counter()
    proof_cores, requirements, counters, unknown = [], [], defaultdict(Counter), []
    result = {}
    trials = 0
    try:
        for labels in partitions:
            checkpoint(deadline)
            n = max(labels) + 1
            by_count[n] += 1
            if any(keeps_pairs(labels, requirements[i]) for i in range(len(requirements))):
                counters[n]["covered"] += 1
                continue
            if trials == max_trials:
                raise BudgetReached
            trials += 1
            counters[n]["tested"] += 1
            cards, generators, refs = grouped_rows(words, rows, labels)
            proof = obstruction(cards, generators, refs, words, rows, labels, deadline)
            if proof:
                minimal = proof["partition"]
                assert coarsens(labels, minimal)
                replay(proof["proof"], other_words, other_rows, minimal)
                pair_constraints = tuple((i, minimal.index(g)) for i, g in enumerate(minimal)
                                         if i != minimal.index(g))
                proof_cores.append(proof)
                requirements.append(pair_constraints)
                counters[n]["proved"] += 1
                continue
            try:
                trial = completion(cards, generators, words, rows, other_words, other_rows,
                                   labels, prime, alphabet, base_seed + by_count[n] - 1,
                                   min(deadline, process_time() + 5))
            except BudgetReached:
                trial = None
            if trial:
                result["selected"] = {"partition": labels, **trial}
                break
            unknown.append(labels)
            counters[n]["unresolved"] += 1
    except BudgetReached:
        result["capped"] = True
    result.update({"proof_cores": proof_cores, "tested": trials, "groups": dict(counters),
                   "unresolved": unknown, "cpu_seconds": process_time() - started})
    return result


def independent_cover(result, rows, words, alphabet, deadline=float("inf")):
    proof_cores = result["proof_cores"]
    for proof in proof_cores:
        checkpoint(deadline)
        replay(proof["proof"], words, rows, proof["partition"])
    schemas = [tuple((i, core["partition"].index(g)) for i, g in enumerate(core["partition"])
                     if i != core["partition"].index(g)) for core in proof_cores]
    selected = result.get("selected")
    if selected:
        decks = selected["witness"]["reset_decks"]
        assert all(decks[p] == decks[selected["partition"].index(g)] for p, g in enumerate(selected["partition"]))
        assert verify_physical(selected["witness"], words, rows, alphabet) == selected["replay"]
        upper = len(set(map(tuple, decks)))
    else:
        upper = len(rows)
    totals, covered = Counter(), Counter()
    for labels in independent_partitions(len(rows)):
        checkpoint(deadline)
        n = max(labels) + 1
        totals[n] += 1
        if n < upper and any(keeps_pairs(labels, schema) for schema in schemas):
            covered[n] += 1
    lower = next((size for size in range(1, upper) if totals[size] != covered[size]), upper)
    return {"lower_bound": lower, "upper_bound": upper, "exact": lower == upper,
            "partitions_by_group_count": totals, "covered_below_witness": covered}


def controls():
    partition_counts = []
    for n in range(1, 7):
        first, second = ordered_partitions(n), tuple(independent_partitions(n))
        assert set(first) == set(second) and len(first) == len(second)
        partition_counts.append(len(first))
    output = {"partitions_through_six": partition_counts, "fixtures": []}
    for prime in (3, 5):
        sites = tuple(range(prime))
        decks = [sites, sites[1:] + sites[:1], sites[::-1]]
        word = (0,) * prime
        words = (word,) * 3
        for required in (2, 3):
            used = [decks[0], decks[0] if required == 2 else decks[1], decks[2]]
            rows = tuple(tuple(d[(t + 1) % prime] for t in range(prime)) for d in used)
            exact_physical = []
            for labels in independent_partitions(3):
                for shift in range(prime):
                    group_rows = [{tuple(deck[(t + 1) * shift % prime] for t in range(prime))
                                   for deck in permutations(sites)} for _ in range(max(labels) + 1)]
                    if all(row in group_rows[labels[p]] for p, row in enumerate(rows)) and all(
                            rows[p] == rows[labels.index(g)] for p, g in enumerate(labels)):
                        exact_physical.append(max(labels) + 1)
                        break
            minimum = min(exact_physical)
            assert minimum == required
            result = screen(words, rows, words, rows, prime, sites, 35200, float("inf"))
            audit = independent_cover(result, rows, words, sites)
            assert audit["exact"] and audit["lower_bound"] == minimum
            output["fixtures"].append({"size": prime, "distinct_decks": minimum,
                                       "tested": result["tested"], **audit})
    return output


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("controls", *RECIPES))
    parser.add_argument("scope", nargs="?", choices=("all", "anchor"))
    args = parser.parse_args()
    if args.stage == "controls":
        data = controls()
        save("reset_group_controls", data)
        print(data)
        return
    start = process_time()
    resource.setrlimit(resource.RLIMIT_CPU, (180, 180))
    old = json.loads((RESULTS / f"{args.stage}_{args.scope}_tagged.json").read_text())
    assert old["status"] == "FEASIBLE"
    words, rows, other_words, other_rows, graph = graph_inputs(args.stage, args.scope)
    alphabet = tuple(sorted(set().union(*rows)))
    data = screen(words, rows, other_words, other_rows, 83, alphabet, old["seed"] + 200, start + 160)
    data.update(catalogue=args.stage, scope=args.scope, checked_links=graph["direct_links"])
    name = f"{args.stage}_{args.scope}_reset_groups"
    save(name, data)
    data = json.loads((RESULTS / f"{name}.json").read_text())
    try:
        data["independent_replay"] = independent_cover(data, other_rows, other_words, alphabet, start + 178)
    except BudgetReached:
        data["replay_capped"] = True
    data["cpu_seconds"] = process_time() - start
    save(name, data)
    print(args.stage, args.scope, data.get("independent_replay"), data["tested"], data["cpu_seconds"])


if __name__ == "__main__":
    main()
