"""Share one arbitrary positive, injective span chart across exact block covers."""

import json
import random
from collections import defaultdict
from itertools import permutations, product
from time import perf_counter

from replay import load_literal, scan_lines, union_components
from screen import RESULT, inputs, point, region_geometry, triangles, Panel
from tiles import TOYS, grid, inventory, masks
from visit_menu import physical_layout, sampled_panel

POLICIES = ("first", "any")
ALPHABET = range(5)
CAP = 30
NULL_COUNT = 39
SEED = 2641903
UNBOUND = (0,) * 5


def block_specs(panel):
    occupied, _, width, menus, _ = inventory(panel)
    specs = []
    for rect in menus["geometry"]:
        atoms = grid(rect)
        local = {site: digit for site, digit in panel.cells.items() if (site[0] // 2, site[1] // 6) in atoms}
        geometry = region_geometry(Panel(panel.name, local, panel.trigrams))
        groups = []
        for component in geometry:
            sites = set(component["pupils"])
            starts = tuple(i for i, coords in enumerate(panel.trigrams) if sites.issuperset(coords))
            sizes = tuple(component["sizes"])
            if len(sizes) > 3 or not starts:
                break
            groups.append((sizes, starts))
        else:
            specs.append((rect, groups))
    return occupied, width, specs


def merge(a, b):
    merged = tuple(x or y for x, y in zip(a, b))
    if any(x and y and x != y for x, y in zip(a, b)):
        return None
    distinct = [value for value in merged if value]
    return merged if len(distinct) == len(set(distinct)) else None


def component_requirements(digits, lengths):
    return {tuple(dict(zip(digits, ordering)).get(d, 0) for d in ALPHABET)
            for ordering in permutations(lengths)}


def build_recipes(glyphs, specs, policy):
    by_tile = {}
    for rect, groups in specs:
        required = {UNBOUND}
        for sizes, sites in groups:
            start_sites = sites[:1] if policy == "first" else sites
            digit_sets = {tuple(sorted(set(glyphs[site]))) for site in start_sites}
            options = set.union(set(), *(component_requirements(digits, sizes) for digits in digit_sets
                                         if len(digits) == len(sizes)))
            required = {joined for a in required for b in options if (joined := merge(a, b)) is not None}
            if not required:
                break
        if required:
            by_tile[rect] = required
    return by_tile


class Supports:
    def __init__(self, occupied, width, recipes):
        self.target = sum(1 << (r * width + c) for r, c in occupied)
        self.atoms = sorted(occupied)
        self.atom_bits = [1 << (r * width + c) for r, c in self.atoms]
        self.rectangles = []
        self.full = 0
        indices = [defaultdict(int) for _ in ALPHABET]
        supports = [0 for _ in occupied]
        cursor = 0
        for rect, options in recipes.items():
            tile = masks(rect, width)
            tile_recipes = 0
            for option in sorted(options):
                item = 1 << cursor
                cursor += 1
                tile_recipes |= item
                for d, length in enumerate(option):
                    indices[d][length] |= item
            self.full |= tile_recipes
            for i, bit in enumerate(self.atom_bits):
                if bit & tile:
                    supports[i] |= tile_recipes
            self.rectangles.append((rect, tile, tile_recipes))
        self.covers = sorted(supports, key=lambda candidates: bin(candidates).count("1"))
        self.indices = indices

    def restrict(self, viable, direction, length):
        return viable & (self.indices[direction][0] | self.indices[direction][length])

    def full_cover(self, viable, deadline):
        available = [(rect, tile) for rect, tile, recipes in self.rectangles if recipes & viable]
        by_atom = [(atom, [(rect, tile) for rect, tile in available if tile & atom])
                   for atom in self.atom_bits]
        failed = set()

        def place(used):
            if perf_counter() >= deadline:
                raise TimeoutError
            if used & self.target == self.target:
                return []
            if used in failed:
                return None
            options = min(([choice for choice in choices if not choice[1] & used]
                           for atom, choices in by_atom if not used & atom), key=len)
            for rect, tile in options:
                suffix = place(used | tile)
                if suffix is not None:
                    return [rect] + suffix
            failed.add(used)
            return None

        return place(0)


def decide(charts, *, reverse_order=False):
    start = perf_counter()
    deadline = start + CAP
    domains = [sorted({length for chart in charts for length in chart.indices[d] if length}) + [0]
               for d in ALPHABET]
    order = sorted(ALPHABET, key=lambda direction: (len(domains[direction]), direction), reverse=reverse_order)
    book = [0] * 5
    nodes = leaves = 0

    def search(depth, masks_by_panel, used):
        nonlocal nodes, leaves
        if perf_counter() >= deadline:
            raise TimeoutError
        nodes += 1
        if any(any(not table & viable for table in chart.covers)
               for chart, viable in zip(charts, masks_by_panel)):
            return None
        if depth == 5:
            leaves += 1
            covers = []
            for chart, viable in zip(charts, masks_by_panel):
                witnessed = chart.full_cover(viable, deadline)
                if witnessed is None:
                    return None
                covers.append(witnessed)
            return covers
        direction = order[depth]
        lengths = domains[direction][::-1] if reverse_order else domains[direction]
        for length in lengths:
            if length in used:
                continue
            book[direction] = length
            reduced = [chart.restrict(viable, direction, length) for chart, viable in zip(charts, masks_by_panel)]
            witnessed = search(depth + 1, reduced, used | ({length} if length else set()))
            if witnessed is not None:
                return witnessed
        book[direction] = 0
        return None

    covers = None
    try:
        covers = search(0, [chart.full for chart in charts], set())
        status = "covered" if covers is not None else "impossible"
    except TimeoutError:
        status = "UNKNOWN"
    return {"status": status, "map": tuple(book) if covers is not None else None, "covers": covers,
            "nodes": nodes, "complete_supported_maps": leaves, "seconds": perf_counter() - start}


def independent_recipes(pupils, trigrams, geometric_rectangles):
    out = {policy: {} for policy in POLICIES}
    for rect in geometric_rectangles:
        footprint = grid(rect)
        sites = {site for site in pupils if (site[0] // 2, site[1] // 6) in footprint}
        components = union_components(sites)
        clues_by_region = []
        for members in map(set, components):
            lengths = {length for _, length in scan_lines(members, 0) + scan_lines(members, 1)}
            if len(lengths) > 3:
                break
            clues = [set(digits) for _, coords, digits in trigrams if members.issuperset(coords)]
            assert clues
            clues_by_region.append((lengths, clues))
        else:
            for policy in POLICIES:
                parts = []
                for lengths, clues in clues_by_region:
                    legal = set()
                    for ds in (clues[:1] if policy == "first" else clues):
                        for filled in product(sorted(lengths), repeat=len(ds)):
                            if len(ds) == len(lengths) and set(filled) == lengths:
                                assignment = dict(zip(sorted(ds), filled))
                                legal.add(tuple(assignment.get(d, 0) for d in ALPHABET))
                    parts.append(legal)
                choices = set()
                for combination in product(*parts):
                    matches = [set(a) - {0} for a in zip(*combination)]
                    if all(len(vals) <= 1 for vals in matches):
                        candidate = tuple(next(iter(vals), 0) for vals in matches)
                        active = tuple(n for n in candidate if n)
                        if len(set(active)) == len(active):
                            choices.add(candidate)
                if choices:
                    out[policy][rect] = choices
    return out


def validate_cover(book, rectangles, occupied, recipes):
    bound = {n for n in book if n}
    limit = max(max(bound, default=0), max(max(r + 1, 3 * (c + 1)) for r, c in occupied))
    fresh = iter(range(limit + 1, limit + 6))
    chart = tuple(length or next(fresh) for length in book)
    assert len(set(chart)) == len(chart)
    used = set()
    for rect in rectangles:
        area = grid(rect)
        assert not used & area
        used |= area
        assert any(all(book[d] == length for d, length in enumerate(req) if length)
                   for req in recipes[rect])
    assert occupied <= used


def load_specs(panels):
    return [block_specs(panel) for panel in panels]


def book_bank(glyphs, specifications, policy):
    recipes = [build_recipes(tris, specs, policy) for tris, (_, _, specs) in zip(glyphs, specifications)]
    charts = [Supports(occupied, width, recipe)
              for (occupied, width, _), recipe in zip(specifications, recipes)]
    return recipes, charts


def controls():
    lines_and_expected = [(lines, i != 2 and i != 7) for i, (lines, _) in enumerate(TOYS)]
    lines_and_expected += [(lines, True) for lines in (("333", "333"), TOYS[5][0])]
    toy_charts = []
    summaries = []
    for lines, expected in lines_and_expected:
        rows = [list(map(int, row)) for row in lines]
        cells = {point(r, c): digit for r, row in enumerate(rows) for c, digit in enumerate(row)}
        canonical = [(item["index"], tuple(point(r, c) for r, c in item["coordinates"]), tuple(item["digits"]))
                     for item in triangles(rows)]
        panel = Panel("toy", cells, tuple(tri[1] for tri in canonical))
        specs = block_specs(panel)
        independent = independent_recipes(cells, canonical, [rect for rect, _ in specs[2]])
        entry = {}
        for policy in POLICIES:
            recipes, charts = book_bank([[t[2] for t in canonical]], [specs], policy)
            assert recipes[0] == independent[policy]
            answer = decide(charts)
            # The mixed 222/000 toy can tile under independent local maps only:
            # fixed injectivity forbids both 0 and 2 naming length 3.
            # Its first clue still permits the full 6-cell rectangle with 2 -> 6.
            assert answer["status"] == ("covered" if expected else "impossible")
            if expected:
                validate_cover(answer["map"], answer["covers"][0], specs[0], independent[policy])
            entry[policy] = answer["status"]
        summaries.append({"lines": lines, "decisions": entry})
        toy_charts.append(Supports(specs[0], specs[1], independent["first"]))
    assert decide(toy_charts[-2:])["status"] == "impossible"  # direction 3 cannot mean both 3 and 4/5
    assert decide([toy_charts[-2]] * 2)["status"] == "covered"
    assert decide(toy_charts[-2:], reverse_order=True)["status"] == "impossible"
    return summaries


def shuffle_trials(glyphs, strata, specifications):
    rng = random.Random(SEED)
    cases = []
    for _ in range(NULL_COUNT):
        packet = [sampled_panel(panel, groups, rng)[0] for panel, groups in zip(glyphs, strata)]
        results = []
        for policy in POLICIES:
            _, charts = book_bank(packet, specifications, policy)
            results.append(decide(charts))
        cases.append(results)
    hits = sum(any(r["status"] != "impossible" for r in results) for results in cases)
    return {"packets": cases, "inclusive_hit_or_cap": hits, "upper_tail_bound": (1 + hits) / (1 + NULL_COUNT)}


def main():
    start = perf_counter()
    planted = controls()
    panels = inputs()
    specifications = load_specs(panels)
    _, strata, glyphs = physical_layout(panels)
    pupils, literal = load_literal()
    independent = [independent_recipes(pupils[panel.name], literal[panel.name], [rect for rect, _ in specs])
                   for panel, (_, _, specs) in zip(panels, specifications)]
    observed = {}
    for policy in POLICIES:
        recipes, charts = book_bank(glyphs, specifications, policy)
        assert recipes == [item[policy] for item in independent]
        cohort = [chart for chart in charts]
        result = {"panels": [decide([chart]) for chart in charts], "first_six": decide(cohort[:6]),
                  "all_nine": decide(cohort), "replay_all_nine": decide(cohort, reverse_order=True),
                  "tiles": [len(x) for x in recipes],
                  "partial_map_records": [sum(map(len, x.values())) for x in recipes]}
        for key in ("first_six", "all_nine", "replay_all_nine"):
            trial = result[key]
            if trial["status"] == "covered":
                for rectangles, panel_data, checked in zip(trial["covers"], specifications, independent):
                    validate_cover(trial["map"], rectangles, panel_data[0], checked[policy])
        left, right = result["all_nine"]["status"], result["replay_all_nine"]["status"]
        assert left == right or "UNKNOWN" in (left, right)
        assert result["first_six"]["status"] != "impossible" or left != "covered"
        observed[policy] = result
    randomization = None
    if any(cases["all_nine"]["status"] == "covered" for cases in observed.values()):
        randomization = shuffle_trials(glyphs, strata, specifications)
    output = {"seconds": perf_counter() - start, "controls": planted, "eye": observed, "null": randomization}
    (RESULT / "common_map.json").write_text(json.dumps(output, separators=(",", ":")) + "\n")
    print(json.dumps({policy: {cohort: observed[policy][cohort]["status"]
                              for cohort in ("first_six", "all_nine", "replay_all_nine")}
                      for policy in POLICIES}))


if __name__ == "__main__":
    main()
