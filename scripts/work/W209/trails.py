"""First-order conditional reference with uniform words on fixed Euler margins."""

import itertools
import math
import time
from collections import Counter, defaultdict

import screen


STAGE = 40
LIMIT = 900
TREE_CAP = 100_000


def determinant(matrix):
    """Fraction-free elimination for the small integer tree cofactors."""
    data = [row.copy() for row in matrix]
    sign = previous = 1
    for k in range(len(data) - 1):
        if not data[k][k]:
            pivot_row = next((i for i in range(k + 1, len(data)) if data[i][k]), None)
            if pivot_row is None:
                return 0
            data[k], data[pivot_row] = data[pivot_row], data[k]
            sign *= -1
        pivot = data[k][k]
        for i in range(k + 1, len(data)):
            for j in range(k + 1, len(data)):
                entry = data[i][j] * pivot - data[i][k] * data[k][j]
                data[i][j], remainder = divmod(entry, previous)
                assert remainder == 0
            data[i][k] = 0
        previous = pivot
    return sign * data[-1][-1] if data else 1


def transitions(word):
    return Counter(zip(word, word[1:]))


class Trail:
    def __init__(self, word):
        self.word = list(word)
        self.first, self.terminal = self.word[0], self.word[-1]
        self.margins = transitions(self.word)
        self.vertices = sorted(set(self.word))
        self.out = {vertex: [] for vertex in self.vertices}
        for (src, dest), count in sorted(self.margins.items()):
            self.out[src].extend([dest] * count)
        self.nonterminal = [x for x in self.vertices if x != self.terminal]
        laplacian = [[(len(self.out[src]) if src == dest else 0) - self.margins[src, dest]
                      for dest in self.nonterminal] for src in self.nonterminal]
        self.tree_count = determinant(laplacian)
        self.support, remainder = divmod(
            self.tree_count * math.prod(
                math.factorial(len(self.out[v]) - int(v != self.terminal)) for v in self.vertices
            ),
            math.prod(math.factorial(multiplicity) for multiplicity in self.margins.values()),
        )
        assert self.support >= 1 and remainder == 0

    def tree(self, source):
        attached = {self.terminal}
        last_exit = {}
        draws = 0
        for start in self.nonterminal:
            path = [start]
            index = {start: 0}
            while path[-1] not in attached:
                draws += 1
                if draws > TREE_CAP:
                    raise TimeoutError("last-exit tree draw cap")
                step = source.choice(self.out[path[-1]])
                if step not in index:
                    index[step] = len(path)
                    path.append(step)
                else:
                    end = index[step] + 1
                    for removed in path[end:]:
                        del index[removed]
                    del path[end:]
            last_exit.update(zip(path, path[1:]))
            attached.update(path)
        assert last_exit.keys() == set(self.nonterminal)
        return last_exit

    def draw(self, source):
        if self.support == 1:
            return self.word
        last_exit = self.tree(source)
        reverse_orders = {}
        for vertex, outgoing in self.out.items():
            earlier = outgoing.copy()
            if vertex in last_exit:
                earlier.remove(last_exit[vertex])
            source.shuffle(earlier)
            reverse_orders[vertex] = ([last_exit[vertex]] if vertex in last_exit else []) + earlier
        word = [self.first]
        for _ in range(1, len(self.word)):
            word.append(reverse_orders[word[-1]].pop())
        assert word[-1] == self.terminal and not any(reverse_orders.values())
        return word


def runs(mask):
    start = None
    for pos, masked in enumerate((*mask, True)):
        if not masked and start is None:
            start = pos
        if masked and start is not None:
            yield start, pos
            start = None


def labelled_tree_orders(trail):
    """Independent tiny oracle: enumerate indexed last exits and all arc orders."""
    positions = [range(len(trail.out[vertex])) for vertex in trail.nonterminal]
    words = Counter()
    accepted_trees = 0
    for selected in itertools.product(*positions):
        ex = dict(zip(trail.nonterminal, selected))
        for start in trail.nonterminal:
            current, seen = start, set()
            while current != trail.terminal and current not in seen:
                seen.add(current)
                current = trail.out[current][ex[current]]
            if current != trail.terminal:
                break
        else:
            accepted_trees += 1
            vertex_orders = []
            for vertex, outgoing in trail.out.items():
                early = [i for i in range(len(outgoing)) if i != ex.get(vertex)]
                right = (ex[vertex],) if vertex in ex else ()
                vertex_orders.append([order + right for order in itertools.permutations(early)])
            for orders in itertools.product(*vertex_orders):
                by_vertex = dict(zip(trail.out, orders))
                seen = Counter()
                path = [trail.first]
                for _ in range(1, len(trail.word)):
                    at = path[-1]
                    path.append(trail.out[at][by_vertex[at][seen[at]]])
                    seen[at] += 1
                words[tuple(path)] += 1
    return accepted_trees, words


def tiny_oracle():
    supports = defaultdict(set)
    for alphabet in (range(2), range(3)):
        for size in range(1, 7):
            for path in itertools.product(alphabet, repeat=size):
                if all(a != b for a, b in zip(path, path[1:])):
                    key = (path[0], path[-1], tuple(sorted(transitions(path).items())))
                    supports[key].add(path)
    words_checked = trees_checked = samples = 0
    source = screen.rng(41)
    pooled_chi_square = 0
    degrees = 0
    for support in supports.values():
        trail = Trail(min(support))
        trees, indexed = labelled_tree_orders(trail)
        assert trees == trail.tree_count
        assert set(indexed) == support and len(support) == trail.support
        assert set(indexed.values()) == {math.prod(math.factorial(n) for n in trail.margins.values())}
        trees_checked += trees
        words_checked += len(support)
        if trail.support > 1:
            observed = Counter(tuple(trail.draw(source)) for _ in range(500))
            samples += 500
            assert set(observed) == support
            target = 500 / trail.support
            pooled_chi_square += math.fsum((n - target) ** 2 / target for n in observed.values())
            degrees += trail.support - 1
    return {
        "margin_fixtures": len(supports), "conditional_words": words_checked,
        "labelled_trees": trees_checked, "sampler_draws": samples,
        "sampler_chi_square": pooled_chi_square, "sampler_degrees_of_freedom": degrees,
    }


def rank_words(words, stage, case, deadline):
    started = time.monotonic()
    layout = [(panel, begin, end, Trail(words[panel][begin:end]))
              for panel, mask in enumerate(screen.MASK) for begin, end in runs(mask)]
    source = screen.rng(stage, case)
    _, menu, values = screen.build_plan(words)
    observed = screen.measure(menu, values, detail=True)
    ref_scores = []
    move_counts = []
    stem = f"trail{stage}_case{case:02d}"
    with (screen.BULK / f"{stem}.bin").open("wb") as stream:
        for _ in range(screen.DRAWS):
            if time.monotonic() > deadline:
                raise TimeoutError("first-order null budget")
            reconstructed = [word.copy() for word in words]
            for panel, begin, end, trail in layout:
                path = trail.draw(source)
                reconstructed[panel][begin:end] = path
            move_counts.append(sum(reconstructed[b][i - 1:i + 2] != words[b][i - 1:i + 2]
                                   for b, i in screen.SITES))
            _, new_menu, new_values = screen.build_plan(reconstructed)
            result = screen.measure(new_menu, new_values, detail=True)
            ref_scores.append([result["choice"], result["total"], result["replication"], result.get("both_arms", [])])
            stream.write(b"".join(bytes(body) for body in reconstructed))
    screen.save_compact(screen.BULK / f"{stem}.json", {"references": ref_scores})
    total = observed["total"]
    hits = None if total is None else sum(
        row[1] is not None and row[1] >= total - screen.TOL for row in ref_scores
    )
    tail = None if hits is None else (1 + hits) / (screen.DRAWS + 1)
    return {
        "stage": stage, "case": case,
        "runs": [[panel, start, stop, trail.support] for panel, start, stop, trail in layout],
        "packet_support": math.prod(trail.support for _, _, _, trail in layout),
        "moved_triplets": [min(move_counts), sum(move_counts) / len(move_counts), max(move_counts)],
        "references": screen.DRAWS, "null_hits": hits, "p": tail,
        "null_replication": sum(row[2] for row in ref_scores),
        "null_replication_capable": sum(sum(row[3]) >= 2 for row in ref_scores),
        "qualified": observed["replication"] and tail <= .05,
        "seconds": time.monotonic() - started,
    }


def main():
    started = time.monotonic()
    deadline = started + LIMIT
    result = {"tiny_oracle": tiny_oracle(), "cases": []}
    for stage, count, input_stage in ((40, 1, 20), (42, 24, 11), (43, 24, 12)):
        for case in range(count):
            try:
                data = (screen.BULK / f"stage{input_stage}_case{case:02d}.json").read_text()
                import json
                words = json.loads(data)["words"]
                result["cases"].append(rank_words(words, stage, case, deadline))
            except TimeoutError as error:
                result["capped"] = {"stage": stage, "case": case, "reason": str(error)}
                break
        if "capped" in result:
            break
    result["seconds"] = time.monotonic() - started
    screen.write_json(screen.RESULTS / "trails.json", result)


if __name__ == "__main__":
    main()
