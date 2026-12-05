"""Build and check the PLST's retained reference subsequence T′."""

from bisect import bisect_left
from functools import lru_cache, reduce
from itertools import product
from operator import or_

from trie import END, compressed_membership, literal_membership, previous_encoding

SEARCH_CAP = 100_000


def link(label):
    return tuple(0 if gap == offset else gap for offset, gap in enumerate(label[1:], 1))


def raw_link(label):
    raw = []
    for offset, token in enumerate(label):
        raw.append(token if token < 0 else offset if token == 0 else raw[offset - token])
    return previous_encoding(raw[1:])


def interval_mask(start, end):
    return ((1 << (end - start)) - 1) << start


def compact_references(word, compare=False):
    primary, secondary = compressed_membership(word)
    nodes = primary | secondary
    ends = sorted(label for label in primary if label and label[-1] == END)
    good = {node for node in nodes if node and link(node) in nodes}
    active = []
    edges = {}
    for node in sorted(nodes):
        while active and node[:len(active[-1])] != active[-1]:
            active.pop()
        if active:
            parent = active[-1]
            if len(node) - len(parent) >= 2 and (parent not in good or node not in good):
                lo = bisect_left(ends, node)
                hi = bisect_left(ends, node + (len(word) + 1,))
                starts = sorted(len(word) + 1 - len(suffix) for suffix in ends[lo:hi])
                assert starts
                edges[parent, node] = [(start + len(parent), start + len(node)) for start in starts]
        active.append(node)

    if compare:
        assert (primary, secondary) == literal_membership(word)
        terminated = (*word, END)
        replay = {}
        for node in nodes - {()}:
            parent_size = next(i for i in range(len(node) - 1, -1, -1) if node[:i] in nodes)
            parent = node[:parent_size]
            if len(node) - parent_size >= 2 and (not parent or raw_link(parent) not in nodes or raw_link(node) not in nodes):
                offsets = [i for i in range(len(terminated) - len(node) + 1)
                           if previous_encoding(terminated[i:i + len(node)]) == node]
                replay[parent, node] = [(i + parent_size, i + len(node)) for i in offsets]
        assert edges == replay
    return (len(primary), len(secondary)), edges


def text_from_choices(word, selected):
    positions = sorted({i for start, end in selected.values() for i in range(start, end)})
    encoded = previous_encoding((*word, END))
    compact = tuple(encoded[i] for i in positions)
    rank = {offset: i for i, offset in enumerate(positions)}
    triples = []
    for (parent, node), (start, end) in selected.items():
        a = rank[start]
        b = rank[end - 1] + 1
        k = a + 1 - len(parent)
        decoded = tuple(0 if compact[i] > i + 1 - k else compact[i] for i in range(a, b))
        assert b - a == end - start
        assert decoded == node[len(parent):]
        triples.append((a, b, k))
    return positions, compact, sorted(triples)


def bit_count(bits):
    return bin(bits).count("1")


def minimum_size(edges, length, upper):
    valid = (1 << length) - 1
    possible = [tuple(interval_mask(a, b) & valid for a, b in choices) for choices in edges.values()]
    common = [reduce(lambda a, b: a & b, choices) for choices in possible]
    forced = reduce(or_, common, 0)
    remaining = []
    for choices in possible:
        keep = []
        for candidate in sorted({mask & ~forced for mask in choices}, key=lambda mask: (bit_count(mask), mask)):
            if not any(mask & candidate == mask for mask in keep):
                keep.append(candidate)
        if len(keep) == 1:
            forced |= keep[0]
        else:
            remaining.append(keep)
    remaining.sort(key=len)
    seen = [set() for _ in range(len(remaining))]
    visited = 0
    best = upper

    def search(depth, selected):
        nonlocal visited, best
        visited += 1
        if visited > SEARCH_CAP:
            raise TimeoutError("minimum reference union state cap")
        n = bit_count(selected)
        if n >= best:
            return
        if depth == len(remaining):
            best = n
            return
        if selected in seen[depth]:
            return
        seen[depth].add(selected)
        for bits in remaining[depth]:
            search(depth + 1, bits | selected)

    try:
        search(0, forced)
    except TimeoutError:
        return {"minimum": None, "upper_bound": best, "states": SEARCH_CAP}
    return {"minimum": best, "states": visited}


def trace(word, compare=False, solve_minimum=False):
    sizes, edges = compact_references(word, compare)
    primary = {edge: variants[0] for edge, variants in edges.items()}
    positions, compact, triples = text_from_choices(word, primary)
    score = len(positions) - (len(word) in positions)
    result = {"type_counts": sizes, "glyphs": score, "marker": len(word) in positions,
              "referenced_edges": len(edges)}
    if solve_minimum:
        result.update(minimum_size(edges, len(word), score))
    if compare:
        result.update(reference_text=compact, triples=triples)
    return result


@lru_cache(maxsize=16384)
def score_word(word):
    result = trace(word)
    return result["glyphs"], result["type_counts"][1]


def source_reference_checks():
    alphabet = {"a": -2, "b": -3, "x": 1, "y": 2, "z": 3, "w": 4}
    word = tuple(alphabet[c] for c in "xyabzwabzxbz")
    result = trace(word, compare=True, solve_minimum=True)
    assert result["reference_text"] == (-2, -3, 0, 0, 4, 9)
    assert result["triples"] == [(0, 2, -1), (2, 4, -1), (4, 6, 1)]
    earlier, later = "b", "a"
    fibonacci = []
    while len(later) <= 233:
        if len(later) in (89, 144, 233):
            static = tuple(alphabet[c] for c in later)
            parameters = tuple(0 if c == "a" else 1 for c in later)
            for tape in (static, parameters):
                assert trace(tape, compare=True)["reference_text"] == ()
            fibonacci.append(len(later) + 1)
        earlier, later = later, later + earlier
    return {"figure_3": result, "fibonacci_lengths": fibonacci}


def finite_reference_checks():
    tested = with_choice = with_savings = 0
    for alphabet in ((0, 1, 2), (-2, 0, 1)):
        for n in range(8):
            for word in product(alphabet, repeat=n):
                _, edges = compact_references(word, compare=True)
                best = n
                for combination in product(*edges.values()):
                    trial = {x for a, b in combination for x in range(a, b) if x < n}
                    best = min(best, len(trial))
                result = trace(word, solve_minimum=True)
                assert result["minimum"] == best
                tested += 1
                with_choice += any(len(variants) > 1 for variants in edges.values())
                with_savings += best < result["glyphs"]
    return {"tapes": tested, "has_multi_witness_edge": with_choice, "saves_over_leftmost": with_savings}
