"""Independent pairwise equality and literal transfer replay for W373."""

import json
from collections import Counter
from itertools import product
import random
from time import perf_counter
import unicodedata

from framing import PANELS, ROOT, load_json
from inscription import inspect


OUT = ROOT / "results/work/W373/primary_replay.json"


def first_conflict(plain, tape):
    return next(((left, right) for right in range(len(plain)) for left in range(right)
                 if (plain[left] == plain[right]) != (tape[left] == tape[right])), None)


def literal_positions(bodies, seams, lines):
    width, tail = map(len, lines)
    cells = []
    for panel, body in bodies.items():
        for arm, cuts in (("native", seams[panel]), ("cell24", [24])):
            for cut in cuts:
                if (arm != "native" or 9 <= cut <= 48) and cut >= width and cut + tail <= len(body):
                    cells.append((panel, arm, cut, cut - width, cut + tail))
    return cells


def literal_screen(bodies, seams, lines, minimum, cases=None):
    plain = lines[0] + lines[1]
    split = len(lines[0])
    forecasts = tuple(index for index in range(split, len(plain)) if plain[index] in lines[0])
    candidates = literal_positions(bodies, seams, lines)
    compatible = 0
    charts = []
    if cases is not None:
        assert len(candidates) == len(cases)
    for index, key in enumerate(candidates):
        panel, arm, cut, start, stop = key
        tape = bodies[panel][start:stop]
        conflict = first_conflict(plain, tape)
        if conflict is None:
            compatible += 1
            chart = dict(zip(plain, tape))
            if len(forecasts) >= minimum:
                charts.append((key, chart))
        if cases is None:
            continue
        row = cases[index]
        assert (panel, arm, cut, start, stop) == tuple(row[k] for k in ("panel", "arm", "seam", "start", "stop"))
        assert row["train_ok"] == (conflict is None or conflict[1] >= split)
        assert row["compatible"] == (conflict is None)
        assert row["qualifiers"] == (conflict is None and len(forecasts) >= minimum)
        assert row["forecast_cells"] == [start + loc for loc in forecasts]
        assert row["forecast_units"] == sorted({plain[loc] for loc in forecasts})
        assert row["forecasts_before_first_conflict"] == sum(conflict is None or i < conflict[1] for i in forecasts)
        if conflict is None:
            assert row["chart"] == chart
        else:
            assert row["first_conflict"] == [dict(body=start + pos, raw=start + pos + 1,
                                                    source=plain[pos], glyph=tape[pos]) for pos in conflict]
    transfers = set()
    directions = []
    for origin, chart in charts:
        encoded = tuple(chart[unit] for unit in plain)
        for target in candidates:
            if target[0] != origin[0] and bodies[target[0]][target[3]:target[4]] == encoded:
                directions.append((origin, target))
                transfers.add(tuple(sorted((origin[:1] + origin[2:], target[:1] + target[2:]))))
    return (compatible, len(charts), len(transfers)), directions


def physical():
    tables = load_json()
    bodies, cuts = {}, {}
    for panel in PANELS:
        columns_by_pair = Counter(cell.row_pair for cell in tables[panel])
        bodies[panel] = tuple(cell.value for cell in tables[panel][1:])
        cuts[panel] = tuple(sum(columns_by_pair[n] for n in range(pair)) - 1
                            for pair in range(1, len(columns_by_pair)))
    return bodies, cuts


def read_source():
    source = (ROOT / "data/reference_texts/kalevala_finnish_pg7000.txt").read_text(encoding="utf-8")
    selections = [["Keksi piirtämän kivessä,", "valeviivan kalliossa."],
                  ["kirjoitti kivehen kirjan", "miekalla tuliterällä,"]]
    returned = {"letter": {}, "word": {}}
    for pair, lines in zip("AB", selections):
        assert source.count("\n" + "\n".join("  " + line for line in lines) + "\n") == 1
        normalized = [unicodedata.normalize("NFC", line).lower() for line in lines]
        returned["letter"][pair] = tuple(tuple(letter for letter in line if letter.isalpha()) for line in normalized)
        returned["word"][pair] = tuple(tuple(word.strip(",.") for word in line.split()) for line in normalized)
    return returned


def tiny_checks():
    tested = 0
    for n in range(2, 5):
        for first in range(1, n):
            for plain in product("abc", repeat=n):
                lines = (plain[:first], plain[first:])
                for tape in product(range(3), repeat=n):
                    train_ok, forecasts, reached, conflict, chart = inspect(lines, tape)
                    expected = first_conflict(plain, tape)
                    assert conflict == expected
                    assert train_ok == (expected is None or expected[1] >= first)
                    assert len(forecasts) == sum(letter in set(lines[0]) for letter in lines[1])
                    assert reached == sum(expected is None or i < expected[1] for i in forecasts)
                    if expected is None:
                        assert tuple(chart[letter] for letter in plain) == tape
                    tested += 1
    return tested


def check_detailed(menu, bodies, seams, units, minimum):
    checked = 0
    for group, pairs in menu.items():
        for pair, stats in pairs.items():
            observed, directions = literal_screen(bodies, seams, units[group][pair], minimum[group], stats["cases"])
            assert observed == (stats["compatible"], stats["qualified"], stats["unique_transfers"])
            keys = ("panel", "arm", "seam", "start", "stop")
            actual = sorted(tuple(tuple(p[key] for key in keys) for p in direction) for direction in stats["transfers"])
            assert sorted(directions) == actual
            checked += len(stats["cases"])
    return checked


def check_plant(trial, lines, wrong, minimum):
    plain = lines[0] + lines[1]
    forecasts = sum(letter in set(lines[0]) for letter in lines[1])
    for index, row in enumerate(trial["placements"]):
        supplied = trial["charts"][index if trial["disjoint"] else 0]
        assert row["tape"] == [supplied[letter] for letter in plain]
        assert len(supplied) == len(set(supplied.values()))
        assert row["forecasts"] == forecasts
        assert row["stop"] - row["start"] == len(plain)
        assert row["seam"] - row["start"] == len(lines[0])
        assert len(wrong[0]) == len(lines[0])
        wrong_plain = wrong[0] + wrong[1]
        if len(wrong_plain) <= len(row["tape"]):
            expected_wrong = first_conflict(wrong_plain, row["tape"][:len(wrong_plain)])
            assert row["wrong_conflict"] == (None if expected_wrong is None else list(expected_wrong))
            assert row["wrong_compatible"] == (expected_wrong is None)
    first, second = trial["placements"]
    assert first["panel"] != second["panel"]
    assert trial["transfer"] == (forecasts >= minimum and first["tape"] == second["tape"])


def run():
    start = perf_counter()
    saved = json.loads((ROOT / "results/work/W373/primary.json").read_text(encoding="utf-8"))
    units = read_source()
    assert json.loads(json.dumps(units)) == saved["source"]["units"]
    bodies, seams = physical()
    for panel in PANELS:
        assert list(seams[panel]) == saved["framing"][panel]["body_seams"]
    minimum = {"letter": 5, "word": 1}
    wrong = {mode: {pair: (pairs[pair][0], pairs[other][1]) for pair, other in ("AB", "BA")}
             for mode, pairs in units.items()}
    observed_checks = check_detailed(saved["observed"], bodies, seams, units, minimum)
    observed_checks += check_detailed(saved["wrong_continuations"], bodies, seams, wrong, minimum)
    for mode, pairs in saved["plants"].items():
        for pair, trials in pairs.items():
            for trial in trials:
                check_plant(trial, units[mode][pair], wrong[mode][pair], minimum[mode])
    check_plant(saved["repeated_word_control"], (("keksi", "pinta", "kiven"), ("kiven", "viiva")),
                (("keksi", "pinta", "kiven"), ("kynän", "viiva")), 1)
    check_plant(saved["disjoint_chart_control"], units["letter"]["A"], wrong["letter"]["A"], 5)
    seed = saved["null"]["seed"]
    rng = random.Random(seed)
    for expected in saved["null"]["draw_counts"]:
        replayed = Counter()
        for pair, mode in product("AB", ("letter", "word")):
            shuffled = []
            for line in units[mode][pair]:
                entries = list(line)
                rng.shuffle(entries)
                shuffled.append(tuple(entries))
            stats, _ = literal_screen(bodies, seams, shuffled, minimum[mode])
            replayed.update(dict(enumerate(stats)))
        assert list(replayed[i] for i in range(3)) == expected
    result = {"placements_including_wrong": observed_checks, "null_draws": len(saved["null"]["draw_counts"]),
              "plants": 26, "tiny_cases": tiny_checks(), "runtime_seconds": perf_counter() - start}
    OUT.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(result))


if __name__ == "__main__":
    run()
