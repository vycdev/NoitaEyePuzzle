"""Check exactly the same formulas under a glyph-to-one-letter decoder."""

from argparse import ArgumentParser
from collections import Counter, defaultdict
import hashlib
import json
from random import Random
from time import perf_counter, process_time

from core import (ARMS, INVOCATION, LENGTHS, NOTE, OUT, PANELS, QUOTE, Forecast, Result,
                  eye_records, load, placements, replay_site, score, site)
from repeat import clock_shuffle
from run import shuffled
from stacked import bracket_menu, csv_geometry, physical_geometry, stacked

LAYOUTS = ARMS + ("stacked",)


def fit_decoder(equations):
    chart = {}
    for cell in equations:
        first = chart.setdefault(cell.glyph, cell)
        if first.letter != cell.letter:
            return (first, cell), None
    return None, chart


def incidence(equations):
    positions = defaultdict(list)
    for i, cell in enumerate(equations):
        positions[cell.glyph].append(i)
    for later, cell in enumerate(equations):
        earlier = positions[cell.glyph][0]
        if cell.letter != equations[earlier].letter:
            return equations[earlier], cell
    return None


def predict(plain, companion):
    training = plain.left + companion.left + companion.quote
    held = plain.right + companion.right
    training_clash, chart = fit_decoder(training)
    if training_clash:
        return Result(training_clash, (), None, False, 0)
    forecasts = tuple(Forecast(chart[cell.glyph], cell) for cell in held if cell.glyph in chart)
    named = {
        guess.target.letter for guess in forecasts if guess.target.panel == companion.right[0].panel
        and guess.target.letter == guess.training.letter
    }
    full_clash, full_chart = fit_decoder(training + held)
    if full_chart is not None:
        aliases = defaultdict(list)
        for label, witness in sorted(full_chart.items()):
            aliases[witness.letter].append(label)
        for span in (plain.tape(), companion.tape()):
            choices = tuple(aliases[cell.letter].index(cell.glyph) for cell in span)
            recovered = tuple(aliases[cell.letter][i] for cell, i in zip(span, choices))
            assert recovered == tuple(cell.glyph for cell in span)
    return Result(None, forecasts, full_clash, full_chart is not None, len(named))


def replay(plain, companion):
    source = plain.left + companion.left + companion.quote
    collision = incidence(source)
    if collision:
        return Result(collision, (), None, False, 0)
    forecasts, names = [], set()
    for part in (plain.right, companion.right):
        for cell in part:
            origins = [origin for origin in source if origin.glyph == cell.glyph]
            if origins:
                forecasts.append(Forecast(origins[0], cell))
                if part is companion.right and origins[0].letter == cell.letter:
                    names.add(cell.letter)
    combined = source + plain.right + companion.right
    full = incidence(combined)
    if full is None:
        labels_by_letter = {
            letter: sorted({cell.glyph for cell in combined if cell.letter == letter})
            for letter in set(cell.letter for cell in combined)
        }
        for span in (plain.tape(), companion.tape()):
            slots = [labels_by_letter[cell.letter].index(cell.glyph) for cell in span]
            assert [labels_by_letter[cell.letter][i] for i, cell in zip(slots, span)] == [
                cell.glyph for cell in span]
    return Result(None, tuple(forecasts), full, full is None, len(names))


def make_span(bodies, panel, start, code, invocation, quote, physical=False, split=3):
    if code.startswith("stacked@"):
        lower = int(code.split("@")[1])
        return stacked(bodies, panel, start, lower, invocation, quote, replay=physical, split=split)
    make = replay_site if physical else site
    return make(bodies, panel, start, invocation, "" if code == "plain" else quote, code, split)


def build_trials(starts, choices):
    by_layout = {layout: [] for layout in LAYOUTS}
    for p, a, q, b in placements(starts):
        for arm in ARMS:
            by_layout[arm].append((arm, p, a, q, b))
        for c in choices.get((q, b), ()):
            by_layout["stacked"].append((f"stacked@{c}", p, a, q, b))
    return by_layout


def screen(bodies, physical, trials, invocation, quote):
    candidates = {(p, a, "plain") for _, p, a, _, _ in trials}
    candidates.update((q, b, arm) for arm, _, _, q, b in trials)
    local, sites = {}, {}
    for p, a, arm in sorted(candidates):
        span = make_span(bodies, p, a, arm, invocation, quote)
        reread = make_span(physical, p, a, arm, invocation, quote, physical=True)
        assert span == reread
        sites[p, a, arm] = span, reread
        local[p, a, arm] = fit_decoder(span.tape())[0]
        assert local[p, a, arm] == incidence(reread.tape())
    outcomes = {}
    for key in trials:
        arm, p, a, q, b = key
        regular, physical_plain = sites[p, a, "plain"]
        companion, physical_companion = sites[q, b, arm]
        answer = predict(regular, companion)
        assert answer == replay(physical_plain, physical_companion)
        outcomes[key] = answer
    return local, outcomes


def stats(local, outcomes, arm):
    group = [r for key, r in outcomes.items() if key[0].split("@")[0] == arm]
    return [
        sum(r.qualifies for r in group), sum(r.exact for r in group),
        sum(r.training_clash is None for r in group),
        sum(key[2].split("@")[0] == arm and clash is None for key, clash in local.items()),
    ]


def controls(by_layout, trials):
    details = {}
    for index, (arm, settings) in enumerate(by_layout.items()):
        records = []
        for rep in range(16):
            seed = 3792274100 + 100*index + rep
            rng = Random(seed)
            chosen = rng.choice(settings)
            spec, p, a, q, b = chosen
            letters = sorted(set(INVOCATION + QUOTE))
            labels = rng.sample(range(83), len(letters) + 4)
            default = dict(zip(letters, labels))
            alternatives = dict(zip("LY", labels[-4:-2]))
            filler = sorted(set(range(83)) - set(labels))
            bodies = []
            for length in LENGTHS:
                row = []
                for _ in range(length):
                    row.append(rng.choice([x for x in filler if not row or x != row[-1]]))
                bodies.append(row)
            target = make_span(bodies, q, b, spec, INVOCATION, QUOTE)
            for span in (site(bodies, p, a, INVOCATION, "", "plain"), target):
                previous = None
                for cell in span.tape():
                    second_in_run = (previous is not None and previous.letter == cell.letter
                                     and previous.index + 1 == cell.index)
                    bodies[cell.panel][cell.index] = (
                        alternatives[cell.letter] if second_in_run else default[cell.letter]
                    )
                    previous = cell
            null_alias, null_merge = [row[:] for row in bodies], [row[:] for row in bodies]
            for label, cell in zip(labels[-2:], (c for c in target.right if c.letter == "L")):
                null_alias[q][cell.index] = label
            null_no_double = [row[:] for row in bodies]
            null_merge[q][target.right[-1].index] = default["A"]
            null_no_double[q][target.right[-1].index] = default["B"]
            result = {"seed": seed, "selected": [spec, PANELS[p], a, PANELS[q], b]}
            for variant, packet in (("positive", bodies), ("new_alias", null_alias),
                                    ("glyph_merge", null_merge),
                                    ("glyph_merge_no_double", null_no_double)):
                doubles = [(panel, i + 1) for panel, row in enumerate(packet)
                           for i, (x, y) in enumerate(zip(row, row[1:])) if x == y]
                expected = []
                if variant == "glyph_merge":
                    last_held = target.right[-1].index
                    expected.append((q, last_held))
                    if spec == "juxtaposition":
                        expected.append((q, last_held + 1))
                assert doubles == expected
                _, outcomes = screen(packet, packet, trials, INVOCATION, QUOTE)
                target_result = outcomes[chosen]
                if variant == "new_alias":
                    assert target_result.exact and target_result.named == 3
                elif variant.startswith("glyph_merge"):
                    assert target_result.training_clash is None and not target_result.exact
                    assert sum(g.training.letter != g.target.letter
                               for g in target_result.forecasts) == 1
                else:
                    assert target_result.qualifies and target_result.named == 4
                result[variant] = [
                    [key[0], PANELS[key[1]], key[2], PANELS[key[3]], key[4]]
                    for key, candidate in outcomes.items() if candidate.qualifies
                ]
            records.append(result)
        details[arm] = records
    return details


def execute(started_utc):
    begin, cpu = perf_counter(), process_time()
    freeze_digest = hashlib.sha256(NOTE.read_bytes()).hexdigest()
    raw, coordinates, bodies, physical, starts, replay_starts = load()
    arguments = len(INVOCATION), len(QUOTE)
    geometry, layouts = csv_geometry(raw), physical_geometry(raw, coordinates)
    assert geometry == layouts
    choices, _, _ = bracket_menu(geometry, starts, *arguments)
    assert choices == bracket_menu(layouts, replay_starts, *arguments, replay=True)[0]
    by_layout = build_trials(starts, choices)
    trials = sum(by_layout.values(), [])
    control_data = controls(by_layout, trials)
    local, outcomes = screen(bodies, physical, trials, INVOCATION, QUOTE)
    eye = score(outcomes)
    last = max(max(s) for s in starts) + len(INVOCATION) + len(QUOTE) - 1
    last = max(last, max(i for indices in choices.values() for i in indices) + len(QUOTE) - 1)
    nulls = {"quote": [], "clock": []}
    max_clock_proposals = 0
    for i in range(999):
        invocation, quote = shuffled(INVOCATION, QUOTE, 3792274500 + i)
        shifted, proposals = clock_shuffle(bodies, 3792275600 + i, last)
        max_clock_proposals = max(max_clock_proposals, proposals)
        for label, candidate, reread, a, b in (
            ("quote", bodies, physical, invocation, quote), ("clock", shifted, shifted, INVOCATION, QUOTE)
        ):
            results = screen(candidate, reread, trials, a, b)
            nulls[label].append([stats(*results, arm) for arm in LAYOUTS])

    def tail(draws):
        return [1 + sum(sum(row[0] for row in draw) >= eye for draw in draws), len(draws) + 1]

    payload = {
        "started_utc": started_utc, "note_at_run_sha256": freeze_digest,
        "clock_last": last, "max_clock_proposals": max_clock_proposals,
        "settings": {key: len(rows) for key, rows in by_layout.items()},
        "eye_by_arm": {arm: stats(local, outcomes, arm) for arm in ("plain",) + LAYOUTS},
        "stat_fields": ["qualified", "full_fit", "training_fit", "local_fit"],
        "eye_score": eye, "controls": control_data, "records": eye_records(local, outcomes, coordinates),
        "nulls": nulls, "tails": {key: tail(draws) for key, draws in nulls.items()},
        "wall_seconds": perf_counter() - begin, "cpu_seconds": process_time() - cpu,
    }
    (OUT / "homophones.json").write_text(json.dumps(payload, separators=(",", ":")) + "\n",
                                       encoding="utf-8")
    print("Eye summaries", payload["settings"], payload["eye_by_arm"], flush=True)
    for label, packets in nulls.items():
        support = Counter(tuple(sum(row[i] for row in packet) for i in range(4))
                          for packet in packets)
        print(label, "tail", tail(packets), "total stat vectors", dict(support), flush=True)
    print("Wall seconds", payload["wall_seconds"], flush=True)


if __name__ == "__main__":
    parser = ArgumentParser()
    parser.add_argument("--started-utc", required=True)
    execute(parser.parse_args().started_utc)
