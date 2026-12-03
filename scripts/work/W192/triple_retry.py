"""Use pure Boolean feasibility for the two capped triple-only comparisons."""

from collections import Counter
from contextlib import ExitStack
from itertools import combinations
import json
import resource
import time

from ortools.sat.python import cp_model

from common import LENGTHS, MENU, ROOT, guard, load_native, placement, read, write

from attribution import MarginalModel, check_local, prepare_local
from closeout import invert_csv
from followup import QuartetModel, ToyAccess
from replay import QuartetAccess


def propose(projection, budgets, deadline):
    encoding = cp_model.CpModel()
    group_count = len(projection.lengths)
    members = [encoding.new_bool_var(f"member_{i}") for i in range(group_count * projection.n)]
    for key in projection.initial_rows(budgets) + projection.clique_rows(budgets):
        kind = key[0]
        if kind == "box":
            continue
        columns, value, cap = projection.coefficients(key, budgets)
        variables = [members[i] for i in columns]
        if kind == "size":
            encoding.add(sum(variables) == cap * value)
        elif kind in {"disjoint", "pair", "clique"}:
            encoding.add_at_most_one(variables)
        elif kind in {"triple", "quartet"}:
            encoding.add_bool_or([~x for x in variables])
        elif kind in {"single", "residue", "quartet_block"}:
            encoding.add(sum(variables) <= cap)
        else:
            raise ValueError(f"Unexpected retained row: {kind}")
    solver = cp_model.CpSolver()
    solver.parameters.num_search_workers = 1
    solver.parameters.random_seed = 192
    solver.parameters.max_time_in_seconds = min(90, guard(deadline))
    result = solver.solve(encoding)
    stats = {"solver_status": solver.status_name(result), "branches": solver.num_branches,
             "conflicts": solver.num_conflicts}
    if result not in (cp_model.FEASIBLE, cp_model.OPTIMAL):
        return None, stats
    groups = tuple(tuple(label for label in range(projection.n)
                         if solver.value(members[group * projection.n + label])) for group in range(group_count))
    return groups, stats


def toy_truth(ticks, lengths, budgets):
    access = ToyAccess(ticks, lengths, budgets)
    labels = set(range(len(ticks)))
    accepted = []
    for left in combinations(sorted(labels), lengths[0]):
        right = tuple(sorted(labels.difference(left)))
        for group, chosen in enumerate((left, right)):
            clock = Counter(r for label in chosen for r in access.residues[group][label])
            if max(clock.values()) > budgets[group] or any(
                not access.fits(group, subset) for subset in combinations(chosen, 3)
            ):
                break
        else:
            accepted.append((left, right))
    return accepted


def qualify(library, deadline):
    ticks = [{0, 1}] * 4 + [{2}] + [set(range(5))] * 4
    lengths = (4, 5)
    output = []
    for budgets in ((4, 3), (4, 4)):
        truth = toy_truth(ticks, lengths, budgets)
        with ExitStack() as stack:
            model = QuartetModel(ticks, lengths, library, stack, deadline)
            model.complete_triples(budgets)
            proposed, stats = propose(model, budgets, deadline)
            if truth and proposed not in truth or not truth and stats["solver_status"] != "INFEASIBLE":
                raise ValueError("Boolean feasibility differs from the literal coupled toy")
            output.append({"ceilings": budgets, "literal_memberships": len(truth), **stats})
    return output


def qualify_marginal(library, deadline):
    ticks = [{0, 1}] * 4 + [{2}] + [set(range(5))] * 4
    result = []
    for budget in (4, 5):
        audit = ToyAccess(ticks, (4, 5), (4, budget))
        with ExitStack() as stack:
            model = MarginalModel(ticks, (5,), library, stack, deadline)
            prepare_local(model, budget)
            groups, stats = propose(model, (budget,), deadline)
            accepted = sum(
                max(Counter(r for x in chosen for r in audit.residues[1][x]).values()) <= budget
                and all(audit.literal[1].exhaust(part, budget) is not None
                        for part in combinations(chosen, 4))
                for chosen in combinations(range(len(ticks)), 5)
            )
            if bool(accepted) != (groups is not None):
                raise ValueError("Boolean feasibility differs from the literal marginal toy")
            if groups is not None:
                check_local(audit, 1, groups[0], 5, budget, deadline)
            result.append({"ceiling": budget, "literal_memberships": accepted, **stats})
    return result


def retry_marginal(times, labels, library, deadline):
    group, budget = 1, 16
    length = LENGTHS[group]
    split, = (pair for pair in MENU if pair[group] == budget)
    row = {"length": length, "ceiling": budget, "status": "UNKNOWN"}
    with ExitStack() as stack:
        model = MarginalModel([times[label] for label in labels], (length,), library, stack, deadline)
        row.update(prepare_local(model, budget))
        groups, stats = propose(model, (budget,), deadline)
        row.update(stats)
        if groups is not None:
            audit = QuartetAccess(times, labels, split, deadline)
            checked = check_local(audit, group, groups[0], length, budget, deadline)
            row.update(status="FEASIBLE_MARGINAL", witness=[labels[label] for label in groups[0]], **checked)
    return row


def main():
    start = time.process_time()
    closeout, attribution = read("closeout"), read("attribution")
    used = closeout["quartet_cpu_before_replay"] + closeout["cpu_seconds"] + attribution["cpu_seconds"]
    cap = min(240, 2400 - used)
    if cap < 1:
        return
    resource.setrlimit(resource.RLIMIT_CPU, (int(cap) + 2, int(cap) + 2))
    deadline = start + cap
    library = load_native()
    result = {"status": "UNKNOWN", "rows": []}
    try:
        result["controls"] = qualify(library, deadline)
        result["marginal_controls"] = qualify_marginal(library, deadline)
        archive = ROOT / "results/work/W157/joint_frontier.json"
        original = json.loads(archive.read_text())
        result["archive_sha256"] = placement.sha(archive)
        times, _ = invert_csv()
        labels = sorted(times)
        series = [times[label] for label in labels]
        for record in attribution["without_quartets"]:
            if record["status"] != "UNKNOWN":
                continue
            budgets = record["ceilings"][1:]
            access = QuartetAccess(times, labels, budgets, deadline)
            row = {"ceilings": record["ceilings"], "status": "UNKNOWN"}
            result["rows"].append(row)
            archival = next((r["witness"] for r in original["rows"] if r["budgets"] == budgets
                             and r["status"] == "FEASIBLE_PROJECTION"), None)
            if archival is not None:
                try:
                    old_checks = access.witness(archival)
                except ValueError as error:
                    row["archival_replay_failure"] = str(error)
                else:
                    row.update(status="FEASIBLE_TRIPLE_PROJECTION", witness=archival,
                               method="archived W157 witness", pairs_and_triples=old_checks)
                    continue
            with ExitStack() as stack:
                model = QuartetModel(series, LENGTHS, library, stack, deadline)
                row["triples"] = model.complete_triples(budgets)
                groups, stats = propose(model, budgets, deadline)
                row.update(method="CP-SAT feasibility", **stats)
                if groups is not None:
                    witness = [[labels[x] for x in group] for group in groups]
                    row.update(status="FEASIBLE_TRIPLE_PROJECTION", witness=witness,
                               pairs_and_triples=access.witness(witness))
            guard(deadline)
        if any(row["length"] == 37 and row["ceiling"] == 16 and row["status"] == "UNKNOWN"
               for row in attribution["marginals"]):
            result["marginal"] = retry_marginal(times, labels, library, deadline)
        result["status"] = "COMPLETE"
    except TimeoutError as error:
        result["reason"] = str(error)
    result.update(utc=placement.stamp(), cpu_seconds=time.process_time() - start)
    write("triple_retry", result)


if __name__ == "__main__":
    main()
