"""Support projection and full route formulas for whole-text puzzle packets."""
from collections import Counter
from itertools import permutations

from cg1426_pool import MeteredFormula
from fm1577_common import legal
from sc1409_replay_sat import FALSE, TRUE, Permutation

SLOTS = 4
# Identity, one swap, either 3-cycle, or any derangement on four endpoints.
PATTERNS = tuple((k, p) for k in (0, 2, 3, 4)
                 for p in permutations(range(k)) if all(j != v for j, v in enumerate(p)))
VARIANTS = ("route", "split")


class SlotFormula(MeteredFormula):
    def either(self, terms):
        terms = tuple(dict.fromkeys(term for term in terms if term != FALSE))
        if TRUE in terms:
            return TRUE
        if len(terms) <= 1:
            return terms[0] if terms else FALSE
        selected = self.fresh()
        self.add(-selected, *terms)
        for term in terms:
            self.add(-term, selected)
        return selected

    def both(self, left, right):
        if left == TRUE:
            return right
        if right == TRUE or left == right:
            return left
        if FALSE in (left, right) or left == -right:
            return FALSE
        selected = self.fresh()
        self.add(-selected, left)
        self.add(-selected, right)
        self.add(selected, -left, -right)
        return selected

    def word(self, width):
        return tuple(self.fresh() for _ in range(width))

    def copy(self, guard, before, after):
        for left, right in zip(before, after, strict=True):
            self.equality(guard, left, right)


def key_shape(row):
    positions = tuple(j for j, old in enumerate(row) if j != old)
    return positions, (len(positions), tuple(positions.index(row[j]) for j in positions))


class Endpoints:
    """A W4 pull row, indexed after the cyclic advance."""

    def __init__(self, formula, n):
        self.f = formula
        self.n = n
        self.options = {pat: formula.fresh() for pat in PATTERNS if pat[0] <= n}
        formula.exactly_one(list(self.options.values()))
        occupied = [formula.either(lit for (k, _), lit in self.options.items() if j < k)
                    for j in range(SLOTS)]
        self.select = [formula.word(n) for _ in range(SLOTS)]
        for j, select in enumerate(self.select):
            # No real selection when padded, exactly one when occupied.
            formula.exactly_one([*select, -occupied[j]])

        # If adjacent endpoints are occupied they must increase strictly.
        for previous, current in zip(self.select, self.select[1:]):
            smaller = FALSE
            for left, right in zip(previous, current, strict=True):
                formula.add(-right, smaller)
                smaller = formula.either((smaller, left))

        self.moved = tuple(formula.either(column) for column in zip(*self.select, strict=True))
        self.route = tuple(tuple(formula.either(lit for (k, perm), lit in self.options.items()
                                               if dst < k and perm[dst] == src)
                                 for src in range(SLOTS)) for dst in range(SLOTS))
        self._scatter = {}
        self.arcs = {}
        formula.phases.extend(-lit for lit in self.moved)

    def scatter(self, src, dest):
        """Select physical destination for the card gathered at endpoint src."""
        index = (src, dest)
        if index not in self._scatter:
            f = self.f
            self._scatter[index] = f.either(f.both(self.route[j][src], self.select[j][dest])
                                            for j in range(len(self.select)))
        return self._scatter[index]

    def arc(self, src, dest):
        if src == dest:
            return -self.moved[src]
        index = (src, dest)
        if index not in self.arcs:
            f = self.f
            self.arcs[index] = f.either(f.both(self.select[j][src], self.scatter(j, dest))
                                       for j in range(len(self.select)))
        return self.arcs[index]

    def assumptions(self, row):
        positions, shape = key_shape(row)
        return [self.options[shape], *(self.select[j][p] for j, p in enumerate(positions))]

    def model_row(self, model):
        k, perm = next(pat for pat, lit in self.options.items() if lit in model)
        chosen = [next(p for p, lit in enumerate(select) if lit in model)
                  for select in self.select[:k]]
        row = list(range(self.n))
        for j, old in enumerate(perm):
            row[chosen[j]] = chosen[old]
        return row

    def prepare(self, variant):
        if variant == "route":
            self.scatter_vectors = [tuple(self.scatter(j, p) for p in range(self.n))
                                    for j in range(len(self.select))]

    def transport(self, previous, after, variant):
        f = self.f
        before = previous[1:] + previous[:1]
        width = len(before[0])
        gathered = [f.word(width) for _ in self.select]
        for p, (source, target) in enumerate(zip(before, after, strict=True)):
            f.copy(-self.moved[p], source, target)

        for j, word in enumerate(gathered):
            for selector, source in zip(self.select[j], before, strict=True):
                f.copy(selector, source, word)
        if variant == "route":
            for selectors, word in zip(self.scatter_vectors, gathered, strict=True):
                for selector, target in zip(selectors, after, strict=True):
                    f.copy(selector, word, target)
        else:
            for j, selectors in enumerate(self.select):
                placed = f.word(width)
                for selector, target in zip(selectors, after, strict=True):
                    f.copy(selector, placed, target)
                for src, word in enumerate(gathered):
                    f.copy(self.route[j][src], word, placed)


class WideEndpoints(Endpoints):
    """An active prefix of sorted sites and a derangement of that prefix."""

    def __init__(self, formula, n, width):
        self.f = f = formula
        self.n = n
        width = min(width, n)
        self.select = [f.word(n) for _ in range(width)]
        occupied = f.word(width)
        for j, select in enumerate(self.select):
            f.exactly_one([*select, -occupied[j]])
            if j:
                f.add(-occupied[j], occupied[j-1])
                smaller = FALSE
                for left, right in zip(self.select[j-1], select, strict=True):
                    f.add(-right, smaller)
                    smaller = f.either((smaller, left))
        self.route = tuple(tuple(f.fresh() if j != k else FALSE for k in range(width))
                           for j in range(width))
        for j, (row, column) in enumerate(zip(self.route, zip(*self.route), strict=True)):
            f.exactly_one([*(x for x in row if x != FALSE), -occupied[j]])
            f.exactly_one([*(x for x in column if x != FALSE), -occupied[j]])
        self.moved = tuple(f.either(column) for column in zip(*self.select, strict=True))
        self._scatter, self.arcs = {}, {}
        f.phases.extend(-lit for lit in self.moved)

    def assumptions(self, row):
        sites, (_, order) = key_shape(row)
        return [*(self.select[j][site] for j, site in enumerate(sites)),
                *(self.route[j][k] for j, k in enumerate(order)),
                *(-lit for p, lit in enumerate(self.moved) if p not in sites)]

    def model_row(self, model):
        chosen = [next((p for p, lit in enumerate(select) if lit in model), None)
                  for select in self.select]
        row = list(range(self.n))
        for j, site in enumerate(chosen):
            if site is not None:
                src = next(k for k, lit in enumerate(self.route[j]) if lit in model)
                row[site] = chosen[src]
        return row


def anchor_clauses(formula, n, readers, moves, ciphertext, crib, variant):
    """Key-only consequences of adjacent reads and straight unbroken paths."""
    adjacent, two_step, short_paths, hits = set(), set(), set(), set()
    for glyphs, text in zip(ciphertext, crib, strict=True):
        slots = [readers[x] for x in text]
        for t, (x, y) in enumerate(zip(slots, slots[1:])):
            adjacent.add((text[t], (x - 1) % n, y, glyphs[t] == glyphs[t + 1]))
            if t + 2 < len(text) and glyphs[t] == glyphs[t + 2]:
                two_step.add((text[t], text[t + 1], (x - 1) % n, slots[t + 2]))
            for gap in range(3, min(6, len(text) - t)):
                if glyphs[t] == glyphs[t + gap]:
                    short_paths.add((tuple(text[t:t + gap]), (x - 1) % n, slots[t + gap]))

        # In a message, a glyph which never moves at a touched endpoint
        # follows the pure advance. The backward walk reverses that advance.
        for direction in (1, -1):
            for t, anchor in enumerate(glyphs):
                path = []
                for u in range(t + direction, len(text) if direction > 0 else -1, direction):
                    s = min(u, u - direction)
                    p = (slots[t] - (s - t + 1)) % n
                    path.append(moves[text[s]].moved[p])
                    straight = (slots[t] - (u - t)) % n == slots[u]
                    same = glyphs[u] == anchor
                    if straight != same:
                        hits.add(tuple(sorted(set(path))))
                        break
                    if same:
                        # A lone touched endpoint along a pure path cannot
                        # both divert the card and return it to that path.
                        # Use occurrences before deduplication.
                        for j, lit in enumerate(path):
                            others = set(path[:j] + path[j + 1:])
                            if lit not in others:
                                hits.add(tuple(sorted({-lit, *others})))
                        break

    for x, p, q, equal in sorted(adjacent):
        arc = moves[x].arc(p, q)
        formula.add(arc if equal else -arc)
    for x, y, p, q in sorted(two_step):
        for mid in range(n):
            first = moves[x].arc(p, mid)
            second = moves[y].arc((mid - 1) % n, q)
            formula.equality(TRUE, first, second)
    # The first and last known positions pin the indicator of this one glyph.
    # Route its indicator through the intervening moves without a full deck.
    for letters, p, q in sorted(short_paths):
        before = [(moves[letters[0]].arc(p, mid),) for mid in range(n)]
        for offset, x in enumerate(letters[1:-1], start=1):
            if offset == len(letters) - 2:
                after = [(moves[letters[-1]].arc((mid - 1) % n, q),) for mid in range(n)]
            else:
                after = [formula.word(1) for _ in range(n)]
            moves[x].transport(before, after, variant)
            before = after
    for clause in sorted(hits):
        formula.add(*clause)
    return dict(adjacent=len(adjacent), two_step=len(two_step),
                short_paths=len(short_paths), straight_path=len(hits))


class SlotEncoding:
    """Reset bijection followed by an exact transport at every known prefix."""

    def __init__(self, solver, case, move_width, variant, prefix_limit=None):
        self.move_width = move_width
        if variant not in VARIANTS:
            raise ValueError(variant)
        self.case = case
        self.formula = f = SlotFormula(solver)
        n, width = case.n, (case.n - 1).bit_length()
        self.topology = Counter()
        if any(x is None for text in case.crib for x in text):
            raise ValueError("The slot formula requires the whole practice text")
        if len(set(case.readers)) != case.a:
            raise ValueError("Readers must occupy different slots")

        # Trie nodes denote decks just before a read. A shared plaintext
        # prefix yields exactly the same deck. Terminal transitions are unused.
        reads, edges = {}, {}
        contradiction = False
        for glyphs, text in zip(case.ciphertext, case.crib, strict=True):
            assert len(glyphs) == len(text)
            if prefix_limit is not None:
                glyphs, text = glyphs[:prefix_limit], text[:prefix_limit]
            if not text:
                continue
            prefix = ()
            for t, (glyph, x) in enumerate(zip(glyphs, text, strict=True)):
                obs = reads.setdefault(prefix, {})
                slot = case.readers[x]
                if obs.setdefault(slot, glyph) != glyph:
                    contradiction = True
                if t + 1 < len(text):
                    child = prefix + (x,)
                    edges.setdefault(child, (prefix, x))
                    prefix = child
        for obs in reads.values():
            if len(set(obs.values())) != len(obs):
                contradiction = True
        root = dict(case.names)
        for slot, glyph in reads.get((), {}).items():
            if root.setdefault(slot, glyph) != glyph:
                contradiction = True
        if len(set(root.values())) != len(root):
            contradiction = True
        if contradiction:
            f.add()
            self.names, self.moves = None, []
            return

        available = ((1 << n) - 1) ^ sum(1 << glyph for glyph in root.values())
        self.names = Permutation(f, [1 << root[p] if p in root else available for p in range(n)])
        reset = [tuple(self.names.bits(False, p)) for p in range(n)]
        self.moves = [(Endpoints(f, n) if move_width == 4 else WideEndpoints(f, n, move_width))
                      for _ in range(case.a)]
        for x, row in case.moves.items():
            if legal(row, x, case.readers, f"W{move_width}", n):
                for lit in self.moves[x].assumptions(row):
                    f.add(lit)
            else:
                f.add()

        for x in sorted({letter for text in case.crib for letter in text}):
            self.moves[x].prepare(variant)
        with f.section("anchor_clauses"):
            self.topology.update(anchor_clauses(f, n, case.readers, self.moves,
                                                case.ciphertext, case.crib, variant))
        decks = {(): reset}
        with f.section("transport"):
            for child, (parent, x) in edges.items():
                obs = reads[child]
                target = [tuple(TRUE if obs[p] >> bit & 1 else FALSE for bit in range(width))
                          if p in obs else f.word(width) for p in range(n)]
                decks[child] = target
                self.moves[x].transport(decks[parent], target, variant)
        self.topology.update(transitions=len(edges), emitted_nodes=len(reads))

    def assumptions(self, q, rows):
        if self.names is None or sorted(q) != list(range(self.case.n)):
            return [FALSE]
        if len(rows) != self.case.a or not all(legal(row, x, self.case.readers, f"W{self.move_width}", self.case.n)
                                               for x, row in enumerate(rows)):
            return [FALSE]
        selected = [self.names.forward[p].get(glyph, FALSE) for p, glyph in enumerate(q)]
        for move, row in zip(self.moves, rows, strict=True):
            selected.extend(move.assumptions(row))
        return sorted(set(selected) - {TRUE})

    def support_variables(self):
        return tuple(lit for move in self.moves for lit in move.moved)

    def support_signature(self, selected):
        return tuple(lit in selected for lit in self.support_variables())

    def support_assumptions(self, signature):
        return [lit if active else -lit
                for lit, active in zip(self.support_variables(), signature, strict=True)]

    def witness(self, selected):
        return dict(q=self.names.selected(selected),
                    T=[move.model_row(selected) for move in self.moves],
                    plaintext=self.case.crib)
