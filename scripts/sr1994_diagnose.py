"""Summarize the remaining branches of the synthetic K12 supplied-site searches."""

from statistics import median

from bc1958_run import load_case
from cc1976_run import check_witness, frozen_prior
from sr1994_run import OUT, ROOT, checkpoint, paths_for, pin, read, verify


def plant_choices(case, answer):
    reset = {glyph: site for site, glyph in enumerate(answer["q"])}
    event_ids = {}
    actions = {}
    space = case["a"] - 1
    for glyphs, letters in zip(case["ciphertext"], answer["plaintext"], strict=True):
        prefix = ()
        for glyph, letter in zip(glyphs, letters, strict=True):
            prefix += (glyph,)
            event = event_ids.setdefault(prefix, len(event_ids))
            action = 2 if letter == space else 1
            assert actions.setdefault(event, action) == action
    return {"reset": reset, "action": actions}


def domain_summary(sizes):
    return dict(values=sum(sizes), ambiguous_glyphs=sum(size > 1 for size in sizes),
                values_above_one_per_glyph=sum(size - 1 for size in sizes))


def frontier(case, answer, solver):
    if not solver["cap_reason"]:
        return None
    assert len(solver["cap_reset_domain_sizes"]) == case["n"]
    assert all(size > 0 for size in solver["cap_reset_domain_sizes"])
    route = solver["cap_path"]
    choices = plant_choices(case, answer)
    planted_branch = {"where": "active_prefix"}
    for depth, frame in enumerate(route, 1):
        value = choices[frame["kind"]][frame["variable"]]
        if frame["active"] == value:
            continue
        assert value in frame["unvisited_siblings"], (depth, value, frame)
        planted_branch = dict(where="unvisited_sibling", depth=depth, planted_value=value, **frame)
        break
    first_reset = next((row for row in route if row["kind"] == "reset"), None)
    return dict(
        cap_phase=solver["cap_phase"], pending_reset_subtrees=sum(
            len(row["unvisited_siblings"]) for row in route if row["kind"] == "reset"),
        pending_action_subtrees=sum(
            len(row["unvisited_siblings"]) for row in route if row["kind"] == "action"),
        first_reset_branch=first_reset, active_depth=len(route), planted_branch=planted_branch,
        root=domain_summary(solver["root"]["reset_sizes_by_glyph"]),
        active=domain_summary(solver["cap_reset_domain_sizes"]),
        tightest_visited=domain_summary(solver["tightest_reset"]["reset_sizes_by_glyph"]),
    )


def wrong_summary(rows):
    solvers = [row["solver"] for row in rows]
    total = sum(s["cpu_seconds"] for s in solvers)
    exhaust = [s for s in solvers if s["exhausted"] and not s["mechanical_keys"]]
    return dict(
        cases=len(solvers), capped=sum(s["cap_reason"] == "CPU" for s in solvers),
        exhausted_keyless=len(exhaust), keys=sum(s["mechanical_keys"] for s in solvers),
        cpu_total_seconds=total,
        median_cpu_seconds=median(s["cpu_seconds"] for s in solvers) if solvers else None,
        exhausted_cpu_seconds=[s["cpu_seconds"] for s in exhaust],
    )


def main():
    pilot = read(OUT / "STAGE1.json")
    plan = read(ROOT / verify(pilot["plan"])["path"])
    results = pilot["results"]
    prior = frozen_prior()
    decks = {}
    for label in plan["decks"]:
        tag = f"{label}-true"
        if tag not in results:
            continue
        case = read(paths_for("pilot", tag)["input"])
        _, answer = load_case(prior, label, "plant")
        check_witness(case, answer, set())
        solver = results[tag]["solver"]
        decks[label] = dict(frontier=frontier(case, answer, solver) if not solver["mechanical_keys"]
                            else None, glyph_cpu_fraction=solver["profile_cpu"]["glyph_paths"] /
                            solver["cpu_seconds"], decision_counts=solver["decision_counts"],
                            wrong_sites=wrong_summary(
                                [row for row in results.values() if row["deck"] == label and row["wrong"]]))
    checkpoint("DIAGNOSTICS", "RECORDED", cases=decks, stage1=pin(OUT / "STAGE1.json"))


if __name__ == "__main__":
    main()
