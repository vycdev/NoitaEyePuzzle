"""Exact vocabulary-coverage bound for the one-letter explanation of marked edges."""

from collections import Counter, defaultdict
from itertools import product
import json
from math import prod
from time import perf_counter

from audit import seeded, source, word_slices
from power import BULK, hash_file, protocol_hash, read


OUT = BULK.parents[1] / "results/work/W409"
HEADER = "### Follow-up 7 — Give the one-letter rival its strongest finite lexical fit"
SIDE_CAP = 200_000
ELIMINATION_CAP = 1_000_000


class CapReached(Exception):
    pass


def dictionary_indices(vocabulary):
    starts, ends, both = defaultdict(set), defaultdict(set), defaultdict(set)
    for word in vocabulary:
        starts[word[1:]].add(word[0])
        ends[word[:-1]].add(word[-1])
        if len(word) >= 2:
            both[word[1:-1]].add((word[0], word[-1]))
    return starts, ends, both


def factors(word_counts, expansions, index):
    variables = set()
    unary, binary = defaultdict(Counter), defaultdict(Counter)
    for word, count in word_counts.items():
        tags = tuple(symbol for symbol in word if symbol in expansions)
        variables.update(tags)
        assert 1 <= len(tags) <= 2 and len(set(tags)) == len(tags)
        if len(tags) == 2:
            assert (word[0], word[-1]) == tags and tags[0][0] == "P" and tags[1][0] == "S"
            for choice in index[2].get("".join(word[1:-1]), ()):
                binary[tags][choice] += count
        elif word[0] == tags[0]:
            assert tags[0][0] == "P"
            for choice in index[0].get("".join(word[1:]), ()):
                unary[tags[0]][choice] += count
        else:
            assert word[-1] == tags[0] and tags[0][0] == "S"
            for choice in index[1].get("".join(word[:-1]), ()):
                unary[tags[0]][choice] += count
    return variables, dict(unary), dict(binary)


def remask(word_counts, expansions, vocabulary):
    by_length = defaultdict(list)
    for word in vocabulary:
        by_length[len(word)].append(word)
    unary, binary = defaultdict(Counter), defaultdict(Counter)
    variables = set()
    for word, count in word_counts.items():
        marked = [i for i, symbol in enumerate(word) if symbol in expansions]
        tags = tuple(word[i] for i in marked)
        variables.update(tags)
        frozen = [(i, symbol) for i, symbol in enumerate(word) if symbol not in expansions]
        for candidate in by_length[len(word)]:
            if all(candidate[i] == symbol for i, symbol in frozen):
                replacement = tuple(candidate[i] for i in marked)
                if len(marked) == 1:
                    unary[tags[0]][replacement[0]] += count
                else:
                    binary[tags][replacement] += count
    return variables, dict(unary), dict(binary)


def domains(variables, unary, binary, alphabet):
    from_table = {tag: set(unary.get(tag, ())) for tag in variables}
    for (prefix, suffix), table in binary.items():
        for first, last in table:
            from_table[prefix].add(first)
            from_table[suffix].add(last)
    choices = {}
    for tag in sorted(variables):
        supported = from_table[tag]
        zero_choices = set(alphabet) - supported
        guaranteed = {min(zero_choices)} if zero_choices else set()
        assert supported <= set(alphabet)
        choices[tag] = sorted(supported | guaranteed)
    return choices


def clusters(variables, pairs):
    adjacency = defaultdict(set)
    for first, second in pairs:
        adjacency[first].add(second)
        adjacency[second].add(first)
    active = set(variables)
    while active:
        component = {min(active)}
        unseen = list(component)
        while unseen:
            tag = unseen.pop()
            next_tags = adjacency[tag] - component
            component.update(next_tags)
            unseen.extend(sorted(next_tags))
        yield component
        active -= component


def value(assignment, unary, binary):
    return sum(table.get(assignment[tag], 0) for tag, table in unary.items()) + \
        sum(table.get((assignment[a], assignment[b]), 0) for (a, b), table in binary.items())


def bipartite(variables, unary, binary, choices):
    mapping = {}
    maximum, work, largest = 0, 0, 0
    for members in clusters(variables, binary):
        partitions = [sorted(tag for tag in members if tag.startswith(side)) for side in "PS"]
        enumerated, solved = sorted(partitions, key=lambda group: prod(len(choices[tag]) for tag in group))
        attempts = prod(len(choices[tag]) for tag in enumerated)
        if attempts > SIDE_CAP:
            raise CapReached(f"component side has {attempts} candidates")
        largest = max(largest, attempts)
        work += attempts
        local_best = -1
        connected = {tag: [(pair, table) for pair, table in binary.items() if tag in pair] for tag in solved}
        for combination in product(*(choices[tag] for tag in enumerated)):
            current = dict(zip(enumerated, combination))
            total = sum(unary.get(tag, {}).get(current[tag], 0) for tag in enumerated)
            for tag in solved:
                counts = {}
                for letter in choices[tag]:
                    count = unary.get(tag, {}).get(letter, 0)
                    for (left, right), table in connected[tag]:
                        pair = (letter, current[right]) if tag == left else (current[left], letter)
                        count += table.get(pair, 0)
                    counts[letter] = count
                selected = max(counts, key=counts.__getitem__)
                current[tag] = selected
                total += counts[selected]
            if total > local_best:
                local_best = total
                best_mapping = current
        maximum += local_best
        mapping.update(best_mapping)
    assert value(mapping, unary, binary) == maximum
    return maximum, mapping, work, largest


def eliminate(variables, unary, binary, choice):
    state = [((tag,), {(letter,): n for letter, n in terms.items()}) for tag, terms in unary.items()]
    state.extend((pair, terms) for pair, terms in binary.items())
    active = set(variables)
    constant = 0
    largest = 0
    while active:
        relevant = {tag: [factor for factor in state if tag in factor[0]] for tag in active}
        neighbors = {tag: sorted({symbol for group, _ in factors_here for symbol in group} - {tag})
                     for tag, factors_here in relevant.items()}
        costs = {tag: prod(len(choice[other]) for other in others) * len(choice[tag]) for tag, others in neighbors.items()}
        selected = min(active, key=lambda tag: (costs[tag], tag))
        largest = max(largest, costs[selected])
        if costs[selected] > ELIMINATION_CAP:
            raise CapReached(f"independent elimination step has {costs[selected]} candidates")
        subset = tuple(neighbors[selected])
        facts = relevant[selected]
        active.remove(selected)
        state = [(scope, terms) for scope, terms in state if selected not in scope]
        collapsed = {}
        for context in product(*(choice[tag] for tag in subset)):
            assignment = dict(zip(subset, context))
            best = 0
            for letter in choice[selected]:
                assignment[selected] = letter
                score = sum(terms.get(tuple(assignment[name] for name in scope), 0) for scope, terms in facts)
                best = max(best, score)
            if best:
                collapsed[context] = best
        if subset and collapsed:
            state.append((subset, collapsed))
        elif not subset:
            constant += collapsed.get((), 0)
    return constant, largest


def expanded_hits(word_counts, expansions, vocabulary):
    matches = 0
    for word, count in word_counts.items():
        expansion = "".join(expansions.get(symbol, symbol) for symbol in word)
        cursor = 0
        replay = []
        for symbol in word:
            plain = expansions.get(symbol, symbol)
            assert expansion[cursor:cursor + len(plain)] == plain
            replay.append(symbol if symbol in expansions else expansion[cursor])
            cursor += len(plain)
        assert cursor == len(expansion) and tuple(replay) == word
        if expansion in vocabulary:
            matches += count
    return matches


def tiny():
    draw = seeded("lexical", "tiny")
    variables = ["P0", "P1", "S0", "S1"]
    alphabet = ("A", "B", "C")
    combinations = list(product(alphabet, repeat=2))
    examined = 0
    for _ in range(96):
        unaries = {tag: {letter: n for letter in alphabet if (n := draw.randrange(3))} for tag in variables}
        binaries = {(a, b): {pair: n for pair in combinations if (n := draw.randrange(3))}
                    for a, b in product(variables[:2], variables[2:])}
        options = domains(variables, unaries, binaries, alphabet)
        direct = max(value(dict(zip(variables, item)), unaries, binaries) for item in product(alphabet, repeat=4))
        first, _, _, _ = bipartite(variables, unaries, binaries, options)
        second, _ = eliminate(variables, unaries, binaries, options)
        assert direct == first == second
        examined += 3 ** 4
    return {"fixture_count": 96, "brute_assignments": examined}


def main():
    start = perf_counter()
    protocol = protocol_hash(HEADER)
    fixtures = tiny()
    views, names, prior = read("allograph_views"), read("allograph_answers"), read("power_answers")
    vocabulary, tables, alphabets = {}, {}, {}
    for edition in ("EN", "FI"):
        words, _ = source(edition)
        vocabulary[edition] = {word for runo in range(1, 17) for word in words[runo]}
        tables[edition] = dictionary_indices(vocabulary[edition])
        alphabets[edition] = sorted({char for runo in words.values() for word in runo for char in word})
    rows = []
    for ticket, (edition, packet, arm) in names["lookup"].items():
        record = prior["editions"][edition]
        naming = record["packets"][packet]["naming"]
        inverse = {label: symbol for symbol, label in naming.items()}
        expansions = {f"{letter}{index}": pair for letter, items in zip("PS", record["inventory"])
                      for index, (pair, _) in enumerate(items)}
        observed = [tuple(inverse[label] for label in word) for body in views[ticket][6:12] for word in word_slices(body)]
        modified = Counter(word for word in observed if any(symbol in expansions for symbol in word))
        count = sum(modified.values())
        pair_hits = expanded_hits(modified, expansions, vocabulary[edition])
        vars_, one, two = factors(modified, expansions, tables[edition])
        assert (vars_, one, two) == remask(modified, expansions, vocabulary[edition])
        opts = domains(vars_, one, two, alphabets[edition])
        row = {"edition": edition, "packet": packet, "arm": arm, "marked_words": count, "two_letter_hits": pair_hits}
        try:
            bound, assignment, work, largest = bipartite(vars_, one, two, opts)
            check, other_largest = eliminate(vars_, one, two, opts)
            assert bound == check == expanded_hits(modified, assignment, vocabulary[edition])
            row.update({"one_letter_max": bound, "maximizer": assignment, "side_assignments": work,
                        "largest_side_component": largest, "largest_elimination_step": other_largest,
                        "preference": count > 0 and 20 * pair_hits >= 7 * count and pair_hits > bound
                        and 20 * (pair_hits - bound) >= 3 * count})
        except CapReached as stopped:
            row.update({"one_letter_max": None, "cap": str(stopped), "preference": None})
        rows.append(row)
    summary = []
    for ed, arm in product(("EN", "FI"), ("compressed", "allograph")):
        relevant = [row for row in rows if (row["edition"], row["arm"]) == (ed, arm)]
        result = {"edition": ed, "arm": arm, "known_pair_hits": sum(row["two_letter_hits"] for row in relevant),
                  "max_one_hits": sum(row["one_letter_max"] or 0 for row in relevant),
                  "total_marked": sum(row["marked_words"] for row in relevant),
                  "preferences": sum(row["preference"] is True for row in relevant),
                  "capped": sum(row["one_letter_max"] is None for row in relevant)}
        summary.append(result)
        print(result)
    output = {"protocol_sha256": protocol, "views_sha256": hash_file(BULK / "allograph_views.json"),
              "answers_sha256": hash_file(BULK / "allograph_answers.json"), "fixtures": fixtures,
              "summary": summary, "rows": rows, "seconds": perf_counter() - start}
    (OUT / "lexical.json").write_text(json.dumps(output, separators=(",", ":")) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
