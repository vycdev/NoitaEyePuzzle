"""Sparse moved-card transport and exact lazy reader observations."""
from cg1426_pool import MeteredFormula
from cl1466_engine import LayoutCase
from fr1587_free import FreePool
from sc1409_replay_sat import FALSE, TRUE

EAGER_DEPTH = 12
MAX_SHORT_GAP = 4
MAX_RETURN_GAP = 6


def route_lanes(formula, move, advance):
    """Cover the moved slots with four ordered lanes shared by every use of a row."""
    slots = range(len(advance))
    diagonal = [move.inverse[slot].get(advance[slot], FALSE) for slot in slots]
    inputs = [[formula.fresh() for _ in slots] for _ in range(4)]
    outputs = [[formula.fresh() for _ in slots] for _ in range(4)]
    for column, default in zip(zip(*inputs, strict=True), diagonal, strict=True):
        formula.amo(column)
        formula.add(default, *column)
        for selected in column:
            formula.add(-selected, -default)
    for source, target in zip(inputs, outputs, strict=True):
        formula.amo(source)
        formula.amo(target)
        # Selecting an input slot determines exactly one output slot. The
        # reverse implication below prevents outputs from an empty lane.
        for slot, selected in enumerate(source):
            for dest, arc in move.forward[advance[slot]].items():
                formula.add(-selected, -arc, target[dest])
        for selected in target:
            formula.add(-selected, *source)
    for previous, current in zip(inputs, inputs[1:]):
        for slot, selected in enumerate(current):
            formula.add(-selected, *previous[:slot])
    return diagonal, inputs, outputs


class PathPool(FreePool):
    def __init__(self, formula, case):
        self.lanes, self.unchecked = {}, {}
        super().__init__(formula, case)
        if self.names is not None:
            self.short_paths()

    def move_deck(self, source, destination, move):
        formula = self.formula
        before, after = self.deck_bits(source), self.deck_bits(destination)
        if move not in self.lanes:
            with formula.section("shared_route_lanes"):
                self.lanes[move] = route_lanes(formula, move, self.advance)
        diagonal, inputs, outputs = self.lanes[move]
        # Rotation is free. Each default row copies from its rotated slot.
        rotated = [before[old] for old in self.advance]
        for default, src, dest in zip(diagonal, rotated, after, strict=True):
            for left, right in zip(src, dest, strict=True):
                formula.equality(default, left, right)
        # Only the four displaced glyphs use indexed lane variables.
        for source_lits, target_lits in zip(inputs, outputs, strict=True):
            bits = [formula.fresh() for _ in before[0]]
            for choices, rows in ((source_lits, rotated), (target_lits, after)):
                for selected, row in zip(choices, rows, strict=True):
                    for left, right in zip(row, bits, strict=True):
                        formula.equality(selected, left, right)
        self.topology["sparse_lane_links"] += 1

    def emit(self, edge):
        if len(edge) <= EAGER_DEPTH:
            return super().emit(edge)
        if edge not in self.letters:
            letter = self.known[edge]
            self.letters[edge] = {letter: TRUE}
            self.unchecked[edge] = set()
            self.topology["deferred_emissions"] += 1
        return self.letters[edge]

    def short_paths(self):
        """Every untouched glyph follows default advance between two observations."""
        windows = set()
        for text, glyphs in zip(self.case.crib, self.case.ciphertext, strict=True):
            for end, glyph in enumerate(glyphs):
                for gap in range(2, min(MAX_SHORT_GAP, end)+1):
                    start = end-gap
                    windows.add((tuple(text[start:end+1]), glyph == glyphs[start]))
        with self.formula.section("short_glyph_paths"):
            for text, equal in sorted(windows):
                for slot, reader in enumerate(self.reader[text[0]]):
                    sites = [(slot-i) % self.n for i in range(1, len(text))]
                    end_reader = self.reader[text[-1]][sites[-1]]
                    if text[0] == text[-1] and sites[-1] != slot:
                        if not equal:
                            continue
                        end_reader = FALSE
                    diagonal = [self.moves[letter].inverse[site].get(self.advance[site], FALSE)
                                for letter, site in zip(text[:-1], sites, strict=True)]
                    self.formula.add(-reader, *(-lit for lit in diagonal),
                                     end_reader if equal else -end_reader)

    def emission_refinements(self, values):
        readers = [next(slot for slot, lit in enumerate(row) if lit in values)
                   for row in self.reader]
        pending = []
        for edge, loaded in self.unchecked.items():
            letter, glyph = self.known[edge], edge[-1]
            site = readers[letter]
            if site in loaded:
                continue
            deck = self.decks[edge[:-1]]
            observed = sum(1 << j for j, bit in enumerate(deck.bits(site)) if bit in values)
            if observed != glyph:
                pending.append((edge, deck, letter, site))
        return pending

    def refine_emissions(self, pending):
        with self.formula.section("refined_reader_emissions"):
            for edge, deck, letter, site in pending:
                deck.observe(site, edge[-1], self.reader[letter][site])
                self.unchecked[edge].add(site)
        self.topology["emission_refinement_rounds"] += 1
        self.topology["emission_refined_sites"] += len(pending)


def path_pool(solver, packet):
    return build_path_pool(solver, packet, PathPool)


class ReturnPathPool(PathPool):
    """Connect the shortest exact returns directly through the key variables."""
    def __init__(self, formula, case):
        super().__init__(formula, case)
        if self.names is not None:
            self.return_paths()

    def return_paths(self):
        endpoints = {}
        for text, glyphs in zip(self.case.crib, self.case.ciphertext, strict=True):
            for end, glyph in enumerate(glyphs):
                for gap in range(1, min(end, MAX_RETURN_GAP)+1):
                    start = end-gap
                    if glyph == glyphs[start]:
                        segment = tuple(text[start:end])
                        if endpoints.setdefault(segment, text[end]) != text[end]:
                            self.formula.add()
                            return
        positions = {path: self.reader[letter] for path, letter in endpoints.items()}
        paths = {path[:i] for path in endpoints for i in range(1, len(path)+1)}
        with self.formula.section("exact_short_returns"):
            for path in sorted(paths, key=lambda item: (len(item), item)):
                if path not in positions:
                    positions[path] = [self.formula.fresh() for _ in range(self.n)]
                    self.formula.exactly_one(positions[path])
                source = positions[path[:-1]] if len(path) > 1 else self.reader[path[0]]
                dest = positions[path]
                move = self.moves[path[-1]]
                for old, arcs in enumerate(move.forward):
                    for new, selected in arcs.items():
                        self.formula.equality(selected, source[old], dest[new])
        self.topology["exact_return_endpoints"] = len(endpoints)
        self.topology["exact_return_path_steps"] = len(paths)


def return_path_pool(solver, packet):
    return build_path_pool(solver, packet, ReturnPathPool)


def build_path_pool(solver, packet, encoding):
    case = LayoutCase(**(packet | {field: dict(packet[field]) for field in ("moves", "names")}))
    pool = encoding(MeteredFormula(solver), case)
    solver.attach(pool)
    return pool
