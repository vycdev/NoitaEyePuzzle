"""Build synthetic glyph sheets with the entire published window geometry."""

from itertools import combinations
from random import Random

from ortools.sat.python import cp_model

from cz1759_model import signature_hits
from nc1957_model import CARDS, SEAM_LIMIT, Components, audit, cell_value


class WindowModel:
    def __init__(self, frame, seed, domains=None):
        self.frame = frame
        self.model = cp_model.CpModel()
        self.equalities = {}
        prefixes = Components()
        for i, j, depth in frame.forks:
            for t in range(depth):
                prefixes.join((i, t), (j, t))
        self.roots = {cell: prefixes.root(cell) for cell in frame.cells()}
        marked = None if domains is not None else {self.roots[cell] for cell in frame.seams()}
        permitted = {root: set(range(CARDS)) for root in set(self.roots.values())}
        if domains is not None:
            for cell, root in self.roots.items():
                permitted[root].intersection_update(domains[cell])
        else:
            for root in marked:
                permitted[root].intersection_update(range(SEAM_LIMIT))
        self.values = {root: self.model.new_int_var_from_domain(
            cp_model.Domain.from_values(sorted(permitted[root])), f"g{root}") for root in sorted(permitted)}
        for a, b in frame.adjacent():
            self.model.add(self.at(a) != self.at(b))
        for i, j, depth in frame.forks:
            self.model.add(self.at((i, depth)) != self.at((j, depth)))
        self.cuts = frame.cuts(False)
        for window in frame.windows:
            self.add_window(window)
        self.solver = cp_model.CpSolver()
        self.solver.parameters.num_search_workers = 1
        self.solver.parameters.random_seed = seed % (2**31 - 1)
        self.solver.parameters.max_deterministic_time = 12
        self.solver.parameters.max_time_in_seconds = 90

    def at(self, cell):
        return self.values[self.roots[cell]]

    def equal(self, left, right):
        key = tuple(sorted((self.roots[left], self.roots[right])))
        if key not in self.equalities:
            a, b = (self.values[root] for root in key)
            flag = self.model.new_bool_var("")
            self.model.add(a == b).only_enforce_if(flag)
            self.model.add(a != b).only_enforce_if(~flag)
            self.equalities[key] = flag
        return self.equalities[key]

    def differences(self, i, s, j, t, offsets):
        mismatches = []
        for a, b in offsets:
            x = self.equal((i, s + a), (i, s + b))
            y = self.equal((j, t + a), (j, t + b))
            mismatch = self.model.new_bool_var("")
            self.model.add_bool_xor([x, y, ~mismatch])
            mismatches.append(mismatch)
        return mismatches

    def repeat_flags(self, i, s, width):
        flags = []
        for delta in range(1, width):
            repeated = self.model.new_bool_var("")
            self.model.add_max_equality(repeated, [self.equal((i, s + k), (i, s + delta))
                                                   for k in range(delta)])
            flags.append(repeated)
        return flags

    def add_window(self, window):
        i, s, j, t, width = window
        for a, b in combinations(range(width), 2):
            self.model.add(self.equal((i, s + a), (i, s + b))
                           == self.equal((j, t + a), (j, t + b)))
        self.model.add(sum(self.repeat_flags(i, s, width)) >= 3)
        self.model.add(sum(self.equal((i, s + d), (j, t + d)) for d in range(width)) <= width // 4)
        if s + width < self.frame.lengths[i] and t + width < self.frame.lengths[j]:
            self.model.add_bool_or(self.differences(i, s, j, t, ((a, width) for a in range(width))))
        if s > self.cuts[i] and t > self.cuts[j]:
            self.model.add_bool_or(self.differences(i, s, j, t, ((-1, a) for a in range(width))))

    def solve(self, tick, rng):
        tick()
        status = self.solver.solve(self.model)
        if status not in (cp_model.OPTIMAL, cp_model.FEASIBLE):
            raise TimeoutError(f"Synthetic window construction {self.solver.status_name(status)}")
        base = [[self.solver.value(self.at((i, t))) for t in range(n)]
                for i, n in enumerate(self.frame.lengths)]
        sheet = self.fill(base, rng)
        audit(sheet, self.frame, "anchors")
        return sheet, dict(detected_windows=len(signature_hits(sheet)))

    def fill(self, sheet, rng):
        """Resample unconstrained background cells without changing any modeled window."""
        pinned = {root for pair in self.equalities for root in pair}
        for i, cut in enumerate(self.frame.cuts(True)):
            pinned.update(self.roots[(i, t)] for t in range(cut))
        result = [row.copy() for row in sheet]
        for i, body in enumerate(result):
            for t in range(len(body)):
                cell = (i, t)
                if self.roots[cell] in pinned:
                    continue
                allowed = list(self.at(cell).proto.domain)
                candidates = [g for low, high in zip(allowed[::2], allowed[1::2], strict=True)
                              for g in range(low, high + 1)]
                previous = body[t - 1] if t else None
                following = body[t + 1] if t + 1 < len(body) else None
                body[t] = rng.choice([g for g in candidates if g not in (previous, following)])
        return result


def profile(frame, seed, tick, domains=None):
    return WindowModel(frame, seed, domains).solve(tick, Random(seed))
