"""Optional whole-message refutations of already selected prefix branches."""

from time import process_time

from pysat.solvers import Solver

from ld1828_solver import Contradiction, SearchCap
from p61851_solver import Projection, setup_projection
from wd1806_oracle import inverse


class Refuter:
    """Ask whether a chosen branch is impossible without supplying candidates."""

    def __init__(self, packet, reset, order, stop):
        self.sat = Solver(name="cadical195")
        self.projection = None
        self.queries = 0
        self.unresolved = 0
        self.groups = {}
        self.stop = stop
        self.witness = None
        try:
            anchors, active, forced = setup_projection(packet, reset, order, 6, stop)
            self.projection = Projection(anchors, active, self.sat)
            self.forced = {row: inverse(pull) for row, pull in forced.items()}
            self.long_routes = sorted((route for route in active if len(route.letters) >= 4),
                                      key=lambda route: len(route.letters))
        except Contradiction:
            pass
        except BaseException:
            self.close()
            raise

    def close(self):
        self.sat.delete()

    def allowed(self, row, source, targets):
        if row in self.forced:
            return [] if self.forced[row][source] not in targets else [None]
        options = self.projection.edges[row][source]
        choices = [options[dest] for dest in targets if dest in options]
        if len(choices) == len(options):
            return [None]
        return choices

    def assumptions(self, dependencies):
        if self.projection is None:
            return None
        query = []
        for x, source, dests in dependencies:
            choices = self.allowed(x, source, dests)
            if not choices:
                return None
            if choices == [None]:
                continue
            if len(choices) == 1:
                query.extend(choices)
                continue
            key = tuple(choices)
            gate = self.groups.get(key)
            if gate is None:
                gate = self.groups[key] = self.projection.ids.id(("prefix6_1855", key))
                self.sat.add_clause([-gate, *choices])
            query.append(gate)
        return list(dict.fromkeys(query))

    def dependencies(self, opened, row, arcs, choice):
        result = [(x, i, (dest,)) for x, pull in opened for i, dest in enumerate(inverse(pull))]
        result.extend((row, src, (dest,)) for src, dest in arcs)
        if choice:
            source, dests = choice
            result.append((row, source, tuple(dests)))
        return result

    def inspect_routes(self):
        """Add exact conditional path clauses for a speculative global assignment."""
        projection = self.projection
        positive = {lit for lit in self.sat.get_model() if lit > 0}
        pushes = {row: [next(dest for dest, lit in options.items() if lit in positive)
                        for options in sources]
                  for row, sources in projection.edges.items()}
        learned = projection.learned
        for path in self.long_routes:
            position = path.start
            used = []
            for i, row in enumerate(path.letters):
                dest = pushes[row][position]
                used.append(projection.chosen_arc(row, position, dest))
                if i < len(path.transfers):
                    position = path.transfers[i][0][dest]
            if dest != path.end:
                projection.reject(used)
                if projection.learned - learned == 32:
                    break
        if projection.learned == learned:
            self.witness = self.forced | pushes
            return True
        return False

    def refutes(self, opened, row, arcs, choice=None, *, exact=False):
        dependencies = self.dependencies(opened, row, arcs, choice)
        if self.witness is not None and all(self.witness[x][src] in dests for x, src, dests in dependencies):
            return False
        query = self.assumptions(dependencies)
        if query is None:
            return True
        rounds = 0
        while exact or rounds < 6:
            if process_time() >= self.stop:
                raise SearchCap
            rounds += 1
            self.queries += 1
            self.sat.conf_budget(1200)
            self.sat.dec_budget(12000)
            status = self.sat.solve_limited(assumptions=query)
            if status is False:
                return True
            if status is True and self.inspect_routes():
                return False
        self.unresolved += 1
        return False
