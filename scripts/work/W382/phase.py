"""Exhaust the informative periodic-chart settings for the literal clauses."""

import argparse
import json
import random
from collections import Counter
from dataclasses import asdict, dataclass
from string import ascii_uppercase
from time import perf_counter

from alternatives import all_sites
from replay import first_occurrences
from run import ORDER, insert, load_inputs, plant_plans, setup, write_receipt
from screen import (EMPTY_SCORE, FIRST, MIN_FORECASTS, SECOND, Trial, Window, evaluate,
                    register, rename_clauses, shuffle_clauses)

HIST = ((0, "cells"), (2, "cells"), (2, "letters"))
PERIODS = range(2, 50)
REPLICATES = 199
SEEDS = (382221461, 382221462, 382221463)


@dataclass(frozen=True)
class Clock:
    gap: int
    counts: str
    period: int

    def held_tick(self, first_width):
        return first_width + self.gap * (self.counts == "cells")


def tagged(sequence, period, start_tick=0):
    return tuple((value, (start_tick + i) % period) for i, value in enumerate(sequence))


def exposure(first, second):
    output = {}
    for gap, counts in HIST:
        for period in PERIODS:
            clock = Clock(gap, counts, period)
            held_tick = clock.held_tick(len(first))
            train = set(tagged(first, period))
            via_tags = tuple(j for j, pair in enumerate(tagged(second, period, held_tick)) if pair in train)
            via_distance = tuple(j for j, c in enumerate(second)
                                 if any(c == a and (j + held_tick - i) % period == 0
                                        for i, a in enumerate(first)))
            assert via_tags == via_distance
            output[clock] = via_tags
    return output


def period_replay(first, second, clock, window, csv_bodies, heads):
    carrier = csv_bodies[window.site.panel]
    start = window.site.start
    end_first = start + len(first)
    start_second = end_first + clock.gap
    full = carrier[start:start_second + len(second)]
    offsets = (*range(len(first)), *range(len(first) + clock.gap, len(full)))
    assert len(offsets) == len(first) + len(second)
    text = first + second
    glyphs = tuple(full[offset] for offset in offsets)
    phase = tuple((index if clock.counts == "letters" else offset) % clock.period
                  for index, offset in enumerate(offsets))
    assert (glyphs[:len(first)], full[len(first):len(first) + clock.gap], glyphs[len(first):]) == (
        window.first, window.skipped, window.second)
    source_first = first_occurrences(zip(phase, text))
    cipher_first = first_occurrences(zip(phase, glyphs))
    n = len(text)
    clash = ()
    for i, (a, b) in enumerate(zip(source_first, cipher_first)):
        if a != b:
            n = i
            clash = (a, i, "forward") if a < i else (b, i, "inverse")
            break
    bindings = tuple((i, (text[i], phase[i]), (glyphs[i], phase[i]))
                     for i in range(n) if source_first[i] == i)
    assert tuple(glyphs[source_first[i]] for i in range(n)) == glyphs[:n]
    assert "".join(text[cipher_first[i]] for i in range(n)) == text[:n]
    if n < len(first):
        return Trial(clash, bindings, (), (), (0, 0, n))
    forecasts = tuple((i - len(first), (text[i], phase[i]), (glyphs[source_first[i]], phase[i]),
                       (glyphs[i], phase[i]))
                      for i in range(len(first), len(text)) if source_first[i] < len(first))
    correct = sum(expected == actual for _, _, expected, actual in forecasts)
    if clash:
        return Trial(clash, bindings, forecasts, (), (1, correct, n))

    exact_replay = tuple(glyphs[source_first[i]] for i in range(len(text)))
    with_gap = exact_replay[:len(first)] + full[len(first):len(first) + clock.gap] + exact_replay[len(first):]
    assert with_gap == full
    checks = []
    for site, typed in heads.items():
        if site.panel == window.site.panel or site.start_class != window.site.start_class:
            continue
        decoded_glyphs = csv_bodies[site.panel][site.start:site.start + len(first)]
        assert tuple(glyph for glyph, _ in typed) == decoded_glyphs
        mismatch = ()
        if decoded_glyphs != exact_replay[:len(first)]:
            i = next(i for i, (a, b) in enumerate(zip(exact_replay, decoded_glyphs)) if a != b)
            mismatch = (i, (exact_replay[i], phase[i]), (decoded_glyphs[i], phase[i]))
        checks.append((site, mismatch))
    stage = 3 if correct >= MIN_FORECASTS and any(not difference for _, difference in checks) else 2
    return Trial((), bindings, forecasts, tuple(checks), (stage, correct, len(text)))


def prepared(clock, active, heads, first_width):
    period = clock.period
    typed_heads = {site: tagged(glyphs, period) for site, glyphs in heads.items()}
    start_tick = clock.held_tick(first_width)
    pairs = [(window, Window(window.site, window.gap, tagged(window.first, period), window.skipped,
                             tagged(window.second, period, start_tick)))
             for window in active if window.gap == clock.gap]
    return pairs, typed_heads


def clock_menu(first, second, clock, active, csv_bodies, keep=False):
    pairs, typed_heads = active
    first_tags = tagged(first, clock.period)
    second_tags = tagged(second, clock.period, clock.held_tick(len(first)))
    stages, clashes = [0] * 4, Counter()
    max_support = max_prefix = 0
    best = EMPTY_SCORE
    exact = []
    for window, typed in pairs:
        probe = evaluate(first_tags, second_tags, typed, typed_heads)
        checked = period_replay(first, second, clock, window, csv_bodies, typed_heads)
        assert probe == checked, (clock, window, probe, checked)
        stages[probe.score[0]] += 1
        best = max(best, probe.score)
        if keep:
            max_prefix = max(max_prefix, probe.score[2])
            max_support = max(max_support, probe.score[1])
            if probe.clash:
                clashes[probe.clash] += 1
            else:
                exact.append({
                    "site": asdict(window.site), "gap": clock.gap, "gap_glyphs": window.skipped,
                    "score": probe.score, "forecasts": probe.forecasts, "bindings": probe.bindings,
                    "confirmations": [asdict(site) for site, diff in probe.confirmations if not diff],
                })
    return {"score": best, "stages": stages, "prefix_max": max_prefix,
            "correct_forecasts_max": max_support, "first_clashes": sorted(clashes.items()),
            "fits": exact}


def all_clocks(first, second, active, heads, csv_bodies, cache, keep=False):
    supported = {clock: indices for clock, indices in exposure(first, second).items()
                 if len(indices) >= MIN_FORECASTS}
    out = []
    for clock, indices in supported.items():
        if clock not in cache:
            cache[clock] = prepared(clock, active, heads, len(first))
        data = clock_menu(first, second, clock, cache[clock], csv_bodies, keep)
        out.append({"clock": asdict(clock), "trained_positions": indices, **data})
    return max((setting["score"] for setting in out), default=EMPTY_SCORE), out


def control(fit_kind, site, copy, clock, registered, rng):
    chart = [dict(zip(ascii_uppercase, rng.sample([g for g in range(83) if g != 66], 26)))
             for _ in range(clock.period)]
    inverse = [{v: k for k, v in phase.items()} for phase in chart]
    train_tags = tagged(FIRST, clock.period)
    held_tags = tagged(SECOND, clock.period, clock.held_tick(len(FIRST)))
    a = tuple(chart[i][letter] for letter, i in train_tags)
    b = tuple(chart[i][letter] for letter, i in held_tags)
    assert "".join(inverse[i][g] for g, (_, i) in zip(a + b, train_tags + held_tags)) == FIRST + SECOND
    filler = {panel: (66,) + tuple(rng.choices(range(83), k=139)) for panel in ORDER}
    packet = insert(filler, site.panel, site.start, a)
    packet = insert(packet, copy.panel, copy.start, a)
    start_b = site.start + len(a) + clock.gap
    packet = insert(packet, site.panel, start_b, b)
    offers = [i for i, tag in enumerate(held_tags) if tag in train_tags]
    if fit_kind == "mutant":
        phase = held_tags[offers[0]][1]
        fresh = min(set(range(83)) - set(inverse[phase]))
        packet = insert(packet, site.panel, start_b + offers[0], (fresh,))
    heads, active, _ = setup(packet, registered, FIRST, SECOND)
    pairs, typed_heads = prepared(clock, active, heads, len(FIRST))
    window, typed = next((w, t) for w, t in pairs if w.site == site)
    trial = evaluate(train_tags, held_tags, typed, typed_heads)
    assert trial == period_replay(FIRST, SECOND, clock, window, packet, typed_heads)
    assert [row[0] for row in trial.forecasts] == offers
    assert window.skipped == filler[site.panel][site.start + len(a):start_b]
    if fit_kind == "positive":
        assert trial.score == (3, len(offers), len(FIRST + SECOND))
        assert dict(trial.confirmations)[copy] == ()
    else:
        assert trial.score == (1, len(offers) - 1, len(FIRST) + offers[0])
    return trial.score, trial.clash


def plants(registered, atlas):
    rng = random.Random(SEEDS[2])
    plans = tuple(plant_plans(registered, atlas))
    by_gap = {gap: iter([(site, copy) for site, copy, width in plans if width == gap]) for gap in (0, 2)}
    out = []
    for clock, offered in exposure(FIRST, SECOND).items():
        if len(offered) < MIN_FORECASTS:
            continue
        for _ in range(2):
            site, copy = next(by_gap[clock.gap])
            # Use the same supplied chart and packet before changing the held glyph.
            state = rng.getstate()
            positive = control("positive", site, copy, clock, registered, rng)
            rng.setstate(state)
            mutant = control("mutant", site, copy, clock, registered, rng)
            out.append({"clock": asdict(clock), "primary": asdict(site), "copy": asdict(copy),
                        "positive": positive, "mutant": mutant})
    return out


def phase_null(transform, seed, active, heads, csv_bodies, observed, cache):
    rng = random.Random(seed)
    maxima, settings_counts = Counter(), Counter()
    counts = [0] * 4
    for _ in range(REPLICATES):
        a, b = transform(rng, FIRST, SECOND)
        for new, old in zip((a, b), (FIRST, SECOND)):
            if transform is rename_clauses:
                assert first_occurrences(new) == first_occurrences(old)
            else:
                assert Counter(new) == Counter(old)
        score, settings = all_clocks(a, b, active, heads, csv_bodies, cache)
        maxima[score] += 1
        settings_counts[len(settings)] += 1
        for setting in settings:
            for stage, count in enumerate(setting["stages"]):
                counts[stage] += count
    return {"seed": seed, "draws": REPLICATES, "whole_menu_maxima": sorted(maxima.items()),
            "settings_per_draw": sorted(settings_counts.items()), "stage_totals": counts,
            "tail": [1 + sum(n for s, n in maxima.items() if s >= observed), 1 + REPLICATES]}


def main(started_utc):
    start = perf_counter()
    hashes = {}
    atlas, physical, csv_bodies, _ = load_inputs(hashes)
    registered = register(ORDER, atlas)
    controls = plants(registered, atlas)
    sites = all_sites(physical, registered)
    heads, active, _ = setup(physical, sites, FIRST, SECOND, csv_bodies)
    cache = {}
    score, settings = all_clocks(FIRST, SECOND, active, heads, csv_bodies, cache, keep=True)
    nulls = {kind: phase_null(transform, seed, active, heads, csv_bodies, score, cache)
             for kind, transform, seed in zip(("identity", "positions"), (rename_clauses, shuffle_clauses), SEEDS)}
    data = {"started_utc": started_utc, "sha256": hashes, "score": score, "settings": settings,
            "exposure": [{"clock": asdict(clock), "indices": indices}
                         for clock, indices in exposure(FIRST, SECOND).items()],
            "controls": controls, "plant_seed": SEEDS[2], "nulls": nulls, "seconds": perf_counter() - start}
    write_receipt("phase.json", data)
    print(json.dumps({key: value for key, value in data.items() if key not in {"controls", "exposure", "settings"}}
                     | {"settings": [{k: v for k, v in s.items() if k != "first_clashes"} for s in settings]}))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--started-utc", required=True, help="Record of date -u at launch")
    main(parser.parse_args().started_utc)
