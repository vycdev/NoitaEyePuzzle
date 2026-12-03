"""Find reduced products explaining the shortest false returns in intact arms."""

import json
import resource
from dataclasses import dataclass
from itertools import product
from math import ceil, floor
from time import process_time

from audit import ROOT, RECIPES, action_words, build_graph, catalogue, independent_catalogue
from audit import link_routes, replay_incidence, w160
from returns import folded_loops, walk
from verify import verify_eye_links


@dataclass(frozen=True, order=True)
class Interval:
    panel: int
    before: int
    after: int

    def cells(self):
        return tuple((self.panel, position)
                     for position in range(self.after, self.before, -1))

    def word(self, words):
        return words[self.panel][self.after - 1:self.before - 1:-1]

    def cards(self, rows):
        return rows[self.panel][self.before - 1], rows[self.panel][self.after - 1]


def sightings(rows):
    for panel, row in enumerate(rows):
        previous = {}
        for i, card in enumerate(row, 1):
            if card in previous:
                yield Interval(panel, previous[card], i)
            previous[card] = i


def minimize(positives, words, query):
    trials = 0

    def accepts(items):
        nonlocal trials
        trials += 1
        arcs, _ = folded_loops([item.word(words) for item in items])
        return walk(arcs, query) == 0

    kept = sorted(positives)
    assert accepts(kept)
    granularity = 2
    while kept:
        width = ceil(len(kept) / granularity)
        for start in range(0, len(kept), width):
            remaining = kept[:start] + kept[start + width:]
            if accepts(remaining):
                kept = remaining
                granularity = max(2, granularity - 1)
                break
        else:
            if granularity >= len(kept):
                break
            granularity = min(len(kept), granularity * 2)
    assert kept and accepts(kept)
    assert all(not accepts(kept[:i] + kept[i + 1:]) for i in range(len(kept)))
    return kept, trials


def inverse(word):
    return tuple(-label for label in reversed(word))


def multiply(left, right):
    overlap = 0
    for a, b in zip(reversed(left), right):
        if a != -b:
            break
        overlap += 1
    return left[:len(left) - overlap] + right[overlap:]


def product_search(loop_words, target, half_depth=4, limit=500000):
    signed = {index: word for index, word in enumerate(loop_words, 1)}
    signed.update({-index: inverse(word) for index, word in enumerate(loop_words, 1)})
    seen = {(): ()}
    frontier = [()]
    capped = False
    for _ in range(half_depth):
        layer = []
        for word in frontier:
            for label, rhs in signed.items():
                candidate = multiply(word, rhs)
                if candidate not in seen:
                    if len(seen) == limit:
                        capped = True
                        break
                    seen[candidate] = seen[word] + (label,)
                    layer.append(candidate)
            if capped:
                break
        if capped:
            break
        frontier = layer
    best = None
    for word, prefix in seen.items():
        suffix = seen.get(multiply(inverse(word), target))
        if suffix is not None:
            sequence = prefix + suffix
            if best is None or (len(sequence), sequence) < (len(best), best):
                best = sequence
    return best, len(seen), capped


def literal_reduce(word, stack):
    for letter in word:
        if stack and stack[-1] == -letter:
            stack.pop()
        else:
            stack.append(letter)


def controls():
    words = ((1, 2), (1, 3), (4, 2))
    alphabet = (1, 2, 3, -1, -2, -3)
    complete = {}
    for depth in range(5):
        for factors in product(alphabet, repeat=depth):
            stack = []
            for factor in factors:
                word = words[abs(factor) - 1]
                literal_reduce(word if factor > 0 else [-x for x in word[::-1]], stack)
            complete.setdefault(tuple(stack), depth)
    targets = [(), (1,), (1, 2), (4, 3), (2, 1), (-3, -4), (4, 4)]
    for target in targets:
        found, _, capped = product_search(words, target, half_depth=2)
        assert not capped
        assert (len(found) if found is not None else None) == complete.get(target)
    assert complete[4, 3] == 3
    return {"factor_sequences": sum(6 ** depth for depth in range(5)),
            "target_comparisons": len(targets), "planted_product_length": complete[4, 3]}


def do_arm(framed, bodies, patterns, alt, label, prefix, literal, shortest):
    intact = build_graph(framed, patterns, "all", prefix=prefix, literal=literal)
    incidence = replay_incidence(framed, alt, "all", prefix=prefix, literal=literal)
    assert intact.labels == incidence.labels
    words = action_words(framed, intact.labels)
    query = Interval(shortest["panel"], *shortest["positions"])
    target = query.word(words)
    assert len(target) == shortest["length"] and query.cards(bodies) == tuple(shortest["cards"])
    old_return = []
    for panel, word in enumerate(words):
        for before in range(1, len(word) - len(target) + 1):
            interval = Interval(panel, before, before + len(target))
            if interval.word(words) == target:
                a, b = interval.cards(bodies)
                if a == b:
                    old_return.append([panel, interval.before, interval.after, a])

    base = tuple(sightings(bodies))
    retained, trials = minimize(base, words, target)
    loop_words = [item.word(words) for item in retained]
    sequence, count, capped = product_search(loop_words, target)

    independent_words = action_words(framed, incidence.labels)

    def replay_word(interval):
        return tuple(independent_words[p][i - 1] for p, i in interval.cells())

    if sequence is not None:
        stack = []
        for factor in sequence:
            item = retained[abs(factor) - 1]
            first, last = item.cards(bodies)
            assert first == last
            word = replay_word(item)
            literal_reduce(word if factor > 0 else [-x for x in word[::-1]], stack)
        assert tuple(stack) == replay_word(query)

    cut = replay_incidence(framed, alt, "all", w160.TARGET, prefix, literal=literal)
    cut_words = action_words(framed, cut.labels)
    cut_graph, _ = folded_loops([item.word(cut_words) for item in retained])
    assert walk(cut_graph, query.word(cut_words)) != 0

    links = set()
    for interval in [query] + retained:
        for cell in interval.cells():
            canonical = intact.labels[cell]
            if cell != canonical:
                links.add(tuple(sorted((cell, canonical))))
    routes = link_routes(intact, sorted(links))
    assert verify_eye_links(framed, alt, "all", None, prefix, routes, literal=literal) == links

    def record(interval):
        return {"panel": interval.panel, "observations": [interval.before, interval.after],
                "cards": interval.cards(bodies),
                "cells_reversed": interval.cells(),
                "canonical_reversed": [intact.labels[cell] for cell in interval.cells()]}

    return {
        "catalogue": label, "prefix": prefix, "literal": literal, "query": record(query),
        "initial_loops": len(base), "tested_subsets": trials, "one_deletion_minimal": True,
        "retained": [record(item) for item in retained],
        "aligned_literal_returns": old_return,
        "expression": sequence, "half_products": count, "product_search_capped": capped,
        "unlink_restores_distinction_in_support": True, "routes": routes,
    }


def main():
    start = process_time()
    prior = {
        name: json.loads((ROOT / f"results/work/W171/{name}.json").read_text())
        for name in ("closure", "repairs", "finite_bound")
    }
    limit = floor(2400 - sum(data["cpu_seconds"] for data in prior.values()) - 90)
    assert limit > 0
    resource.setrlimit(resource.RLIMIT_CPU, (limit, limit + 1))
    control = controls()
    framed = w160.load_rows()
    bodies = tuple(row[1:] for row in framed)
    result = []
    for label, recipe in RECIPES.items():
        patterns, _ = catalogue(framed, recipe)
        alt, _, _ = independent_catalogue(framed, recipe)
        assert patterns == alt
        arms = [(arm["prefix"], False, arm["return_check"]["shortest"])
                for arm in prior["closure"]["eye"]["arms"]
                if arm["catalogue"] == label and arm["scope"] == "all" and not arm["unlinked"]]
        if label == "constructive_100_2":
            extra = prior["repairs"]["literal_section_arms"][0]
            assert not extra["unlink"]
            arms.append((False, True, extra["return_check"]["shortest"]))
        for prefix, literal, shortest in arms:
            arm = do_arm(framed, bodies, patterns, alt, label, prefix, literal, shortest)
            print(label, f"prefix={prefix}", f"literal={literal}",
                  "loops", len(arm["retained"]), "expression", arm["expression"], flush=True)
            result.append(arm)
    receipt = {"controls": control, "arms": result, "cpu_seconds": process_time() - start}
    output = ROOT / "results/work/W171/short_return.json"
    payload = json.dumps(receipt, separators=(",", ":")) + "\n"
    assert len(payload.encode("utf-8")) < 1024 ** 2
    output.write_text(payload, encoding="utf-8")


if __name__ == "__main__":
    main()
