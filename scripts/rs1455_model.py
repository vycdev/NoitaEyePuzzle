"""Reader-variable clauses for the frozen synthetic L1249 puzzle engine."""
from cg1426_pool import SparsePrefixPool
from sc1409_replay_sat import FALSE, TRUE


def root_domains(case, names=None, moves=None):
    """Start with layout-independent masks and the supplied key cells only."""
    n, a = case.n, case.a
    names = case.names if names is None else names
    supplied = case.moves if moves is None else moves
    domains = []
    for letter in range(a):
        for site in range(n):
            old = supplied[letter][site] if letter in supplied else -1
            if letter == 0:
                assert old in (-1, site)
                old = site
            domains.append((1 << n) - 1 if old < 0 else 1 << ((old + 1) % n))
    domains.extend(1 << names[site] if site in names else (1 << n) - 1 for site in range(n))

    by_text, by_glyphs, states = {(): ()}, {(): ()}, set()
    for crib, cipher in zip(case.crib, case.ciphertext, strict=True):
        length = next((i for i, letter in enumerate(crib) if letter is None), len(crib))
        for stop in range(1, length + 1):
            text, glyphs = tuple(crib[:stop]), tuple(cipher[:stop])
            if by_glyphs.setdefault(glyphs, text) != text:
                return {"status": "UNSAT"}
            if by_text.setdefault(text, glyphs) != glyphs:
                return {"status": "UNSAT"}
            if stop < length:
                states.add(text)
    domains.extend([(1 << n) - 1] * (len(states) * n))
    return {"status": "ROOT_COMPLETE", "root_domains": domains}


class ReaderPool(SparsePrefixPool):
    def __init__(self, formula, case, root, stock_links=448, *, force_spaced=False):
        super().__init__(formula, case, root, stock_links)
        self.reader_vars = []
        self.occupied = []
        if self.names is None:
            return
        n, a = self.n, self.a
        with formula.section("readers"):
            for letter in range(a):
                # Row zero is identity. With reader zero at site zero, its
                # emitted card lands at site n-1, so that site is a hole.
                choices = ({0: TRUE} if letter == 0 else
                           {site: formula.fresh() for site in range(1, n - 1)})
                formula.exactly_one(list(choices.values()))
                if force_spaced and letter:
                    formula.add(choices[n * letter // a])
                self.reader_vars.append(choices)
            for site in range(n):
                if site in (0, n - 1):
                    self.occupied.append(TRUE if site == 0 else FALSE)
                    continue
                options = [row[site] for row in self.reader_vars[1:]]
                formula.amo(options)
                lit = formula.fresh()
                self.occupied.append(lit)
                formula.add(-lit, *options)
                for choice in options:
                    formula.add(-choice, lit)
        with formula.section("reader_legality"):
            for x, choices in enumerate(self.reader_vars):
                for site, reader in choices.items():
                    for destination, arc in self.moves[x].forward[site].items():
                        formula.add(-reader, -arc, -self.occupied[destination])

    def emit(self, edge):
        if edge in self.letters:
            return self.letters[edge]
        with self.formula.section("emissions"):
            deck = self.decks[edge[:-1]]
            glyph = edge[-1]
            known = self.known.get(edge)
            choices = ({known: TRUE} if known is not None else
                       {x: self.formula.fresh() for x in range(self.a)})
            self.formula.exactly_one(list(choices.values()))
            for letter, x_lit in choices.items():
                for site, reader in self.reader_vars[letter].items():
                    if deck.permutation is not None:
                        glyph_lit = deck.permutation.forward[deck.slots[site]].get(glyph, FALSE)
                        self.formula.add(-x_lit, -reader, glyph_lit)
                    else:
                        for offset, bit in enumerate(deck.bits(site)):
                            self.formula.add(-x_lit, -reader, bit if glyph & (1 << offset) else -bit)
            self.letters[edge] = choices
            self.topology["emissions"] += 1
        return choices

    def candidate(self, values):
        key, pushes = super().candidate(values)
        key["readers"] = [next(site for site, lit in row.items() if lit == TRUE or lit in values)
                          for row in self.reader_vars]
        return key, pushes

    def trace(self, key, pushes, values):
        # The base replay walks physical positions, using the candidate layout.
        previous = self.readers
        try:
            self.readers = key["readers"]
            return super().trace(key, pushes, values)
        finally:
            self.readers = previous

    def explain(self, key, pushes, path, index, text, glyph):
        """Imply that the card's proved landing coordinate can emit here."""
        last = next((t for t in range(index - 1, -1, -1) if path[t + 1][-1] == glyph), None)
        if last is None:
            slot = key["q"].index(glyph)
            support = {self.names.forward[slot][glyph]}
            start = 0
        else:
            letter = text[last]
            slot = key["readers"][letter]
            support = {self.letters[path[last + 1]][letter], self.reader_vars[letter][slot]}
            start = last
        for t in range(start, index):
            letter = text[t]
            new = pushes[letter][slot]
            support.add(self.letters[path[t + 1]][letter])
            support.add(self.moves[letter].forward[slot][new])
            slot = new
        known = self.known.get(path[index + 1])
        needed = self.occupied[slot] if known is None else self.reader_vars[known].get(slot, FALSE)
        with self.formula.section("replay"):
            clause = [-lit for lit in sorted(support) if lit != TRUE]
            self.formula.add(needed, *clause)
        return len(clause) + int(needed != FALSE)

    def refine_duplicate(self, text, key, pushes, values):
        """A deferred emission depends on the replay path and its reader."""
        denied = [match for match in self.blocked[self.text_key(text)] if match[2] not in values]
        assert denied
        with self.formula.section("blocking"):
            for message, position, lit in denied:
                glyph = self.case.ciphertext[message][position]
                slot = key["q"].index(glyph)
                support = {self.names.forward[slot][glyph]}
                for letter in text[message][:position]:
                    new = pushes[letter][slot]
                    support.add(self.moves[letter].forward[slot][new])
                    slot = new
                letter = text[message][position]
                assert slot == key["readers"][letter]
                support.add(self.reader_vars[letter][slot])
                self.formula.add(lit, *(-item for item in sorted(support) if item != TRUE))
        self.topology["deferred_match_refinements"] += len(denied)

    def block_key(self, key, pushes):
        """Block this full labelled key for exhaustive toy comparisons."""
        clause = [-self.names.forward[slot][glyph] for slot, glyph in enumerate(key["q"])]
        for move, push in zip(self.moves, pushes, strict=True):
            clause.extend(-move.forward[old][new] for old, new in enumerate(push))
        clause.extend(-row[slot] for row, slot in zip(self.reader_vars, key["readers"], strict=True))
        self.formula.add(*clause)

    def fixed(self, get):
        known = super().fixed(get)
        if self.names is not None:
            known["readers"] = {x: site for x, row in enumerate(self.reader_vars)
                                for site, lit in row.items() if get(lit) > 0}
        return known
