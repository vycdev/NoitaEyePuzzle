"""Independent W239 physical, source, and pairwise equality replay."""

import itertools
import json
import unicodedata
from collections import Counter, defaultdict

from screen import JSON, NAMES, QUOTES, SOURCE, plant_pair, primary_scan


def physical_replay(panels, csv_rows):
    messages = json.loads(JSON.read_text(encoding="utf-8"))["messages"]
    pupils = 0
    trigrams = 0
    frames = []
    no_double = []
    row_pair_count = 0
    for name, actual in zip(NAMES, panels):
        message = messages[name]
        sectors = defaultdict(list)
        seen = set()
        for glyph in message["glyphs"]:
            y = glyph["row"]
            x2 = glyph["x2"]
            column = glyph["col"]
            orientation = glyph["orientation"]
            assert x2 == 2 * column + y % 2
            assert (y, column) not in seen and 0 <= orientation <= 4
            seen.add((y, column))
            assert message["rows"][y][column] == orientation
            sectors[y // 2, x2 // 3].append((x2, y, orientation))
        assert len(seen) == sum(map(len, message["rows"]))
        previous = -1
        anchor_offsets = [0]
        rebuilt = []
        for (pair, sector), entries in sorted(sectors.items()):
            low, middle, high = sorted(entries)
            assert [low[0], middle[0], high[0]] == [3 * sector + i for i in range(3)]
            assert low[1] == high[1] and abs(low[1] - middle[1]) == 1
            is_up = middle[1] > low[1]
            assert is_up == (sector % 2 == 0)
            ordered = (low, high, middle) if is_up else (high, low, middle)
            directions = "".join(str(item[2]) for item in ordered)
            reconstructed = pair, "up" if is_up else "down", directions, int(directions, 5)
            raw_index = len(rebuilt)
            if pair != previous:
                assert sector == 0 and pair == previous + 1
                row_pair_count += 1
                if raw_index != 0:
                    anchor_offsets.append(raw_index - 1)
            previous = pair
            old = message["trigrams"][raw_index]
            assert old["index"] == raw_index and old["row_pair"] == pair and old["type"] == reconstructed[1]
            assert old["digits"] == list(map(int, directions))
            assert old["coordinates"] == [[y, (x2 - y % 2) // 2] for x2, y, _ in ordered]
            rebuilt.append(reconstructed)
        assert rebuilt == csv_rows[name]
        values = tuple(item[3] for item in rebuilt)
        assert values == tuple(message["values"])
        body = values[1:]
        assert body == actual.values and tuple(anchor_offsets) == actual.starts
        frames.append(values[0])
        pupils += len(seen)
        trigrams += len(rebuilt)
        no_double.append(sum(a == b for a, b in zip(body, body[1:])))
    return {
        "pupils": pupils, "raw_trigrams": trigrams, "body_trigrams": trigrams - len(frames),
        "frames": frames, "row_pairs": row_pair_count, "body_adjacencies_equal": no_double,
    }


def source_replay(literal, line_numbers):
    lines = SOURCE.read_text(encoding="utf-8").splitlines()
    runo = None
    seen = []
    for number, line in enumerate(lines, start=1):
        clean = line.strip()
        if clean in {"Toinen runo", "Kolmas runo"}:
            runo = clean
        if number in line_numbers:
            expected = QUOTES[line_numbers.index(number)]
            assert runo == "Toinen runo" and clean == expected + ","
            seen.append(clean)
    assert len(seen) == 2
    for mode, quotes in literal.items():
        for line, quote in zip(seen, quotes):
            words = []
            for chunk in line.split():
                normalized = unicodedata.normalize("NFC", chunk).upper()
                letters = [letter for letter in normalized if unicodedata.category(letter).startswith("L")]
                if mode == "within_word":
                    letters = [letter for i, letter in enumerate(letters) if i == 0 or letters[i - 1] != letter]
                words.append(letters)
            precise = []
            marked = []
            for word in words:
                for i, letter in enumerate(word):
                    if mode != "across_words" or not precise or precise[-1] != letter:
                        precise.append(letter)
                    if word[:4] == list("SILM") and i < 4:
                        marked.append(len(precise) - 1)
            assert "".join(precise) == quote.letters
            assert tuple(marked) == quote.root
            assert tuple(len(word) for word in words) == quote.word_lengths


def equality_exact(letters, glyphs):
    return all(
        (letters[i] == letters[j]) == (glyphs[i] == glyphs[j])
        for i in range(len(letters)) for j in range(i)
    )


def direct_scan(panels, quotes):
    menus = []
    solos = []
    for quote in quotes:
        length = len(quote.letters)
        menu = {}
        solo = {}
        for panel_id, panel in enumerate(panels):
            for start in panel.starts:
                glyphs = panel.values[start:start + length]
                if len(glyphs) == length:
                    key = (panel_id, start)
                    menu[key] = glyphs
                    if equality_exact(quote.letters, glyphs):
                        solo[key] = glyphs
        menus.append(menu)
        solos.append(solo)
    a, b = [quote.letters for quote in quotes]
    shared = [(i, a.index(letter)) for i, letter in enumerate(b) if a.count(letter) > 0]
    trials = Counter()
    pairs = []
    triples = []
    for key_a, x in solos[0].items():
        for key_b, y in menus[1].items():
            if key_a[0] == key_b[0]:
                continue
            trials[sum(y[i] == x[j] for i, j in shared)] += 1
            if not equality_exact(a + b, x + y):
                continue
            pairs.append((key_a, key_b))
            for third_type, group in enumerate(solos):
                for key_c, z in group.items():
                    if len({key_a[0], key_b[0], key_c[0]}) != 3:
                        continue
                    if equality_exact(a + b + quotes[third_type].letters, x + y + z):
                        triples.append((key_a, key_b, third_type, key_c))
    return {
        "menu": tuple(tuple(menu) for menu in menus),
        "solos": tuple(tuple(solo) for solo in solos),
        "forced": tuple(i for i, _ in shared),
        "forecast_trials": dict(sorted(trials.items())),
        "pairs": tuple(pairs),
        "triples": tuple(triples),
    }


def audit_plants(panels, forms, rng, split_kind):
    rows = []
    for case in range(24):
        quotes = forms[case % len(forms)]
        (shared, split), placement = plant_pair(panels, quotes, rng, case % 2, split_kind=split_kind)
        site_a, site_b, third_type, site_c = placement
        patched_sites = {site_a: 0, site_b: 1, site_c: third_type}
        cell_forecasts = []
        for arm_id, plant in enumerate((shared, split)):
            for panel_id, panel in enumerate(plant):
                for index in range(1, len(panel.values)):
                    expected_equal = False
                    for (body, start), kind in patched_sites.items():
                        offset = index - start
                        letters = quotes[kind].letters
                        if body == panel_id and 0 < offset < len(letters):
                            expected_equal = letters[offset - 1] == letters[offset]
                    assert (panel.values[index - 1] == panel.values[index]) == expected_equal
            for scan_quotes in forms:
                fast = primary_scan(plant, scan_quotes)
                slow = direct_scan(plant, scan_quotes)
                assert fast == slow
                if scan_quotes == quotes:
                    assert site_a in slow["solos"][0] and site_b in slow["solos"][1]
                    assert site_c in slow["solos"][third_type]
                    assert (placement in slow["triples"]) == (arm_id == 0)
                if arm_id == 1:
                    assert not slow["triples"]
            clips = []
            for (panel_id, start), kind in patched_sites.items():
                length = len(quotes[kind].letters)
                clips.append(plant[panel_id].values[start:start + length])
            a, b = (quote.letters for quote in quotes)
            correct = sum(clips[1][i] == clips[0][a.index(letter)] for i, letter in enumerate(b) if letter in a)
            root_correct = sum(clips[1][i] == clips[0][a.index(b[i])] for i in quotes[1].root)
            cross_pairs = sum(
                (x == y) != (clips[0][i] == clips[1][j])
                for (i, x), (j, y) in itertools.product(enumerate(a), enumerate(b))
            )
            cell_forecasts.append({"correct": correct, "root_correct": root_correct, "cross_violations": cross_pairs})
        expected = sum(letter in quotes[0].letters for letter in quotes[1].letters)
        assert cell_forecasts[0] == {"correct": expected, "root_correct": 4, "cross_violations": 0}
        if split_kind == "root_swap":
            assert cell_forecasts[1]["root_correct"] == 2
        else:
            assert cell_forecasts[1]["correct"] == expected and cell_forecasts[1]["root_correct"] == 4
        assert cell_forecasts[1]["cross_violations"] > 0
        rows.append({"placement": placement, "forecasts": cell_forecasts})
    return {"counts": {"shared_found": 24, "split_rejected": 24}, "split_kind": split_kind, "cases": rows}
