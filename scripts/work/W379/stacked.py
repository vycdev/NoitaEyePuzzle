"""Check the alternative layout with the second formula on the next row pair."""

from argparse import ArgumentParser
from collections import Counter
import hashlib
import json
from itertools import product
from random import Random
from time import perf_counter, process_time

from core import (INVOCATION, LENGTHS, NOTE, OUT, PANELS, QUOTE, Site, cells, equality_clash,
                  evaluate, eye_records, fit, load, placements, replay_evaluate, replay_site,
                  score, site)
from repeat import TREATMENTS, clock_shuffle, no_doubles, quote_shuffle, render, runs


def csv_geometry(raw):
    schedules = []
    for panel in raw:
        areas = {}
        for raw_index, cell in enumerate(panel):
            row = areas.setdefault(cell.row_pair, [])
            row.append((raw_index - 1, 3 + 9*len(row)))
        schedules.append({key: tuple((i, x) for i, x in row if i >= 0)
                          for key, row in areas.items()})
    return tuple(schedules)


def physical_geometry(raw, coordinates):
    schedules = []
    for panel, positions in zip(raw, coordinates):
        rows = {}
        for i, (cell, triangle) in enumerate(zip(panel[1:], positions[1:])):
            assert len({physical_row // 2 for physical_row, _ in triangle}) == 1
            pair = triangle[0][0] // 2
            assert pair == cell.row_pair
            center = sum(2*column + physical_row % 2 for physical_row, column in triangle)
            rows.setdefault(pair, []).append((i, center))
        schedules.append({key: tuple(row) for key, row in rows.items()})
    return tuple(schedules)


def bracket_menu(schedules, starts, head_length, quote_length, replay=False, split=3):
    candidates, rejected, off_bracket = {}, {}, {}
    for panel, panel_starts in enumerate(starts):
        row_map = schedules[panel]
        by_index = {i: (row, x) for row, sequence in row_map.items() for i, x in sequence}
        for start in panel_starts:
            key = (panel, start)
            first_row = by_index[start][0]
            if any(by_index[i][0] != first_row for i in range(start, start + head_length)):
                rejected[key] = {"reason": "invocation crosses row pair"}
                continue
            next_row = row_map.get(first_row + 1, ())
            pitch = by_index[start + split - 1][1] + by_index[start + split][1]
            if replay:
                chosen = [
                    i for i, x in next_row
                    if not any(min(2*x, pitch) < 2*y < max(2*x, pitch)
                               or (2*y == pitch and 2*x != pitch) for _, y in next_row)
                    and (2*x == pitch or min(2*y for _, y in next_row) <= pitch <=
                         max(2*y for _, y in next_row))
                ]
            else:
                below = [i for i, x in next_row if 2*x <= pitch]
                above = [i for i, x in next_row if 2*x >= pitch]
                chosen = sorted(set((below[-1], above[0]))) if below and above else []
            legal = {i for i, _ in next_row[:max(0, len(next_row) - quote_length + 1)]}
            candidates[key] = tuple(i for i in chosen if i in legal)
            rejected[key] = {"pitch_twice": pitch, "no_bracket": not chosen,
                             "too_short": [i for i in chosen if i not in legal],
                             "below_row": first_row + 1}
            off_bracket[key] = tuple(sorted(legal - set(chosen)))
    return candidates, rejected, off_bracket


def stacked(bodies, panel, start, quote_start, invocation, quote, replay=False, split=3):
    constructor = replay_site if replay else site
    head = constructor(bodies, panel, start, invocation, "", "plain", split)
    lower = (tuple(type(head.left[0])(panel, i + quote_start, token, glyph)
                   for i, (token, glyph) in enumerate(
                       zip(quote, bodies[panel][quote_start:quote_start + len(quote)])))
             if replay else cells(bodies, panel, range(quote_start, quote_start + len(quote)), quote))
    return Site(head.left, lower, head.right)


def screen(bodies, replay, starts, invocation, quote, choices):
    local, outcomes = {}, {}
    plain = {}
    companion = {}
    for p, panel_starts in enumerate(starts):
        for a in panel_starts:
            regular = site(bodies, p, a, invocation, "", "plain")
            other = replay_site(replay, p, a, invocation, "", "plain")
            assert regular == other
            plain[p, a] = regular, other
            local[p, a, "plain"] = fit(regular.tape())[0]
            assert local[p, a, "plain"] == equality_clash(other.tape())
            for b in choices.get((p, a), ()):
                regular = stacked(bodies, p, a, b, invocation, quote)
                other = stacked(replay, p, a, b, invocation, quote, replay=True)
                assert regular == other
                companion[p, a, b] = regular, other
                key = (p, a, f"stacked@{b}")
                local[key] = fit(regular.tape())[0]
                assert local[key] == equality_clash(other.tape())
    for p, a, q, b in placements(starts):
        first, reread_first = plain[p, a]
        for c in choices.get((q, b), ()):
            second, reread_second = companion[q, b, c]
            outcome = evaluate(first, second)
            assert outcome == replay_evaluate(reread_first, reread_second)
            outcomes[f"stacked@{c}", p, a, q, b] = outcome
    return local, outcomes


def control(rng, trial, off, starts, choices, invocation, quote):
    p, a, q, b, c = trial
    alphabet = sorted(set(invocation + quote))
    chart = dict(zip(alphabet, rng.sample(range(83), len(alphabet))))
    filler = sorted(set(range(83)) - set(chart.values()))
    background = []
    for length in LENGTHS:
        row = []
        for _ in range(length):
            row.append(rng.choice([g for g in filler if not row or g != row[-1]]))
        background.append(row)
    results = {}
    for name, lower_start in (("positive", c), ("off_bracket", off), ("forecast_foil", c)):
        variant = [row[:] for row in background]
        plain = site(variant, p, a, invocation, "", "plain")
        other = stacked(variant, q, b, lower_start, invocation, quote)
        assigned = plain.tape() + other.tape()
        for cell in assigned:
            variant[cell.panel][cell.index] = chart[cell.letter]
        if name == "forecast_foil":
            first = next(cell for cell in other.right if cell.letter in invocation[:3] + quote)
            variant[q][first.index] = filler[0]
        assert all(map(no_doubles, variant))
        _, outcomes = screen(variant, variant, starts, invocation, quote, choices)
        key = (f"stacked@{c}", p, a, q, b)
        selected = outcomes[key]
        assert selected.qualifies == (name == "positive")
        assert score(outcomes) == (name == "positive")
        if name == "off_bracket":
            target = stacked(variant, q, b, off, invocation, quote, replay=True)
            plain = replay_site(variant, p, a, invocation, "", "plain")
            assert replay_evaluate(plain, target).qualifies
        elif name == "forecast_foil":
            assert selected.training_clash is None and selected.full_clash is not None
            assert sum(guess.training.glyph != guess.target.glyph for guess in selected.forecasts) == 1
        results[name] = score(outcomes)
    return results


def statistics(local, outcomes):
    return [score(outcomes), sum(result.exact for result in outcomes.values()),
            sum(result.training_clash is None for result in outcomes.values()),
            sum(key[2] == "plain" and clash is None for key, clash in local.items()),
            sum(key[2] != "plain" and clash is None for key, clash in local.items())]


def execute(started_utc):
    begin, cpu = perf_counter(), process_time()
    freeze_digest = hashlib.sha256(NOTE.read_bytes()).hexdigest()
    raw, coordinates, bodies, replay, starts, replay_starts = load()
    geometry = csv_geometry(raw)
    physical = physical_geometry(raw, coordinates)
    assert geometry == physical
    formulas = {t: (render(runs(INVOCATION), t), render(runs(QUOTE), t)) for t in TREATMENTS}
    choices, eyes, designs, controls = {}, {}, {}, {}
    score_eye = 0
    last = 0
    for index, treatment in enumerate(TREATMENTS):
        invocation, quote = formulas[treatment]
        choices[treatment], rejected, off = bracket_menu(geometry, starts, len(invocation), len(quote))
        assert (choices[treatment], rejected, off) == bracket_menu(
            physical, replay_starts, len(invocation), len(quote), replay=True
        )
        legal = choices[treatment]
        last = max(last, max(i for indices in legal.values() for i in indices) + len(quote) - 1)
        local, outcomes = screen(bodies, replay, starts, invocation, quote, legal)
        eyes[treatment] = {"tested": len(outcomes), "stats": statistics(local, outcomes),
                           "records": eye_records(local, outcomes, coordinates)}
        score_eye += score(outcomes)
        designs[treatment] = [
            {"panel": PANELS[q], "upper_start": b, "lower_starts": legal.get((q, b), ()),
             "off_bracket": off.get((q, b), ()), **details}
            for (q, b), details in rejected.items()
        ]
        proposals = [(p, a, q, b, c) for p, a, q, b in placements(starts) if off.get((q, b))
                     for c in legal.get((q, b), ())]
        cases = []
        for rep in range(16):
            seed = 3792271500 + 100*index + rep
            rng = Random(seed)
            proposal = rng.choice(proposals)
            outside = rng.choice(off[proposal[2:4]])
            answers = control(rng, proposal, outside, starts, legal, invocation, quote)
            cases.append({"seed": seed, "trial": proposal, "off_bracket": outside,
                          "counts": answers})
        controls[treatment] = cases

    nulls = {"quote": [], "clock": []}
    attempts = {"quote": [], "clock": []}
    for rep in range(999):
        shuffled, count = quote_shuffle(3792271800 + rep)
        attempts["quote"].append(count)
        shifted, count = clock_shuffle(bodies, 3792272900 + rep, last)
        attempts["clock"].append(count)
        for label, inputs, data, replay_data in (
            ("quote", shuffled, bodies, replay), ("clock", formulas, shifted, shifted)
        ):
            nulls[label].append([statistics(*screen(data, replay_data, starts, *inputs[t], choices[t]))
                                 for t in TREATMENTS])
    def tail(draws):
        return [1 + sum(sum(row[0] for row in draw) >= score_eye for draw in draws), len(draws) + 1]

    payload = {
        "started_utc": started_utc, "note_at_run_sha256": freeze_digest,
        "clock_last": last, "designs": designs, "eyes": eyes, "controls": controls,
        "stat_fields": ["qualified", "full_fit", "training_fit", "plain_local", "stacked_local"],
        "eye_score": score_eye, "nulls": nulls, "tails": {k: tail(d) for k, d in nulls.items()},
        "max_attempts": {k: max(a) for k, a in attempts.items()},
        "wall_seconds": perf_counter() - begin, "cpu_seconds": process_time() - cpu,
    }
    (OUT / "stacked.json").write_text(json.dumps(payload, separators=(",", ":")) + "\n",
                                   encoding="utf-8")
    print("Eye summaries", {k: (v["tested"], v["stats"]) for k, v in eyes.items()}, flush=True)
    for label, packets in nulls.items():
        support = Counter(tuple(sum(row[i] for row in packet) for i in range(5))
                          for packet in packets)
        print(label, "tail", tail(packets), "total stat vectors", dict(support), flush=True)
    print("Wall seconds", payload["wall_seconds"], flush=True)


if __name__ == "__main__":
    parser = ArgumentParser()
    parser.add_argument("--started-utc", required=True)
    execute(parser.parse_args().started_utc)
