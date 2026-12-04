"""Alternate exact search for W264 span maps, branching on mandatory tile support."""

import argparse
import json
import random
from collections import defaultdict
from functools import lru_cache
from time import perf_counter

from common_map import (NULL_COUNT, POLICIES, SEED, UNBOUND, block_specs, build_recipes,
                        independent_recipes, load_specs, merge, validate_cover)
from replay import load_literal
from screen import RESULT, Panel, inputs, point, triangles
from tiles import TOYS, check_solution, masks, solve
from visit_menu import physical_layout, sampled_panel

TRAIN_CHART = (6, 3, 12, 4, 2)


def bits(mask):
    while mask:
        bit = mask & -mask
        yield bit.bit_length() - 1
        mask -= bit


def support_mask(options, bit_for):
    return sum(bit_for[option] for option in options)


def cover_engine(occupied, width, recipes, bit_for, deadline):
    atom_masks = {site: 1 << (site[0] * width + site[1]) for site in occupied}
    target = sum(atom_masks.values())
    rectangles = [(rect, masks(rect, width), support_mask(options, bit_for)) for rect, options in recipes.items()]
    rectangles.sort(key=lambda rect: -len(tuple(bits(rect[1] & target))))
    atom_options = {}
    for site, bit in sorted(atom_masks.items()):
        choices = 0
        for _, full_area, options in rectangles:
            if bit & full_area:
                choices |= options
        atom_options[site] = choices
    all_options = 0
    for x in atom_options.values():
        all_options |= x

    @lru_cache(maxsize=None)
    def cover(enabled):
        allowed = [(rect, footprint) for rect, footprint, formula in rectangles if enabled & formula]
        choices = [(site, [(rect, area) for rect, area in allowed if area & site]) for site in atom_masks.values()]
        visited = set()

        def place(covered):
            if perf_counter() >= deadline:
                raise TimeoutError
            if target & covered == target:
                return []
            if covered in visited:
                return None
            visited.add(covered)
            options = min(([choice for choice in legal if not choice[1] & covered]
                           for atom, legal in choices if not atom & covered), key=len)
            for rect, area in options:
                rest = place(covered | area)
                if rest is not None:
                    return [rect] + rest
            return None

        return place(0)

    return atom_options, all_options, cover


def search(specifications, recipes, limit):
    started = perf_counter()
    deadline = started + limit
    requirements = sorted({option for entries in recipes for options in entries.values() for option in options},
                          key=lambda req: (sum(value != 0 for value in req), max(req), sum(req), req))
    bit_for = {option: 1 << i for i, option in enumerate(requirements)}
    all_bits = (1 << len(bit_for)) - 1
    available = [defaultdict(int) for _ in UNBOUND]
    for option, bit in bit_for.items():
        for d, length in enumerate(option):
            available[d][length] |= bit
    engines = [cover_engine(occupied, width, reqs, bit_for, deadline)
               for (occupied, width, _), reqs in zip(specifications, recipes)]
    clauses = {clause for options, _, _ in engines for clause in options.values()}
    clauses = sorted(clauses, key=lambda x: (len(tuple(bits(x))), x))
    absent = [(i, site) for i, (options, _, _) in enumerate(engines) for site, formula in options.items()
              if not formula]
    seen = set()
    full_cover_checks = 0

    def descend(book, compatible):
        nonlocal full_cover_checks
        if perf_counter() >= deadline:
            raise TimeoutError
        if book in seen:
            return None
        seen.add(book)
        possible = compatible
        for d, length in enumerate(book):
            if length:
                possible &= available[d][0] | available[d][length]
                for other in range(len(book)):
                    if d != other:
                        possible &= ~available[other][length]
        active = possible
        for d, length in enumerate(book):
            if not length:
                active &= available[d][0]
        branch = None
        count = len(requirements) + 1
        for options in clauses:
            options &= possible
            if not options:
                return None
            if not options & active:
                size = len(tuple(bits(options)))
                if size < count:
                    branch, count = options, size
        if branch is None:
            covers = []
            for _, options, cover in engines:
                full_cover_checks += 1
                witness = cover(active & options)
                if witness is None:
                    branch = (options & possible) & ~active
                    break
                covers.append(witness)
            if branch is None:
                return book, covers
        for i in bits(branch):
            proposal = merge(book, requirements[i])
            assert proposal is not None and proposal != book
            result = descend(proposal, possible)
            if result is not None:
                return result
        return None

    solution = None
    try:
        solution = descend(UNBOUND, all_bits)
        status = "covered" if solution is not None else "impossible"
    except TimeoutError:
        status = "UNKNOWN"
    return {"status": status, "map": solution[0] if solution else None, "covers": solution[1] if solution else None,
            "map_states": len(seen), "full_cover_checks": full_cover_checks, "uncovered_atoms": absent,
            "seconds": perf_counter() - started}


def controls():
    outcomes = []
    for i, (lines, _) in enumerate(TOYS):
        rows = [list(map(int, row)) for row in lines]
        cells = {point(r, c): digit for r, row in enumerate(rows) for c, digit in enumerate(row)}
        canonical = [(item["index"], tuple(point(r, c) for r, c in item["coordinates"]), item["digits"])
                     for item in triangles(rows)]
        specs = block_specs(Panel("toy", cells, tuple(tri[1] for tri in canonical)))
        independent = independent_recipes(cells, canonical, [rect for rect, _ in specs[2]])
        choices = [item[2] for item in canonical]
        for policy in POLICIES:
            recipes = build_recipes(choices, specs[2], policy)
            assert recipes == independent[policy]
            trial = search([specs], [recipes], 4)
            expected = "impossible" if i in (2, 7) else "covered"
            assert trial["status"] == expected
            if expected == "covered":
                validate_cover(trial["map"], trial["covers"][0], specs[0], independent[policy])
        outcomes.append((specs, independent))
    # Both single-rectangle toys require code 0, with disjoint possible lengths.
    # The all-zero width-three tile needs 0 -> 3; the ragged tile needs 0 -> 4 or 5.
    a, b = outcomes[1], outcomes[6]
    for policy in POLICIES:
        assert search([a[0], b[0]], [a[1][policy], b[1][policy]], 4)["status"] == "impossible"
        assert search([a[0], a[0]], [a[1][policy], a[1][policy]], 4)["status"] == "covered"
    return {"planted_grids": len(outcomes), "matched_or_conflicting_pairs": 4}


def audit(specifications, glyphs, independent):
    outcome = {}
    for policy in POLICIES:
        rec = [g[policy] for g in independent]
        assert rec == [build_recipes(tris, specs[2], policy) for tris, specs in zip(glyphs, specifications)]
        outcome[policy] = {"first_six": search(specifications[:6], rec[:6], 120),
                           "all_nine": search(specifications, rec, 120)}
        for result in outcome[policy].values():
            if result["status"] == "covered":
                for rectangles, stored, verified in zip(result["covers"], specifications, rec):
                    validate_cover(result["map"], rectangles, stored[0], verified)
    return outcome


def conditional_null(specifications, glyphs, strata):
    rng = random.Random(SEED)
    cases = []
    for index in range(NULL_COUNT):
        try:
            packet = [sampled_panel(panel, groups, rng)[0] for panel, groups in zip(glyphs, strata)]
        except TimeoutError:
            cases.append({"draw": index, "proposal_cap": True})
            continue
        cases.append({policy: search(specifications, [build_recipes(tape, g[2], policy)
                                                     for tape, g in zip(packet, specifications)], 30)
                      for policy in POLICIES})
    hits = sum(any(key not in results or results[key]["status"] != "impossible" for key in POLICIES)
               for results in cases)
    return {"packets": cases, "inclusive_hit_or_cap": hits, "upper_tail_bound": (1 + hits) / (1 + NULL_COUNT)}


def matching_tiles(recipes):
    return [rect for rect, alternatives in recipes.items()
            if any(all(not value or TRAIN_CHART[d] == value for d, value in enumerate(option))
                   for option in alternatives)]


def transfer_check(specifications, independent):
    calibration = json.loads((RESULT / "required_tiles.json").read_text())["eye"]["any"]["first_six"]
    assert tuple(calibration["map"]) == TRAIN_CHART
    for digit in (0, 2):
        rows = [[digit] * 3, [digit] * 3]
        pupils = {point(r, c): value for r, line in enumerate(rows) for c, value in enumerate(line)}
        canonical = [(item["index"], tuple(point(r, c) for r, c in item["coordinates"]), item["digits"])
                     for item in triangles(rows)]
        panel = Panel("toy", pupils, tuple(coords for _, coords, _ in canonical))
        spec = block_specs(panel)
        source = independent_recipes(pupils, canonical, [rect for rect, _ in spec[2]])["any"]
        assert not matching_tiles(source)
    records = []
    for i, ((occupied, width, _), geometry) in enumerate(zip(specifications, independent)):
        recipes = geometry["any"]
        valid = matching_tiles(recipes)
        if i < 6:
            outcome = {"decision": "covered", "cover": [tuple(rect) for rect in calibration["covers"][i]]}
        else:
            outcome = solve(occupied, width, valid)
        replay = check_solution(occupied, set(valid), outcome)
        if outcome["decision"] == "covered":
            validate_cover(TRAIN_CHART, outcome["cover"], occupied, recipes)
        records.append({"panel_index": i, "valid_tiles": len(valid), "replay": replay, **outcome})
    return {"train_chart": TRAIN_CHART, "toy_negative_count": 2, "panels": records}


def main():
    parser = argparse.ArgumentParser()
    modes = parser.add_mutually_exclusive_group()
    modes.add_argument("--null", action="store_true", help="Run only the conditional replay null from the note")
    modes.add_argument("--transfer", action="store_true", help="Test the previously selected calibration chart")
    args = parser.parse_args()
    started = perf_counter()
    planted = controls()
    panels = inputs()
    specifications = load_specs(panels)
    _, strata, glyphs = physical_layout(panels)
    if args.null:
        n = conditional_null(specifications, glyphs, strata)
        (RESULT / "required_tiles_null.json").write_text(json.dumps(n, separators=(",", ":")) + "\n")
        print({"upper_tail_bound": n["upper_tail_bound"], "seconds": perf_counter() - started})
        return
    pupils, literal = load_literal()
    independent = [independent_recipes(pupils[panel.name], literal[panel.name], [rect for rect, _ in specs])
                   for panel, (_, _, specs) in zip(panels, specifications)]
    if args.transfer:
        fixed = transfer_check(specifications, independent)
        fixed["seconds"] = perf_counter() - started
        (RESULT / "fixed_chart_transfer.json").write_text(json.dumps(fixed, separators=(",", ":")) + "\n")
        print({"decisions": [panel["decision"] for panel in fixed["panels"]], "seconds": fixed["seconds"]})
        return
    eye = audit(specifications, glyphs, independent)
    output = {"seconds": perf_counter() - started, "controls": planted, "eye": eye}
    (RESULT / "required_tiles.json").write_text(json.dumps(output, separators=(",", ":")) + "\n")
    print({policy: {cohort: result["status"] for cohort, result in cohorts.items()}
           for policy, cohorts in eye.items()})


if __name__ == "__main__":
    main()
