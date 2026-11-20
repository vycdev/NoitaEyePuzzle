"""The frozen 1420 puzzle pool with optional crib-guided decision phases."""
from collections import Counter, defaultdict
from contextlib import contextmanager
import ctypes
from pathlib import Path
import resource

from pysat.solvers import Cadical300

from hy1497_physical import physical
from hy1497_io import text_hash, write
from hy1497_formula import FALSE, TRUE, Formula, awake
from hy1497_sat import SEED, CountOnly, Deck, Encoding, FixedValues

def peak_rss():
    return resource.getrusage(resource.RUSAGE_SELF).ru_maxrss


class MeteredFormula(Formula):
    def __init__(self, solver):
        self.family = "key_and_root"
        self.by_family = defaultdict(Counter)
        super().__init__(solver)
        self.by_family[self.family].update(variables=1, clauses=1, literals=1)

    @contextmanager
    def section(self, name):
        previous = self.family
        self.family = name
        try:
            yield
        finally:
            self.family = previous

    def fresh(self):
        self.by_family[self.family]["variables"] += 1
        return super().fresh()

    def raw(self, clause):
        counts = self.by_family[self.family]
        counts["clauses"] += 1
        counts["literals"] += len(clause)
        super().raw(clause)

    def guarded_count(self, *arguments):
        before = self.variables
        super().guarded_count(*arguments)
        self.by_family[self.family]["variables"] += self.variables - before

    def family_counts(self):
        result = {name: dict(counts) for name, counts in self.by_family.items()}
        assert {unit: sum(row.get(unit, 0) for row in result.values())
                for unit in self.counts()} == self.counts()
        return result


class NativeCounts:
    """Read the live CaDiCaL clause counts from the pinned extension."""
    def __init__(self, fixed):
        self.fixed = fixed
        self.methods = {}
        for name in ("irredundant", "redundant"):
            func = getattr(fixed.library, f"_ZNK10CaDiCaL3006Solver{len(name)}{name}Ev")
            func.argtypes = [ctypes.c_void_p]
            func.restype = ctypes.c_int64
            self.methods[name] = func

    def counts(self):
        return {name: func(self.fixed.pointer) for name, func in self.methods.items()}


def crib_phase_scores(case, paths):
    """Score each hidden emission using the known context and the frozen R2 table."""
    import numpy as np

    language = Path(case.lm).stem.removeprefix("lm_")
    table_path = Path(case.source_model)
    if language not in {"en", "fi"} or table_path.name != f"S_{language}.bin":
        raise ValueError("Missing or inconsistent packet model language")
    alphabet, order = 27, 5
    offsets = [sum(alphabet**j for j in range(1, width)) for width in range(order + 1)]
    table = np.memmap(table_path, dtype="<f8", mode="r")
    assert table.size == offsets[order] + alphabet**order
    candidates = np.arange(case.a, dtype=np.int64)
    by_edge = {}
    for crib, path in zip(case.crib, paths, strict=True):
        for position, letter in enumerate(crib):
            if letter is not None:
                continue
            start = position
            while start > max(0, position - (order - 1)) and crib[start - 1] is not None:
                start -= 1
            code = 0
            for known in crib[start:position]:
                code = code * alphabet + known
            codes = code * alphabet + candidates
            width = position - start + 1
            scores = table[offsets[width] + codes]
            for known in crib[position + 1:position + order]:
                if known is None:
                    break
                width = min(width + 1, order)
                codes = (codes * alphabet + known) % alphabet**order
                scores += table[offsets[width] + codes]
            edge = path[position + 1]
            if edge in by_edge:
                by_edge[edge] += scores
            else:
                by_edge[edge] = scores
    return by_edge


class TextPool(Encoding):
    def __init__(self, formula, case, root):
        super().__init__(formula, case, root)
        self.blocked = {}
        self.deferred = {}
        self.crib_phases = None

    def build_prefix(self, domains):
        with self.formula.section("prefix_deck"):
            super().build_prefix(domains)

    def prefix_transport(self, source, destination, move):
        with self.formula.section("prefix_transport"):
            super().prefix_transport(source, destination, move)

    def emit(self, edge):
        new = self.crib_phases is not None and edge not in self.letters
        with self.formula.section("emissions"):
            choices = super().emit(edge)
        if new and len(choices) > 1:
            scores = self.crib_phases[edge]
            preferred = max(choices, key=lambda letter: (scores[letter], -letter))
            self.formula.solver.set_phases([lit if letter == preferred else -lit
                                            for letter, lit in choices.items()])
            self.topology["crib_phase_emissions"] += 1
            self.topology["crib_phase_literals"] += len(choices)
        return choices

    def route(self, choices):
        with self.formula.section("suffix_route"):
            return super().route(choices)

    def suffix_transport(self, edge, choices):
        with self.formula.section("suffix_transport"):
            super().suffix_transport(edge, choices)

    def explain(self, *arguments):
        with self.formula.section("replay"):
            return super().explain(*arguments)

    @staticmethod
    def text_key(text):
        return tuple(map(tuple, text))

    def block_text(self, text):
        """Forbid all keys yielding this text, including unseen key variants.

        An unencoded emission gets a deferred fixed-path match literal. Its
        reference path uses the certificate's letters. Any different legal
        text either differs at an encoded emission, or has a first difference
        at a deferred emission whose fixed-path match can be false.
        """
        clause, missing, seen = [], [], set()
        for message, (crib, path, line) in enumerate(zip(self.case.crib, self.paths, text, strict=True)):
            prefix = ()
            for position, (known, edge, letter) in enumerate(zip(crib, path[1:], line, strict=True)):
                prefix += (letter,)
                if known is not None or edge in seen:
                    continue
                seen.add(edge)
                if edge in self.letters:
                    lit = self.letters[edge][letter]
                else:
                    ref = (edge, prefix)
                    if ref not in self.deferred:
                        with self.formula.section("blocking"):
                            self.deferred[ref] = self.formula.fresh()
                    lit = self.deferred[ref]
                    missing.append((message, position, lit))
                clause.append(-lit)
        self.blocked[self.text_key(text)] = missing
        with self.formula.section("blocking"):
            self.formula.add(*clause)
        self.topology["text_blocking_clauses"] += 1
        self.topology["deferred_match_literals"] = len(self.deferred)

    def refine_duplicate(self, text, key, pushes, values):
        """Force each falsely denied reference emission by its exact card path."""
        learned = 0
        denied = [match for match in self.blocked[self.text_key(text)] if match[2] not in values]
        for message, position, lit in denied:
            glyph = self.case.ciphertext[message][position]
            slot = key["q"].index(glyph)
            support = {self.names.forward[slot][glyph]}
            for letter in text[message][:position]:
                new = pushes[letter][slot]
                support.add(self.moves[letter].forward[slot][new])
                slot = new
            assert slot == self.readers[text[message][position]]
            with self.formula.section("blocking"):
                self.formula.add(lit, *(-item for item in sorted(support) if item != TRUE))
            learned += 1
        # The known-model segment already agreed, so the blocking clause
        # could only be satisfied by at least one falsely denied emission.
        assert learned
        self.topology["deferred_match_refinements"] += learned


class ProjectedModel:
    """Read literals before the next clause addition without copying the model."""

    def __init__(self, native):
        self.pointer = native.pointer
        self.val = native.library._ZN10CaDiCaL3006Solver3valEib
        self.val.argtypes = [ctypes.c_void_p, ctypes.c_int, ctypes.c_bool]
        self.val.restype = ctypes.c_int

    def __contains__(self, lit):
        return lit == TRUE or (lit != FALSE and self.val(self.pointer, lit, True) == lit)


class ThinPool(TextPool):
    """Use binary route bits and shared decode guards after the stock links."""

    def __init__(self, formula, case, root, stock_links):
        self.stock_links = stock_links if case.n > 7 else 0
        super().__init__(formula, case, root)

    def thin_route(self, choices, new):
        formula = self.formula
        selections = [(lit, self.moves[x].inverse[new], self.moves[x].bits(True, new))
                      for x, lit in choices.items()]
        route = []
        for column in zip(*(bits for _, _, bits in selections), strict=True):
            if len(set(column)) == 1:
                route.append(column[0])
                continue
            value = formula.fresh()
            for (guard, _, _), bit in zip(selections, column, strict=True):
                formula.equality(guard, value, bit)
            route.append(value)
        positions = sorted(set().union(*(arcs for _, arcs, _ in selections)))
        return dict(self.route_guards(route, positions, TRUE, len(route) - 1))

    def route_guards(self, bits, positions, parent, offset):
        """Decode an already legal move index with shared prefix conjunctions."""
        if len(positions) == 1:
            yield positions[0], parent
            return
        for set_bit, condition in ((False, -bits[offset]), (True, bits[offset])):
            branch = [old for old in positions if bool(old & (1 << offset)) == set_bit]
            if not branch:
                continue
            if len(branch) == len(positions):
                guard = parent
            elif parent == TRUE:
                guard = condition
            else:
                assert abs(condition) != 1
                guard = self.formula.fresh()
                self.formula.add(-guard, parent)
                self.formula.add(-guard, condition)
                self.formula.add(-parent, -condition, guard)
            yield from self.route_guards(bits, branch, guard, offset - 1)

    def suffix_transport(self, edge, choices):
        if self.topology["suffix_links"] < self.stock_links or len(choices) == 1:
            super().suffix_transport(edge, choices)
            return
        formula = self.formula
        source = self.decks[edge[:-1]]
        with formula.section("suffix_transport"):
            target = Deck(formula, self.n)
        for new in range(self.n):
            with formula.section("suffix_route"):
                guards = self.thin_route(choices, new)
            with formula.section("suffix_transport"):
                for old, guard in guards.items():
                    for before, after in zip(source.bits(old), target.bits(new), strict=True):
                        formula.equality(guard, before, after)
        self.decks[edge] = target
        self.topology.update(suffix_links=1, mux_routes=1, thin_mux_routes=1)


def low_crib(case):
    known = sum(x is not None for row in case.crib for x in row)
    return 5 * known <= 2 * sum(map(len, case.crib))


class SparsePrefixPool(ThinPool):
    """Move glyph labels in bits. Keep direct clauses at forced glyph endpoints."""

    def prefix_transport(self, source, destination, move):
        self.topology["sparse_prefix_links"] += 1
        formula = self.formula
        with formula.section("prefix_transport"):
            for old, row in enumerate(move.forward):
                before = source.bits(old)
                for new, arc in row.items():
                    after = destination.bits(new)
                    for left, right in zip(before, after, strict=True):
                        formula.equality(arc, left, right)
            # A fixed observation is also a useful unit-propagation anchor.
            # Its direct position implications are redundant with the bit copy.
            for glyph in range(self.n):
                before = source.positions_for(glyph)
                after = destination.positions_for(glyph)
                if len(before) == 1:
                    old, here = next(iter(before.items()))
                    for new, arc in move.forward[old].items():
                        formula.add(-here, -arc, after.get(new, FALSE))
                if len(after) == 1:
                    new, here = next(iter(after.items()))
                    for old, arc in move.inverse[new].items():
                        formula.add(-here, -arc, before.get(old, FALSE))


# The 1416 storage prices give a deterministic way to spot expensive
# starting formulas. Leave most of the 4 GiB allowance for the lazy suffix
# and native solver, and keep the stronger stock propagation on smaller CNFs.
INITIAL_LAYOUT_BYTES = 1450 << 20


def stock_size(case, root):
    formula = Formula(CountOnly())
    count = Encoding(formula, case, root)
    count.prepare("B")
    return 160 * formula.variables + 135 * formula.clauses + 30 * formula.literals


def layout(mode, case, root):
    # Only the development controls use alternate layouts. The freeze
    # names the one layout subsequently accepted by the runner.
    if mode == "adaptive":
        estimate = stock_size(case, root) if case.n > 7 and low_crib(case) else None
        large = estimate is not None and estimate >= INITIAL_LAYOUT_BYTES
        sparse = large or case.n <= 7
        policy = dict(mode=mode, predicted_stock_bytes=estimate, stock_ceiling_bytes=INITIAL_LAYOUT_BYTES,
                      sparse_prefix=sparse, stock_suffix_links=0 if case.n <= 7 else 192 if large else 448)
        return (SparsePrefixPool if sparse else ThinPool), (policy["stock_suffix_links"],), {}, True, policy
    if mode == "stock":
        return TextPool, (), {}, False, {"mode": mode}
    if mode == "arena":
        return ThinPool, (448,), {"arenasort": 0, "arena": 0}, True, {"mode": mode}
    if mode == "sparse":
        return SparsePrefixPool, (192,), {}, True, {"mode": mode}
    if mode == "thin_448":
        return ThinPool, (448,), {}, True, {"mode": mode}
    if mode == "thin_400":
        return ThinPool, (400,), {}, True, {"mode": mode}
    raise ValueError(mode)


def refine_failures(encoding, key, pushes, failures, path_sizes):
    for path, index, partial, glyph in failures:
        encoding.extend(path, index + 1)
        path_sizes[encoding.explain(key, pushes, path, index, partial, glyph)] += 1


def solve(case, root, output, deadline, limit, started, invoked, mode, guided=False, *,
          builder=None, metadata=None):
    output = output.resolve()
    if builder is None:
        encoding_type, arguments, options, project, policy = layout(mode, case, root)
    else:
        assert not guided
        options, project, policy = {}, True, {"mode": mode, **metadata}
    with Cadical300() as solver:
        solver.configure({"seed": SEED, **options})
        if builder is not None:
            encoding = builder(solver, case, root)
        else:
            encoding = encoding_type(MeteredFormula(solver), case, root, *arguments)
            if guided:
                policy["phase_guidance"] = "frozen_r2_known_neighbours"
                if encoding.names is not None:
                    encoding.crib_phases = crib_phase_scores(case, encoding.paths)
                    policy["guided_edges_precomputed"] = len(encoding.crib_phases)
            encoding.prepare("B")
        formula = encoding.formula
        initial_families = formula.family_counts()
        solver.set_phases(formula.phases)
        initial = formula.counts()
        if encoding.names is None:
            write(output, dict(status="UNSAT_ROOT", initial_cnf=initial, current_cnf=initial,
                               families=initial_families, initial_families=initial_families,
                               native_clauses={}, certificates=[], elapsed=awake() - started, policy=policy))
            return
        get = FixedValues(solver)
        native = NativeCounts(get)
        model = ProjectedModel(get) if project else None
        consistent, implied = solver.propagate()
        assert not implied
        before = encoding.fixed(get) if consistent else {}
        assert not solver.accum_stats()["conflicts"]
        build_elapsed = awake() - started
        initial_peak = peak_rss()
        first_model = None
        at_600 = None
        models = rejected = duplicate_models = 0
        path_sizes = Counter()
        certificates = []
        best_replay = [0] * len(case.ciphertext)
        status = "CAPPED" if consistent else "UNSAT"
        last = started
        previous_fixed = before

        def snapshot():
            nonlocal last, at_600
            last = awake()
            since_launch = last - invoked
            stats = solver.accum_stats()
            if at_600 is None and (since_launch >= 600 or status != "CAPPED"):
                at_600 = dict(snapshot_seconds=since_launch, sat=stats, peak_rss_bytes=peak_rss(),
                              complete_sat_models=models, rejected_partial_models=rejected)
            live = encoding.fixed(get) if status not in ("UNSAT", "EXHAUSTED") else previous_fixed
            write(output, dict(status=status, initial_cnf=initial, current_cnf=formula.counts(),
                               topology=dict(encoding.topology), elapsed=last - started,
                               initial_families=initial_families, families=formula.family_counts(),
                               native_clauses=native.counts(), policy=policy,
                               solver_startup_seconds=started - invoked,
                               build_and_root_seconds=build_elapsed, sat=stats, at_600=at_600,
                               initial_peak_rss_bytes=initial_peak, first_model_seconds=first_model,
                               root_fixed=before, fixed=live, complete_sat_models=models,
                               rejected_partial_models=rejected, duplicate_text_models=duplicate_models,
                               learned_path_clause_lengths=path_sizes,
                               deepest_model_replay_by_message=best_replay, certificates=certificates,
                               peak_rss_bytes=peak_rss()))
            return live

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
                if first_model is None:
                    first_model = awake() - invoked
                values = model if project else {lit for lit in solver.get_model() if lit > 0}
                key, pushes = encoding.candidate(values)
                text, failures = encoding.trace(key, pushes, values)
                best_replay[:] = [max(old, len(row)) for old, row in zip(best_replay, text, strict=True)]
                if failures:
                    rejected += 1
                    refine_failures(encoding, key, pushes, failures, path_sizes)
                elif encoding.text_key(text) in encoding.blocked:
                    duplicate_models += 1
                    encoding.refine_duplicate(text, key, pushes, values)
                else:
                    key["plaintext"] = text
                    physical(case.packet(), key, text, case.names, case.moves)
                    certificates.append(dict(witness=key, seconds=awake() - started,
                                             peak_rss_bytes=peak_rss(), text_sha256=text_hash(text)))
                    previous_fixed = snapshot()
                    if limit and len(certificates) >= limit:
                        status = "TEXT_LIMIT"
                        break
                    encoding.block_text(text)
            if awake() - last >= 4:
                previous_fixed = snapshot()
        snapshot()
