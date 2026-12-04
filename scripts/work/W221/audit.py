"""Independent W221 equality kernel, seed and physical replay."""

import csv
import io
import json
import re
from collections import Counter, defaultdict
from hashlib import sha256
from itertools import combinations
from pathlib import Path
from random import Random
from time import perf_counter
from unicodedata import normalize


ROOT = Path(__file__).resolve().parents[3]
OUT = ROOT / "results/work/W221"
ORDERS = ("AB", "BA", "AA", "BB")
ATLAS = "notes/EYE_PASSAGE_CONTEXT_ATLAS_20261029.md"
CSV = "data/derived/trigrams.csv"
JSON = "data/derived/messages.json"
PANELS = ("E1", "W1", "E2", "W2", "E3", "W3", "E4", "W4", "E5")
TRIM = 1
MOD = 83


def load_json(path):
    return json.loads(path.read_text(encoding="utf-8"))


def canonical(values):
    return tuple(values.index(value) for value in values)


def load_frames():
    atlas = (ROOT / ATLAS).read_text(encoding="utf-8")
    passages = [line.split("|")[1:5] for line in atlas.splitlines()
                if re.match(r"^\| P\d\d \|", line) and " / " in line]
    assert len(passages) == 18
    rows = {}
    for identifier, endpoints, offset, width in passages:
        endpoints = re.findall(r"([EW]\d) \[(\d+),(\d+)\)", endpoints)
        left, right = endpoints
        assert int(right[1]) - int(left[1]) == int(offset)
        assert all(int(stop) - int(start) == int(width) for _, start, stop in endpoints)
        rows[identifier.strip()] = tuple((panel, int(start), int(stop)) for panel, start, stop in endpoints)

    csv_records = defaultdict(list)
    for rec in csv.DictReader(io.StringIO((ROOT / CSV).read_text(encoding="utf-8"))):
        name = rec["message"]
        csv_records[name[0].upper() + name[-1]].append(rec)
    messages = load_json(ROOT / JSON)["messages"]
    by_panel = {name[0].upper() + name[-1]: record for name, record in messages.items()}
    bodies, physical = {}, {}
    assert set(csv_records) == set(by_panel) == set(PANELS)
    for natural_index, panel in enumerate(PANELS):
        records, message = csv_records[panel], by_panel[panel]
        assert natural_index == message["engine_id"]
        physical[panel] = []
        visited = set()
        for i, (row, glyph) in enumerate(zip(records, message["trigrams"])):
            assert i == int(row["index"]) == glyph["index"]
            coords = tuple(map(tuple, glyph["coordinates"]))
            assert set(coords).isdisjoint(visited)
            visited.update(coords)
            top = 2 * int(row["row_pair"])
            assert top // 2 == glyph["row_pair"]
            column = min(col for _, col in coords) // 3 * 3
            xyz = ((top, column), (top, column + 1), (top + 1, column)) if row["type"] == "up" else (
                (top + 1, column + 2), (top + 1, column + 1), (top, column + 2))
            assert coords == xyz and row["type"] == glyph["type"]
            digits = tuple(message["rows"][r][c] for r, c in xyz)
            raw = int(row["value"])
            assert raw == int(row["digits_base5"], 5) == glyph["value"] == message["values"][i]
            assert digits == tuple(glyph["digits"]) == base5(raw)
            physical[panel].append((xyz, digits, raw))
        assert len(records) == len(message["trigrams"]) == len(message["values"])
        assert len(visited) == sum(map(len, message["rows"]))
        bodies[panel] = tuple(raw for _, _, raw in physical[panel][TRIM:])
        assert len(bodies[panel]) and bodies[panel][0] == 66
        assert all(a != b for a, b in zip(bodies[panel], bodies[panel][1:]))
    for window in rows.values():
        a, b = [canonical(bodies[panel][start:stop]) for panel, start, stop in window]
        assert a == b
    return rows, bodies, physical


def base5(raw):
    quotient, c = divmod(raw, 5)
    a, b = divmod(quotient, 5)
    return a, b, c


def source_words(primary):
    source_path = next(path for path in primary["input_sha256"] if path.endswith("pg7000.txt"))
    source = (ROOT / source_path).read_text(encoding="utf-8").splitlines()
    words = {}
    check = ("KÄVI KUUTA KATSOMAHAN PÄIVEÄ KERITTÄMÄHÄN", "KÄYPÄ KUUTA KATSOMAHAN PÄIVEÄ TÄHYÄMÄHÄN")
    for version, quotation in zip("AB", check):
        record = primary["source_lines"][version]
        lines = [source[i - 1].strip() for i in record["line_numbers"]]
        assert lines == record["lines"]
        tokens = ["".join(c for c in normalize("NFC", word.upper()) if c.isalpha())
                  for word in " ".join(lines).split()]
        assert " ".join(tokens) == quotation
        words[version] = tokens
    return words


def alignment(words, anchor, observed, arm):
    begin = anchor - len(words[0])
    finish = begin + sum(map(len, words))
    if not 0 <= begin <= finish <= len(observed):
        return False, False, False, {}

    passage = "".join(words)
    strip = tuple((observed[position] - arm * position) % MOD for position in range(begin, finish))
    head = words[1] + words[2]
    head_indices = strip[len(words[0]):len(words[0]) + len(head)]
    if canonical(head) != canonical(head_indices):
        return True, False, False, {}
    forecasts = {}
    for i, letter in enumerate(passage):
        rel = i - len(words[0])
        if not 0 <= rel < len(head) and letter in head:
            raw_prediction = (observed[anchor + head.index(letter)] + arm * (rel - head.index(letter))) % MOD
            forecasts[rel] = raw_prediction
    exact = canonical(passage) == canonical(strip)
    return True, True, exact, forecasts


def evaluate(words, legs, bodies, arm):
    ledger = [{v: alignment(seq, anchor, bodies[panel], arm) for v, seq in words.items()}
              for panel, anchor in legs]
    differing = [sorted(i for i, a in row["A"][3].items() if i in row["B"][3] and row["B"][3][i] != a)
                 for row in ledger]
    grades = {}
    for order in ORDERS:
        left, right = (row[version] for row, version in zip(ledger, order))
        bounds, trained, exact = (a and b for a, b in zip(left[:3], right[:3]))
        qualified = exact and order in ("AB", "BA") and len(left[3]) >= 3 and len(right[3]) >= 3 and any(differing)
        grades[order] = dict(bounds=bounds, training=trained, exact=exact, qualified=qualified)
    return grades, ledger, differing


def replay_certificate(words, legs, bodies, physical, arm, saved, checks):
    grades, ledger, differing = evaluate(words, legs, bodies, arm)
    assert grades == saved["assignments"] and differing == [list(positions) for positions in saved["different_positions"]]
    checks["menu_assignments"] += len(grades)
    for (panel, anchor), raw_ledger, expected in zip(legs, ledger, saved["legs"]):
        for v, (bounds, training, exact, forecasts) in raw_ledger.items():
            record = expected[v]
            checks["leg_checks"] += 1
            assert [bounds, training, exact] == [record[key] for key in ("bounds", "training", "exact")]
            observed = bodies[panel]
            text = "".join(words[v])
            start = -len(words[v][0])
            assert sorted((rel, val, observed[anchor + rel]) for rel, val in forecasts.items()) == sorted(
                map(tuple, record["predictions"])
            )
            for rel, raw in forecasts.items():
                digits = physical[panel][anchor + rel + TRIM][1]
                assert digits == base5(observed[anchor + rel])
                if exact:
                    assert digits == base5(raw)
                checks["forecast_physical_cells"] += 1
            if exact:
                first = anchor + start
                names = [(raw - arm * t) % MOD for t, raw in enumerate(observed[first:first + len(text)], first)]
                first_occurrence_chart = {letter: names[text.index(letter)] for letter in set(text)}
                inverse = {name: letter for letter, name in first_occurrence_chart.items()}
                assert "".join(inverse[name] for name in names) == text
                for t, letter in enumerate(text, first):
                    assert base5((first_occurrence_chart[letter] + arm * t) % MOD) == physical[panel][t + TRIM][1]
                    checks["exact_physical_cells"] += 1
            if record["conflict"] is not None:
                a, b, kind = record["conflict"]
                raw_a, raw_b = [physical[panel][anchor + rel + TRIM][2] for rel in (a, b)]
                glyph_eq = (raw_b - raw_a - arm * (b - a)) % MOD == 0
                letter_eq = text[a - start] == text[b - start]
                assert (letter_eq and not glyph_eq) if kind == "letter" else (glyph_eq and not letter_eq)
                checks["obstruction_physical_cells"] += 2
    return grades


def direct_statistics(qualified):
    edges = sorted({tuple(sorted(panel for panel, _ in legs)) for legs in qualified})
    for size in range(len(PANELS) // 2, -1, -1):
        if any(len({panel for edge in matching for panel in edge}) == 2 * size for matching in combinations(edges, size)):
            return size


def audit_source_null(words, audit_sites, bodies, primary):
    rng = Random(2212263)
    counts = {str(arm): Counter() for arm in (0, 1)}
    scores, distinct = [], set()
    for _ in range(399):
        permuted = {}
        for version in "AB":
            lead, kuuta, katsomahan, noun, verb = words[version]
            l, v = list(lead), list(verb)
            rng.shuffle(l)
            rng.shuffle(v)
            permuted[version] = ["".join(l), kuuta, katsomahan, noun, "".join(v)]
        distinct.add(tuple(tuple(value) for value in permuted.values()))
        wins = []
        for site in audit_sites:
            legs = site["site"]["legs"]
            arm = site["arm"]
            tested, probes, differing = evaluate(permuted, legs, bodies, arm)
            for probe, distinct_forecasts in zip(probes, differing):
                counts[str(arm)]["leg_distinct_forecast"] += bool(distinct_forecasts)
                for version, (bounds, training, exact, forecasts) in probe.items():
                    for key, value in (("bounds", bounds), ("training", training), ("exact", exact),
                                       ("3_forecasts", len(forecasts) >= 3)):
                        counts[str(arm)][f"{version}_leg_{key}"] += value
            for order, outcome in tested.items():
                for key, flag in outcome.items():
                    counts[str(arm)][f"{order}_{key}"] += flag
                if outcome["qualified"]:
                    wins.append(legs)
        scores.append(direct_statistics(wins))
    assert counts == primary["aggregate_arms"] and scores == primary["scores"] and len(distinct) == primary["distinct_sources"]
    return len(scores) * len(audit_sites) * len(ORDERS)


def plant_geometry(bodies):
    frames = {}
    for panel, body in bodies.items():
        raw = [66] + body
        upper = [None] * (3 * ((len(raw) + 1) // 2))
        lower = [None] * len(upper)
        frame = []
        for i, value in enumerate(raw):
            col = 3 * (i // 2)
            coords = ((0, col), (0, col + 1), (1, col)) if i % 2 == 0 else (
                (1, col + 2), (1, col + 1), (0, col + 2))
            for (r, c), digit in zip(coords, base5(value)):
                (upper, lower)[r][c] = digit
            frame.append(coords)
        frames[panel] = [(coords, tuple((upper, lower)[r][c] for r, c in coords), value)
                         for coords, value in zip(frame, raw)]
    return frames


def audit_plants(words, plants):
    checks = Counter()
    arms = defaultdict(Counter)
    rng = Random(2210049)
    for plant in plants:
        arm, order, legs = plant["true_arm"], plant["true_order"], plant["site"]["legs"]
        bodies = plant["bodies"]
        physical = plant_geometry(bodies)
        for (panel, anchor), v, chart, excerpt, no_doubles in zip(
            legs, order, plant["charts"], plant["excerpts"], plant["no_doubles"]
        ):
            seq = "".join(words[v])
            start = anchor - len(words[v][0])
            alphabet = sorted(set(seq))
            assert list(zip(alphabet, rng.sample(range(MOD), len(alphabet)))) == list(chart.items())
            carrier = [rng.randrange(MOD) for _ in bodies[panel]]
            inverse = {val: letter for letter, val in chart.items()}
            assert len(inverse) == len(chart)
            decoded = ""
            for t, glyph in enumerate(excerpt, start):
                decoded += inverse[(glyph - arm * t) % MOD]
                assert physical[panel][t + TRIM][1] == base5((chart[seq[t - start]] + arm * t) % MOD)
                carrier[t] = glyph
                checks["supplied_key_physical_cells"] += 1
            assert decoded == seq and carrier == bodies[panel]
            assert no_doubles == all(a != b for a, b in zip(excerpt, excerpt[1:]))
            arms[arm]["no_double_legs"] += no_doubles
        for saved in plant["scores"]["details"]:
            grades = replay_certificate(words, legs, bodies, physical, saved["arm"], saved, checks)
            if arm == saved["arm"]:
                assert [v for v, grade in grades.items() if grade["qualified"]] == [order]
                arms[arm]["true_pairs_qualified"] += 1
                arms[arm]["no_double_pairs"] += all(plant["no_doubles"])
                proofs = saved["legs"]
                for leg, v, differences in zip(proofs, order, saved["different_positions"]):
                    count = len(leg[v]["predictions"])
                    arms[arm][f"{v}_oracle_forecasts"] += count
                    arms[arm][f"{v}_oracle_differences"] += len(differences)
            else:
                assert not any(outcome["qualified"] for outcome in grades.values())
    return checks, dict(arms)


def main():
    begin = perf_counter()
    primary = load_json(OUT / "primary.json")
    plants = load_json(OUT / "plants.json")
    words = source_words(primary)
    for path, digest in primary["input_sha256"].items():
        assert sha256((ROOT / path).read_bytes()).hexdigest() == digest
    rows, bodies, physical = load_frames()
    assert primary["body_lengths"] == {panel: len(body) for panel, body in bodies.items()}
    checks, qualified = Counter(), []
    for saved in primary["eyes"]["details"]:
        site = saved["site"]
        legs = [[panel, start + site["offset"]] for panel, start, _ in rows[site["identifier"]]]
        assert legs == site["legs"]
        grades = replay_certificate(words, legs, bodies, physical, saved["arm"], saved, checks)
        if any(grade["qualified"] for grade in grades.values()):
            qualified.append(legs)
    assert direct_statistics(qualified) == primary["eyes"]["score"]
    plant_checks, arms = audit_plants(words, plants)
    null_settings = audit_source_null(words, primary["eyes"]["details"], bodies, primary["source_null"])
    result = {"eye_checks": checks, "plant_checks": plant_checks, "plant_oracle": arms,
              "null_assignments_replayed": null_settings, "raw_trigrams_replayed": sum(map(len, physical.values())),
              "core_pairs_replayed": len(rows), "seconds": perf_counter() - begin}
    (OUT / "audit.json").write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
