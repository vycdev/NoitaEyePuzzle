"""Two exact clause-learning encodings for the synthetic L1249 deck puzzle."""
from collections import Counter
import ctypes
from pathlib import Path
import resource
import sys

import pysolvers
from pysat.solvers import Cadical300

from nm1399_run import physical
from sc1409_replay_io import parse, read, text_hash, write
from sc1409_replay_sat import FALSE, TRUE, Formula, Permutation, awake, key_variables

SEED = 1409
PASSES = {"prefix": 3, "suffix": 1}
MEMORY = 1 << 30


class CountOnly:
    def add_clause(self, clause):
        pass


class FixedValues:
    """Read CaDiCaL's permanent assignments without adding probe decisions."""

    def __init__(self, solver):
        self.library = ctypes.CDLL(pysolvers.__file__)
        self.fixed = getattr(self.library, "_ZNK10CaDiCaL3006Solver5fixedEi")
        self.fixed.argtypes = [ctypes.c_void_p, ctypes.c_int]
        self.fixed.restype = ctypes.c_int
        capsule = ctypes.pythonapi.PyCapsule_GetPointer
        capsule.argtypes = [ctypes.py_object, ctypes.c_char_p]
        capsule.restype = ctypes.c_void_p
        self.pointer = capsule(solver.cadical, None)

    def __call__(self, literal):
        if abs(literal) == 1:
            return literal
        return self.fixed(self.pointer, literal)


class Deck:
    """Glyph bits by physical slot, optionally linked to a one-hot permutation."""

    def __init__(self, formula, n, permutation=None, slots=None, bits=None):
        self.formula = formula
        self.n = n
        self.permutation = permutation
        self.slots = tuple(range(n)) if slots is None else slots
        self.width = (n - 1).bit_length()
        self.bit_rows = bits
        self.positions = {}
        if permutation is None and bits is None:
            self.bit_rows = [[formula.fresh() for _ in range(self.width)] for _ in range(n)]

    def bits(self, slot):
        if self.permutation is not None:
            return self.permutation.bits(False, self.slots[slot])
        return self.bit_rows[slot]

    def positions_for(self, glyph):
        if glyph not in self.positions:
            self.positions[glyph] = {
                slot: row[glyph] for slot, ref in enumerate(self.slots)
                if glyph in (row := self.permutation.forward[ref])
            }
        return self.positions[glyph]

    def permuted(self, inverse):
        if self.permutation is not None:
            return Deck(self.formula, self.n, self.permutation, tuple(self.slots[old] for old in inverse))
        return Deck(self.formula, self.n, bits=[self.bits(old) for old in inverse])

    def observe(self, slot, glyph, guard):
        if self.permutation is not None:
            self.formula.add(-guard, self.permutation.forward[self.slots[slot]].get(glyph, FALSE))
        else:
            for offset, bit in enumerate(self.bits(slot)):
                self.formula.add(-guard, bit if (glyph >> offset) & 1 else -bit)


class Encoding:
    def __init__(self, formula, case, root):
        self.formula, self.case = formula, case
        self.n, self.a = case.n, case.a
        self.readers = case.readers
        self.topology = Counter()
        self.paths = []
        self.known = {}
        for cr, cipher in zip(case.crib, case.ciphertext, strict=True):
            path = [()]
            for index, glyph in enumerate(cipher):
                edge = path[-1] + (glyph,)
                path.append(edge)
                if cr[index] is not None:
                    previous = self.known.setdefault(edge, cr[index])
                    if previous != cr[index]:
                        formula.add()
            self.paths.append(path)
        if root["status"] == "UNSAT":
            formula.add()
            self.names, self.moves, self.decks, self.letters = None, [], {}, {}
            return
        assert root["status"] == "ROOT_COMPLETE"
        domains = root["root_domains"]
        self.names, self.moves = key_variables(formula, case, domains)
        self.constant_route = [
            move.selected(set(), inverse=True) if all(len(row) == 1 for row in move.forward) else None
            for move in self.moves
        ]
        self.build_prefix(domains[self.a * self.n:])

    def build_prefix(self, domains):
        # Native states are in first-occurrence order and use the known text
        # as trie labels. A ciphertext disagreement on the same text is UNSAT.
        n = self.n
        text_nodes = {(): ()}
        bases = [()]
        links = []
        slots = {(): tuple(range(n))}
        base_for = {(): ()}
        combined = {(): list(domains[:n])}
        for crib, path in zip(self.case.crib, self.paths, strict=True):
            text = ()
            length = next((i for i, x in enumerate(crib) if x is None), len(crib))
            for time, x in enumerate(crib[:length - 1] if length else ()):
                parent, child = path[time:time + 2]
                text += (x,)
                if text in text_nodes:
                    if text_nodes[text] != child:
                        self.formula.add()
                    continue
                text_nodes[text] = child
                state = len(bases)
                masks = domains[state * n:(state + 1) * n]
                assert len(masks) == n
                assert child not in slots
                if (route := self.constant_route[x]) is None:
                    base = child
                    slots[child] = tuple(range(n))
                    combined[base] = list(masks)
                    links.append((parent, child, x))
                else:
                    base = base_for[parent]
                    slots[child] = tuple(slots[parent][old] for old in route)
                    for at, ref in enumerate(slots[child]):
                        combined[base][ref] &= masks[at]
                bases.append(child)
                base_for[child] = base
        assert len(domains) == n * len(bases)
        for slot, mask in enumerate(combined[()]):
            for glyph, lit in self.names.forward[slot].items():
                if not mask & (1 << glyph):
                    self.formula.add(-lit)
        permutations = {node: Permutation(self.formula, mask) for node, mask in combined.items() if node}
        permutations[()] = self.names
        self.decks = {p: Deck(self.formula, n, permutations[base_for[p]], slots[p]) for p in bases}
        self.letters = {}
        self.topology.update(prefix_decks=len(permutations), prefix_states=len(bases), prefix_links=len(links))
        for parent, child, x in links:
            self.prefix_transport(self.decks[parent], self.decks[child], self.moves[x])

    def prefix_transport(self, source, destination, move):
        formula = self.formula
        width = (self.n - 1).bit_length()
        for glyph in range(self.n):
            before, after = source.positions_for(glyph), destination.positions_for(glyph)
            for positions, targets, arcs, inverse, shift in (
                (before, after, move.forward, False, -1),
                (after, before, move.inverse, True, 1),
            ):
                target_bits = None
                for slot, here in positions.items():
                    options = arcs[slot]
                    if len(options) <= PASSES["prefix"] * width // 2 or len(targets) == 1:
                        for other, arc in options.items():
                            formula.add(-here, -arc, targets.get(other, FALSE))
                    else:
                        baseline = (slot + shift) % self.n
                        formula.add(-here, -options.get(baseline, FALSE), targets.get(baseline, FALSE))
                        if target_bits is None:
                            target_bits = formula.bits(targets, width)
                        for left, right in zip(move.bits(inverse, slot), target_bits, strict=True):
                            formula.equality(here, left, right)

    def emit(self, edge):
        if edge in self.letters:
            return self.letters[edge]
        source = self.decks[edge[:-1]]
        glyph = edge[-1]
        if edge in self.known:
            choices = {self.known[edge]: TRUE}
        else:
            available = (source.positions_for(glyph) if source.permutation is not None else self.readers)
            options = [x for x, slot in enumerate(self.readers) if slot in available]
            choices = {x: TRUE if len(options) == 1 else self.formula.fresh() for x in options}
            self.formula.exactly_one(list(choices.values()))
        for x, lit in choices.items():
            source.observe(self.readers[x], glyph, lit)
        self.letters[edge] = choices
        self.topology["emissions"] += 1
        return choices

    def route(self, choices):
        if len(choices) == 1:
            x = next(iter(choices))
            return self.constant_route[x], self.moves[x]
        formula, n = self.formula, self.n
        domains = [0] * n
        for x in choices:
            for new, olds in enumerate(self.moves[x].inverse):
                for old in olds:
                    domains[new] |= 1 << old
        route = Permutation(formula, domains)
        for x, lit in choices.items():
            move = self.moves[x]
            for new in range(n):
                for a, b in zip(move.bits(True, new), route.bits(False, new), strict=True):
                    formula.equality(lit, a, b)
        self.topology["mux_routes"] += 1
        return None, route

    def suffix_transport(self, edge, choices):
        source = self.decks[edge[:-1]]
        inverse, route = self.route(choices)
        if inverse is not None:
            self.decks[edge] = source.permuted(inverse)
            self.topology["collapsed_suffix_links"] += 1
            return
        target = Deck(self.formula, self.n)
        # For a mux, the new slot indexes the forward permutation. For a
        # fixed-letter move it indexes the inverse old-to-new arc table.
        arcs = route.inverse if len(choices) == 1 else route.forward
        for new, olds in enumerate(arcs):
            target_bits = target.bits(new)
            for old, lit in olds.items():
                for left, right in zip(source.bits(old), target_bits, strict=True):
                    self.formula.equality(lit, left, right)
        self.decks[edge] = target
        self.topology["suffix_links"] += 1

    def extend(self, path, positions):
        for edge in path[1:positions + 1]:
            if edge[:-1] not in self.decks:
                parent = edge[:-1]
                choices = self.letters[parent]
                self.suffix_transport(parent, choices)
            self.emit(edge)

    def prepare(self, variant):
        if self.names is None:
            return
        for crib, path in zip(self.case.crib, self.paths, strict=True):
            known = next((i for i, x in enumerate(crib) if x is None), len(crib))
            positions = len(crib) if variant == "A" else min(len(crib), known + PASSES["suffix"])
            self.extend(path, positions)

    def candidate(self, values):
        q = self.names.selected(values)
        pushes = [move.selected(values) for move in self.moves]
        rows = [[(old - 1) % self.n for old in move.selected(values, inverse=True)] for move in self.moves]
        return dict(q=q, T=rows), pushes

    def trace(self, key, pushes, values):
        """Find one real replay failure per message, with its arc explanation."""
        read_at = {site: x for x, site in enumerate(self.readers)}
        names = [key["q"].index(glyph) for glyph in range(self.n)]
        texts, failures = [], []
        for crib, cipher, path in zip(self.case.crib, self.case.ciphertext, self.paths, strict=True):
            positions = names.copy()
            text = []
            for index, (glyph, known) in enumerate(zip(cipher, crib, strict=True)):
                letter = read_at.get(positions[glyph])
                if letter is None or (known is not None and letter != known):
                    assert path[index + 1] not in self.letters, "encoded replay failure"
                    failures.append((path, index, text, glyph))
                    break
                if (choices := self.letters.get(path[index + 1])) is not None:
                    lit = choices[letter]
                    assert lit == TRUE or lit in values, "letter model disagrees with replay"
                text.append(letter)
                positions = [pushes[letter][slot] for slot in positions]
            texts.append(text)
        return texts, failures

    def explain(self, key, pushes, path, index, text, glyph):
        """A failed path from its previous emission (or reset) forces this clause."""
        last = next((t for t in range(index - 1, -1, -1) if path[t + 1][-1] == glyph), None)
        if last is None:
            slot = key["q"].index(glyph)
            support = {self.names.forward[slot][glyph]}
            start = 0
        else:
            support = {self.letters[path[last + 1]][text[last]]}
            slot = self.readers[text[last]]
            start = last
        for t in range(start, index):
            x = text[t]
            new = pushes[x][slot]
            support.add(self.letters[path[t + 1]][x])
            support.add(self.moves[x].forward[slot][new])
            slot = new
        assert slot not in self.readers or self.known[path[index + 1]] != self.readers.index(slot)
        clause = [-lit for lit in sorted(support) if lit > 1]
        self.formula.add(*clause)
        return len(clause)

    def block(self, key, pushes):
        disabled = [-self.names.forward[slot][glyph] for slot, glyph in enumerate(key["q"])]
        for move, push in zip(self.moves, pushes, strict=True):
            disabled.extend(-move.forward[old][new] for old, new in enumerate(push))
        self.formula.add(*disabled)

    def fixed(self, get):
        if self.names is None:
            return {}
        moves = []
        for x, move in enumerate(self.moves):
            if x not in self.case.moves and all(any(get(lit) > 0 for lit in row.values())
                                                for row in move.inverse):
                moves.append(x)
        name_cells = sum(any(get(lit) > 0 for lit in row.values()) for row in self.names.forward)
        prefix, unknown = [], []
        for crib, path in zip(self.case.crib, self.paths, strict=True):
            fixed = [any(get(lit) > 0 for lit in self.letters.get(edge, {}).values())
                     for edge in path[1:]]
            prefix.append(next((i for i, yes in enumerate(fixed) if not yes), len(fixed)))
            unknown.append([i for i, yes in enumerate(fixed) if yes and crib[i] is None])
        return dict(unsupplied_moves=moves, name_slots=name_cells, contiguous_text_positions=prefix,
                    unknown_text_positions=unknown, unknown_letters=sum(map(len, unknown)))


def build(case, root, variant, solver):
    formula = Formula(solver)
    encoding = Encoding(formula, case, root)
    encoding.prepare(variant)
    return formula, encoding


def size(case, root, output):
    formula, encoding = build(case, root, "A", CountOnly())
    counts = formula.counts()
    # Conservative allocation allowance for indexed literals, clauses and
    # variable metadata, with headroom for Python structures and CDCL state.
    static = 48 * counts["clauses"] + 8 * counts["literals"] + 160 * counts["variables"]
    estimate = static + 384 * (1 << 20)
    write(output, dict(cnf=counts, topology=encoding.topology,
                       estimated_storage_bytes=estimate, price=dict(clause=48, literal=8, variable=160,
                                                                    reserve=384 * (1 << 20)),
                       peak_rss_bytes=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,
                       passes=estimate <= 3 * MEMORY))


def solve(case, root, variant, output, deadline, limit, started, invoked):
    output = output.resolve()
    with Cadical300() as solver:
        solver.configure({"seed": SEED})
        formula, encoding = build(case, root, variant, solver)
        solver.set_phases(formula.phases)
        initial = formula.counts()
        if encoding.names is None:
            write(output, dict(status="UNSAT_ROOT", initial_cnf=initial, certificates=[]))
            return
        get = FixedValues(solver)
        consistent, implied = solver.propagate()
        assert not implied
        before = encoding.fixed(get) if consistent else {}
        assert not solver.accum_stats()["conflicts"]
        build_elapsed = awake() - started
        models, rejected = 0, 0
        path_sizes = Counter()
        certificates = []
        best_replay = [0] * len(case.ciphertext)
        status = "CAPPED"
        last = started

        def snapshot():
            nonlocal last
            last = awake()
            live = encoding.fixed(get) if status not in ("UNSAT", "EXHAUSTED") else previous_fixed
            write(output, dict(status=status, initial_cnf=initial, current_cnf=formula.counts(),
                               topology=dict(encoding.topology), elapsed=last - started,
                               solver_startup_seconds=started - invoked,
                               build_and_root_seconds=build_elapsed, sat=solver.accum_stats(),
                               root_fixed=before, fixed=live, complete_sat_models=models,
                               rejected_partial_models=rejected, learned_path_clause_lengths=path_sizes,
                               deepest_model_replay_by_message=best_replay, certificates=certificates,
                               peak_rss_bytes=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss))
            return live

        if not consistent:
            status = "UNSAT"
        previous_fixed = before
        snapshot()
        while status == "CAPPED" and awake() < deadline - 0.3:
            solver.conf_budget(240)
            solver.dec_budget(max(12_000, 2 * formula.variables))
            result = solver.solve_limited()
            if result is False:
                status = "EXHAUSTED" if certificates else "UNSAT"
                break
            if result is True:
                models += 1
                values = set(lit for lit in solver.get_model() if lit > 0)
                key, pushes = encoding.candidate(values)
                text, failures = encoding.trace(key, pushes, values)
                best_replay[:] = [max(old, len(row)) for old, row in zip(best_replay, text, strict=True)]
                if failures:
                    assert variant == "B"
                    rejected += 1
                    for path, index, partial, glyph in failures:
                        encoding.extend(path, index + 1)
                        path_sizes[encoding.explain(key, pushes, path, index, partial, glyph)] += 1
                else:
                    key["plaintext"] = text
                    physical(case.packet(), key, text, case.names, case.moves)
                    certificates.append(dict(witness=key, seconds=awake() - started, text_sha256=text_hash(text)))
                    previous_fixed = snapshot()
                    if limit and len(certificates) >= limit:
                        status = "KEY_LIMIT"
                        break
                    encoding.block(key, pushes)
            if awake() - last >= 4:
                previous_fixed = snapshot()
        snapshot()


if __name__ == "__main__":
    started = awake()
    method, variant, path, root_path, output_path, *settings = sys.argv[1:]
    if method == "size":
        size(parse(path), read(root_path), output_path)
    else:
        solve(parse(path), read(root_path), variant, Path(output_path),
              float(settings[0]), int(settings[1]), started, float(settings[2]))
