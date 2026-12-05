"""Rebuild one-omission frames and independently verify every selection."""

import argparse
from collections import defaultdict
from itertools import combinations, permutations, product
import json
import time

from scripts.work.W361.adapted_replay import (
    FLOOR, PROFILES, allowed, independent_carrier, parse,
)
from scripts.work.W361.replay import (
    FAMILIES, OUT, arrange, independent_rng, independent_source, load_inputs, plain,
)


def projections(site, lengths, family, sizes):
    """Choose line coordinates as ordered subsets with compulsory endpoints."""
    panel, a, b = site
    requested_a, requested_b = lengths
    result = []
    for head_plus, tail_plus in ((0, 0), (1, 0), (0, 1)):
        next_start = b + (head_plus if family == "atlas" else 0)
        head_support = tuple(range(a, a + requested_a + head_plus))
        tail_support = tuple(range(next_start, next_start + requested_b + tail_plus))
        if head_support[-1] >= next_start or tail_support[-1] >= sizes[panel]:
            continue
        line_choices = []
        for width, support in zip(lengths, (head_support, tail_support)):
            allowed = [indices for indices in combinations(support, width)
                       if indices[0] == support[0] and indices[-1] == support[-1]]
            line_choices.append(allowed)
        variants = []
        for left, right in product(*line_choices):
            omitted = set(head_support + tail_support) - set(left + right)
            line = 0 if head_plus else 1 if tail_plus else -1
            variants.append((line, min(omitted, default=-1), left + right))
        result.extend(sorted(variants))
    return tuple(result)


def kernel(sequence):
    masks = defaultdict(int)
    for bit, symbol in enumerate(sequence):
        masks[symbol] |= 1 << bit
    return frozenset(masks.values())


def project_all(packet, menus):
    result = {}
    for width, families in menus.items():
        result[width] = {}
        for family, (_, choices) in families.items():
            groups = {}
            for site, options in choices.items():
                grouped = defaultdict(list)
                body = packet[site[0]]
                for line, skip, positions in options:
                    glyphs = tuple(body[i] for i in positions)
                    grouped[kernel(glyphs)].append((glyphs, line, skip, positions))
                groups[site] = grouped
            result[width][family] = groups
    return result


def grade(templates, indexed, menus):
    arms, details = {}, {}
    for profile, (head, end) in templates.items():
        text = head + end
        width = len(head), len(end)
        signature = kernel(text)
        assert sum(token in head for token in end) >= FLOOR[profile]
        arms[profile], details[profile] = {}, {}
        for family in FAMILIES:
            registered, _ = menus[width][family]
            local = {site: groups[signature] for site, groups in indexed[width][family].items()
                     if signature in groups}
            pair_fits = {pair for pair in registered if all(site in local for site in pair)}
            vectors = {site: {row[0] for row in choices} for site, choices in local.items()}
            successes = {pair for pair in pair_fits if vectors[pair[0]] & vectors[pair[1]]}
            arms[profile][family] = {
                "success_count": len(successes), "fit_independent_pairs": len(pair_fits),
                "fit_local_sites": len(local), "fit_local_paths": sum(map(len, local.values())),
            }
            details[profile][family] = local, pair_fits, successes
    return arms, details, max(arm["success_count"] for sets in arms.values() for arm in sets.values())


def check_geometry(bodies, menus, receipt):
    examined = 0
    for widths, families in menus.items():
        for family in FAMILIES:
            pairs, paths = families[family]
            published = receipt["+".join(map(str, widths))][family]
            assert published["paths"] == sum(map(len, paths.values()))
            assert len(paths) == published["local_sites"]
            assert len(pairs) == published["pairs"]
            for row, pair in zip(published["pair_rows"], sorted(pairs)):
                assert plain(pair) == row["pair"]
                left, right = pair
                assert row["limits"] == [len(paths[left]), len(paths[right])]
                shared = set()
                if bodies[left[0]][left[1]] == bodies[right[0]][right[1]]:
                    possibilities = [
                        [tuple(bodies[site[0]][position] for position in possible[2])
                         for possible in paths[site]] for site in pair
                    ]
                    shared = {a for a in possibilities[0] for b in possibilities[1] if a == b}
                assert plain(sorted(shared)) == row["literal_vectors"]
                examined += 1
            assert published["pairs_with_shared_vector"] == sum(
                bool(row["literal_vectors"]) for row in published["pair_rows"]
            )
    return examined


def grade_details(templates, bodies, details, recorded):
    replays = 0
    for profile, (head, tail) in templates.items():
        text = head + tail
        for family in FAMILIES:
            local, pair_fits, successes = details[profile][family]
            arm = recorded[profile][family]
            assert plain(sorted(pair_fits)) == arm["fit_pairs"]
            assert plain(sorted(successes)) == arm["winner_pairs"]
            emitted = defaultdict(set)
            for match in arm["local_fit_rows"]:
                site = tuple(match["site"])
                glyphs = tuple(match["glyphs"])
                inverse = dict(zip(glyphs, text))
                chart = {token: glyph for glyph, token in inverse.items()}
                assert chart == match["chart"]
                assert tuple(chart[token] for token in text) == glyphs
                assert tuple(inverse[glyph] for glyph in glyphs) == text
                preds = [[i, chart[t], glyphs[i]] for i, t in enumerate(tail, len(head)) if t in head]
                assert match["forecast"] == preds and match["floor_ok"] and len(preds) >= FLOOR[profile]
                assert match["head_conflict"] is None and match["tail_conflict"] is None
                for path in match["paths"]:
                    assert glyphs == tuple(bodies[site[0]][i] for i in path["positions"])
                    emitted[site].add((glyphs, path["line"], path["skip"], tuple(path["positions"])))
                    replays += 1
            assert dict(emitted) == {site: set(forms) for site, forms in local.items()}
    return replays


def plant_packet(background, pair, choices, text, keys, filler):
    packet = dict(background)
    for (panel, _, _), (_, extra_cell, retained), key, extra in zip(pair, choices, keys, filler):
        paint = dict(zip(retained, (key[token] for token in text)))
        paint[extra_cell] = extra
        packet[panel] = tuple(paint.get(i, glyph) for i, glyph in enumerate(packet[panel]))
    return packet


def plant_replay(templates, menus, sizes, receipt):
    count = 0
    for profile, cohort in receipt["calibration"].items():
        head, ending = templates[profile]
        text = head + ending
        unique = sorted(set(text))
        assert len(cohort) == 24
        for i, trial in enumerate(cohort):
            assert i == trial["trial"]
            side = (i // 2) % 2
            family = FAMILIES[i % 2]
            assert trial["launch_skip_line"] == side and trial["family"] == family
            pairings, paths = menus[(len(head), len(ending))][family]
            candidates = []
            for pair in sorted(pairings):
                eligible = [[option for option in paths[site] if option[0] == need]
                            for site, need in zip(pair, (side, 1 - side))]
                if all(eligible):
                    candidates.append((pair, eligible))
            rng = independent_rng(f"omission|plant|{profile}|{i}")
            pair, choices = candidates[rng.randrange(len(candidates))]
            selection = [form[rng.randrange(len(form))] for form in choices]
            assert plain(pair) == trial["pair"]
            assert [skip for _, skip, _ in selection] == trial["skip_cells"]
            assert plain([positions for _, _, positions in selection]) == trial["retained"]
            for attempt in range(1, trial["draws"] + 1):
                background = independent_carrier(rng, sizes)
                key = dict(zip(unique, rng.sample(range(83), len(unique))))
                other = dict(zip(unique, rng.sample(range(83), len(unique))))
                fill = [rng.randrange(83), rng.randrange(83)]
                pos = plant_packet(background, pair, selection, text, (key, key), fill)
                neg = plant_packet(background, pair, selection, text, (key, other), fill)
                assert (allowed(pos) and allowed(neg)) == (attempt == trial["draws"])
            assert key == trial["shared_key"] and other == trial["independent_key"]
            assert fill == trial["filler"]
            for mode, packet in (("positive", pos), ("control", neg)):
                arms, meta, maximum = grade(templates, project_all(packet, menus), menus)
                assert arms == trial[mode]["arms"] and maximum == trial[mode]["max"]
                assert (pair in meta[profile][family][2]) == trial[mode]["nominated"]
                count += 1
    return count


def run():
    started = time.perf_counter()
    receipt = json.loads((OUT / "omission.json").read_bytes())
    bodies, intervals, passages, _, _ = load_inputs()
    _, words = independent_source()
    templates = {profile: parse(words, profile) for profile in PROFILES}
    sizes = {panel: len(body) for panel, body in bodies.items()}
    menus = {}
    for widths in {tuple(map(len, tokens)) for tokens in templates.values()}:
        menus[widths] = {
            family: (pairs, {site: projections(site, widths, family, sizes) for site in locations})
            for family, (locations, pairs, _) in arrange(widths, sizes, intervals, passages).items()
        }
    checked = check_geometry(bodies, menus, receipt["geometry"])
    indexed = project_all(bodies, menus)
    eye, detail, maximum = grade(templates, indexed, menus)
    assert maximum == receipt["eye_max"]
    for profile, variants in eye.items():
        for family, stats in variants.items():
            for key, value in stats.items():
                assert value == receipt["eye"][profile][family][key]
    decoded_paths = grade_details(templates, bodies, detail, receipt["eye"])

    all_orders = product(permutations(range(4)), permutations(range(3)))
    scores = {}
    for order, row in zip(all_orders, receipt["exact_orders"]):
        assert plain(order) == row["order"]
        reordered = tuple(tuple(words[line][i] for i in word_order)
                          for line, word_order in enumerate(order))
        parsed = {profile: parse(reordered, profile) for profile in PROFILES}
        arms, _, value = grade(parsed, indexed, menus)
        assert arms == row["arms"] and value == row["max"]
        scores[order] = row
    assert len(scores) == len(receipt["exact_orders"]) == 144
    assert receipt["exact_tail"] == {
        "at_least": sum(row["max"] >= maximum for row in scores.values()),
        "total": len(scores),
    }
    rng = independent_rng("omission|word_order")
    for expected in receipt["shuffles"]:
        actual = (tuple(rng.sample(range(4), 4)), tuple(rng.sample(range(3), 3)))
        assert scores[actual] == expected
    n = len(receipt["shuffles"])
    exceed = sum(row["max"] >= maximum for row in receipt["shuffles"])
    assert n == 399
    assert receipt["tail"] == {"at_least": exceed, "total": n, "inclusive": (exceed + 1) / (n + 1)}
    plant_cases = plant_replay(templates, menus, sizes, receipt)
    return {
        "pair_geometries_replayed": checked, "paths_replayed": decoded_paths,
        "calibration_packets": plant_cases, "permutations": len(scores), "draws": n,
        "elapsed_seconds": time.perf_counter() - started,
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--force", action="store_true", help="regenerate this item's own receipt")
    args = parser.parse_args()
    result = run()
    with (OUT / "omission_replay.json").open("w" if args.force else "x", encoding="utf-8") as handle:
        json.dump(result, handle, sort_keys=True)
        handle.write("\n")
    print(json.dumps(result))
