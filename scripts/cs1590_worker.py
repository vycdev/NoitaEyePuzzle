"""Score-directed branch and bound over the exact 1589 W4 completion formula."""
from dataclasses import dataclass
from functools import lru_cache
from heapq import heappop, heappush
from itertools import count
from math import prod
from pathlib import Path
import ctypes
import sys

import numpy as np
from pysat.solvers import Cadical300

from cf1583_worker import prefix_packet, transfer
from cg1426_pool import ProjectedModel, peak_rss
from cl1466_engine import load_case
from cp1589_worker import initialize, solve
from fm1577_common import awake, read, replay, write
from fm1577_worker import limit_reads
from sc1409_sat import FixedValues
from sc1409_replay_sat import TRUE
from wd1579_lazy import ROUND_LIMIT

K = 20
QUERY_SECONDS = 18
ROOT_SECONDS = 90
SCAN_LIMIT = 40000
BASE = 27


def text_id(text):
    return bytes(x for body in text for x in body)


@lru_cache(maxsize=2)
def score_tables(table_path):
    table = np.memmap(table_path, dtype="<f8", mode="r")
    tables = {}
    offset = 0
    for order in range(1, 6):
        size = BASE**order
        tables[order] = table[offset:offset+size].reshape((BASE,)*order)
        offset += size
    assert offset == len(table)
    maxima = {order: float(values.max()) for order, values in tables.items()}
    assert all(np.isfinite(list(maxima.values())))
    return tables, maxima


class Objective:
    """Use the frozen C1 scoring order and its hidden-letter normalization."""

    def __init__(self, table_path, crib, at):
        self.tables, self.maxima = score_tables(table_path)
        # Encode constants as -1-letter and hidden edge IDs as nonnegative.
        self.layout = [tuple(at[m, t] if known is None else -1-known
                             for t, known in enumerate(body)) for m, body in enumerate(crib)]
        self.terms = [row[max(0, t-4):t+1] for row, body in zip(self.layout, crib, strict=True)
                      for t, known in enumerate(body) if known is None]
        self.by_var = {}
        for i, term in enumerate(self.terms):
            for var in sorted(set(term)):
                if var >= 0:
                    self.by_var.setdefault(var, []).append(i)
        self.count = max(1, len(self.terms))

    def average(self, values):
        total = 0.0
        for value in values:
            total += value
        return total / self.count

    def value(self, term, letters):
        return float(self.tables[len(term)][tuple(letters[v] if v >= 0 else -1-v for v in term)])

    def exact(self, letters):
        return self.average(self.value(term, letters) for term in self.terms)

    @lru_cache(maxsize=40)
    def projected_table(self, order, free):
        if not free:
            return self.tables[order]
        if len(free) == order:
            return self.maxima[order]
        previous, axis = free[:-1], free[-1]
        return self.projected_table(order, previous).max(axis=axis-len(previous))

    @lru_cache(maxsize=8192)
    def maximum(self, domains):
        restricted = {i: letters for i, letters in enumerate(domains) if len(letters) != BASE}
        # Maximize out full-alphabet axes first. If a jointly restricted
        # rectangle is still large, relax its widest domains to the full
        # alphabet until the remaining rectangle fits the scan budget.
        while prod(map(len, restricted.values())) > SCAN_LIMIT:
            axis = max(restricted, key=lambda i: len(restricted[i]))
            del restricted[axis]
        free = tuple(i for i in range(len(domains)) if i not in restricted)
        values = self.projected_table(len(domains), free)
        if not restricted:
            return float(values)
        if all(len(d) == 1 for d in restricted.values()):
            return float(values[tuple(d[0] for d in restricted.values())])
        return float(values[np.ix_(*restricted.values())].max())

    def upper(self, term, domains):
        return self.maximum(tuple(domains[v] if v >= 0 else (-1-v,) for v in term))

    def delta(self, var, letter, letters):
        trial = list(letters)
        trial[var] = letter
        return sum(self.value(self.terms[i], trial) - self.value(self.terms[i], letters)
                   for i in self.by_var[var])

    def initial_hint(self, domains):
        letters = [d[0] for d in domains]
        done = set()
        for term in self.terms:
            var = term[-1]
            if var not in done:
                letters[var] = max(domains[var], key=lambda x: (self.value(
                    term, letters[:var] + [x] + letters[var+1:]), -x))
                done.add(var)
        return tuple(letters)

    def split(self, node, letters):
        options = []
        for var, domain in enumerate(node.domains):
            if len(domain) < 2:
                continue
            changes = sorted(((self.delta(var, x, letters), x)
                              for x in domain if x != letters[var]), key=lambda row: (-row[0], row[1]))
            options.append((changes[0][0], -var, [x for _, x in changes]))
        if not options:
            return
        _, negative, preferred = max(options)
        var = -negative
        # Small preferred bands constrain the exact puzzle search early. The
        # complement keeps the rest of the alphabet in the certified frontier.
        good = tuple(sorted(preferred[:min(3, len(preferred)//2+1)]))
        rest = tuple(x for x in node.domains[var] if x not in good)
        for domain in (good, rest):
            domains = node.domains[:var] + (domain,) + node.domains[var+1:]
            adjusted = list(letters)
            if letters[var] not in domain:
                adjusted[var] = max(domain, key=lambda x: (self.delta(var, x, letters), -x))
            bounds = list(node.term_bounds)
            for i in self.by_var[var]:
                bounds[i] = self.upper(self.terms[i], domains)
            yield Node(domains, tuple(bounds), tuple(adjusted), node.depth+1)


@dataclass
class Node:
    domains: tuple
    term_bounds: tuple
    hint: tuple
    depth: int = 0
    retries: int = 0


def coordinates(pool):
    # If two messages share a ciphertext edge, the formula uses one letter.
    at = {}
    groups = {}
    for m, (row, path) in enumerate(zip(pool.case.crib, pool.paths, strict=True)):
        for t, known in enumerate(row):
            if known is None:
                at[m, t] = groups.setdefault(path[t+1], len(groups))
    return at, list(groups)


def optimize(packet, case, prior, table, fixed=(), guides=(), deadline=None,
             publish=lambda _: None, started=None):
    Objective.maximum.cache_clear()
    Objective.projected_table.cache_clear()
    start = awake() if started is None else started
    _, maxima = score_tables(table)
    publish(dict(status="BUILDING", elapsed_seconds=awake()-start, certificates=[], legal_texts_found=0,
                 upper=max(maxima.values()), lower=None, gap=None, no_incumbent=True, frontier=1,
                 peak_rss_bytes=peak_rss()))
    with Cadical300() as solver:
        pool = initialize(solver, case)
        if pool.names is None:
            result = dict(status="UNSAT", elapsed_seconds=awake()-start, certificates=[],
                          legal_texts_found=0, upper=None, lower=None, gap=None, frontier=0,
                          peak_rss_bytes=peak_rss(), coupling={})
            publish(result)
            return result

        at, edges = coordinates(pool)
        choices = [pool.letters[edge] for edge in edges]
        domains = [tuple(sorted(allowed)) for allowed in choices]
        facts = {}
        for m, t, x in fixed:
            if (m, t) in at:
                var = at[m, t]
                assert x in domains[var] and facts.setdefault(var, x) == x
                domains[var] = (x,)
            else:
                assert case.crib[m][t] == x
        domains = tuple(domains)
        active = {}
        if prior is not None:
            assert replay(prefix_packet(packet), prior, "W4") == len(case.crib)
            active = transfer(pool, prior)
        initial_keys = len(active)
        fixed_values = ProjectedModel(FixedValues(solver))
        model = Objective(table, case.crib, at)
        location = [None]*len(edges)
        groups = [[] for _ in edges]
        for pos, var in at.items():
            location[var] = pos
            groups[var].append(pos)

        def project(text):
            return tuple(text[m][t] for m, t in location)

        for key in guides:
            assert replay(packet, key, "W4") == len(case.crib)
            assert all(x in domain for x, domain in zip(project(key["plaintext"]), domains, strict=True))
        guide = max(guides, key=lambda key: model.exact(project(key["plaintext"])), default=None)
        root_hint = model.initial_hint(domains) if guide is None else project(guide["plaintext"])
        root = Node(domains, tuple(model.upper(term, domains) for term in model.terms), root_hint)
        # Add only facts proved on the whole exact formula at step 1589.
        for var, x in facts.items():
            pool.formula.add(choices[var][x])
        gate_labels, gates = {}, {}
        frontier, certificates = [], []
        sequence = count()
        stats = dict(queries=0, stalled_queries=0, infeasible_nodes=0, pruned_nodes=0,
                     splits=0, core_rounds=0, distinct_witnesses=0, empty_cores=0)
        core_map = []
        initial_cnf = pool.formula.counts()
        last = 0.0
        current = None
        build_seconds = awake()-start

        def put(node):
            bound = model.average(node.term_bounds)
            if len(certificates) == K and bound < certificates[-1]["score"]:
                stats["pruned_nodes"] += 1
                return
            priority = model.exact(node.hint)*.9 + bound*.1 - .06*node.retries
            heappush(frontier, (-priority, next(sequence), bound, node))

        def snapshot(status):
            nonlocal last
            last = awake()
            lower = certificates[0]["score"] if certificates else None
            bounds = [row[2] for row in frontier]
            if current is not None:
                bounds.append(model.average(current.term_bounds))
            upper = max(bounds + ([lower] if lower is not None else []), default=None)
            coupling = dict(positions=groups, structural_domains=domains,
                            score_factors=sorted({tuple(sorted({v for v in term if v >= 0
                                                               and len(domains[v]) > 1}))
                                                  for term in model.terms}),
                            unsat_cores=core_map, proven_fixed_edges=len(facts))
            result = dict(status=status, elapsed_seconds=last-start, build_seconds=build_seconds,
                          initial_cnf=initial_cnf, current_cnf=pool.formula.counts(),
                          initial_key_assumptions=initial_keys, key_assumptions_left=len(active),
                          refinement_rounds=len(pool.rounds), stat=stats, sat=solver.accum_stats(),
                          frontier=len(bounds), lower=lower, upper=upper,
                          gap=upper-lower if lower is not None else None,
                          no_incumbent=(lower is None), proved_best=lower is not None and lower == upper,
                          legal_texts_found=stats["distinct_witnesses"], peak_rss_bytes=peak_rss(),
                          guide_count=len(guides), guide_score=None if guide is None else model.exact(root_hint),
                          certificates=certificates, coupling=coupling)
            publish(result)
            return result

        def assumption(var, domain):
            if len(domain) == 1 and choices[var][domain[0]] != TRUE:
                literal = choices[var][domain[0]]
            else:
                spec = var, domain
                if spec not in gates:
                    gates[spec] = pool.formula.fresh()
                    pool.formula.add(-gates[spec], *(choices[var][x] for x in domain))
                literal = gates[spec]
            gate_labels[literal] = [var, domain]
            return literal

        put(root)
        snapshot("SEARCHING")
        status = "SEARCHING"
        while frontier and (deadline is None or awake() < deadline-.4):
            _, _, bound, current = heappop(frontier)
            if len(certificates) == K and bound < certificates[-1]["score"]:
                stats["pruned_nodes"] += 1
                current = None
                continue
            locks = list(dict.fromkeys(assumption(v, d) for v, d in enumerate(current.domains)
                                       if d != domains[v]))
            phase_literals = [lit if x == preferred else -lit
                              for row, preferred in zip(choices, current.hint, strict=True)
                              for x, lit in row.items() if abs(lit) > 1]
            solver.set_phases(phase_literals)
            stats["queries"] += 1
            window = ROOT_SECONDS if stats["queries"] == 1 else QUERY_SECONDS
            cutoff = float("inf") if deadline is None else min(deadline-.4, awake()+window)
            outcome, key = "STALL", None
            while awake() < cutoff:
                found = solve(solver, pool, list(dict.fromkeys([*active, *locks])), deadline)
                if found is False:
                    failed = set(solver.get_core() or ()) if active or locks else set()
                    assert failed <= set(active) | set(locks)
                    dropped = failed.intersection(active)
                    if dropped:
                        for lit in dropped:
                            del active[lit]
                        stats["core_rounds"] += 1
                        continue
                    outcome = "UNSAT"
                    stats["infeasible_nodes"] += 1
                    stats["empty_cores"] += int(not failed)
                    if failed and len(core_map) < 128:
                        core_map.append([gate_labels[lit] for lit in locks if lit in failed])
                    break
                if found is True:
                    key = pool.check(fixed_values)
                    if key is not None:
                        assert replay(packet, key, "W4") == len(case.crib)
                        outcome = "SAT"
                        break
                    if deadline is not None and len(pool.rounds) >= ROUND_LIMIT:
                        status = "ROUND_CAP"
                        break
                if awake()-last >= 4:
                    snapshot("SEARCHING")
            if status == "ROUND_CAP":
                break

            if outcome == "UNSAT":
                if not failed:
                    frontier.clear()
                current = None
                continue
            if outcome == "SAT":
                text = key["plaintext"]
                letters = project(text)
                assert all(x in d for x, d in zip(letters, current.domains, strict=True))
                score = model.exact(letters)
                assert score <= bound
                assert pool.text_key(text) not in pool.blocked
                pool.block_text(text)
                stats["distinct_witnesses"] += 1
                record = dict(discovery=stats["distinct_witnesses"], seconds=awake()-start,
                              peak_rss_bytes=peak_rss(), score=score, certificate=key)
                certificates.append(record)
                certificates.sort(key=lambda row: (-row["score"], text_id(row["certificate"]["plaintext"])))
                del certificates[K:]
            else:
                stats["stalled_queries"] += 1
                letters = current.hint
            children = list(model.split(current, letters))
            if children:
                stats["splits"] += 1
                for child in children:
                    put(child)
            elif outcome == "STALL":
                current.retries += 1
                put(current)
            # A visited singleton with a witness is exhausted by its text block.
            current = None
            if outcome == "SAT" or awake()-last >= 4:
                snapshot("SEARCHING")

        if status == "SEARCHING":
            status = "TIME_CAP" if frontier else ("OPTIMAL" if certificates else "UNSAT")
        return snapshot(status)


def main():
    ctypes.CDLL(None).pthread_set_qos_class_self_np(9, 0)
    path, output, prior, table, facts, start, deadline, *archives = sys.argv[1:]
    path, output, table = map(Path, (path, output, table))
    prior, facts = [Path(p) if p != "-" else None for p in (prior, facts)]
    archive_paths = list(map(Path, archives))
    limit_reads([path, output, output.with_suffix(".json.tmp"), prior, table, facts, *archive_paths])
    guides = [row["certificate"] for archive in archive_paths for row in read(archive)["certificates"]]
    optimize(read(path), load_case(path), None if prior is None else read(prior)["certificate"],
             table, fixed=() if facts is None else read(facts), guides=guides,
             started=float(start), deadline=float(deadline), publish=lambda data: write(output, data))


if __name__ == "__main__":
    main()
