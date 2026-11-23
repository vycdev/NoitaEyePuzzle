"""Recursively split stalled width-five practice branches on moved sites."""

from collections import Counter
from dataclasses import dataclass
from itertools import product
from pathlib import Path
import sys
from time import process_time, sleep

from cg1426_pool import ProjectedModel, peak_rss
from ck1571_transport import CheckedCadical
from cl1466_engine import load_case
from cu1651_worker import bounded, support
from cw1655_worker import condition, coordinates, lookahead, partition, prepare
from cw1656_worker import configure_worker, leaf_id, leaf_order, resume_partition, timed_solver
from fm1577_common import awake, read, write
from fm1577_encoding import witness
from sc1409_replay_sat import TRUE
from sc1409_sat import FixedValues, SEED
from wf1635_search import move_width


class Cutoff(Exception):
    """The current search stage reached its awake deadline."""


@dataclass
class Node:
    path: tuple
    literals: tuple
    visits: int = 0
    seconds: float = 0.
    status: str = "open"
    terminal: bool = False


def fresh_plan(solver, pool, node, letters, frequency, policy, guard):
    assumptions = list(node.literals)
    consistent, trail = solver.propagate(assumptions=assumptions)
    guard()
    if not consistent:
        return None
    assigned = {abs(lit) for lit in (*assumptions, *trail)}
    ranked = []
    for letter, site in product(letters, range(pool.n)):
        lit = support(pool, letter, site)
        if abs(lit) == TRUE or abs(lit) in assigned:
            continue
        scores = []
        for polarity in (lit, -lit):
            ok, implied = solver.propagate(assumptions=[*assumptions, polarity])
            guard()
            if not ok:
                break
            scores.append(sum(abs(value) not in assigned for value in implied))
        if len(scores) == 2 and min(scores) > 0:
            ranked.append(dict(letter=letter, site=site, propagated=scores,
                               score=(1 + scores[0]) * (1 + scores[1])))
    counts, plan = Counter(), []
    for row in sorted(ranked, key=lambda r: (-r["score"], -frequency[r["letter"]],
                                            r["letter"], r["site"])):
        if counts[row["letter"]] < policy["per_letter"]:
            counts[row["letter"]] += 1
            plan.append(row)
            if len(plan) == policy["flags"]:
                break
    return plan


class Search:
    def __init__(self, solver, pool, flags, order, letters, policy, ladder):
        self.solver = solver
        self.pool = pool
        self.letters = letters
        self.frequency = Counter(x for body in pool.case.crib for x in body)
        self.policy = policy
        self.ladder = ladder
        self.nodes = {}
        self.groups = {}
        self.sat_refutations = Counter()
        self.deadline_hits = 0
        self.overdue_calls = 0
        self.sweeps = 0
        self.found = None
        self.active = None
        for bits in order:
            path = (leaf_id(bits),)
            self.nodes[path] = Node(path, tuple(condition(flags, bits)))
        self.frontier = list(self.nodes)

    def guard(self):
        if awake() >= self.stop:
            raise Cutoff

    def split(self, node):
        plan = fresh_plan(self.solver, self.pool, node, self.letters, self.frequency,
                          self.policy, self.guard)
        if plan is None:
            node.status = "propagation"
            return
        if not plan:
            node.terminal = True
            return
        flags = [support(self.pool, letter, site) for letter, site in coordinates(plan)]
        assert len(set(map(abs, (*node.literals, *flags)))) == len(node.literals) + len(flags)
        dropped = []

        def visit(prefix):
            consistent, _ = self.solver.propagate(
                assumptions=[*node.literals, *condition(flags, prefix)])
            self.guard()
            if not consistent:
                dropped.append(prefix)
            elif len(prefix) < len(flags):
                visit(prefix + (0,))
                visit(prefix + (1,))

        visit(())
        # Publish a split only after both sides of every new flag are accounted for.
        # A stage deadline during lookahead leaves the original branch open.
        ordered = leaf_order(plan, product((0, 1), repeat=len(flags)))
        pruned = {bits for bits in ordered if any(bits[:len(p)] == p for p in dropped)}
        assert len(pruned) == sum(1 << (len(flags) - len(p)) for p in dropped)
        children = []
        for bits in ordered:
            path = node.path + (leaf_id(bits),)
            assert path not in self.nodes
            self.nodes[path] = Node(path, node.literals + tuple(condition(flags, bits)),
                                    status="propagation" if bits in pruned else "open")
            if bits not in pruned:
                children.append(path)
        node.status = "split"
        self.groups[node.path] = dict(flags=plan, dropped_prefixes=list(map(leaf_id, dropped)))
        self.frontier.extend(children)

    def close(self, node):
        core = set(self.solver.get_core() or ())
        assert core <= set(node.literals)
        node.status = "unsat"
        for path in self.frontier:
            other = self.nodes[path]
            if other.status == "open" and core.issubset(other.literals):
                other.status = "core"
        self.sat_refutations[len(node.path) - 1] += 1

    def sweep(self, set_deadline, did_hit, accept, publish):
        for _ in range(len(self.frontier)):
            self.guard()
            path = self.frontier.pop(0)
            node = self.nodes[path]
            if node.status != "open":
                continue
            self.active = path
            try:
                depth = len(path) - 1
                allowance = self.policy["allowances"][depth] if depth < self.policy["depth"] else None
                if not node.terminal and allowance is not None and node.seconds >= allowance:
                    self.split(node)
                else:
                    start = awake()
                    cutoff = self.stop
                    if not node.terminal and allowance is not None:
                        cutoff = min(cutoff, start + allowance - node.seconds)
                    set_deadline(cutoff)
                    level = self.ladder[min(node.visits, len(self.ladder) - 1)]
                    verdict = bounded(self.solver, self.pool, node.literals, level)
                    end = awake()
                    node.visits += 1
                    node.seconds += end - start
                    self.deadline_hits += did_hit()
                    if end > cutoff:
                        self.overdue_calls += 1
                    elif verdict is False:
                        self.close(node)
                    elif verdict is True and accept(node, self.stop):
                        node.status = "sat"
                        self.found = path
                        return
            finally:
                if node.status == "open":
                    self.frontier.append(path)
                self.active = None
            publish()
        self.sweeps += 1

    def run(self, stop, timer, accept, publish):
        self.stop = stop
        try:
            while self.frontier and self.found is None:
                self.sweep(*timer, accept, publish)
        except Cutoff:
            return "ARM_CAP"
        return "SAT" if self.found is not None else "UNSAT"

    def record(self):
        # Descendants are inserted after their ancestor. Roll up negative closure
        # separately from direct refutation and from a verified witness.
        by_depth = {}
        rolled = {}
        for path, node in reversed(tuple(self.nodes.items())):
            depth = len(path) - 1
            stats = by_depth.setdefault(depth, Counter())
            stats[node.status] += 1
            if node.status == "split":
                flags = self.groups[path]["flags"]
                children = (path + (leaf_id(bits),) for bits in product((0, 1), repeat=len(flags)))
                rolled[path] = all([rolled[child] for child in children])
            else:
                rolled[path] = node.status in {"propagation", "unsat", "core"}
            stats["closed_including_rollup"] += rolled[path]
        return dict(depths=by_depth, full_sweeps=self.sweeps, found=self.found, active=self.active,
                    sat_refutations_by_depth=self.sat_refutations, deadline_hits=self.deadline_hits,
                    overdue_calls=self.overdue_calls, frontier=[p for p in self.frontier
                                                                 if self.nodes[p].status == "open"],
                    nodes={":".join(p): [n.status, round(n.seconds, 6), n.visits, rolled[p]]
                           for p, n in self.nodes.items()},
                    groups={":".join(p): row for p, row in self.groups.items()})


def rates(tree, seconds):
    depths = tree["depths"]
    parents = depths.get(0, {}).get("closed_including_rollup", 0)
    children = sum(row["closed_including_rollup"] for depth, row in depths.items() if int(depth))
    return dict(parents_closed=parents, children_closed=children,
                parents_per_awake_minute=60 * parents / seconds,
                combined_per_awake_minute=60 * (parents + children) / seconds)


def run(output, launched, deadline, packet, frozen, bridge, tag, pilot, go, shared):
    configure_worker([packet, frozen, bridge, output, output.with_suffix(".json.tmp"),
                      pilot, pilot.with_suffix(".json.tmp") if pilot else None,
                      go, shared, shared.with_suffix(".json.tmp") if shared else None])
    cpu_began = process_time()
    data, case, freeze = read(packet), load_case(packet), read(frozen)
    assert not case.names and not case.moves and sum(map(len, case.crib)) == 1027
    frequency = Counter(x for body in case.crib for x in body)
    settings = freeze["split_settings"]
    letters = settings["letters"][tag.removesuffix("-shuffle")]
    assert sorted(frequency, key=lambda x: (-frequency[x], x))[:3] == letters
    last = float("-inf")
    status, certificate, verification, search = "RUNNING", None, None, None
    metadata = {}

    def snapshot(force=False, target=None, extra=None):
        nonlocal last
        now = awake()
        if force or now - last >= 8:
            last = now
            write(target or output, dict(status=status, elapsed_seconds=now-launched,
                                         cpu_seconds=process_time()-cpu_began, peak_rss_bytes=peak_rss(),
                                         certificate=certificate, verification_seconds=verification,
                                         tree=search.record() if search is not None else None,
                                         **metadata, **(extra or {})))

    snapshot(True)
    with move_width(5), CheckedCadical() as solver:
        solver.configure({"seed": SEED})
        pool, opening = prepare(solver, case)
        values = ProjectedModel(FixedValues(solver))
        metadata.update(build_seconds=awake()-launched, cnf=pool.formula.counts())
        if tag in freeze["continuations"]:
            prior = freeze["continuations"][tag]
            plan = prior["plan"]
            flags, order, excluded = resume_partition(pool, prior)
            assert order == list(map(tuple, prior["frozen_order"]))
            filters = dict(leaves=1 << len(flags), previously_closed=excluded)
        else:
            if tag.endswith("-shuffle"):
                plan = read(shared)["split"]
            else:
                plan = lookahead(solver, pool, letters, settings)[0] if (
                    pool.names is not None and solver.propagate()[0]) else []
                write(shared, dict(split=plan))
            flags, survivors, prefixes, drops, filters = partition(
                solver, pool, opening, letters, plan, snapshot)
            order = leaf_order(plan, survivors)
            filters.update(propagation_prefixes=prefixes, row_rejected_leaves=sorted(drops))
        metadata.update(split=plan, order=order, filters=filters)
        search = Search(solver, pool, flags, order, letters, freeze["recursive"],
                        settings["conflict_ladder"])

        def accept(node, cutoff):
            nonlocal certificate, verification
            key = witness(pool, values)[0]
            assert verify_key(data, key)["exact_letters"] == 1027
            assert all(lit in values for lit in node.literals)
            if awake() >= cutoff:
                return False
            certificate, verification = key, awake() - launched
            return True

        def publish():
            metadata["solver"] = solver.accum_stats()
            snapshot()

        with timed_solver(solver, bridge) as timer:
            if pilot is not None:
                pilot_seconds = freeze["budgets"]["pilot"]
                cutoff = launched + pilot_seconds
                status = search.run(cutoff, timer, accept, publish)
                tree = search.record()
                rate = rates(tree, min(pilot_seconds, awake() - launched))
                passed = status == "SAT" or (
                    status == "ARM_CAP" and rate["combined_per_awake_minute"] > freeze["pilot_baseline"])
                snapshot(True, pilot, dict(pilot_passed=passed, pilot_rates=rate))
                if not passed or status == "SAT":
                    snapshot(True)
                    return
                while not go.is_file() and awake() < deadline:
                    sleep(.1)
            status = search.run(deadline - .3, timer, accept, publish)
        metadata["solver"] = solver.accum_stats()
        snapshot(True)


if __name__ == "__main__":
    from wf1641_fullcrop import verify_key

    out, launched, stop, source, frozen, bridge, tag, pilot, go, shared = sys.argv[1:]
    run(Path(out), float(launched), float(stop), Path(source), Path(frozen), Path(bridge), tag,
        *(None if path == "-" else Path(path) for path in (pilot, go, shared)))
