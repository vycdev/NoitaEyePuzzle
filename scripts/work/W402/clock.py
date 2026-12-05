"""Finite within-row label clocks for the W402 literal seam."""

import json
import random
import sys
from collections import Counter, defaultdict
from functools import lru_cache
from time import perf_counter

from boundary import rename_tail, shape_name_groups, shuffle_rows
from native_charts import Window, all_windows
from screen import (DIAL, FIRST, OUT, SECOND, SHIFTS, agreement, all_sites, check, draw_chart, emit,
                    equality_pairs, pairwise, physical_sites, read_inputs, replay, replay_score, score, teach)

CLOCKS = ("continuous", "native-reset")


@lru_cache(maxsize=None)
def repeated_checks(text):
    seen = {}
    pairs = []
    for i, symbol in enumerate(text):
        if symbol in seen:
            pairs.append((i, seen[symbol]))
        else:
            seen[symbol] = i
    return tuple(pairs)


def required_steps(text, observed, clock):
    forced = None
    for a, b in repeated_checks(text):
        dt = (clock[a] - clock[b]) % 83
        dg = (observed[a] - observed[b]) % 83
        if dt == 0:
            if dg:
                return ()
            continue
        candidate = dg * pow(dt, -1, 83) % 83
        if forced is not None and candidate != forced:
            return ()
        forced = candidate
    return DIAL if forced is None else (forced,)


def normalize(observed, clock, step):
    return tuple((glyph - step * t) % 83 for glyph, t in zip(observed, clock))


def legal_steps(text, observed, clock):
    possible = required_steps(text, observed, clock)
    return tuple(step for step in possible if teach(text, normalize(observed, clock, step))[2] is None)


def brute_steps(text, observed, clock):
    equality = equality_pairs(text)
    return tuple(step for step in DIAL if equality_pairs(
        tuple((glyph + 83 * 82 - t * step) % 83 for glyph, t in zip(observed, clock))) == equality)


def raw_emit(base, clock, step, pulse=0):
    return tuple((glyph + step * t + pulse) % 83 for glyph, t in zip(base, clock))


def clocks_for(rows, lengths):
    continuous = [tuple(range(len(panel))) for panel in rows]
    local = [tuple(i for width in panel for i in range(width)) for panel in lengths]
    reference = []
    for panel in rows:
        start = 0
        offsets = []
        for i, group in enumerate(panel):
            if i == 0 or panel[i - 1] != group:
                start = i
            offsets.append(i - start)
        reference.append(tuple(offsets))
    assert local == reference
    return {"continuous": continuous, "native-reset": local}


def controls(windows, sites, clocks):
    rng = random.Random("W402:clock-plants:v1")
    tiny = Counter()
    for i in range(96):
        width = 4 + i % 9
        stencil = "".join(rng.choices("ABCDE", k=width))
        coords = tuple(rng.choices(range(1 + i % 7), k=width))
        if i % 3:
            known = rng.randrange(83)
            observed = raw_emit(emit(stencil, draw_chart(stencil, rng)), coords, known)
        else:
            observed = tuple(rng.choices(DIAL, k=width))
            known = None
        exact = legal_steps(stencil, observed, coords)
        assert exact == brute_steps(stencil, observed, coords)
        if known is not None:
            assert known in exact
        tiny["passed"] += 1
        tiny["no_step"] += not exact
        tiny["one_step"] += len(exact) == 1
        tiny["multiple_steps"] += len(exact) > 1

    records = []
    native = [win for win in windows if win in sites]
    other = [win for win in windows if win not in sites]
    for clock_name, clock in clocks.items():
        for pulse in SHIFTS:
            for i in range(12):
                locations = native if i % 2 else other
                window = locations[i * len(locations) // 12]
                ca, cb = window.take(clock)
                for attempt in range(10_000):
                    step = rng.randrange(1, 83)
                    chart = draw_chart(FIRST + SECOND, rng)
                    left = raw_emit(emit(FIRST, chart), ca, step)
                    right = raw_emit(emit(SECOND, chart), cb, step, pulse)
                    negative = raw_emit(emit(SECOND, draw_chart(SECOND, rng)), cb, step, pulse)
                    if any(a == b for leg in (left, right, negative) for a, b in pairwise(leg)):
                        continue
                    if window.gap == 0 and left[-1] in (right[0], negative[0]):
                        continue
                    break
                else:
                    raise RuntimeError("could not generate no-double clock plant")
                steps = legal_steps(FIRST, left, ca)
                assert steps == brute_steps(FIRST, left, ca) and steps == (step,)
                for kind, last in (("positive", right), ("crossed", negative)):
                    a, b = normalize(left, ca, step), normalize(last, cb, step)
                    result = check(FIRST, SECOND, a, b, pulse)
                    agreement(result, replay(FIRST, SECOND, a, b, pulse))
                    assert raw_emit(a, ca, step) == left and raw_emit(b, cb, step) == last
                    records.append({"clock": clock_name, "pulse": pulse, "case": kind, "step": step,
                                    "detected": result[-1], **window.record(), "native": window in sites,
                                    "attempts": attempt + 1})
    return tiny, records


def prepared(windows, clocks, carrier, reference=None):
    result = {name: [] for name in CLOCKS}
    for name in CLOCKS:
        clock = clocks[name]
        label_steps = {}
        for window in windows:
            left, right = window.take(carrier)
            ca, cb = window.take(clock)
            key = (window.panel, window.first)
            if key not in label_steps:
                allowed = required_steps(FIRST, left, ca)
                fitted = tuple(step for step in allowed if teach(FIRST, normalize(left, ca, step))[2] is None)
                if reference is not None:
                    from_csv, _ = window.take(reference)
                    assert fitted == brute_steps(FIRST, from_csv, ca)
                label_steps[key] = (len(allowed), fitted)
            count, fits = label_steps[key]
            result[name].append((window, count, fits, left, right, ca, cb))
    return result


def predictive(prepared_menu, native, registered, continuation, capture=False, reference=None):
    arms, hits = [], []
    for clock, trials in prepared_menu.items():
        for pulse in SHIFTS:
            detailed = {name: Counter() for name in ("all", "native", "registered")}
            calls, independent = [], []
            for window, still_allowed, strides, left, right, ca, cb in trials:
                scopes = ["all"]
                if window in native:
                    scopes.append("native")
                if window in registered:
                    scopes.append("registered")
                for scope in scopes:
                    tally = detailed[scope]
                    tally["sites"] += 1
                    tally["equation_surviving_sites"] += still_allowed > 0
                    tally["prefix_chart_sites"] += bool(strides)
                    tally["prefix_strides"] += len(strides)
                for stride in strides:
                    a, b = normalize(left, ca, stride), normalize(right, cb, stride)
                    result = check(FIRST, continuation, a, b, pulse)
                    csv_left, csv_right = (left, right) if reference is None else window.take(reference)
                    replayed = replay(FIRST, continuation, normalize(csv_left, ca, stride),
                                      normalize(csv_right, cb, stride), pulse)
                    agreement(result, replayed)
                    for scope in scopes:
                        detailed[scope]["local_close_after_taught_stride"] += result[1] is None
                        detailed[scope]["held_out_calls"] += result[-1]
                    if replayed[-1]:
                        independent.append(window)
                    if result[-1]:
                        calls.append(window)
                        assert raw_emit(a, ca, stride) == left and raw_emit(b, cb, stride) == right
                        if capture:
                            hits.append({"clock": clock, "pulse": pulse, "stride": stride,
                                         "read": [FIRST, continuation], **window.record()})
            # Different fitting strides on one site share every physical cell.
            assert score(calls) == replay_score(independent)
            arms.append({"clock": clock, "pulse": pulse, "score": score(calls), "statistics": detailed})
    return max(arm["score"] for arm in arms), arms, hits


def row_ceiling(windows, eye, reference, rows, clock, native, registered):
    """Independent chart and arbitrary literal stride per physical row pair."""
    totals = {scope: Counter() for scope in ("all", "native", "registered")}
    for window in windows:
        row_groups = defaultdict(lambda: [[], [], []])
        left_rows, right_rows = window.take(rows)
        left_ticks, right_ticks = window.take(clock)
        a, b = window.take(eye)
        c, d = window.take(reference)
        assert (a, b) == (c, d)
        for row, token, glyph, tick in zip(left_rows + right_rows, FIRST + SECOND, a + b, left_ticks + right_ticks):
            group = row_groups[row]
            group[0].append(token)
            group[1].append(glyph)
            group[2].append(tick)
        phases = []
        for tokens, glyphs, coords in row_groups.values():
            source = "".join(tokens)
            main = legal_steps(source, glyphs, coords)
            replayed = brute_steps(source, glyphs, coords)
            assert main == replayed
            phases.append(main)
        scopes = ["all"]
        if window in native:
            scopes.append("native")
        if window in registered:
            scopes.append("registered")
        for scope in scopes:
            totals[scope]["sites"] += 1
            totals[scope]["joint_local_feasible"] += all(phases)
    return totals


def main(start_utc):
    started = perf_counter()
    eye, reference, rows, lengths = read_inputs()
    positions = all_sites(rows, len(FIRST), len(SECOND))
    assert positions == physical_sites(lengths, len(FIRST), len(SECOND))
    native = {Window(site.panel, site.left_start, site.gap) for site in positions if site.left_start >= 2}
    registered = {Window(site.panel, site.left_start, site.gap) for site in positions if site.left_start >= 2 and site.join < 2}
    windows = all_windows(lengths)
    clocks = clocks_for(rows, lengths)
    tiny, plants = controls(windows, native, clocks)
    training = prepared(windows, clocks, eye, reference)
    observed, settings, hits = predictive(training, native, registered, SECOND, True, reference)
    ceiling = row_ceiling(windows, eye, reference, rows, clocks["native-reset"], native, registered)
    source_rng = random.Random("W402:clock-source:v1")
    carrier_rng = random.Random("W402:clock-carrier:v1")
    groupings = shape_name_groups(SECOND)
    source_null, carrier_null, rejected_carriers = [], [], 0
    for _ in range(399):
        tail = rename_tail(groupings, source_rng)
        statistic, _, _ = predictive(training, native, registered, tail, reference=reference)
        source_null.append(statistic)
        carrier, rejected = shuffle_rows(eye, lengths, carrier_rng)
        shuffled = prepared(windows, clocks, carrier)
        statistic, _, _ = predictive(shuffled, native, registered, SECOND)
        carrier_null.append(statistic)
        rejected_carriers += rejected
    qualified = []
    for clock in CLOCKS:
        for pulse in SHIFTS:
            actual = Counter(row["case"] for row in plants if row["clock"] == clock and row["pulse"] == pulse and row["detected"])
            qualified.append({"clock": clock, "pulse": pulse, "positive": actual["positive"], "crossed": actual["crossed"],
                              "qualified": actual["positive"] >= 11 and actual["crossed"] <= 1})
    payload = {"start_utc": start_utc, "runtime_seconds": perf_counter() - started,
               "settings_menu": len(windows) * len(DIAL) * len(CLOCKS) * len(SHIFTS),
               "tiny": tiny, "qualification": qualified, "plants": plants, "eye_arms": settings, "eye_calls": hits,
               "structural": ceiling, "eye_score": observed, "source_null_scores": source_null,
               "carrier_null_scores": carrier_null, "row_permutation_rejections": rejected_carriers,
               "source_inclusive_p": [1 + sum(value >= observed for value in source_null), 400],
               "carrier_inclusive_p": [1 + sum(value >= observed for value in carrier_null), 400]}
    (OUT / "clock.json").write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({key: payload[key] for key in ("runtime_seconds", "settings_menu", "qualification", "eye_arms",
                                                 "structural", "source_inclusive_p", "carrier_inclusive_p")}, indent=2))


if __name__ == "__main__":
    main(sys.argv[1])
