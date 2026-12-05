"""Screen one inserted physical cell per couplet without changing registered starts."""

import argparse
from collections import defaultdict
from dataclasses import dataclass
import time

from scripts.work.W361.adapted import ATTAINABLE, FLOORS, PROFILES, adapted_tokens, has_no_double
from scripts.work.W361.screen import (
    FAMILIES, FROZEN, RESULTS, build_menus, grade, load_experiment, no_double_background, orders,
    reorder, rng_for, tail, write,
)


@dataclass(frozen=True)
class Path:
    positions: tuple
    skipped: int = -1
    line: int = -1


def paths(site, widths, family, size):
    head, tail = widths
    options = []
    for arm in (-1, 0, 1):
        a = range(site.first, site.first + head + (arm == 0))
        end = site.second + int(family == "atlas" and arm == 0)
        b = range(end, end + tail + (arm == 1))
        if a.stop > b.start or b.stop > size:
            continue
        if arm == -1:
            options.append(Path((*a, *b)))
        else:
            omitted_from = a if arm == 0 else b
            for missing in omitted_from[1:-1]:
                options.append(Path(tuple(position for position in (*a, *b) if position != missing),
                                    missing, arm))
    return tuple(options)


def actual_menus(widths, sizes, bounds, atlas):
    base = build_menus(widths, sizes, bounds, atlas)
    return {
        family: (base[family], {site: paths(site, widths, family, sizes[site.panel])
                                for site in base[family].placements})
        for family in FAMILIES
    }


def shape(values):
    seen = {}
    return tuple(seen.setdefault(value, i) for i, value in enumerate(values))


def index_packet(packet, menu):
    indexed = {}
    for site, options in menu.items():
        body = packet[site.panel]
        fits = defaultdict(lambda: defaultdict(list))
        for path in options:
            glyphs = tuple(body[i] for i in path.positions)
            fits[shape(glyphs)][glyphs].append(path)
        indexed[site] = fits
    return indexed


def check_arm(tokens, floor, menu, index, details=False):
    text = tokens[0] + tokens[1]
    key = shape(text)
    enough = sum(token in tokens[0] for token in tokens[1]) >= floor
    assert enough
    local = {site: choices[key] for site, choices in index.items() if key in choices}
    fit_pairs = [pair for pair in sorted(menu.pairs) if all(site in local for site in pair)]
    winners = {}
    for pair in fit_pairs:
        left, right = pair
        exact = local[left].keys() & local[right].keys()
        if exact:
            winners[pair] = sorted(exact)
    result = {
        "success_count": len(winners),
        "fit_independent_pairs": len(fit_pairs),
        "fit_local_sites": len(local),
        "fit_local_paths": sum(len(choices) for groups in local.values() for choices in groups.values()),
    }
    if details:
        local_rows = []
        for site, vectors in sorted(local.items()):
            for glyphs, matches in sorted(vectors.items()):
                trace = grade(tokens, glyphs, floor)
                assert trace["head_conflict"] is None and trace["tail_conflict"] is None
                assert trace["floor_ok"] and trace["chart"] is not None
                local_rows.append({
                    "site": site.key(), "glyphs": glyphs,
                    "paths": [{"positions": path.positions, "skip": path.skipped, "line": path.line}
                              for path in matches],
                    **trace,
                })
        result.update({
            "fit_pairs": [tuple(site.key() for site in pair) for pair in fit_pairs],
            "winner_pairs": [tuple(site.key() for site in pair) for pair in winners],
            "local_fit_rows": local_rows,
        })
    return result, winners


def packet_indexes(packet, menu_by_width):
    return {
        width: {family: index_packet(packet, path_menu) for family, (_, path_menu) in menus.items()}
        for width, menus in menu_by_width.items()
    }


def all_grades(templates, indexed, menu_by_width, detail=False):
    data = {}
    winners = {}
    for profile, tokens in templates.items():
        width = tuple(map(len, tokens))
        data[profile] = {}
        winners[profile] = {}
        for family in FAMILIES:
            menu, _ = menu_by_width[width][family]
            row, win = check_arm(tokens, FLOORS[profile], menu, indexed[width][family], detail)
            data[profile][family] = row
            winners[profile][family] = win
    maximum = max(family["success_count"] for profile in data.values() for family in profile.values())
    return data, winners, maximum


def source_free(indexed, menu_by_width):
    outcome = {}
    for widths, families in menu_by_width.items():
        arms = {}
        for family, (menu, path_menu) in families.items():
            idx = indexed[widths][family]
            rows = []
            for pair in sorted(menu.pairs):
                left, right = pair
                shared = {
                    glyphs
                    for form in idx[left].keys() & idx[right].keys()
                    for glyphs in idx[left][form].keys() & idx[right][form].keys()
                }
                rows.append({
                    "pair": tuple(site.key() for site in pair),
                    "limits": [len(path_menu[left]), len(path_menu[right])],
                    "literal_vectors": sorted(shared),
                })
            arms[family] = {
                "local_sites": len(path_menu), "pairs": len(menu.pairs),
                "paths": sum(map(len, path_menu.values())),
                "pairs_with_shared_vector": sum(bool(row["literal_vectors"]) for row in rows),
                "pair_rows": rows,
            }
        outcome["+".join(map(str, widths))] = arms
    return outcome


def place_plants(background, pair, chosen, text, keys, filler):
    result = dict(background)
    for site, path, chart, extra in zip(pair, chosen, keys, filler):
        body = list(background[site.panel])
        for i, token in zip(path.positions, text):
            body[i] = chart[token]
        body[path.skipped] = extra
        result[site.panel] = tuple(body)
    return result


def plant_trials(templates, menu_by_width, sizes):
    result = {}
    for profile in ATTAINABLE:
        tokens = templates[profile]
        width = tuple(map(len, tokens))
        text = tokens[0] + tokens[1]
        repertoire = sorted(set(text))
        result[profile] = trials = []
        for i in range(24):
            family = FAMILIES[i % 2]
            side = (i // 2) % 2
            rng = rng_for(f"omission|plant|{profile}|{i}")
            menu, path_menu = menu_by_width[width][family]
            candidates = [
                (pair, [path for path in path_menu[pair[0]] if path.line == side],
                 [path for path in path_menu[pair[1]] if path.line == 1 - side])
                for pair in sorted(menu.pairs)
            ]
            legal = [(pair, a, b) for pair, a, b in candidates if a and b]
            pair, launch, forecast = rng.choice(legal)
            chosen = rng.choice(launch), rng.choice(forecast)
            for attempt in range(1, 1001):
                background = no_double_background(rng, sizes)
                shared = dict(zip(repertoire, rng.sample(range(83), len(repertoire))))
                independent = dict(zip(repertoire, rng.sample(range(83), len(repertoire))))
                fill = [rng.randrange(83), rng.randrange(83)]
                pos = place_plants(background, pair, chosen, text, (shared, shared), fill)
                neg = place_plants(background, pair, chosen, text, (shared, independent), fill)
                if has_no_double(pos) and has_no_double(neg):
                    break
            else:
                raise RuntimeError(f"No valid no-double omission carrier for {profile} case {i}")
            record = {
                "trial": i, "family": family, "launch_skip_line": side,
                "pair": tuple(site.key() for site in pair), "draws": attempt,
                "shared_key": shared, "independent_key": independent, "filler": fill,
                "skip_cells": [path.skipped for path in chosen],
                "retained": [path.positions for path in chosen],
            }
            for label, packet in (("positive", pos), ("control", neg)):
                indexes = packet_indexes(packet, menu_by_width)
                report, winners, value = all_grades(templates, indexes, menu_by_width)
                record[label] = {"arms": report, "max": value, "nominated": pair in winners[profile][family]}
            vector = tuple(shared[token] for token in text)
            for site, path in zip(pair, chosen):
                replayed = tuple(pos[site.panel][position] for position in path.positions)
                assert vector == replayed
            trials.append(record)
    return result


def run():
    started = time.perf_counter()
    _, bounds, atlas, bodies, sizes = load_experiment()
    templates = {profile: adapted_tokens(FROZEN, profile) for profile in PROFILES}
    menu_by_width = {
        width: actual_menus(width, sizes, bounds, atlas)
        for width in sorted({tuple(map(len, tokens)) for tokens in templates.values()})
    }
    plants = plant_trials(templates, menu_by_width, sizes)
    idx = packet_indexes(bodies, menu_by_width)
    geometry = source_free(idx, menu_by_width)
    eye, _, value = all_grades(templates, idx, menu_by_width, True)
    exact_scores = []
    for order in orders():
        words = reorder(order)
        parsed = {profile: adapted_tokens(words, profile) for profile in PROFILES}
        arms, _, maximum = all_grades(parsed, idx, menu_by_width)
        exact_scores.append({"order": order, "arms": arms, "max": maximum})
    by_order = {row["order"]: row for row in exact_scores}
    rng = rng_for("omission|word_order")
    draws = [by_order[(tuple(rng.sample(range(4), 4)), tuple(rng.sample(range(3), 3)))]
             for _ in range(399)]
    return {
        "eye": eye, "eye_max": value, "calibration": plants, "geometry": geometry,
        "shuffles": draws, "exact_orders": exact_scores, "tail": tail(draws, value),
        "exact_tail": {"at_least": sum(row["max"] >= value for row in exact_scores),
                       "total": len(exact_scores)},
        "elapsed_seconds": time.perf_counter() - started,
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--force", action="store_true", help="regenerate this item's own receipt")
    args = parser.parse_args()
    result = run()
    write(RESULTS / "omission.json", result, args.force)
    print("eye", result["eye_max"], "tail", result["tail"])
    for profile, families in result["eye"].items():
        print(profile, {family: {k: v for k, v in data.items() if isinstance(v, int)}
                        for family, data in families.items()})
