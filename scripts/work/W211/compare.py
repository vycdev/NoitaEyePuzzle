"""Replay the two independent marginals and the four disjoint triple comparisons."""

from contextlib import ExitStack
import json
import time

from projection import MENU, RESULTS, ROOT, finish, guard, library, limited, load
from attribution import check_local
from closeout import invert_csv
from common import LENGTHS, placement
from followup import QuartetModel
from quartets import inspect_proof
from reduce_rows import reduced
from replay import QuartetAccess
from triple_retry import propose, qualify

ARCHIVE = ROOT / "results/work/W192/attribution.json"
REFERENCES = ROOT / "results/work/W157/full_triples.json"


def marginal_witnesses(times, deadline):
    budgets = (16, 17)
    archived = json.loads(ARCHIVE.read_text())["marginals"]
    labels = sorted(times)
    audit = QuartetAccess(times, labels, budgets, deadline)
    rows = []
    for group, (length, ceiling) in enumerate(zip(LENGTHS, budgets, strict=True)):
        source, = (row for row in archived if (row["length"], row["ceiling"]) == (length, ceiling))
        if source["status"] != "FEASIBLE_MARGINAL":
            raise ValueError("Archived marginal did not retain a verified witness")
        witness = source["witness"]
        occupants = tuple(sorted(labels.index(label) for label in witness))
        verified = check_local(audit, group, occupants, length, ceiling, deadline)
        if any(verified[key] != source[key] for key in ("clock_max", "pairs_and_triples", "quartets")):
            raise ValueError("Archived and current marginal replay disagree")
        rows.append({"length": length, "ceiling": ceiling, "witness": witness, **verified})
    return rows


def central(budgets, times, deadline, lib, result):
    labels = sorted(times)
    with ExitStack() as stack:
        model = QuartetModel([times[label] for label in labels], LENGTHS, lib, stack, deadline)
        result["menu"] = model.complete_triples(budgets)
        candidate, status = model.propose(budgets, min(45, guard(deadline)))
        result["attempts"] = [{"method": "full triple MILP", "status": status}]
        if candidate is None and guard(deadline) > 3:
            candidate, stats = propose(model, budgets, deadline)
            result["attempts"].append({"method": "full Boolean triple model", **stats})
        if candidate is None and guard(deadline) > 3:
            stats = reduced(model, budgets, deadline)
            proof = stats.pop("proof", None)
            candidate = stats.pop("witness", None)
            result["attempts"].append({"method": "reduced weighted proof", **stats})
            if proof is not None:
                exact = inspect_proof(proof, times, labels, budgets, deadline)
                result.update(status="INFEASIBLE_TRIPLE_PROJECTION", integer_replay=exact)
                return
        if candidate is not None:
            result["witness"] = [[labels[index] for index in group] for group in candidate]


def compare(times, deadline, lib, result):
    labels = sorted(times)
    sources = json.loads(REFERENCES.read_text())["rows"]
    for budgets in MENU[:4]:
        row = {"ceilings": [10, *budgets], "status": "UNKNOWN"}
        result.append(row)
        prior = next((source for source in sources
                      if source["status"] == "FEASIBLE_PROJECTION"
                      and all(old <= new for old, new in zip(source["budgets"], budgets, strict=True))),
                     None)
        if prior is not None:
            row.update(witness=prior["witness"], inherited_ceilings=[10, *prior["budgets"]])
        else:
            central(budgets, times, deadline, lib, row)
        if "witness" in row:
            audit = QuartetAccess(times, labels, budgets, deadline)
            count = audit.witness(row["witness"])
            guard(deadline)
            row.update(status="FEASIBLE_TRIPLE_PROJECTION", pairs_and_triples=count)


def main():
    accounted = load("prepare")["cpu_seconds"] + load("audit")["cpu_seconds"]
    for i, cap in enumerate((480, 480, 480, 480, 120)):
        if (RESULTS / f"split_{i}.json").is_file():
            accounted += load(f"split_{i}")["cpu_seconds"]
        else:
            accounted += cap
        if (RESULTS / f"retry_{i}.json").is_file():
            accounted += load(f"retry_{i}")["cpu_seconds"]
    cap = min(210, int(2700 - accounted - 15))
    if cap < 30:
        print("No allocation for the frozen projection attribution", flush=True)
        return
    start, wall, deadline = limited(cap)
    times, _ = invert_csv()
    result = {"status": "UNKNOWN", "quartet_cpu_before_comparison": accounted,
              "archive_sha256": placement.sha(ARCHIVE), "triple_comparisons": []}
    try:
        lib = library()
        result["boolean_controls"] = qualify(lib, deadline)
        result["marginal_witnesses"] = marginal_witnesses(times, deadline)
        compare(times, deadline, lib, result["triple_comparisons"])
        guard(deadline)
        result["status"] = "COMPLETE"
    except TimeoutError as error:
        result["reason"] = str(error)
    finish("comparison", result, start, wall)


if __name__ == "__main__":
    main()
