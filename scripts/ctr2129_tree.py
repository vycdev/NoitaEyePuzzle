"""Count and index labelled opening assignments in a prefix trie."""

from collections import defaultdict
from dataclasses import dataclass
from itertools import accumulate, permutations
from bisect import bisect_right
from math import prod

DEPTH = 30
SPACE = 26
ALPHABET = "abcdefghijklmnopqrstuvwxyz "
TOKEN_MAP = bytes.maketrans(ALPHABET.encode("ascii"), bytes(range(27)))


def tree_from_pairs(leaves, relations):
    """Internal nodes carry the number of tokens shared by their children."""
    if len(leaves) == 1:
        return leaves[0]
    depth = min(relations[i, j] for i, j in permutations(leaves, 2))
    groups = []
    for leaf in leaves:
        group = next((g for g in groups if relations[g[0], leaf] > depth), None)
        if group is None:
            groups.append([leaf])
        else:
            group.append(leaf)
    return depth, tuple(tree_from_pairs(group, relations) for group in groups)


def indexed_pairs(tree):
    """Recover the complete pairwise relation from the compressed tree."""
    if isinstance(tree, int):
        return [tree], {}
    depth, children = tree
    groups = [indexed_pairs(child) for child in children]
    relations = {k: v for _, pairs in groups for k, v in pairs.items()}
    for i, (left, _) in enumerate(groups):
        for right, _ in groups[i+1:]:
            relations.update({(min(a, b), max(a, b)): depth for a in left for b in right})
    return [leaf for group, _ in groups for leaf in group], relations


def exact_tree(rows, pairs):
    return all(rows[i][:d] == rows[j][:d] and rows[i][d] != rows[j][d] for i, j, d in pairs)


def pattern(lines):
    """Same joint first-occurrence naming as step 2089, with space fixed."""
    flat = b"".join(lines)
    table = bytearray(range(256))
    named = {SPACE}
    for token in flat:
        if token not in named:
            table[token] = len(named) - 1
            named.add(token)
    return flat.translate(table)


def unpack(flat):
    assert len(flat) % DEPTH == 0
    return [list(flat[i:i+DEPTH]) for i in range(0, len(flat), DEPTH)]


@dataclass(frozen=True, slots=True)
class Unit:
    book: str
    offset: int
    kinds: tuple[str, ...]
    head: bytes


class Bucket:
    """A choice of the source units for one labelled leaf."""
    def __init__(self, leaf, units):
        self.leaf, self.units, self.count = leaf, units, len(units)

    def put(self, rank, result):
        result[self.leaf] = self.units[rank]


class Product:
    """Cartesian product of child assignments rooted in distinct trie branches."""
    def __init__(self, children):
        self.children = children
        self.count = prod(child.count for child in children)

    def put(self, rank, result):
        for child in reversed(self.children):
            rank, index = divmod(rank, child.count)
            child.put(index, result)
        assert rank == 0


class Choice:
    def __init__(self, options):
        self.options = options
        self.ends = tuple(accumulate(option.count for option in options))
        self.count = self.ends[-1] if self.ends else 0

    def put(self, rank, result):
        if not 0 <= rank < self.count:
            raise IndexError(rank)
        i = bisect_right(self.ends, rank)
        self.options[i].put(rank - (self.ends[i-1] if i else 0), result)


def catalog(tree, units):
    """Compile the exact prefix trie as a counted tree of choices and products."""
    def collect(node, entering):
        depth, children = node
        by_prefix = defaultdict(list)
        for unit in entering:
            by_prefix[unit.head[:depth+1]].append(unit)
        by_parent = defaultdict(dict)
        for prefix, group in by_prefix.items():
            by_parent[prefix[:-1]][prefix[-1]] = group
        result = []
        for branch in by_parent.values():
            if len(branch) < len(children):
                continue
            options = []
            for child in children:
                choices = {}
                for token, group in branch.items():
                    entry = Bucket(child, group) if isinstance(child, int) else collect(child, group)
                    if entry.count:
                        choices[token] = entry
                if not choices:
                    break
                options.append(choices)
            if len(options) == len(children):
                def join(index, selected, used):
                    if index == len(options):
                        result.append(Product(tuple(selected)))
                        return
                    for token, choice in options[index].items():
                        if token not in used:
                            join(index + 1, (*selected, choice), used | {token})
                join(0, (), set())
        return Choice(result)
    return collect(tree, units)


def assignment(index, rank, size=9):
    row = [None] * size
    index.put(rank, row)
    assert all(unit is not None for unit in row)
    return row


def toy_audit(tree, pairs):
    """Compare every labelled assignment on four small corpora, retaining ties."""
    def build(node, stem, out):
        if isinstance(node, int):
            out[node] = (stem + bytes([node]) * DEPTH)[:DEPTH]
            return
        depth, children = node
        prefix = stem + bytes([16]) * (depth - len(stem))
        for token, child in enumerate(children):
            build(child, prefix + bytes([token]), out)
    core = [None] * 9
    build(tree, b"", core)
    cases = [core, [*core, core[0]], [*core[:-1], core[7]],
             [*core, bytes([24]) * DEPTH]]
    results = []
    for heads in cases:
        units = [Unit("toy", i, ("line",), head) for i, head in enumerate(heads)]
        index = catalog(tree, units)
        actual = {tuple(u.offset for u in assignment(index, rank)) for rank in range(index.count)}
        # Brute force with independent pairwise LCP comparisons and positional identities.
        lcp = {(i, j): next((k for k, (a, b) in enumerate(zip(x, y)) if a != b), DEPTH)
               for i, x in enumerate(heads) for j, y in enumerate(heads)}
        expected = {row for row in permutations(range(len(units)), 9)
                    if all(lcp[row[i], row[j]] == depth for i, j, depth in pairs)}
        assert actual == expected and len(actual) == index.count
        results.append(dict(units=len(units), exact_labelled_assignments=len(expected)))
    return results
