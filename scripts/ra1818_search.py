"""Support menus and joint W6 puzzle-key search with one shared arc per row."""

from collections import Counter
from time import process_time

from pysat.card import CardEnc, EncType
from pysat.formula import IDPool
from pysat.solvers import Solver

from ra1818_paths import prune, units
from rp1598_clauses import bits, restrict_rows
from sp1809_support import Paths, SupportSAT, case_from, support_bit
from wd1806_oracle import inverse

MENU_LIMIT = 8
GLOBAL_MENU_CPU = 105
MENU_CPU = 165
LOCAL_NEIGHBORS = 3
WIDTH = 6


def attempt(sat, deadline, assumptions=(), *, tranche=12000):
    """Use bounded native calls so the current results can be checkpointed."""
    while process_time() < deadline:
        sat.conf_budget(tranche)
        result = sat.solve_limited(assumptions=list(assumptions))
        if result is not None:
            return result
    return None


def menu_search(model, x, deadline, *, exact=False, initial=None):
    row = model.row(x)
    gate = model.ids.id()
    assumptions = [gate]
    if exact:
        model.cardinality([-lit for lit in row], model.n - WIDTH, gate=gate)
    candidates = []

    def keep(sites):
        candidates.append(sites)
        chosen = set(sites)
        model.sat.add_clause([-gate, *(-lit if i in chosen else lit for i, lit in enumerate(row))])

    if initial is not None:
        keep(initial)
    complete = False
    while len(candidates) <= MENU_LIMIT:
        verdict = attempt(model.sat, deadline, assumptions, tranche=2500)
        if verdict is not True:
            complete = verdict is False
            break
        if len(candidates) == MENU_LIMIT:
            break
        positive = model.model()
        keep([i for i, lit in enumerate(row) if lit in positive])
    model.sat.add_clause([-gate])
    return dict(candidates=candidates, complete=complete,
                scope="restricted_exact_six" if exact else "at_most_six")


def phase_order(model, clauses, fixed):
    pressure = Counter()
    for clause in clauses:
        if set(clause).isdisjoint(fixed):
            remaining = [v for v in clause if -v not in fixed]
            for v in remaining:
                pressure[v] += 1 / len(remaining)**2
    phases = []
    for x in model.used:
        row = model.row(x)
        leading = sorted(row, key=lambda v: (v not in fixed, pressure[-v] - pressure[v], v))[:WIDTH]
        phases.extend(v if x and v in leading else -v for v in row)
    model.sat.set_phases(phases)


def menus(packet, anchors, started, save):
    """Try a common support table first, then project weaker local formulas."""
    case = case_from(packet)
    fixed = units(packet, anchors, WIDTH)
    row = dict(status="RUNNING", observations=anchors.counts, clauses=len(anchors.clauses),
               menus={}, forced=[], global_support="UNTRIED")
    if fixed is None:
        row.update(status="UNSAT", global_support="UNSAT")
        save(row)
        return row
    row["forced"] = sorted(fixed)
    arcs = restrict_rows(anchors.arcs, fixed, case.n)
    short = []
    for w in anchors.short:
        reduced = prune(w, arcs, case.n)
        if reduced is None:
            row.update(status="UNSAT", global_support="UNSAT")
            save(row)
            return row
        short.append(reduced)
    anchors.short = short
    clauses = []
    counts = Counter(x for body in case.crib for x in body[:-1] if x)
    order = sorted(counts, key=lambda x: (-counts[x], x))
    for clause in anchors.clauses:
        if fixed.isdisjoint(clause):
            clauses.append([v for v in clause if -v not in fixed])
    fixed_clauses = [[v] for v in sorted(fixed)]
    deadline = started + GLOBAL_MENU_CPU
    with SupportSAT(case, Paths(fixed_clauses + clauses, arcs, short, {}), WIDTH) as model:
        phase_order(model, clauses, fixed)
        status = attempt(model.sat, min(deadline, started + 45))
        row["global_support"] = {True: "SAT", False: "UNSAT", None: "CAPPED"}[status]
        if status is False:
            row["status"] = "UNSAT"
            save(row)
            return row
        if status is True:
            positive = model.model()
            for index, x in enumerate(order):
                if process_time() >= deadline:
                    break
                initial = [p for p, v in enumerate(model.row(x)) if v in positive]
                slice_end = min(deadline, process_time() + (deadline-process_time()) / (len(order)-index))
                row["menus"][str(x)] = dict(menu_search(model, x, slice_end, initial=initial), scope="global")
        save(row)

    # In a fallback bag, all retained constraints are still exact consequences.
    # Each basket shares position supports across its windows, with routes
    # otherwise independent. A unique local result is a necessary support.
    local_clauses = []
    connections = {x: Counter() for x in order}
    for clause in clauses:
        letters = frozenset((abs(v)-1) // case.n for v in clause)
        local_clauses.append((letters, clause))
        for x in letters:
            if x in connections:
                for y in letters - {x}:
                    connections[x][y] += 1 / len(clause)**2

    for index, x in enumerate(order):
        existing = row["menus"].get(str(x), {})
        if existing.get("complete") or len(existing.get("candidates", [])) == MENU_LIMIT:
            continue
        if process_time() >= started + MENU_CPU:
            break
        bag = {0, x, *sorted(connections[x], key=lambda y: (-connections[x][y], y))[:LOCAL_NEIGHBORS]}
        deadline = process_time() + (started + MENU_CPU - process_time()) / (len(order)-index)
        local = Paths(fixed_clauses + [clause for letters, clause in local_clauses if letters <= bag],
                      arcs, [w for w in short if set(w.letters) <= bag], {})
        with SupportSAT(case, local, WIDTH) as model:
            phase_order(model, local.clauses, fixed)
            verdict = attempt(model.sat, min(deadline, process_time() + 2))
            if verdict is False:
                row.update(status="UNSAT", local_contradiction=x)
                save(row)
                return row
            if verdict is None:
                continue
            # First test unrestricted uniqueness. For broad menus prefer the
            # source generator's exact-six draws, without removing legal keys.
            unrestricted = menu_search(model, x, min(deadline, process_time() + 2))
            if unrestricted["complete"] or process_time() >= deadline:
                selected = unrestricted
            else:
                six = menu_search(model, x, deadline, exact=True)
                selected = six if len(six["candidates"]) >= len(unrestricted["candidates"]) else unrestricted
            selected["bag"] = sorted(bag)
            selected["projection"] = "local"
            if selected["complete"] and selected["scope"] == "restricted_exact_six":
                selected["complete"] = False
            row["menus"][str(x)] = selected
        save(row)
    row["menu_phase_cpu_seconds"] = process_time() - started
    save(row)
    return row


class Joint:
    """Sparse permutations with one shared Boolean for each allowed row arc."""

    def __init__(self, packet, anchors, width=WIDTH):
        self.n, self.a = packet["n"], packet["a"]
        self.ids = IDPool(start_from=self.n * self.a + 1)
        self.sat = Solver(name="cadical195", bootstrap_with=anchors.clauses)
        self.expanded = set()
        self.conflicts = set()
        self.edges = {}
        self.arc_masks = {}
        fixed = units(packet, anchors, width)
        if fixed is None:
            self.sat.add_clause([])
            return
        domains = restrict_rows(anchors.arcs, fixed, self.n)
        active = {x for text in packet["crib"] for x in text[:-1]}
        for x in sorted(active):
            masks = self.arc_masks[x] = domains[x]
            row = self.edges[x] = []
            incoming = [[] for _ in range(self.n)]
            for src, mask in enumerate(masks):
                outgoing = {dest: self.ids.id() for dest in bits(mask)}
                row.append(outgoing)
                self.one(list(outgoing.values()))
                for dest, edge in outgoing.items():
                    incoming[dest].append(edge)
                touch = support_bit(self.n, x, src)
                diagonal = outgoing.get(src)
                if diagonal is None:
                    self.sat.add_clause([touch])
                else:
                    self.sat.add_clause([diagonal, touch])
                    self.sat.add_clause([-diagonal, -touch])
            for column in incoming:
                self.one(column)
            touches = [support_bit(self.n, x, p) for p in range(self.n)]
            if width < self.n:
                self.sat.append_formula(CardEnc.atmost(touches, width, vpool=self.ids,
                                                      encoding=EncType.seqcounter).clauses)
        for w in anchors.short:
            self.add_window(w)

    def __enter__(self):
        return self

    def __exit__(self, *exc):
        self.sat.delete()

    def one(self, options):
        self.sat.add_clause(options)
        if len(options) > 1:
            self.sat.append_formula(CardEnc.atmost(options, 1, vpool=self.ids, encoding=EncType.seqcounter).clauses)

    def add_window(self, w):
        if w in self.expanded:
            return
        self.expanded.add(w)
        layers = [{p: self.ids.id() for p in bits(mask)} for mask in w.sites]
        for layer in layers:
            self.one(list(layer.values()))
        for t, x in enumerate(w.letters):
            next_layer = layers[t + 1]
            for p, current in layers[t].items():
                edges = self.edges[x][(p - 1) % self.n]
                for dest, edge in edges.items():
                    following = next_layer.get(dest)
                    self.sat.add_clause([-current, -edge] if following is None
                                        else [-current, -edge, following])

    def prefer(self, supports):
        phases = []
        for x, rows in supports.items():
            choices = rows["candidates"]
            if choices:
                phases.extend((1 if p in choices[0] else -1) * support_bit(self.n, int(x), p)
                              for p in range(self.n))
            if rows["complete"] and len(choices) == 1:
                # Even the local relaxation can certify a necessary support.
                self.sat.append_formula([[v] for v in
                    ((1 if p in choices[0] else -1) * support_bit(self.n, int(x), p)
                     for p in range(self.n))])
        self.sat.set_phases(phases)

    def push(self):
        selected = set(v for v in self.sat.get_model() if v > 0)
        identity = list(range(self.n))
        return [[next(dest for dest, bit in row.items() if bit in selected) for row in self.edges[x]]
                if x in self.edges else identity.copy() for x in range(self.a)]

    def rule_out(self, w, push, pull):
        """Reject a concrete pair of forward/backward paths as soon as they clash."""
        first, last = [list(bits(w.sites[k])) for k in (0, -1)]
        if not first or not last:
            self.sat.add_clause([])
            return
        forward = [first[0]]
        left = []
        for x in w.letters:
            src = (forward[-1] - 1) % self.n
            dest = push[x][src]
            left.append(self.edges[x][src][dest])
            forward.append(dest)
        backward = [last[0]]
        right = []
        for x in reversed(w.letters):
            p = pull[x][backward[-1]]
            right.append(self.edges[x][p][backward[-1]])
            backward.append((p + 1) % self.n)
        backward.reverse()
        right.reverse()
        for t in sorted({0, len(left)//2, len(left)}):
            if forward[t] != backward[t]:
                clause = tuple(sorted(set(left[:t] + right[t:])))
                if clause not in self.conflicts:
                    self.conflicts.add(clause)
                    self.sat.add_clause([-lit for lit in clause])
        for t, pos in enumerate(forward[1:], 1):
            if not w.sites[t] & (1 << pos):
                clause = tuple(sorted(set(left[:t])))
                if clause not in self.conflicts:
                    self.conflicts.add(clause)
                    self.sat.add_clause([-lit for lit in clause])
                break


def row_search(packet, anchors, report, deadline, save):
    """Check candidate rows against every physical path and replay the winner."""
    from ra1818_paths import follows
    from wd1806_data import replay

    started = process_time()
    with Joint(packet, anchors) as joint:
        joint.prefer(report["menus"])
        iteration = 0
        best = 0
        report.update(row_status="RUNNING", short_windows=len(joint.expanded),
                      joint_variables=joint.ids.top, joint_clauses=joint.sat.nof_clauses())
        save(report)
        while process_time() < deadline:
            result = attempt(joint.sat, deadline)
            if result is False:
                report["row_status"] = report["status"] = "UNSAT"
                break
            if result is None:
                break
            push = joint.push()
            pull = [inverse(row) for row in push]
            failed = [w for w in anchors.windows if not follows(w, push, joint.n)]
            iteration += 1
            best = max(best, len(anchors.windows) - len(failed))
            if not failed:
                key = dict(q=packet["reset"], T=pull, plaintext=packet["crib"])
                report["replay"] = replay(packet, key, WIDTH)
                report["key"] = key
                report["row_status"] = report["status"] = "CERTIFIED"
                break
            for w in failed[:96]:
                joint.rule_out(w, push, pull)
            # Promote recurring short failures into exact shared transition
            # constraints. The same row arcs serve all paths and all messages.
            promote = 0
            for w in failed:
                if len(w.letters) > 9 or promote == 12:
                    break
                if w not in joint.expanded:
                    narrowed = prune(w, joint.arc_masks, joint.n)
                    if narrowed is None:
                        joint.sat.add_clause([])
                        break
                    joint.add_window(narrowed)
                    joint.expanded.add(w)
                    promote += 1
            if iteration == 1 or iteration % 25 == 0:
                report.update(candidates_examined=iteration, best_satisfied_windows=best,
                              expanded_windows=len(joint.expanded), learned_path_cuts=len(joint.conflicts))
                save(report)
        if report["row_status"] == "RUNNING":
            report["row_status"] = report["status"] = "CAPPED"
        report.update(row_cpu_seconds=process_time() - started, candidates_examined=iteration,
                      best_satisfied_windows=best, expanded_windows=len(joint.expanded),
                      learned_path_cuts=len(joint.conflicts), joint_stats=joint.sat.accum_stats())
        save(report)
