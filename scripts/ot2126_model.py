"""Partial cells in the frozen Separator range tier, with verdict-only output."""
from collections import defaultdict
from itertools import combinations
from time import process_time

from cm1959_model import Contradiction
from jc1962_model import crib_sites
from mf1956_model import opening_tree
from sf2097_model import RangeJoin
from ws1993_model import move_domains

ANY, LETTER, SPACE = -3, -2, -1


class Sheet:
    def __init__(self, ciphertext, n=83, readers=27, width=(8, 16)):
        self.cells, self.paths, self.internal = opening_tree(ciphertext)
        self.n, self.readers, self.width = n, readers, width
        self.clocks = {}
        for path in self.paths:
            for clock, cell in enumerate(path):
                self.clocks[cell] = clock
        self.full = max(map(len, self.paths))


def opening(sheet, rows, depth):
    """Return canonical unnamed equality classes on the shared tree."""
    names = {sheet.readers - 1: SPACE}
    state = {}
    for path, row in zip(sheet.paths, rows, strict=True):
        for cell, ch in zip(path[:depth], row[:depth], strict=True):
            token = names.setdefault(ch, len(names) - 1)
            assert state.setdefault(cell, token) == token
    return state


def prepare(sheet, state, guard):
    """Reuse frozen offset and move closure on deterministic board segments."""
    space = sheet.readers - 1
    labels = {i: space if token == SPACE else token for i, token in state.items()
              if token == SPACE or token >= 0}
    letters = {i for i, token in state.items() if token == LETTER}
    boards, edges = defaultdict(list), {}
    anchors = {-1: (-1, 0)}
    for i, (parent, glyph) in enumerate(sheet.cells):
        board, offset = anchors[parent]
        if i in labels:
            boards[board].append((labels[i], offset, glyph))
        if i in labels and labels[i] == space:
            edges[i] = board, offset + 1
            anchors[i] = i, 0
        elif i in labels or i in letters:
            anchors[i] = board, offset + 1
        else:
            # The state after this cell is available to SAT, but its rotation
            # relative to the preceding board is unknown during closure.
            anchors[i] = i, 0
    case = dict(n=sheet.n, reader_count=sheet.readers, width=sheet.width, space_site=0)
    domains, origin, delta, fixed = crib_sites(case, boards)
    moves = move_domains(sheet.n, *sheet.width, fixed, edges)
    guard()
    return case, (sheet.cells, sheet.paths, sheet.internal, labels, boards, edges), (
        domains, origin, delta, fixed, moves), letters


class PartialJoin(RangeJoin):
    """Unnamed letters select any non-space occupied site independently."""

    def extend(self, horizon):
        # Preserve the range tier's ordinary deck transition, hit matrix,
        # move grounding and pinned boards. An unnamed letter cannot move it.
        f = self.f
        prefix = {i for path in self.paths for i in path[:horizon]}
        start_cells = sorted(i for i in prefix if self.hits[i] is None)
        for i in start_cells:
            self.guard()
            parent, glyph = self.cells[i]
            deck = self.decks[parent]
            known = self.labels.get(i)
            letter_only = i in self.letters
            if known is None:
                hits = {p: f.new() for p in self.bank if not letter_only or p != self.space_site}
                f.exactly_one(list(hits.values()))
                for p, hit in hits.items():
                    f.add([-hit, self.bank[p]])
            else:
                hits = self.site[known]
            self.hits[i] = hits
            for p, hit in hits.items():
                self.require_glyph(hit, deck[p], glyph)
            if i not in self.internal:
                continue
            base = deck[1:] + deck[:1]
            if letter_only or (known is not None and known != self.space):
                self.decks[i] = base
                continue
            trigger = hits[self.space_site]
            out = self.add_advance(base, trigger)
            self.transitions.append((i, trigger, base, out))
            self.decks[i] = out
            if known == self.space or self.n <= 17:
                guards = [] if known == self.space else [-trigger]
                for dest, row in enumerate(self.moves):
                    for source, flag in row.items():
                        if source != dest and flag is not None:
                            f.equal_bits(base[source], out[dest], [*guards, -flag])
                            self.grounded[dest, source].add(i)
        for i in [-1, *start_cells]:
            for p, glyph in self.fixed_boards.get(i, {}).items():
                if i in self.decks:
                    for digit, bit in enumerate(self.decks[i][p]):
                        f.add([bit if glyph >> digit & 1 else -bit])
        self.active = horizon
        self.add_suffix_relations()

    def __init__(self, prepared, depth, guard):
        case, geometry, preparation, self.letters = prepared
        self.guard = guard
        # A range tier horizon depends on the deepest explicit observation.
        case["prefixes"] = [range(depth)]
        super().__init__(case, geometry, preparation, "first")


def solve(model, guard, assumptions=()):
    """Certify the range decision using the frozen lazy move clauses."""
    while True:
        guard()
        model.solver.conf_budget(200)
        status = model.solver.solve_limited(assumptions=list(assumptions))
        if status is None:
            continue
        if not status:
            return None
        assignment = bytearray(value > 0 for value in [0, *model.solver.get_model()])
        move = [next(p for p, lit in row.items() if lit is None or assignment[lit])
                for row in model.moves]
        if not model.complete(assignment, move):
            return assignment, sum(i != p for i, p in enumerate(move))


def check_partial(sheet, state, cap=None, check=lambda: None):
    """Return REFUTED, CONSISTENT or CAPPED on a partial opening and all bodies."""
    started = process_time()

    def guard():
        check()
        if cap is not None and process_time() - started >= cap:
            raise TimeoutError("Partial check CPU cap")

    phase = "closure"
    model = PartialJoin.__new__(PartialJoin)
    try:
        valid = set(range(sheet.readers - 1)) | {ANY, LETTER, SPACE}
        if any(i not in sheet.clocks or token not in valid for i, token in state.items()):
            raise ValueError("Invalid partial tree cell")
        state = {i: token for i, token in state.items() if token != ANY}
        prepared = prepare(sheet, state, guard)
        depth = max((sheet.clocks[i] + 1 for i in state), default=0)
        phase = "formula"
        model.__init__(prepared, depth, guard)
        remaining = sorted(set(model.horizons[1:] + [model.final_horizon]))
        for horizon in [model.active, *remaining]:
            phase = f"clock-{horizon}"
            if horizon > model.active:
                model.extend(horizon)
            result = solve(model, guard)
            if result is None:
                return "REFUTED", phase
        return "CONSISTENT", phase
    except Contradiction as error:
        return "REFUTED", str(error)
    except TimeoutError:
        check()  # Distinguish the stage deadline from a bounded call.
        return "CAPPED", phase
    finally:
        if hasattr(model, "solver"):
            model.solver.delete()
