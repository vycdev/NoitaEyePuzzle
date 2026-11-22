"""Observe moves and bit-deck decisions and project sample trails onto nine prefixes."""
from collections import Counter, defaultdict
import ctypes
from pathlib import Path
import sys

from cg1426_pool import ProjectedModel
from ck1571_transport import CheckedCadical
from cl1466_engine import load_case
from fm1577_common import awake, read, replay, write
from fm1577_encoding import build, witness
from lg1603_worker import restrict
from pysat.engines import Propagator
from sc1409_replay_sat import TRUE, members
from sc1409_sat import FixedValues, SEED


class Learned:
    def __init__(self, fixed, library, variables):
        self.fixed = fixed
        self.variables = variables
        self.lib = ctypes.CDLL(str(library))
        connect = fixed.library._ZN10CaDiCaL3006Solver15connect_learnerEPNS_7LearnerE
        self.disconnect = fixed.library._ZN10CaDiCaL3006Solver18disconnect_learnerEv
        signatures = (
            (connect, [ctypes.c_void_p, ctypes.c_void_p], None),
            (self.disconnect, [ctypes.c_void_p], None),
            (self.lib.ep1610_new, [ctypes.c_uint], ctypes.c_void_p),
            (self.lib.ep1610_delete, [ctypes.c_void_p], None),
            (self.lib.ep1610_hits, [ctypes.c_void_p], ctypes.POINTER(ctypes.c_uint64)),
            (self.lib.ep1610_clauses, [ctypes.c_void_p], ctypes.c_uint64),
            (self.lib.ep1610_literals, [ctypes.c_void_p], ctypes.c_uint64),
        )
        for function, arguments, result in signatures:
            function.argtypes, function.restype = arguments, result
        self.handle = self.lib.ep1610_new(variables)
        connect(fixed.pointer, self.handle)

    def close(self):
        self.disconnect(self.fixed.pointer)
        self.lib.ep1610_delete(self.handle)

    def summary(self, metadata):
        counts = self.lib.ep1610_hits(self.handle)
        clauses = self.lib.ep1610_clauses(self.handle)
        literals = self.lib.ep1610_literals(self.handle)
        hits = {var: counts[var] for var in metadata if counts[var]}
        return dict(clauses=clauses, literals=literals,
                    mean_size=literals/clauses if clauses else None,
                    attribution=attribute(metadata, hits))


def locations(pool):
    """Map variable IDs to card sites and every message position sharing the node."""
    meta = {}
    for slot, choices in enumerate(pool.names.forward):
        for glyph, var in choices.items():
            if var != TRUE:
                meta[var] = ("reset", slot, glyph)
    for letter, move in enumerate(pool.moves):
        for old, choices in enumerate(move.forward):
            for new, var in choices.items():
                if var != TRUE:
                    meta[var] = ("move", letter, (old-1) % pool.n, new)
    paths = defaultdict(set)
    for b, path in enumerate(pool.paths):
        for t, node in enumerate(path[:-1]):
            paths[node].add((b, t))
    decks = defaultdict(set)
    for node, positions in paths.items():
        deck = pool.decks[node]
        if deck.permutation is not None:
            continue
        for site in range(pool.n):
            for var in deck.bits(site):
                if abs(var) > 1:
                    decks[abs(var)].update((b, t, site) for b, t in positions)
    for var, positions in decks.items():
        meta[var] = ("deck", sorted(positions))
    return meta


def attribute(meta, counts):
    def dim(rows):
        return {":".join(map(str, k)) if isinstance(k, tuple) else str(k): v
                for k, v in sorted(rows.items())}

    kinds, moves, sources, destinations = Counter(), Counter(), Counter(), Counter()
    move_sites, positions, deck_sites, reset_sites, glyphs = (
        Counter(), Counter(), Counter(), Counter(), Counter())
    for var, count in counts.items():
        kind, *entry = meta[var]
        kinds[kind] += count
        if kind == "move":
            x, old, new = entry
            moves[x] += count
            sources[old] += count
            destinations[new] += count
            move_sites[x, new] += count
        elif kind == "reset":
            site, glyph = entry
            reset_sites[site] += count
            glyphs[glyph] += count
        else:
            for b, t, site in entry[0]:
                positions[b, t] += count
                deck_sites[site] += count
    return dict(variables=dim(kinds), move_rows=dim(moves), shifted_source_sites=dim(sources),
                destination_sites=dim(destinations), move_row_sites=dim(move_sites),
                reset_sites=dim(reset_sites), reset_glyphs=dim(glyphs),
                message_positions=dim(positions), deck_sites=dim(deck_sites))


def projected_depth(pool, assigned):
    """Relax joint all-different away and carry each card's reachable site set."""
    n, case = pool.n, pool.case
    full = (1 << n) - 1

    def selected(choices):
        positive = [value for value, lit in choices.items() if lit == TRUE or assigned.get(lit) == lit]
        if positive:
            return 1 << positive[0]
        return sum(1 << value for value, lit in choices.items() if assigned.get(lit) != -lit)

    routes = [[selected(options) for options in move.forward] for move in pool.moves]
    reset = [selected(options) for options in pool.names.inverse]

    def over_route(source, move):
        output = 0
        for site in members(source):
            output |= move[site]
            if output == full:
                break
        return output

    result = []
    for text, glyphs in zip(case.crib, case.ciphertext, strict=True):
        domains = reset[:]
        supported = certified = 0
        first_ambiguous = None
        for t, (x, glyph) in enumerate(zip(text, glyphs, strict=True)):
            reader = 1 << pool.readers[x]
            if not domains[glyph] & reader:
                break
            forced = domains[glyph] == reader
            domains = [reader if g == glyph else sites & ~reader for g, sites in enumerate(domains)]
            if not all(domains):
                break
            if forced:
                certified += 1
            elif first_ambiguous is None:
                first_ambiguous = t
            supported += 1
            domains = [over_route(sites, routes[x]) for sites in domains]
        result.append(dict(consistent_through=supported, certified_reads=certified,
                           forced_prefix=first_ambiguous if first_ambiguous is not None else supported))
    return result


class Observe(Propagator):
    """Sample deck decisions and keep the move-and-reset part of the active trail."""
    def __init__(self, solver, pool, meta):
        super().__init__()
        self.solver, self.pool, self.meta = solver, pool, meta
        self.levels = [[]]
        self.assigned = {}
        self.permanent = set()
        self.decisions = Counter()
        self.queries = 0
        self.samples = []
        solver.connect_propagator(self)
        for var, (kind, *extra) in meta.items():
            if kind != "deck" or all((t + 2*b + site) % 5 == 0 for b, t, site in extra[0]):
                solver.observe(var)

    def on_assignment(self, lit, fixed=False):
        var = abs(lit)
        metadata = self.meta.get(var)
        if metadata is None:
            return
        kind = metadata[0]
        if not fixed and self.solver.is_decision(lit):
            self.decisions[var] += 1
        if kind == "deck":
            return
        if fixed:
            self.permanent.add(var)
        elif var not in self.assigned:
            self.levels[-1].append(var)
        self.assigned[var] = lit

    def on_new_level(self):
        self.levels.append([])

    def on_backtrack(self, to):
        for level in self.levels[to+1:]:
            for var in level:
                if var not in self.permanent:
                    self.assigned.pop(var, None)
        del self.levels[to+1:]

    def decide(self):
        self.queries += 1
        if self.queries in (1, 64, 256, 1024, 4096, 16384, 65536, 262144):
            self.samples.append(dict(decision_callbacks=self.queries, level=len(self.levels)-1,
                                     key_assignments=len(self.assigned),
                                     bodies=projected_depth(self.pool, self.assigned)))
        return 0

    def check_model(self, model):
        return True

    def add_clause(self):
        return []


def main(output, stop, path, library):
    began = awake()
    packet, case = read(path), load_case(path)
    with CheckedCadical() as solver:
        solver.configure({"seed": SEED})
        pool = build(solver, case, "W4")
        assert pool.names is not None
        solver.set_phases(pool.formula.phases)
        fixed = FixedValues(solver)
        vocab = locations(pool)
        initial = pool.formula.counts()
        build_seconds = awake()-began
        row_visits = Counter(x for line in case.crib for x in line[:-1])
        learned = Learned(fixed, library, initial["variables"])
        trace = Observe(solver, pool, vocab)
        status = "TIME_CAP"
        last = 0

        def snapshot():
            write(output, dict(status=status, build_seconds=build_seconds, initial_cnf=initial,
                               sat=solver.accum_stats(), callbacks=trace.queries, samples=trace.samples,
                               decisions=attribute(vocab, trace.decisions),
                               learned=learned.summary(vocab), topology=pool.topology,
                               move_row_visits=dict(sorted(row_visits.items())),
                               observation_durations=[len(line) for line in case.crib]))
        try:
            while awake() < stop-1.5:
                solver.conf_budget(240)
                solver.dec_budget(max(12000, 2*pool.formula.variables))
                found = solver.solve_limited()
                if found is True:
                    assert replay(packet, witness(pool, ProjectedModel(fixed))[0], "W4") == 9
                    status = "SAT"
                    break
                if found is False:
                    status = "UNSAT"
                    break
                if awake()-last >= 10:
                    snapshot()
                    last = awake()
            snapshot()
        finally:
            solver.disconnect_propagator()
            learned.close()


if __name__ == "__main__":
    ctypes.CDLL(None).pthread_set_qos_class_self_np(9, 0)
    output, stop, path, library = sys.argv[1:]
    output, path, library = map(Path, (output, path, library))
    restrict([output, output.with_suffix(".json.tmp"), path, library])
    main(output, float(stop), path, library)
