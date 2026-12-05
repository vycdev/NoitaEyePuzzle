"""Frozen single-boundary encodings of the printed maxim."""

import json
import random
import sys
from collections import Counter, defaultdict
from itertools import accumulate
from pathlib import Path
from time import perf_counter

from screen import (DIAL, FIRST, OUT, PANELS, SECOND, SHIFTS, agreement, all_sites, check, digest, draw_chart,
                    emit, fill, pairwise, physical_sites, predictions, read_inputs, replay, replay_score, score)

REPEAT_SECOND = 11
VARIANTS = {
    "repeat-marker": FIRST[:REPEAT_SECOND] + "~" + FIRST[REPEAT_SECOND + 1:],
    "space-token": FIRST[:REPEAT_SECOND] + "#" + FIRST[REPEAT_SECOND:],
    "collapsed-double": FIRST[:REPEAT_SECOND] + FIRST[REPEAT_SECOND + 1:],
}


def restore(variant, stencil):
    if variant == "repeat-marker":
        assert stencil[REPEAT_SECOND - 1:REPEAT_SECOND + 1] == "R~"
        return stencil.replace("~", "R")
    if variant == "space-token":
        assert stencil[REPEAT_SECOND - 1:REPEAT_SECOND + 2] == "R#R"
        return stencil.replace("#", "")
    return stencil[:REPEAT_SECOND] + "R" + stencil[REPEAT_SECOND:]


def doubled(cells):
    return any(a == b for a, b in pairwise(cells))


def make_legs(stencil, site, shift, rng, left=None, true_right=None, kind="positive"):
    for _ in range(10_000):
        if kind == "positive":
            chart = draw_chart(stencil + SECOND, rng)
            left = emit(stencil, chart)
            right = emit(SECOND, chart, shift)
        elif kind == "crossed":
            right = emit(SECOND, draw_chart(SECOND, rng), shift)
        else:
            alternate = set(DIAL) - set(left) - set(true_right) - {(value + shift) % 83 for value in left}
            fresh = rng.choice(sorted(alternate))
            right = tuple(fresh if source == "G" else value for source, value in zip(SECOND, true_right))
        if not doubled(left) and not doubled(right) and (site.gap or left[-1] != right[0]):
            return left, right
    raise RuntimeError(f"control conditioning cap for {kind}")


def fitted(stencil, left, right, shift, csv_left=None, csv_right=None, tail=SECOND):
    main_result = check(stencil, tail, left, right, shift)
    independent = replay(stencil, tail, left if csv_left is None else csv_left,
                         right if csv_right is None else csv_right, shift)
    agreement(main_result, independent)
    return main_result, independent


def report_control(kind, variant, shift, site, left, right, lengths, rng):
    packet = fill(sum(lengths[site.panel]), site, left, right, rng)
    assert not doubled(packet)
    report, independent = fitted(VARIANTS[variant], packet[site.left_start:site.left_stop],
                                 packet[site.right_start:site.right_stop], shift, left, right)
    return ({**site.record(), "variant": variant, "shift": shift, "control": kind,
             "call": report[-1], "left_fit": report[0] is None, "right_fit": report[1] is None,
             "correct": len(report[3])}, independent[-1])


def controls(menus, lengths):
    rng = random.Random("W402:boundary-plants:v1")
    paired, doubles = [], []
    for variant, stencil in VARIANTS.items():
        menu = menus[variant]
        for shift in SHIFTS:
            for i in range(12):
                options = [site for site in menu if site.gap == i % 4]
                site = options[(i // 4 + 3 * shift) % len(options)]
                left, positive = make_legs(stencil, site, shift, rng)
                for kind in ("positive", "crossed", "terminal-binding"):
                    right = positive if kind == "positive" else make_legs(
                        stencil, site, shift, rng, left, positive, kind)[1]
                    receipt, _ = report_control(kind, variant, shift, site, left, right, lengths, rng)
                    paired.append(receipt)

            by_panel = {}
            for site in menu:
                if site.gap == 0:
                    by_panel.setdefault(site.panel, site)
            first_zero_sites = list(by_panel.values())
            for i in range(8):
                a = first_zero_sites[i % len(first_zero_sites)]
                b = first_zero_sites[(i + 1) % len(first_zero_sites)]
                left, positive = make_legs(stencil, a, shift, rng)
                scores = {}
                for kind in ("positive", "terminal-binding"):
                    actual, independently = [], []
                    for site in (a, b):
                        right = positive if kind == "positive" else make_legs(
                            stencil, site, shift, rng, left, positive, kind)[1]
                        row, independent = report_control(kind, variant, shift, site, left, right, lengths, rng)
                        if row["call"]:
                            actual.append(site)
                        if independent:
                            independently.append(site)
                    scores[kind] = score(actual)
                    assert scores[kind] == replay_score(independently)
                doubles.append({"variant": variant, "shift": shift, "panels": [PANELS[a.panel], PANELS[b.panel]],
                                "score": scores})
    return paired, doubles


def shape_name_groups(tail):
    counts = Counter(tail)
    terminal = set(tail[-7:])
    groups = defaultdict(list)
    for token, count in sorted(counts.items()):
        if token not in terminal:
            groups[count].append(token)
    return tuple(groups.values())


def rename_tail(groups, rng):
    renaming = {old: new for group in groups for old, new in zip(group, rng.sample(group, len(group)))}
    return "".join(renaming.get(token, token) for token in SECOND)


def shuffle_rows(carrier, lengths, rng):
    result, rejected = [], 0
    for body, widths in zip(carrier, lengths):
        chunks = [body[start:stop] for start, stop in pairwise((0, *accumulate(widths)))]
        for _ in range(10_000):
            reordered = tuple(chunks[0][:2]) + tuple(rng.sample(chunks[0][2:], len(chunks[0]) - 2))
            for chunk in chunks[1:]:
                reordered += tuple(rng.sample(chunk, len(chunk)))
            if not doubled(reordered):
                break
            rejected += 1
        else:
            raise RuntimeError("matched row null conditioning cap")
        assert reordered[:2] == body[:2]
        assert all(Counter(reordered[start:stop]) == Counter(body[start:stop])
                   for start, stop in pairwise((0, *accumulate(widths))))
        result.append(reordered)
    return result, rejected


def evaluate(menus, carrier, csv_carrier, tail=SECOND, capture=False):
    result, detail = [], []
    for variant, menu in menus.items():
        stencil = VARIANTS[variant]
        for shift in SHIFTS:
            calls, verified = [], []
            local_left, local_right, first_two, after_66, whole = 0, 0, 0, 0, 0
            for site in menu:
                left, right = site.take(carrier)
                csv_left, csv_right = site.take(csv_carrier)
                trial, independent = fitted(stencil, left, right, shift, csv_left, csv_right, tail)
                local_left += trial[0] is None
                local_right += trial[1] is None
                first_two += site.join < 2
                after_66 += site.left_start >= 2
                whole += site.inside
                if trial[-1]:
                    calls.append(site)
                if independent[-1]:
                    verified.append(site)
                if capture:
                    detail.append({"variant": variant, "shift": shift, **site.record(),
                                   "left_conflict": trial[0], "right_conflict": trial[1],
                                   "transfer": len(trial[3]), "call": trial[-1]})
            statistic = score(calls)
            assert statistic == replay_score(verified)
            result.append({"variant": variant, "shift": shift, "total": len(menu), "first_two": first_two,
                           "whole": whole, "after_66": after_66, "left_fits": local_left,
                           "right_fits": local_right, "calls": len(calls), "score": statistic})
    return max(arm["score"] for arm in result), result, detail


def qualify(controls, pairs):
    result = []
    for variant in VARIANTS:
        for shift in SHIFTS:
            relevant = [row for row in controls if row["variant"] == variant and row["shift"] == shift]
            totals = {kind: sum(row["call"] for row in relevant if row["control"] == kind)
                      for kind in ("positive", "crossed", "terminal-binding")}
            two_site = [row["score"] for row in pairs if row["variant"] == variant and row["shift"] == shift]
            calibrated = (totals["positive"] >= 11 and totals["crossed"] <= 1 and totals["terminal-binding"] <= 1
                          and all(pair == {"positive": 2, "terminal-binding": 0} for pair in two_site))
            result.append({"variant": variant, "shift": shift, **totals, "two_site": len(two_site),
                           "calibrated": calibrated})
    return result


def main(start_utc):
    from math import factorial, prod

    started = perf_counter()
    primary, csv_carrier, tags, lengths = read_inputs()
    menus = {}
    for variant, stencil in VARIANTS.items():
        assert restore(variant, stencil) == FIRST
        assert predictions(SECOND, set(stencil)) == predictions(SECOND, set(FIRST))
        menus[variant] = all_sites(tags, len(stencil), len(SECOND))
        assert menus[variant] == physical_sites(lengths, len(stencil), len(SECOND))
    planted, paired = controls(menus, lengths)
    calibration = qualify(planted, paired)
    observed, eye, placements = evaluate(menus, primary, csv_carrier, capture=True)
    groups = shape_name_groups(SECOND)
    source_rng = random.Random("W402:boundary-source:v1")
    carrier_rng = random.Random("W402:boundary-carrier:v1")
    source_null, carrier_null, source_variants = [], [], set()
    rejections = 0
    for _ in range(399):
        shuffled_source = rename_tail(groups, source_rng)
        assert shuffled_source[-7:] == SECOND[-7:] and Counter(shuffled_source) == Counter(SECOND)
        source_variants.add(shuffled_source)
        statistic, _, _ = evaluate(menus, primary, csv_carrier, shuffled_source)
        source_null.append(statistic)
        carrier, rejected = shuffle_rows(primary, lengths, carrier_rng)
        statistic, _, _ = evaluate(menus, carrier, carrier)
        carrier_null.append(statistic)
        rejections += rejected
    payload = {"start_utc": start_utc, "runtime_seconds": perf_counter() - started,
               "screen_sha256": digest(Path(__file__).with_name("screen.py")), "variants": VARIANTS,
               "menu_size": sum(len(menu) * len(SHIFTS) for menu in menus.values()),
               "calibration": calibration, "planted": planted, "two_site_controls": paired,
               "eye_score": observed, "eyes": eye, "placements": placements,
               "source_groups": groups, "exact_source_support": prod(factorial(len(group)) for group in groups),
               "sampled_distinct_source": len(source_variants), "row_null_rejections": rejections,
               "source_null_scores": source_null, "carrier_null_scores": carrier_null,
               "source_inclusive_p": [1 + sum(value >= observed for value in source_null), 400],
               "carrier_inclusive_p": [1 + sum(value >= observed for value in carrier_null), 400]}
    (OUT / "boundary.json").write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({key: payload[key] for key in ("runtime_seconds", "menu_size", "calibration", "eyes",
                     "exact_source_support", "row_null_rejections", "source_inclusive_p", "carrier_inclusive_p")},
                     indent=2))


if __name__ == "__main__":
    main(sys.argv[1])
