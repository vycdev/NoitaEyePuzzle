"""Independent reset phases, replayable difference-cycle cuts and exact cover."""

from collections import Counter
from itertools import combinations, permutations
from pathlib import Path
import sys
import time

from ortools.sat.python import cp_model

ROOT = Path(__file__).resolve().parents[3]
sys.path[:0] = [str(ROOT / "scripts/work/W213"), str(ROOT / "scripts")]
import audit
import phase
from phase_lazy import conflict_sets
import screen

OUT = ROOT / "results/work/W237"
BULK = ROOT / "generated/work_W237"
N, K, CAP = 83, 27, 5
CEILINGS = 3, 4
LENGTHS = screen.LENGTHS


def negative_cycle(matrix, block, lead):
    """Find a shortest-cardinality simple negative cycle in a failing block."""
    for size in range(2, len(block) + 1):
        for labels in combinations(block, size):
            first, *others = labels
            for tail in permutations(others):
                cycle = (first, *tail)
                if sum(matrix[b][a] for a, b in zip(cycle, cycle[1:] + cycle[:1])) > size * lead:
                    return cycle
    raise AssertionError(("missing cycle", block, lead))


class Packet:
    def __init__(self, bodies, n, deadline=float("inf")):
        self.bodies = bodies
        self.n = n
        self.matrices = phase.directional(bodies, n)
        self.levels = phase.phase_levels(self.matrices)
        self.graphs = {lead: screen.graph(self.levels, lead) for lead in (1, 2)}
        self.cuts = {1: {}, 2: {}}
        self.cache_hits = Counter()
        self.checked = Counter()
        self.pair_counts = {}
        for lead in (1, 2):
            for a, b in combinations(range(n), 2):
                if self.levels[a][b] > lead:
                    body = next(i for i, m in enumerate(self.matrices)
                                if m[a][b] + m[b][a] > 2 * lead)
                    self.remember(lead, body, (a, b))
            self.pair_counts[lead] = len(self.cuts[lead])
            screen.check_time(deadline)

    def remember(self, lead, body, cycle):
        block = tuple(sorted(cycle))
        if block in self.cuts[lead]:
            return self.cuts[lead][block]
        edges = tuple(zip(cycle, cycle[1:] + cycle[:1]))
        live = dict.fromkeys(cycle, 0)
        prefixes = [None] * len(edges)
        matrix = self.matrices[body]
        for position, label in enumerate((None, *self.bodies[body])):
            if label in live:
                live[label] += 1
            for i, (a, b) in enumerate(edges):
                if prefixes[i] is None and live[b] - live[a] == matrix[b][a]:
                    prefixes[i] = position
            if None not in prefixes:
                break
        assert None not in prefixes
        certificate = (body, cycle, tuple(prefixes))
        self.cuts[lead][block] = certificate
        return certificate

    def assess(self, block, lead):
        """Return a certified failing subset, or a normalized vector per body."""
        block = tuple(sorted(block))
        cuts = self.cuts[lead]
        for size in range(2, len(block) + 1):
            for subset in combinations(block, size):
                if subset in cuts:
                    self.cache_hits[lead] += 1
                    return cuts[subset], None
        self.checked[lead] += 1
        offsets = []
        for body, matrix in enumerate(self.matrices):
            vector = phase.initial_counts(matrix, block, lead)
            if vector is None:
                cycle = negative_cycle(matrix, block, lead)
                return self.remember(lead, body, cycle), None
            offsets.append(vector)
        return None, offsets

    def strict_catalog(self, cap, deadline):
        graph = self.graphs[1]
        columns = []

        def extend(prefix, available):
            screen.check_time(deadline)
            for label in screen.members(available):
                available ^= 1 << label
                block = (*prefix, label)
                if len(block) >= 3 and self.assess(block, 1)[0]:
                    continue
                columns.append(block)
                if len(block) < cap and available:
                    extend(block, available & graph[label])

        extend((), (1 << self.n) - 1)
        return columns

    def witness(self, partition, k, e, cap):
        assert len(partition) == k
        assert all(1 <= len(group) <= cap for group in partition)
        assert sorted(label for group in partition for label in group) == list(range(self.n))
        records = []
        for block in sorted(tuple(sorted(group)) for group in partition):
            _, offsets = self.assess(block, 1)
            lead = 1
            if offsets is None:
                lead = 2
                cut, offsets = self.assess(block, 2)
                assert cut is None
            records.append((block, lead, offsets))
        assert sum(lead == 2 for _, lead, _ in records) <= e
        return records


def clique_witnesses(packet, deadline):
    # The clique routine's optimization quality is optional. Every returned set is checked.
    return conflict_sets(packet.levels, min(deadline, time.process_time() + 0.35))


def prefixed_cuts(packet, lead, minimum=3):
    return [certificate for subset, certificate in sorted(packet.cuts[lead].items())
            if len(subset) >= minimum]


def solve(packet, columns, k, e, cap, deadline, cliques=()):
    """Strict columns plus exact-count relaxed slots, refined on demand."""
    start = time.process_time()
    row = {"grade": "UNKNOWN", "rounds": [], "strict_columns": len(columns)}
    try:
        if e > k:
            raise ValueError("exception ceiling exceeds class count")
        model = cp_model.CpModel()
        incidence = [[] for _ in range(packet.n)]
        strict = []
        for i, block in enumerate(columns):
            use = model.new_bool_var(f"s{i}")
            strict.append(use)
            for a in block:
                incidence[a].append(use)
        model.add(sum(strict) == k - e)
        slots = []
        for j in range(e):
            screen.check_time(deadline)
            members = [model.new_bool_var(f"r{j}_{a}") for a in range(packet.n)]
            model.add_linear_constraint(sum(members), 1, cap)
            for subset in packet.cuts[2]:
                if len(subset) == 2:
                    a, b = subset
                    model.add_at_most_one(members[a], members[b])
            if slots:
                for a, use in enumerate(members):
                    model.add_bool_or(slots[-1][:a]).only_enforce_if(use)
            slots.append(members)
            for a, use in enumerate(members):
                incidence[a].append(use)
        for choices in incidence:
            model.add_exactly_one(choices)
        if slots:
            for labels in cliques:
                model.add(sum(members[a] for members in slots for a in labels) >= len(labels) - (k - e))

        applied = set()

        def apply(certificate):
            subset = tuple(sorted(certificate[1]))
            if len(subset) == 2 or subset in applied:
                return
            applied.add(subset)
            for members in slots:
                model.add_bool_or(members[a].Not() for a in subset)

        for certificate in prefixed_cuts(packet, 2):
            apply(certificate)
        row["start_variables"] = len(model.proto.variables)
        row["start_constraints"] = len(model.proto.constraints)
        while time.process_time() < deadline:
            solver = cp_model.CpSolver()
            solver.parameters.num_search_workers = 1
            solver.parameters.random_seed = 237
            solver.parameters.max_time_in_seconds = max(0, deadline - time.process_time())
            status = solver.solve(model)
            round_ = {"status": solver.status_name(status), "wall": round(solver.wall_time, 6),
                      "branches": solver.num_branches, "conflicts": solver.num_conflicts}
            row["rounds"].append(round_)
            if status == cp_model.MODEL_INVALID:
                raise ValueError(solver.response_stats())
            if status not in (cp_model.OPTIMAL, cp_model.FEASIBLE):
                break
            relaxed = [tuple(a for a, use in enumerate(members) if solver.value(use))
                       for members in slots]
            cuts = [cut for block in relaxed if (cut := packet.assess(block, 2)[0]) is not None]
            if not cuts:
                partition = [block for block, use in zip(columns, strict) if solver.value(use)] + relaxed
                witness = packet.witness(partition, k, e, cap)
                row.update(grade="SAT", witness=witness,
                           exceptions=sum(lead == 2 for _, lead, _ in witness))
                break
            for certificate in cuts:
                apply(certificate)
            round_["relaxed"] = relaxed
            round_["failed_slots"] = len(cuts)
        row["nonpair_cuts_applied"] = len(applied)
    except screen.Capped:
        row["capped_during_build"] = True
    row["cpu_seconds"] = round(time.process_time() - start, 6)
    return row


def read_eyes():
    bodies = screen.read_eyes()
    assert bodies == audit.csv_bodies()
    return bodies
