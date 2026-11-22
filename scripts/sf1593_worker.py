"""Resume the pinned score-directed engine in a fresh W4 solver process."""
from heapq import heappop, heappush
from pathlib import Path
import ctypes
import sys

from pysat.solvers import Cadical300
from cf1583_worker import prefix_packet, transfer
from cg1426_pool import ProjectedModel, peak_rss
from cl1466_engine import load_case
from cp1589_worker import initialize, solve
from cs1590_worker import K, QUERY_SECONDS, ROOT_SECONDS, Node, Objective, coordinates, score_tables, text_id
from fm1577_common import awake, read, replay, write
from fm1577_worker import limit_reads
from sc1409_replay_sat import TRUE
from sc1409_sat import FixedValues
from wd1579_lazy import ROUND_LIMIT


def pack_node(node):
    return [node.domains, node.term_bounds, node.hint, node.depth, node.retries]


def unpack_node(row):
    domains, bounds, hint, depth, retries = row
    return Node(tuple(map(tuple, domains)), tuple(bounds), tuple(hint), depth, retries)


def optimize(packet, case, prior, table, fixed=(), guides=(), deadline=None,
             publish=lambda _: None, started=None, batch_end=None, resume=None, query_limit=None):
    Objective.maximum.cache_clear()
    Objective.projected_table.cache_clear()
    start = awake() if started is None else started
    _, maxima = score_tables(table)
    if resume is None:
        publish(dict(status="BUILDING", elapsed_seconds=awake()-start, certificates=[], legal_texts_found=0,
                     upper=max(maxima.values()), lower=None, gap=None, no_incumbent=True, frontier=1,
                     peak_rss_bytes=peak_rss()))
    child_started = awake()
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
        sequence = 0 if resume is None else resume["sequence"]
        journal = []
        window_left, current_entry = None, None
        stats = dict(queries=0, stalled_queries=0, infeasible_nodes=0, pruned_nodes=0,
                     splits=0, core_rounds=0, distinct_witnesses=0, empty_cores=0, closed_singletons=0)
        core_map = []
        initial_cnf = pool.formula.counts()
        last = 0.0
        current = None

        def put(node):
            nonlocal sequence
            bound = model.average(node.term_bounds)
            if len(certificates) == K and bound < certificates[-1]["score"]:
                stats["pruned_nodes"] += 1
                return
            priority = model.exact(node.hint)*.9 + bound*.1 - .06*node.retries
            heappush(frontier, (-priority, sequence, bound, node))
            sequence += 1

        def snapshot(status, *, saved_window=None):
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
            result["state"] = dict(
                journal=journal, active=list(active), stat=stats, core_map=core_map,
                certificates=certificates, frontier=[[*row[:3], pack_node(row[3])] for row in frontier],
                current=None if current_entry is None else [*current_entry[:3], pack_node(current)],
                window_left=window_left if saved_window is None else saved_window,
                sequence=sequence, cnf=pool.formula.counts())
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
                    journal.append(["guard", var, domain, gates[spec]])
                literal = gates[spec]
            gate_labels[literal] = [var, domain]
            return literal

        def add_core(failed):
            literals = sorted(failed)
            pool.formula.add(*(-lit for lit in literals))
            journal.append(["core", literals])

        def restore(state):
            for kind, *payload in state["journal"]:
                if kind == "guard":
                    var, domain, literal = payload
                    assert assumption(var, tuple(domain)) == literal
                elif kind == "refine":
                    edges, receipt = payload
                    for edge in edges:
                        pool.copy_edge(tuple(edge))
                    pool.register_bits()
                    pool.rounds.append(receipt)
                    journal.append([kind, edges, receipt])
                elif kind == "block":
                    (text,) = payload
                    pool.block_text(text)
                    assert not any(pool.blocked.values())
                    journal.append([kind, text])
                else:
                    assert kind == "core"
                    add_core(payload[0])
            assert pool.formula.counts() == state["cnf"], "restored formula differs"

        copied = []
        copy_edge = pool.copy_edge

        def note_copy(edge):
            copy_edge(edge)
            copied.append(edge)

        if resume is None:
            put(root)
        else:
            restore(resume)
            active = {lit: active[lit] for lit in resume["active"]}
            stats.update(resume["stat"])
            core_map.extend(resume["core_map"])
            certificates.extend(resume["certificates"])
            frontier.extend((*row[:3], unpack_node(row[3])) for row in resume["frontier"])
            if resume["current"] is not None:
                entry = resume["current"]
                current = unpack_node(entry[3])
                current_entry = (*entry[:3], current)
                window_left = resume["window_left"]
        pool.copy_edge = note_copy
        build_seconds = awake()-child_started
        snapshot("SEARCHING")
        completed_queries = 0
        child_end = float("inf") if batch_end is None else batch_end
        trial_end = float("inf") if deadline is None else deadline-.4
        status = "SEARCHING"
        while (current_entry is not None or frontier) and awake() < trial_end:
            if awake() >= child_end or (query_limit is not None and completed_queries >= query_limit):
                status = "BATCH"
                break
            if current_entry is None:
                current_entry = heappop(frontier)
                _, _, bound, current = current_entry
                if len(certificates) == K and bound < certificates[-1]["score"]:
                    stats["pruned_nodes"] += 1
                    current = current_entry = None
                    continue
                stats["queries"] += 1
                window = ROOT_SECONDS if stats["queries"] == 1 else QUERY_SECONDS
                window_left = float("inf") if deadline is None else window
            _, _, bound, current = current_entry
            locks = list(dict.fromkeys(assumption(v, d) for v, d in enumerate(current.domains)
                                       if d != domains[v]))
            phase_literals = [lit if x == preferred else -lit
                              for row, preferred in zip(choices, current.hint, strict=True)
                              for x, lit in row.items() if abs(lit) > 1]
            solver.set_phases(phase_literals)
            query_start = awake()
            cutoff = min(trial_end, child_end, query_start + window_left)
            outcome, key = "STALL", None
            while awake() < cutoff:
                found = solve(solver, pool, list(dict.fromkeys([*active, *locks])), deadline)
                if found is False:
                    failed = set(solver.get_core() or ()) if active or locks else set()
                    assert failed <= set(active) | set(locks)
                    add_core(failed)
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
                    copied.clear()
                    key = pool.check(fixed_values)
                    if copied:
                        journal.append(["refine", list(copied), pool.rounds[-1]])
                    if key is not None:
                        assert replay(packet, key, "W4") == len(case.crib)
                        outcome = "SAT"
                        break
                    if deadline is not None and len(pool.rounds) >= ROUND_LIMIT:
                        status = "ROUND_CAP"
                        break
                if awake()-last >= 4:
                    snapshot("SEARCHING", saved_window=max(0.0, window_left-(awake()-query_start)))
            if outcome == "STALL" and status != "ROUND_CAP" and cutoff == child_end < trial_end:
                window_left = max(0.0, window_left-(awake()-query_start))
                if window_left > 0:
                    status = "BATCH"
                    break
            completed_queries += 1
            if status == "ROUND_CAP":
                break

            if outcome == "UNSAT":
                if not failed:
                    frontier.clear()
                current = current_entry = None
                window_left = None
                if awake()-last >= 4:
                    snapshot("SEARCHING")
                continue
            if outcome == "SAT":
                text = key["plaintext"]
                letters = project(text)
                assert all(x in d for x, d in zip(letters, current.domains, strict=True))
                score = model.exact(letters)
                assert score <= bound
                assert pool.text_key(text) not in pool.blocked
                pool.block_text(text)
                assert not any(pool.blocked.values())
                journal.append(["block", text])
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
            else:
                stats["closed_singletons"] += 1
            current = current_entry = None
            window_left = None
            if outcome == "SAT" or awake()-last >= 4:
                snapshot("SEARCHING")

        if status == "SEARCHING":
            status = "TIME_CAP" if frontier or current_entry is not None else ("OPTIMAL" if certificates else "UNSAT")
        return snapshot(status)


def main():
    ctypes.CDLL(None).pthread_set_qos_class_self_np(9, 0)
    batch_end, path, output, prior, table, facts, start, deadline, *archives = sys.argv[1:]
    path, output, table = map(Path, (path, output, table))
    prior, facts = [Path(p) if p != "-" else None for p in (prior, facts)]
    archive_paths = list(map(Path, archives))
    limit_reads([path, output, output.with_suffix(".json.tmp"), prior, table, facts, *archive_paths])
    previous = read(output) if output.exists() else {}
    guides = [row["certificate"] for archive in archive_paths for row in read(archive)["certificates"]]
    optimize(read(path), load_case(path), None if prior is None else read(prior)["certificate"],
             table, fixed=() if facts is None else read(facts), guides=guides,
             started=float(start), deadline=float(deadline), batch_end=float(batch_end),
             resume=previous.get("state"), publish=lambda data: write(output, data))


if __name__ == "__main__":
    main()
