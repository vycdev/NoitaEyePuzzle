"""Find a second chart for the same mask where the last ambiguous link differs."""

from copy import copy
from time import process_time

from classify import (GENERATED, RESULTS, all_cpu, difference, extend_parameters, load, model,
                      pair_rows, project, store)
from repair_audit import archive_eye
from replay import grouped_replay
from tagged_decks import make_witness
from chart_slices import native, qualify


def run():
    start = all_cpu()
    controls = qualify()
    observed = load(RESULTS / "physical_links_initial.json")
    assert observed["unknown"] == [[[4, 80], [7, 5]]]
    mask = [142, 149, 316, 317, 328, 329]
    current = load(RESULTS / "classification.json")["decisions"]
    warm = next(row["witness"] for row in current if row["deletions"] == mask)
    menu, _, _ = model.eye_problem()
    audit, _ = archive_eye()
    kept = set(menu.columns) - set(mask)
    labels = audit.labels(kept)
    left, right = map(tuple, observed["unknown"][0])
    distinct = None
    outcomes = []
    model.GENERATED = GENERATED
    for order in range(2):
        variant = copy(menu)
        if order:
            variant.cards = tuple(reversed(menu.cards))
        words, forms, actions, _ = project(variant, kept, 83, process_time() + 8)
        action_difference = difference(actions[labels[left]], actions[labels[right]], 83)
        assert action_difference
        forms[len(menu.rows), 0] = {}
        forms[len(menu.rows), 1] = action_difference
        active, cards, _ = model.peel(forms, 83)
        pairs = pair_rows(forms, active, 83)
        assert () not in pairs
        core, deferred = model.peel_constraints(sorted(pairs), 83)
        variables = sorted({col for row in core for col, _ in row})
        index = {col: i for i, col in enumerate(variables)}
        numeric = [tuple((index[col], c) for col, c in row) for row in core]
        parameters = model.warm_parameters(variant, warm, 83)
        sample = [parameters.get(col, 0) for col in variables]
        completion, trace = native(numeric, 83, sample, 12)
        summary = {"basis": order, "slice": trace}
        outcomes.append(summary)
        if completion is not None:
            parameters.update(zip(variables, completion))
            distinct = extend_parameters(variant, words, forms, actions, 83, parameters,
                                         active, cards, deferred)
            break
        coords, weighted = model.finish(variant, kept, forms, 83, warm, 60, 5, 422580 + order,
                                        diagnostic=True, weighted=True)
        summary["weighted"] = weighted
        if coords is not None and len({(p, x) for (p, _), x in coords.items()}) == len(forms):
            distinct = make_witness(words, menu.rows, coords, 83, sorted(audit.alphabet))
            break
    output = {"controls": controls, "attempts": outcomes, "status": "UNKNOWN", "link": (left, right)}
    if distinct is not None:
        candidate = {"deletions": mask, "witness": distinct}
        shifts = dict(distinct["action_scalars"])
        residues = [shifts[labels[left]], shifts[labels[right]]]
        assert len(set(residues)) == 2
        output.update(status="FEASIBLE", action_residues=residues, candidate=candidate,
                      replay=audit.witness(candidate), alternative_replay=grouped_replay(audit, candidate))
    output["aggregate_cpu"] = all_cpu() - start
    store(RESULTS / "link_counterexample.json", output)
    print(output["status"], outcomes, output["aggregate_cpu"], flush=True)


if __name__ == "__main__":
    run()
