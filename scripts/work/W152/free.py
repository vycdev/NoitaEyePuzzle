"""Shared square-affine actions with zero or one fixed common glyph name."""

import argparse
import itertools
from collections import Counter
from dataclasses import replace

from anchors import Anchored, check
from collision import EVERY_POINT, all_pair_planes
from join import ProjectionCache, candidate_slopes, canonical, joined_shifts, pack_candidates, solve_rows
from study import CPU_CAP, EXCLUDED, IDS, Native, P, RESULTS, f5_cases, fields, read_eye, read_json, save

OPTIONAL = "anchored_optional"
SETTINGS = ((), (54,), (62,))


def gauge_rows(slopes, anchor_count):
    vectors = {8: (1, 0, 0), 10: (slopes[14], 1, 0), 14: (0, 1, 0), 17: (0, 0, 1)}
    translations = [i for i in IDS if slopes[i] == 1]
    others = [i for i in IDS if slopes[i] != 1]
    pinned = ()
    if not anchor_count and others:
        pinned = ((*vectors[others[0]], 0),)
    if translations:
        return (pinned + ((*vectors[translations[0]], 1),),)
    zero = tuple((*vectors[i], 0) for i in (8, 14, 17))
    profiles = [zero]
    constraints = list(pinned)
    for i in others:
        if not anchor_count and i == others[0]:
            continue
        profiles.append((*constraints, (*vectors[i], 1)))
        constraints.append((*vectors[i], 0))
    return tuple(profiles)


def legal(b, slopes, p):
    shifts = joined_shifts(b, slopes, p)
    return all(shifts[i] != 0 for i in IDS if slopes[i] == 1)


def representatives(space, slopes, anchor_count, p):
    if space is None:
        return ()
    rows = tuple((*coefficients, rhs) for _, coefficients, rhs in space)
    unique = set()
    for model in gauge_rows(slopes, anchor_count):
        family = solve_rows(canonical((*rows, *model), p), p)
        for b in family:
            if legal(b, slopes, p):
                assert b not in unique
                unique.add(b)
    return tuple(sorted(unique))


def gauge_control():
    p = 5
    totals = Counter()
    for a8, a14, a17 in itertools.product(range(1, p), repeat=3):
        slopes = dict(zip(IDS, (a8, a14 * a8 % p, a14, a17)))
        for anchor_count in (0, 1):
            normalized = set(representatives((), slopes, anchor_count, p))
            allowed = [b for b in itertools.product(range(p), repeat=3) if legal(b, slopes, p)]
            covered = set()
            for b in allowed:
                orbit = set()
                for u, v in itertools.product(range(1, p), (0,) if anchor_count else range(p)):
                    orbit.add(tuple((u * shift + (1 - slopes[i]) * v) % p
                                    for i, shift in zip((8, 14, 17), b)))
                    totals["conjugations_checked"] += 1
                agreement = orbit & normalized
                assert len(agreement) == 1, (slopes, anchor_count, b, orbit, normalized)
                covered.update(agreement)
            assert covered == normalized
            totals["eligible_intercept_tuples"] += len(allowed)
            totals["canonical_representatives"] += len(normalized)
            totals["slope_anchor_settings"] += 1
    return dict(totals)


def optional_controls(native):
    results = {}
    for anchors in ((), (0,)):
        groups = []
        answers = {}
        for case, _ in f5_cases():
            p = len(case.alphabet)
            charts = [coordinates for coordinates in itertools.permutations(range(p))
                      if tuple(coordinates[i] for i in anchors) == tuple(range(len(anchors)))]
            assert len(charts) == (120 if not anchors else 24)
            for slopes in itertools.product(range(1, p), repeat=2):
                new_case = replace(case, name=f"{case.name}.{slopes[0]}.{slopes[1]}")
                group = Anchored(new_case, anchors, slopes)
                groups.append(group)
                possible = set()
                for chart in charts:
                    implied = []
                    for a, arrows in zip(slopes, case.arrows):
                        shifts = {(chart[y] - a * chart[x]) % p for x, y in arrows}
                        implied.append(range(p) if not shifts else shifts if len(shifts) == 1 else ())
                    possible.update(itertools.product(*implied))
                answers[new_case.name] = possible
        totals = {}
        for route in ("primary", "cover"):
            check_results = check(native, groups, route, allowance=35, executable=OPTIONAL)
            counts = Counter()
            for group in groups:
                name = group.case.name
                trace = check_results[name]["trace"]
                assert set(trace) <= EXCLUDED | {"S"}
                observed = {b for b, status in zip(group.eligible, trace) if status == "S"}
                assert observed == answers[name]
                counts.update(trace)
            totals[route] = counts
        results[str(len(anchors))] = totals
    return {"F5_packets": 128, "cells_per_gauge_per_route": 128 * 16 * 25,
            "canonicalization_oracle": gauge_control(), "route_counts": results}


def free_census(native, alphabet, rows, physical, unrestricted=False, resume=False):
    family = "AGL" if unrestricted else "QR"
    slopes_list = candidate_slopes(family)
    if unrestricted:
        squares = set(fields(P, "QR"))
        slopes_list = [slopes for slopes in slopes_list if not set(slopes.values()) <= squares]
        assert len(slopes_list) == 4208
        square_results = read_json(RESULTS / "free_anchors.json")["settings"]
        tested = [anchors for anchors in SETTINGS if
                  square_results["none" if not anchors else str(anchors[0])]["status"] == "excluded"]
        two_anchors = read_json(RESULTS / "anchor_space.json")["anchors"]["54.62"]["summary"]
        if not two_anchors.get("witnessed"):
            tested.append((54, 62))
    else:
        tested = SETTINGS
    spaces = ProjectionCache(P, alphabet, rows)
    receipt = "unrestricted_anchors" if unrestricted else "free_anchors"
    results = read_json(RESULTS / (receipt + ".json"))["settings"] if resume else {}
    for anchors in tested:
        name = ".".join(map(str, anchors)) or "none"
        if name in results and results[name]["status"] in ("compatible", "excluded"):
            continue
        records = Counter()
        witness = None
        trace = []
        for index, slopes in enumerate(slopes_list):
            if native.cpu > CPU_CAP - 50:
                records["unrun"] = len(slopes_list) - index
                break
            first, second = spaces.project(slopes, anchors)
            assert first == second, (anchors, slopes, first, second)
            choices = (representatives(first, slopes, len(anchors), P) if len(anchors) < 2 else
                       tuple(b for b in solve_rows(first, P) if legal(b, slopes, P)))
            records["slope_profiles_examined"] += 1
            if not choices:
                records["no_legal_representatives"] += 1
                trace.append(0)
                continue
            records["canonical_intercepts"] += len(choices)
            planes, _ = all_pair_planes(spaces, anchors, slopes, first)
            eligible = (() if EVERY_POINT in planes else
                        tuple(b for b in choices if not any(
                            (c0 * b[0] + c1 * b[1] + c2 * b[2] - rhs) % P == 0
                            for c0, c1, c2, rhs in planes)))
            outcomes = Counter(forced_collisions=len(choices) - len(eligible))
            found = None
            for start in range(0, len(eligible), 32):
                partial, found = pack_candidates(native, alphabet, rows, physical, anchors, slopes,
                                                 eligible[start:start + 32], executable=OPTIONAL)
                outcomes.update(partial)
                if found:
                    outcomes["unneeded_after_witness"] = max(0, len(eligible) - start - 32)
                    break
            records.update({"shifts_" + key: value for key, value in outcomes.items()})
            trace.append(dict(outcomes))
            if found:
                witness = {"slope_index": index, "slopes": slopes, **found}
                records["unneeded_after_witness"] = len(slopes_list) - index - 1
                break
            if (index + 1) % 512 == 0:
                print(f"Shared actions with anchors {anchors}, {index + 1} profiles: {dict(records)} "
                      f"at {native.cpu:.2f} CPU s", flush=True)
        if witness:
            decision = "compatible"
        elif not records.get("unrun") and not records.get("shifts_unknown"):
            decision = "excluded"
        else:
            decision = "UNKNOWN"
        results[name] = {"anchors": anchors, "summary": records, "status": decision,
                         "witness": witness, "trace": trace}
        save(receipt, {"slope_family": family, "settings": results, **native.checkpoint()})
        print(f"Shared actions with anchors {anchors}: {decision}, {dict(records)} "
              f"at {native.cpu:.2f} CPU s", flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--prior-cpu", required=True, type=float)
    parser.add_argument("--control-only", action="store_true")
    parser.add_argument("--skip-controls", action="store_true")
    parser.add_argument("--unrestricted", action="store_true")
    parser.add_argument("--resume", action="store_true")
    args = parser.parse_args()
    native = Native(args.prior_cpu)
    if not args.skip_controls:
        controls = optional_controls(native)
        save("free_controls", {**controls, **native.checkpoint()})
        print("Fixed-intercept F5 and affine gauge oracles agree", flush=True)
    if args.control_only:
        return
    alphabet, rows, physical, _ = read_eye()
    free_census(native, alphabet, rows, physical, args.unrestricted, args.resume)


if __name__ == "__main__":
    main()
