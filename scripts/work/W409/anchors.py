"""One-letter vocabulary upper bounds with unknown ordinary symbol names."""

from collections import Counter, defaultdict
from functools import lru_cache
from itertools import product
import json
from time import perf_counter

from audit import seeded, source, word_slices
from power import BULK, hash_file, protocol_hash, read


OUT = BULK.parents[1] / "results/work/W409"
HEADER = "### Follow-up 8 — Bound the one-letter explanation with anonymous ordinary names"
RUNGS = (0, 4, 8, 12)
CAP = 200_000


class CapReached(Exception):
    pass


def candidates(word, tags, dictionary_words):
    output = []
    for raw in dictionary_words:
        names = {}
        assigned_letters = set()
        for label, letter in zip(word, raw):
            if label in names:
                if names[label] != letter:
                    break
            elif label not in tags:
                if letter in assigned_letters:
                    break
                assigned_letters.add(letter)
            names[label] = letter
        else:
            output.append(names)
    return output


def independent_candidates(word, tags, vocabulary):
    all_labels = tuple(dict.fromkeys(word))
    ordinary = [i for i, symbol in enumerate(word) if symbol not in tags]
    marked = [i for i, symbol in enumerate(word) if symbol in tags]
    accepted = set()
    for spelling in vocabulary:
        projections = {(word[i], spelling[i]) for i in ordinary}
        if len(projections) != len({word[i] for i in ordinary}) or len(projections) != len({spelling[i] for i in ordinary}):
            continue
        mark_map = {(word[i], spelling[i]) for i in marked}
        if len(mark_map) != len({word[i] for i in marked}):
            continue
        names = dict(projections | mark_map)
        accepted.add(tuple(names[label] for label in all_labels))
    return accepted


def with_anchors(choices, anchors, ordinary):
    anchored_letters = set(anchors.values())
    return [mapping for mapping in choices if all(
        letter == anchors[label] if label in anchors else letter not in anchored_letters
        for label, letter in mapping.items() if label in ordinary)]


def projection(mapping, common, private, letter_bits):
    key = tuple(mapping[label] for label in common)
    # Individual candidate maps are already injective on the ordinary labels.
    return key, sum(letter_bits[mapping[label]] for label in private)


def compatible(left, right, ordinary, letter_bits):
    a, b = left[0].keys(), right[0].keys()
    common = tuple(sorted(a & b))
    left_private, right_private = (a - b) & ordinary, (b - a) & ordinary
    classes = defaultdict(set)
    for mapping in right:
        key, mask = projection(mapping, common, right_private, letter_bits)
        classes[key].add(mask)
    for mapping in left:
        key, mask = projection(mapping, common, left_private, letter_bits)
        if any(not mask & other for other in classes.get(key, ())):
            return True
    return False


def independent_compatible(left, right, ordinary):
    common = sorted(left[0].keys() & right[0].keys())
    shared_ordinary = len(ordinary.intersection(common))
    signatures = defaultdict(set)
    for mapping in left:
        signature = tuple(mapping[label] for label in common)
        signatures[signature].add(frozenset(letter for label, letter in mapping.items() if label in ordinary))
    for mapping in right:
        signature = tuple(mapping[label] for label in common)
        image = {letter for label, letter in mapping.items() if label in ordinary}
        if any(len(image & counterpart) == shared_ordinary for counterpart in signatures.get(signature, ())):
            return True
    return False


def indices(mask):
    while mask:
        bit = mask & -mask
        yield bit.bit_length() - 1
        mask ^= bit


def components(mask, adjacency):
    unseen = mask
    while unseen:
        frontier = unseen & -unseen
        current = 0
        while frontier:
            current |= frontier
            neighbors = 0
            for i in indices(frontier):
                neighbors |= adjacency[i]
            frontier = neighbors & unseen & ~current
        yield current
        unseen &= ~current


def independence(adjacency, weights):
    states = 0

    @lru_cache(maxsize=None)
    def walk(mask):
        nonlocal states
        states += 1
        if states > CAP:
            raise CapReached
        if mask == 0:
            return 0
        groups = list(components(mask, adjacency))
        if len(groups) > 1:
            return sum(walk(connected) for connected in groups)
        point = max(indices(mask), key=lambda i: (bin(adjacency[i] & mask).count("1"), weights[i]))
        if 1 << point == mask:
            return weights[point]
        excludes = mask & ~(1 << point)
        return max(walk(excludes), weights[point] + walk(excludes & ~adjacency[point]))

    return walk((1 << len(weights)) - 1), states


def covering(adjacency, weights):
    states = 0

    @lru_cache(maxsize=None)
    def walk(mask):
        nonlocal states
        states += 1
        if states > CAP:
            raise CapReached
        groups = list(components(mask, adjacency))
        if not groups:
            return 0
        if len(groups) > 1:
            return sum(walk(connected) for connected in groups)
        remaining = list(indices(mask))
        a = max(remaining, key=lambda i: (bin(adjacency[i] & mask).count("1"), -weights[i], i))
        neighbors = list(indices(adjacency[a] & mask))
        if not neighbors:
            return 0
        b = max(neighbors, key=lambda i: (bin(adjacency[i] & mask).count("1"), -weights[i], i))
        # Every vertex cover must contain at least one endpoint of this edge.
        return min(weights[a] + walk(mask ^ (1 << a)), weights[b] + walk(mask ^ (1 << b)))

    return sum(weights) - walk((1 << len(weights)) - 1), states


def clique_cover(adjacency, weights):
    cliques = []
    order = sorted(range(len(weights)), key=lambda i: (-weights[i], -bin(adjacency[i]).count("1"), i))
    for point in order:
        for clique in cliques:
            if all(adjacency[point] & (1 << other) for other in clique):
                clique.append(point)
                break
        else:
            cliques.append([point])
    assert sorted(point for clique in cliques for point in clique) == list(range(len(weights)))
    assert all(adjacency[a] & (1 << b) for clique in cliques for a in clique for b in clique if a != b)
    return sum(max(weights[i] for i in clique) for clique in cliques)


def graph_bound(cases, ordinary, letter_bits):
    values = [maps for _, maps in cases]
    weights = [n for n, _ in cases]
    graph = [0] * len(weights)
    incompatible = []
    for i, left in enumerate(values):
        for j in range(i + 1, len(values)):
            if not compatible(left, values[j], ordinary, letter_bits):
                graph[i] |= 1 << j
                graph[j] |= 1 << i
                incompatible.append((i, j))
    for i, j in incompatible:
        assert not independent_compatible(values[i], values[j], ordinary)
    upper = clique_cover(graph, weights)
    states = [None, None]
    capped = False
    try:
        maximum, states[0] = independence(graph, weights)
        alternate, states[1] = covering(graph, weights)
        assert maximum == alternate <= upper
        upper = maximum
    except CapReached:
        capped = True
    pairs = len(values) * (len(values) - 1) // 2
    return upper, len(incompatible), pairs, states, capped


def tiny():
    draw = seeded("anchors", "tiny")
    seen = 0
    for _ in range(96):
        count = draw.randrange(4, 11)
        weights = [draw.randrange(1, 6) for _ in range(count)]
        adjacency = [0] * count
        for i in range(count):
            for j in range(i):
                if draw.randrange(2):
                    adjacency[i] |= 1 << j
                    adjacency[j] |= 1 << i
        count_all = 1 << count
        exact = max(sum(weights[i] for i in indices(mask)) for mask in range(count_all)
                    if all(not adjacency[i] & mask for i in indices(mask)))
        assert exact == independence(adjacency, weights)[0] == covering(adjacency, weights)[0] <= clique_cover(adjacency, weights)
        seen += count_all
    return {"graphs": 96, "exhaustive_subsets": seen}


def score_ticket(edition, packet, arm, tape, expanded_map, expected, vocabulary, words_by_length, alphabet):
    tags = set(expanded_map)
    ordinary = set(expected) - tags
    counts = Counter(token for body in tape[:6] for token in body[0] if token in ordinary)
    priority = sorted(counts, key=counts.__getitem__, reverse=True)
    words = Counter(tuple(word) for body in tape[6:12] for word in word_slices(body)
                    if tags.intersection(word))
    dictionary = {}
    for word in words:
        terms = words_by_length[len(word)]
        primary = candidates(word, tags, terms)
        witness = {tuple(mapping[label] for label in dict.fromkeys(word)) for mapping in primary}
        assert witness == independent_candidates(word, tags, terms) and len(witness) == len(primary)
        dictionary[word] = primary
    actual = sum(n for word, n in words.items() if "".join(expanded_map.get(token, expected[token]) for token in word) in vocabulary)
    total = sum(words.values())
    rungs = []
    last_bound = None
    letter_bits = {letter: 1 << i for i, letter in enumerate(alphabet)}
    for limit in RUNGS:
        specification = {label: expected[label] for label in priority[:limit]}
        active = []
        for word, weight in words.items():
            valid = with_anchors(dictionary[word], specification, ordinary)
            # Independent consistency check, including reserved values for names that are absent from this word.
            colors = {value: key for key, value in specification.items()}
            replay = [candidate for candidate in dictionary[word] if all(
                candidate.get(label, char) == char and not any(candidate[code] == char and code != colors[char]
                   for code in ordinary.intersection(candidate)) for label, char in specification.items())]
            assert valid == replay
            if valid:
                active.append((weight, valid))
        one_word = sum(weight for weight, _ in active)
        upper, conflicts, pairs, states, capped = graph_bound(active, ordinary, letter_bits)
        assert upper <= one_word <= total
        if last_bound is not None and not capped:
            assert upper <= last_bound
        last_bound = upper
        rungs.append({"anchors": len(specification), "one_word_ceiling": one_word, "pair_ceiling": upper,
                      "pair_checks": pairs, "conflicts": conflicts, "search_states": states, "capped": capped,
                      "preference": total > 0 and 20 * actual >= 7 * total and actual > upper
                                    and 20 * (actual - upper) >= 3 * total})
    return {"edition": edition, "packet": packet, "arm": arm, "marked_words": total,
            "known_pair_hits": actual, "rungs": rungs}


def main():
    begin = perf_counter()
    protocol = protocol_hash(HEADER)
    tiny_result = tiny()
    views, names, prior = read("allograph_views"), read("allograph_answers"), read("power_answers")
    lexical_report = json.loads((OUT / "lexical.json").read_bytes())
    known = {(row["edition"], row["packet"], row["arm"]): row for row in lexical_report["rows"]}
    data = {}
    for edition in ("EN", "FI"):
        book, _ = source(edition)
        vocabulary = {word for runo in range(1, 17) for word in book[runo]}
        words_by_length = defaultdict(list)
        for word in sorted(vocabulary):
            words_by_length[len(word)].append(word)
        alphabet = sorted({char for word in vocabulary for char in word})
        data[edition] = vocabulary, words_by_length, alphabet
    rows = []
    for ticket, (edition, packet, arm) in names["lookup"].items():
        record = prior["editions"][edition]
        naming = record["packets"][packet]["naming"]
        inverse = {label: name for name, label in naming.items()}
        expansions = {naming[f"{side}{i}"]: pair for side, pairs in zip("PS", record["inventory"])
                      for i, (pair, _) in enumerate(pairs)}
        row = score_ticket(edition, packet, arm, views[ticket], expansions, inverse, *data[edition])
        exact = known[edition, packet, arm]
        assert (row["known_pair_hits"], row["marked_words"]) == (exact["two_letter_hits"], exact["marked_words"])
        if exact["one_letter_max"] is not None:
            assert all(rung["pair_ceiling"] >= exact["one_letter_max"] for rung in row["rungs"])
        rows.append(row)
    summary = []
    for ed, arm, (index, rung) in product(("EN", "FI"), ("compressed", "allograph"), enumerate(RUNGS)):
        pieces = [row for row in rows if (row["edition"], row["arm"]) == (ed, arm)]
        selected = [row["rungs"][index] for row in pieces]
        report = {"edition": ed, "arm": arm, "anchors": rung, "preferences": sum(item["preference"] for item in selected),
                  "capped": sum(item["capped"] for item in selected),
                  "marked_words": sum(item["marked_words"] for item in pieces),
                  "known_pair_hits": sum(item["known_pair_hits"] for item in pieces)}
        for field in ("one_word_ceiling", "pair_ceiling", "conflicts", "pair_checks"):
            report[field] = sum(item[field] for item in selected)
        summary.append(report)
        print(report)
    result = {"protocol_sha256": protocol, "views_sha256": hash_file(BULK / "allograph_views.json"),
              "answers_sha256": hash_file(BULK / "allograph_answers.json"), "fixtures": tiny_result,
              "summary": summary, "rows": rows, "seconds": perf_counter() - begin}
    (OUT / "anchors.json").write_text(json.dumps(result, separators=(",", ":")) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
