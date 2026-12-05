"""Independent physical replay of W339's conditional two-plane scan."""

import argparse
import itertools
import json
import random
import time
from collections import Counter
from functools import lru_cache

import replay
import replay_two


WIDTHS = range(6, 13)
FIXED = {"E4": (2, 3), "E5": (2, 3)}


def build(left, right):
    settings = {}
    for w in WIDTHS:
        bands = {}
        for r, x in sorted(left):
            if r % 2:
                continue
            coords = replay.locations(r, x // 2, w)
            if coords <= left.keys():
                common = {d for d in replay.OFFSETS if replay.move(coords, d) <= right.keys()}
                if common:
                    bands[r, x // 2] = (coords, common)
        settings[w] = bands
    result = {}
    for w, bands in settings.items():
        result[w] = []
        for (one, (a, options_a)), (two, (b, options_b)) in itertools.combinations(bands.items(), 2):
            common = tuple(sorted(options_a & options_b, key=lambda d: (abs(d), d)))
            if one[0] != two[0] and len(common) > 1:
                result[w].append((one, two, tuple(sorted(a)), tuple(sorted(b)), common))
    return settings, result


def measure(left, right, menus):
    @lru_cache(maxsize=None)
    def agreement(coords, shift, held):
        y = coords[0][0] + held
        return sum(left[r, x] == right[r, x + 2 * shift] for r, x in coords if r == y)

    @lru_cache(maxsize=None)
    def learned(sites, options):
        return min(options, key=lambda d: (-agreement(sites, d, 0), abs(d), d))

    settings, selections = {}, []
    for w, settings_list in menus.items():
        eligible, correct = 0, 0
        potential = []
        requirement = -(-2 * w // 3)
        gain = -(-w // 6)
        for one, two, a, b, common in settings_list:
            da, db = learned(a, common), learned(b, common)
            if da == db:
                continue
            eligible += 1
            records = []
            for loc, sites, shift, other in ((one, a, da, db), (two, b, db, da)):
                selected = agreement(sites, shift, 1)
                alternative = agreement(sites, other, 1)
                margin = min(selected - requirement, selected - alternative - gain)
                records.append([*loc, shift, agreement(sites, shift, 0), selected, alternative, margin])
            slack, second = sorted(record[6] for record in records)
            correct += slack >= 0
            total = sum(record[4] for record in records)
            key = (-slack, -second, -total, tuple(tuple(item[:3]) for item in records), w)
            potential.append((key, {"width": w, "eligible_shifts": list(common), "score": slack,
                                    "secondary": second, "bands": records}))
        chosen = min(potential, key=lambda a: a[0], default=(None, None))
        if chosen[1] is not None:
            selections.append(chosen)
        settings[str(w)] = {"geometry": len(settings_list), "different_learned": eligible, "calls": correct,
                            "best": chosen[1]}
    best = min(selections, key=lambda a: a[0], default=(None, None))[1]
    return {"best": best, "by_width": settings}


def verify_trace(lattice, count_expected):
    # The strips' physical owner groups identify whole-triangle equality even
    # where only one or two of the three pupils are inside the measured eight columns.
    owned = []
    for name in ("E5", "E4"):
        sites = replay_two.triangle_sites(lattice[name])
        owned.append({site: tuple(lattice[name][p] for p in triangle) for group in sites
                      for triangle in group for site in triangle})
    counts = Counter()
    for actual in count_expected:
        position = (actual["row"], 2 * actual["column"] + actual["row"] % 2)
        same = owned[0][position] == owned[1][position]
        pupil = lattice["E5"][position] == lattice["E4"][position]
        assert actual["same_pupil"] == pupil and actual["same_trigram"] == same
        counts[f"triangle_equal={same},pupil_equal={pupil}"] += 1
    return dict(counts)


def verify_upper_bound(lattice, raw_bands, expected):
    actual = []
    for w in WIDTHS:
        for (r, c), (sites, shifts) in raw_bands[w].items():
            if r != 8 or not shifts - {0}:
                continue
            scores = {d: sum(lattice["E5"][y, x] == lattice["E4"][y, x + 2 * d]
                             for y, x in sites if y == 9) for d in shifts - {0}}
            best = max(scores.values())
            offsets = sorted((d for d, score in scores.items() if score == best), key=lambda d: (abs(d), d))
            actual.append({"width": w, "band": [r, c], "max_nonzero_matches": best, "offsets_at_maximum": offsets})
    assert actual == expected
    return len(actual)


def verify_controls(lattice):
    receipt = replay.load("results/work/W339/anchored_controls.json")
    packets = replay.load("generated/work_W339/anchored_packets.json")
    assert len(packets) == len(receipt["controls"]) == 24
    _, plan = build(lattice["E5"], lattice["E4"])
    calls = Counter()
    recoveries = 0
    for packet, expected in zip(packets, receipt["controls"]):
        a = replay.lattice_from_rows(packet["left"])
        early, late, d = expected["planted"]
        assert [early, late, d] in receipt["legal_plants"]
        assert a.keys() == lattice["E5"].keys()
        assert all(a[r, x] == v for (r, x), v in lattice["E5"].items() if r in FIXED["E5"])
        for name, grid in packet["arms"].items():
            b = replay.lattice_from_rows(grid)
            assert b.keys() == lattice["E4"].keys()
            assert all(b[r, x] == v for (r, x), v in lattice["E4"].items() if r in FIXED["E4"])
            selection = measure(a, b, plan)["best"]
            assert selection == expected["readout"][name]
            hit = selection is not None and selection["score"] >= 0
            calls[name] += hit
            if name in ("plant", "single_depth"):
                planted = d if name == "plant" else 0
                mismatch = Counter(r for r, x in replay.locations(*late, 8) if a[r, x] != b[r, x + 2 * planted])
                assert mismatch == {late[0] + 1: 1}
            if name == "plant":
                recovered = hit
                if recovered:
                    chosen_a, chosen_b = selection["bands"]
                    true_sites = replay.locations(*late, 8)
                    selected_sites = replay.locations(*chosen_b[:2], selection["width"])
                    recovered &= (chosen_a[0], chosen_a[2]) == (early[0], 0) and chosen_b[2] == d and len(
                        true_sites & selected_sites) >= 12
                assert recovered == expected["recovered"]
                recoveries += recovered
    assert dict(calls) == receipt["calls"] and recoveries == receipt["recoveries"]
    return {"verified_cases": 72, "recoveries": recoveries}


def verify_eye(lattice, metadata):
    receipt = replay.load("results/work/W339/anchored_eye.json")
    draws = replay.load("generated/work_W339/anchored_null_pair_width_scores.json")
    assert receipt["pair_menu"] == replay.json_form(replay_two.MENU) and receipt["widths"] == list(WIDTHS)
    built = {(a, b): build(lattice[a], lattice[b]) for a, b in replay_two.MENU}
    for a, b in replay_two.MENU:
        entry = receipt["pairs"][f"{a}/{b}"]
        assert measure(lattice[a], lattice[b], built[a, b][1]) == {k: entry[k] for k in ("best", "by_width")}
    reduced, held = {}, {}
    for name in replay_two.EAST:
        held[name] = {point: v for point, v in lattice[name].items() if point[0] in FIXED.get(name, ())}
        reduced[name] = {point: v for point, v in lattice[name].items() if point not in held[name]}
    groups = {name: replay_two.triangle_sites(reduced[name]) for name in replay_two.EAST}
    count = 0
    for method, seed in (("rows", 339120506), ("triangles", 339120507)):
        info = receipt["nulls"][method]
        assert info["seed"] == seed and len(info["maxima"]) == len(draws[method]) == 399
        rng = random.Random(seed)
        for expected, maxi in zip(draws[method], info["maxima"]):
            if method == "rows":
                surrogate = {n: replay.shuffled_lattice(reduced[n], rng, len(metadata[n]["row_lengths"]))
                             for n in replay_two.EAST}
            else:
                surrogate = {n: replay_two.permute_triangles(reduced[n], groups[n], rng) for n in replay_two.EAST}
            for n in surrogate:
                surrogate[n].update(held[n])
            scores = []
            for a, b in replay_two.MENU:
                matches = measure(surrogate[a], surrogate[b], built[a, b][1])["by_width"]
                scores.extend(entry["best"]["score"] if entry["best"] is not None else None
                              for entry in matches.values())
            assert scores == expected and max((value for value in scores if value is not None), default=None) == maxi
            count += len(scores)
        for report in receipt["pairs"].values():
            score = report["best"]["score"] if report["best"] is not None else None
            exceed = sum(score is None or value is not None and value >= score for value in info["maxima"])
            assert exceed == report[f"{method}_exceedances"] and (1 + exceed) / 400 == report[f"{method}_tail"]
    trace = verify_trace(lattice, receipt["early_trace"])
    late_bands = verify_upper_bound(lattice, built["E5", "E4"][0], receipt["target_late_upper_bound"])
    return {"verified_settings": len(built) * len(WIDTHS), "verified_null_setting_scores": count,
            "trace_counts": trace, "verified_late_bands": late_bands}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("controls", "eye"))
    args = parser.parse_args()
    start, tick = replay.now(), time.monotonic()
    lattice, metadata, _ = replay.build_lattices()
    data = verify_controls(lattice) if args.stage == "controls" else verify_eye(lattice, metadata)
    data.update({"start_utc": start, "end_utc": replay.now(), "seconds": time.monotonic() - tick})
    (replay.OUT / f"replay_anchored_{args.stage}.json").write_text(json.dumps(data, indent=2) + "\n")
