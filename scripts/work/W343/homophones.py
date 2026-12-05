"""Shared homophonic crib screen, checked by algebraic forbidden slopes."""

import argparse
from collections import Counter
from hashlib import sha256
from itertools import combinations
import json
from pathlib import Path
from random import Random
from time import perf_counter

import advances
import replay
import run
import screen


PLANT_SEED = 343226606
SOURCE_SEED = 343226607
COLUMN_SEED = 343226608
SHUFFLES = 399
MOD = screen.SIZE
ALL = (1 << MOD) - 1
INVERSES = (None,) + tuple(pow(i, -1, MOD) for i in range(1, MOD))
PAIR_MENU = tuple(combo for n in range(1, 4) for combo in combinations(range(6, 9), n))


def fit(rows, slope, initial=None):
    matched = 0
    chart = {} if initial is None else dict(initial)
    for t, glyph, letter, in_preamble in rows:
        rank = (glyph - slope * t) % MOD
        if initial is not None and in_preamble and rank in initial:
            matched += 1
        if chart.setdefault(rank, letter) != letter:
            return None, matched
    return chart, matched


def allowed(rows):
    forbidden = 0
    for j, (t, glyph, letter, _) in enumerate(rows):
        for u, other, name, _ in rows[:j]:
            if letter == name:
                continue
            delta = (t - u) % MOD
            if delta:
                forbidden |= 1 << ((glyph - other) * INVERSES[delta] % MOD)
                if forbidden == ALL:
                    return 0
            elif glyph == other:
                return 0
    return ALL ^ forbidden


def ranks_by_rotation(rows, rotations):
    return tuple(rotations[t].index(glyph) for t, glyph, _, _ in rows)


def replay_fit(rows, ranks, rotations):
    letters = tuple(row[2] for row in rows)
    first = tuple(ranks.index(rank) for rank in ranks)
    decoded = tuple(letters[index] for index in first)
    if decoded != letters:
        return None
    rebuilt = tuple(rotations[row[0]][ranks[index]] for row, index in zip(rows, first))
    assert rebuilt == tuple(row[1] for row in rows)
    return dict(zip(ranks, letters))


def catalog(packet):
    by_panel = [advances.geometry(row) for row in packet]
    menu = sorted({name for layout in by_panel for name in layout} - {"title"})
    return {
        name: {n: layout[name] for n, layout in enumerate(by_panel) if name in layout}
        for name in menu
    }


def bindings(packet, locations, compact):
    fields = dict(zip(("issuer", "preamble"), compact))
    return {
        index: tuple((t, packet[index][t + 1].glyph, letter, field == "preamble")
                     for field, start, _ in spans for t, letter in enumerate(fields[field], start))
        for index, spans in locations.items()
    }


def screen_packet(packet, menu, spelling, summarize_local=False):
    compact = screen.normalize(spelling)
    assert compact == tuple(s.replace(" ", "") for s in spelling)
    settings_tested = 0
    trained, diagnostics = [], {}
    for location, panels in menu.items():
        rows = bindings(packet, panels, compact)
        if summarize_local:
            counts = {}
            for n, row in rows.items():
                legal = sum(1 << a for a in range(MOD) if fit(row, a)[0] is not None)
                assert legal == allowed(row)
                counts[screen.SHORT_NAMES[n]] = legal.bit_count() if hasattr(int, "bit_count") else bin(legal).count("1")
            diagnostics[location] = counts
        if any(n not in rows for n in range(6)):
            continue
        settings_tested += MOD
        training = sum((rows[n] for n in range(6)), ())
        direct = {a: chart for a in range(MOD) if (chart := fit(training, a)[0]) is not None}
        assert sum(1 << a for a in direct) == allowed(training)
        for a, fixed in direct.items():
            rotations = replay.rotation_views(tuple(range(MOD)), max(map(len, packet)) - 1, a)
            observed_ranks = {n: ranks_by_rotation(data, rotations) for n, data in rows.items()}
            training_ranks = sum((observed_ranks[n] for n in range(6)), ())
            assert fixed == replay_fit(training, training_ranks, rotations)
            successes = []
            individual_predictions = {}
            for subset in PAIR_MENU:
                if any(n not in rows for n in subset):
                    continue
                direct_counts = {n: fit(rows[n], a, fixed) for n in subset}
                combined = sum((rows[n] for n in subset), ())
                combined_ranks = sum((observed_ranks[n] for n in subset), ())
                chart, _ = fit(combined, a, fixed)
                direct_good = chart is not None and all(c[1] >= 6 for c in direct_counts.values())
                oracle_counts = {
                    n: sum(rank in training_ranks and in_preamble
                           for (_, _, _, in_preamble), rank in zip(rows[n], observed_ranks[n]))
                    for n in subset
                }
                replay_chart = replay_fit(training + combined, training_ranks + combined_ranks, rotations)
                assert (chart is None) == (replay_chart is None)
                if chart is not None:
                    assert chart == replay_chart
                    assert oracle_counts == {n: item[1] for n, item in direct_counts.items()}
                assert direct_good == (replay_chart is not None and min(oracle_counts.values()) >= 6)
                if len(subset) == 1:
                    n = subset[0]
                    individual_predictions[screen.SHORT_NAMES[n]] = oracle_counts[n] if chart is not None else None
                if direct_good:
                    successes.append(tuple(screen.SHORT_NAMES[n] for n in subset))
            trained.append({
                "geometry": location, "advance": a, "qualified_holdout_subsets": successes,
                "holdout_predictions_if_consistent": individual_predictions,
            })
    return {
        "settings_tested": settings_tested,
        "local_slope_counts": diagnostics,
        "score": max((len(s) for x in trained for s in x["qualified_holdout_subsets"]), default=0),
        "trained": trained,
    }


def glyph_column_shuffle(packet, rng, stop, alphabet):
    rows = [list(panel) for panel in packet]
    movable = tuple(g for g in alphabet if g != 66)
    moved, attempts = 0, 0
    for t in range(25, stop):
        raw = t + 1
        existing = [i for i, row in enumerate(rows) if raw < len(row)]
        assert existing
        for _ in range(256):
            attempts += 1
            renamed = dict(zip(movable, rng.sample(movable, len(movable))))
            renamed[66] = 66
            if all(
                (new := renamed[packet[n][raw].glyph]) != rows[n][raw - 1].glyph
                and (raw + 1 == len(rows[n]) or t + 1 < stop or new != packet[n][raw + 1].glyph)
                for n in existing
            ):
                break
        else:
            raise RuntimeError(f"column {t} hit the 256-draw cap")
        before = tuple(packet[i][raw].glyph for i in existing)
        after = tuple(renamed[x] for x in before)
        assert all((a == b) == (x == y) for (a, x), (b, y) in combinations(zip(before, after), 2))
        for index, n in enumerate(existing):
            glyph = after[index]
            assert (glyph == 66) == (before[index] == 66)
            moved += glyph != before[index]
            rows[n][raw] = rows[n][raw]._replace(glyph=glyph)
    for base, new in zip(packet, rows):
        assert base[:26] == tuple(new[:26]) and base[stop + 1:] == tuple(new[stop + 1:])
        assert all(a.glyph != b.glyph for a, b in zip(new[1:], new[2:]))
    return tuple(tuple(row) for row in rows), moved, attempts


def positive_packets(template, coordinates, shapes, alphabet, menu):
    rng = Random(PLANT_SEED)
    prepared = []
    geometry_names = ("linked/immediate", "linked/seam-1", "bare/frame", "bare/seam-1")
    for k in range(24):
        name = geometry_names[k % 4]
        slope = (31 * k + 7) % MOD
        spelling = screen.LITERALS
        fields = menu[name]
        letters = sorted(set(advances.PREAMBLE + (advances.TITLE if name.startswith("linked") else "")))
        raw_aliases = rng.sample(range(MOD), 2 * len(letters))
        aliases = {letter: tuple(raw_aliases[2*i:2*i+2]) for i, letter in enumerate(letters)}
        novel = min(set(range(MOD)) - set(raw_aliases))
        chart = {rank: letter for letter, ranks in aliases.items() for rank in ranks}
        positive, adverse = [], []
        for n, (panel, coord, shape) in enumerate(zip(template, coordinates, shapes)):
            spans = fields[n]
            coded = {}
            for field, start, text in spans:
                for t, letter in enumerate(text, start):
                    salt = int(slope == 0 and coded.get(t - 1, ("", None))[0] == letter)
                    coded[t] = letter, aliases[letter][(n + salt) % 2]
            encoded = run.filler(rng, alphabet, len(panel), {
                1: 66, **{t + 1: alphabet[(rank + slope * t) % MOD] for t, (_, rank) in coded.items()}
            })
            positive.append(replay.reconstitute(panel, encoded, coord, shape))
            alternative = dict(coded)
            if (k < 12 and n in (6, 7)) or (k >= 12 and n == 8):
                t = next(t for t, (letter, _) in coded.items() if letter == "Q")
                used = {rank for _, rank in coded.values()}
                conflict = min(rank for rank in chart if rank not in used and chart[rank] != "Q")
                alternative[t] = "Q", conflict
            if k >= 12 and n in (6, 7):
                letter = "Q" if n == 6 else "N"
                t = next(t for t, (name_at_t, _) in coded.items() if name_at_t == letter)
                assert sum(name_at_t == letter for name_at_t, _ in coded.values()) == 1
                alternative[t] = letter, novel
            for t, (_, rank) in alternative.items():
                encoded[t + 1] = alphabet[(rank + slope * t) % MOD]
            adverse.append(replay.reconstitute(panel, encoded, coord, shape))
            rotations = replay.rotation_views(alphabet, len(panel) - 1, slope)
            for cell, (letter, rank) in coded.items():
                assert chart[rank] == letter
                assert rotations[cell][rank] == positive[-1][cell + 1].glyph
            for cell, (_, rank) in alternative.items():
                assert rotations[cell][rank] == adverse[-1][cell + 1].glyph
            for candidate in (positive[-1], adverse[-1]):
                panel_bindings = bindings([candidate], {0: spans}, screen.normalize(spelling))[0]
                independently = ranks_by_rotation(panel_bindings, rotations)
                assert replay_fit(panel_bindings, independently, rotations) is not None
        true = screen_packet(positive, menu, spelling)
        false = screen_packet(adverse, menu, spelling)
        registered = next(x for x in true["trained"] if (x["geometry"], x["advance"]) == (name, slope))
        challenged = next(x for x in false["trained"] if (x["geometry"], x["advance"]) == (name, slope))
        assert ("E4", "W4", "E5") in registered["qualified_holdout_subsets"]
        expected = [("E5",)] if k < 12 else [("E4",), ("W4",)]
        assert challenged["qualified_holdout_subsets"] == expected
        prepared.append({
            "case": k, "geometry": name, "advance": slope,
            "positive_score": true["score"], "adverse_score": false["score"],
            "adverse_qualified_subsets_at_plant": expected,
            "adverse_alternative_calls": [
                (r["geometry"], r["advance"], [s for s in r["qualified_holdout_subsets"] if len(s) >= 2])
                for r in false["trained"] if any(len(s) >= 2 for s in r["qualified_holdout_subsets"])
            ],
        })
    return prepared


def null_distributions(packet, menu, alphabet, observed):
    source, structure = Random(SOURCE_SEED), Random(COLUMN_SEED)
    stop = max(start + len(text) for panel_specs in menu.values()
               for spans in panel_specs.values() for _, start, text in spans)
    outcome = {"source": [], "columns": []}
    movement = []
    for _ in range(SHUFFLES):
        shuffled = tuple(" ".join(run.shuffle_word(source, s) for s in word.split(" "))
                         for word in screen.LITERALS)
        randomized, moved, attempts = glyph_column_shuffle(packet, structure, stop, alphabet)
        movement.append((moved, attempts))
        for arm, candidate, text in (
            ("source", packet, shuffled), ("columns", randomized, screen.LITERALS),
        ):
            result = screen_packet(candidate, menu, text)
            outcome[arm].append((result["score"], len(result["trained"])))
    return {
        "scores_and_training_counts": outcome,
        "tails": {
            name: [1 + sum(score >= observed for score, _ in cases), SHUFFLES + 1]
            for name, cases in outcome.items()
        },
        "column_interval_body": [25, stop],
        "column_changes_and_attempts": movement,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--started-utc", required=True)
    args = parser.parse_args()
    clock = perf_counter()
    protocol = run.NOTE.read_text(encoding="utf-8").split("### Follow-up 3 — ", 1)[1]
    protocol = protocol.split("\n### Follow-up 3 outcome", 1)[0]
    packet = screen.load_csv()
    physical, coordinates, shapes = replay.load_physical()
    assert packet == physical
    alphabet = tuple(sorted({tri.glyph for panel in packet for tri in panel[1:]}))
    assert alphabet == tuple(range(MOD))
    menu = catalog(packet)
    for name, layout in menu.items():
        for i, spans in layout.items():
            advances.verify_geometry(physical[i], advances.geometry(packet[i]))
            assert spans == advances.geometry(physical[i])[name]
    controls = positive_packets(packet, coordinates, shapes, alphabet, menu)
    pos = sum(x["positive_score"] >= 2 for x in controls)
    neg = sum(x["adverse_score"] >= 2 for x in controls)
    print(json.dumps({"positive_calls": pos, "adverse_calls": neg,
                      "adverse_cross_calls": [x for x in controls if x["adverse_score"] >= 2]}), flush=True)
    observed = screen_packet(packet, menu, screen.LITERALS, summarize_local=True)
    print(json.dumps({"controls": [pos, neg], "eye": observed}), flush=True)
    null = null_distributions(packet, menu, alphabet, observed["score"])
    result = {
        "started_utc": args.started_utc, "elapsed_seconds": perf_counter() - clock,
        "protocol_sha256": sha256(protocol.encode("utf-8")).hexdigest(),
        "script_sha256": run.digest(Path(__file__)),
        "input_sha256": {name: run.digest(screen.DATA / name) for name in ("trigrams.csv", "messages.json")},
        "seeds": {"controls": PLANT_SEED, "source": SOURCE_SEED, "columns": COLUMN_SEED},
        "controls": controls, "positive_calls": pos, "adverse_calls": neg,
        "controls_pass": pos >= 18 and neg <= 2,
        "eye": observed, "null": null,
    }
    run.write_receipt("homophones.json", result)
    print(json.dumps({"tails": null["tails"], "elapsed_seconds": result["elapsed_seconds"]}))


if __name__ == "__main__":
    main()
