"""Derive exact reset-deck offsets before and including each first space."""

from collections import defaultdict
from itertools import permutations, product
from random import Random

from pysat.card import CardEnc, EncType
from pysat.formula import IDPool
from pysat.solvers import Solver

SPACE = 26


def opening_pattern(text, cells, space=SPACE):
    names = {space: space}
    rows = []
    for body in text:
        row = []
        for token in body[:cells]:
            if token not in names:
                names[token] = len(names) - 1
            row.append(names[token])
        rows.append(row)
    return rows


def fragments(glyphs, pattern, size, space=SPACE):
    """Solve pos(glyph) - reader(class) = time modulo the deck size."""
    graph = defaultdict(list)
    graph[(1, space)]
    equations = 0
    for body, labels in zip(glyphs, pattern, strict=True):
        for time, (glyph, token) in enumerate(zip(body, labels)):
            card, site = (0, glyph), (1, token)
            graph[site].append((card, time))
            graph[card].append((site, -time))
            equations += 1
            if token == space:
                break
    seen = {}
    result = []
    for root in graph:
        if root in seen:
            continue
        seen[root] = 0
        todo = [root]
        part = []
        for vertex in todo:
            part.append((*vertex, seen[vertex]))
            for neighbor, delta in graph[vertex]:
                value = (seen[vertex] + delta) % size
                if neighbor not in seen:
                    seen[neighbor] = value
                    todo.append(neighbor)
                elif value != seen[neighbor]:
                    return None, equations
        result.append(part)
    return result, equations


def placements(parts, size, bank_size, marked=None, samples=0, seed=0):
    """Solve the pre-space fragment constraints with the space site at zero.

    Enforce distinct cards and extend the observed readers to a nonadjacent
    bank of the required size. This relaxation leaves all space moves free.
    """
    if parts is None:
        return None
    pool = IDPool()
    by_card = defaultdict(list)
    by_reader = defaultdict(list)
    choices, clauses = [], []
    marked = marked or {}
    reserved = {g: p for p, g in marked.items()}
    bank = [pool.id(("bank", p)) for p in range(size)]
    clauses.extend([-bank[p], -bank[(p + 1) % size]] for p in range(size))
    clauses.extend(CardEnc.atleast(bank, bound=bank_size, vpool=pool,
                                  encoding=EncType.seqcounter).clauses)
    for index, part in enumerate(parts):
        origins = []
        for base in ([0] if index == 0 else range(size)):
            cards = [((off + base) % size, name) for kind, name, off in part if kind == 0]
            readers = [(off + base) % size for kind, _, off in part if kind == 1]
            reader_cells = [p for site in readers for p in (site, (site + 1) % size)]
            if (len({p for p, _ in cards}) != len(cards)
                    or len(set(reader_cells)) != len(reader_cells)):
                continue
            if any(marked.get(p, g) != g or reserved.get(g, p) != p for p, g in cards):
                continue
            var = pool.id((index, base))
            origins.append(var)
            for p, _ in cards:
                by_card[p].append(var)
            clauses.extend([-var, bank[p]] for p in readers)
            for p in reader_cells:
                by_reader[p].append(var)
        if not origins:
            return None
        choices.append(origins)
        clauses.append(origins)
    for group in [*choices, *by_card.values(), *by_reader.values()]:
        if len(group) > 1:
            clauses.extend(CardEnc.atmost(group, vpool=pool, encoding=EncType.seqcounter).clauses)

    def to_layout(row):
        cards, readers = dict(marked), {}
        for part, var in zip(parts, row, strict=True):
            _, base = pool.obj(var)
            for kind, name, off in part:
                (readers if kind else cards)[(base + off) % size] = name
        return cards, readers

    rng = Random(seed)
    with Solver(name="cadical195", bootstrap_with=clauses) as sat:
        if not sat.solve():
            return None

        def selected():
            model = set(sat.get_model())
            return [next(var for var in group if var in model) for group in choices]

        first = selected()
        unique = [i for i, var in enumerate(first)
                  if len(choices[i]) == 1 or not sat.solve(assumptions=[-var])]
        absolute = {}
        for i in unique:
            cards, _ = to_layout_subset(parts[i], pool.obj(first[i])[1], size)
            absolute.update(cards)
        layouts = []
        for _ in range(samples):
            picks = list(range(len(choices)))
            rng.shuffle(picks)
            assumptions = []
            for i in picks:
                if len(choices[i]) == 1:
                    continue
                group = choices[i]
                var = rng.choice(group)
                if sat.solve(assumptions=[*assumptions, var]):
                    assumptions.append(var)
            assert sat.solve(assumptions=assumptions)
            layout = to_layout(selected())
            if layout not in layouts:
                layouts.append(layout)
        return absolute, unique, layouts


def to_layout_subset(part, base, size):
    cards, readers = {}, {}
    for kind, name, off in part:
        (readers if kind else cards)[(base + off) % size] = name
    return cards, readers


def audit_toys():
    """Enumerate full toy keys and independently simulate both clock and move."""
    rows = []
    for number in range(8):
        size = 5 + number // 4
        space = 2
        rng = Random(201800 + number)
        reset = rng.sample(range(size), size)
        reader = [2 + number % 2, 0]
        tokens = [[0, space, 0, space], [space, 0, 0, space]]
        # Vary the length before the first move, including a line truncated before space.
        tokens[0] = [0] * (1 + number % 3) + tokens[0][1:]
        pulls = list(permutations(range(size)))

        def valid(pull, sites):
            return (2 <= sum(i != p for i, p in enumerate(pull)) <= 3
                    and pull[-1] not in {(s - 1) % size for s in sites})

        def encode(deck, pull, sites, text):
            out = []
            for row in text:
                state = list(deck)
                emitted = []
                for token in row:
                    emitted.append(state[sites[token == space]])
                    state = state[1:] + state[:1]
                    if token == space:
                        state = [state[p] for p in pull]
                out.append(emitted)
            return out

        planted = rng.choice([p for p in pulls if valid(p, reader)])
        ciphertext = encode(reset, planted, reader, tokens)
        pattern = opening_pattern(tokens, 2 + number % 3, space)
        parts, observed = fragments(ciphertext, pattern, size, space)
        fixed, unique, _ = placements(parts, size, len(reader))
        compatible = 0
        # Two tokens exhaust all globally consistent label-to-reader assignments.
        for a in range(2, size - 1):
            sites = [a, 0]
            for deck, pull in product(permutations(range(size)), (p for p in pulls if valid(p, sites))):
                got = encode(deck, pull, sites, pattern)
                if any(x != y[:len(x)] for x, y in zip(got, ciphertext, strict=True)):
                    continue
                compatible += 1
                inverse = [deck.index(i) for i in range(size)]
                for part in parts:
                    bases = {(inverse[name] if kind == 0 else sites[name == space]) - off
                             for kind, name, off in part}
                    assert len({p % size for p in bases}) == 1
                assert all(deck[p] == g for p, g in fixed.items())
        assert compatible
        rows.append(dict(n=size, crib_cells=len(pattern[0]), compatible_full_keys=compatible,
                         prelude_equations=observed, fixed_slots=len(fixed), unique_fragments=len(unique)))
    return rows
