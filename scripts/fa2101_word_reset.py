"""Check a common deck that resets immediately after each emitted space."""
import argparse
import json
import resource
import time

from ortools.sat.python import cp_model

from fa2101_glyphs import bodies, published_sheet


def feasibility(sheet, size, readers, max_word, wall_limit):
    model = cp_model.CpModel()
    bank = [model.new_bool_var(f"reader_{site}") for site in range(size)]
    # Rotate coordinates so the space reader is at zero.
    model.add(bank[0] == 1)
    model.add(sum(bank) == readers)
    for site in range(size):
        model.add(bank[site] + bank[(site + 1) % size] <= 1)

    placements = {
        glyph: model.new_int_var(0, size - 1, f"reset_card_{glyph}")
        for glyph in sorted({glyph for row in sheet.values() for glyph in row})
    }
    model.add_all_different(placements.values())
    profiles = {}
    for glyph, pos in placements.items():
        for age in range(max_word + 1):
            read = model.new_bool_var(f"can_read_{glyph}_{age}")
            space = model.new_bool_var(f"space_{glyph}_{age}")
            model.add_element(pos, bank[-age:] + bank[:-age], read)
            model.add(pos == age).only_enforce_if(space)
            model.add(pos != age).only_enforce_if(~space)
            profiles[glyph, age] = (read, space)

    for name, row in sheet.items():
        ages = [
            [
                model.new_bool_var(f"{name}_{clock}_age_{age}")
                for age in range(min(clock, max_word) + 1)
            ]
            for clock in range(len(row))
        ]
        for clock, glyph in enumerate(row):
            model.add_exactly_one(ages[clock])
            for age, at_age in enumerate(ages[clock]):
                read, space = profiles[glyph, age]
                model.add_implication(at_age, read)
                if age == 0:
                    model.add_implication(at_age, ~space)
                if age == max_word:
                    model.add_implication(at_age, space)
                if clock + 1 < len(row):
                    next_ages = ages[clock + 1]
                    model.add_bool_or([~at_age, ~space, next_ages[0]])
                    if age < max_word:
                        model.add_bool_or([~at_age, space, next_ages[age + 1]])

    solver = cp_model.CpSolver()
    solver.parameters.num_workers = 1
    solver.parameters.max_time_in_seconds = wall_limit
    started = time.process_time()
    status = solver.solve(model)
    return {
        "status": solver.status_name(status),
        "solver_cpu_seconds": round(time.process_time() - started, 6),
        "branches": solver.num_branches,
        "conflicts": solver.num_conflicts,
        "model_variables": len(model.proto.variables),
        "model_constraints": len(model.proto.constraints),
    }


def emit(tokens, deck, sites):
    result = []
    age = 0
    for letter in tokens:
        result.append(deck[(sites[letter] + age) % len(deck)])
        age = 0 if letter == " " else age + 1
    return result


def synthetic_checks():
    deck = [5, 7, 2, 8, 4, 3, 0, 1, 6]
    sites = {" ": 0, "a": 3, "b": 5}
    positive = {"A": emit("ab a", deck, sites), "B": emit("b ba b", deck, sites)}
    negative = {"A": [0, 1], "B": [1, 2]}
    accepted = feasibility(positive, 9, 3, 2, 10)
    rejected = feasibility(negative, 9, 3, 2, 10)
    assert accepted["status"] in {"OPTIMAL", "FEASIBLE"}
    assert rejected["status"] == "INFEASIBLE"
    return {
        "satisfying": {"bodies": positive, **accepted},
        "violating": {"bodies": negative, **rejected},
    }


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--cpu-cap", type=float, default=880)
    args = parser.parse_args()
    if not 0 < args.cpu_cap <= 880:
        parser.error("CPU-cap allowance must lie in (0, 880] seconds")
    # The wall limit is conservative on this awake Mac. This independent
    # process CPU limit also covers the build and synthetic controls.
    resource.setrlimit(resource.RLIMIT_CPU, (899, 899))
    synthetic = synthetic_checks()
    published = feasibility(bodies(published_sheet()), 83, 27, 12, args.cpu_cap)
    verdict = {
        "INFEASIBLE": "AGREE",
        "OPTIMAL": "DISAGREE",
        "FEASIBLE": "DISAGREE",
        "UNKNOWN": "NOT RE-DERIVED",
    }[published["status"]]
    print(json.dumps({
        "synthetic": synthetic,
        "published": published,
        "assumptions": {
            "cycle": 83, "reader_sites_including_space": 27,
            "min_word": 1, "max_word": 12, "space_emits": True,
            "start_age": 0, "allow_cutoff": True, "separated_readers": True,
        },
        "wall_limit_seconds": args.cpu_cap,
        "total_cpu_seconds": round(time.process_time(), 6),
        "verdict": verdict,
    }, indent=2))


if __name__ == "__main__":
    main()
