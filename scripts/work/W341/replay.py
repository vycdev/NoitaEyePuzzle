"""Independent W341 oracle from physical pupils and equality relations."""

from __future__ import annotations

import argparse
import csv
import json
import re
from collections import Counter, defaultdict
from hashlib import sha256
from itertools import combinations, product
from pathlib import Path
from random import Random
from time import perf_counter
from unicodedata import normalize

ROOT = Path(__file__).resolve().parents[3]
RESULTS = ROOT / "results/work/W341"
PANELS = ("E1", "W1", "E2", "W2", "E3", "W3", "E4", "W4", "E5")
UNITS = ("letters", "syllables")


def load(name):
    return json.loads((RESULTS / name).read_bytes())


def save(name, value):
    (RESULTS / name).write_text(json.dumps(value, ensure_ascii=False, sort_keys=True,
                                          separators=(",", ":")) + "\n", encoding="utf-8")


def sources():
    path = ROOT / "data/reference_texts/kalevala_finnish_pg7000.txt"
    heading, matches = None, []
    for line_number, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
        if line.startswith("    ") and line.endswith(" runo"):
            heading = (line_number, line.strip())
        words = re.findall(r"[^\W\d_]+", normalize("NFC", line.upper()))
        if words in (["SILMÄT", "SELVÄNÄ", "TULENA"], ["SEN", "SILMÄT", "PALOI", "TULENA"]):
            matches.append((heading, line_number, words))
    assert [(heading, line) for heading, line, _ in matches] == [
        ((8280, "Yhdeksästoista runo"), 8554), ((13738, "Kahdeksaskolmatta runo"), 13790)
    ]
    letters = [tuple(tuple(word) for word in words) for _, _, words in matches]
    syllables = []
    for _, _, words in matches:
        lengths = {"SILMÄT": (3, 3), "SELVÄNÄ": (3, 2, 2), "TULENA": (2, 2, 2),
                   "SEN": (3,), "PALOI": (2, 3)}
        pieces = []
        for word in words:
            start, segments = 0, []
            for width in lengths[word]:
                segments.append(word[start:start + width])
                start += width
            assert start == len(word)
            pieces.append(tuple(segments))
        syllables.append(tuple(pieces))
    return dict(zip(UNITS, (letters, syllables)))


def flatten(words):
    return tuple(token for word in words for token in word)


def shared(words):
    a, b, c, d = (len(word) for word in words)
    return tuple(range(a, a + b)) + tuple(range(a + b + c, a + b + c + d))


def kernel(tokens):
    repeated = defaultdict(list)
    for position, token in enumerate(tokens):
        repeated[token].append(position)
    return frozenset(pair for uses in repeated.values() for pair in combinations(uses, 2))


def has_no_double(body):
    return all(values[0] != values[1] for values in zip(body[:-1], body[1:]))


def site_result(site, words, clock, ranks):
    eagle, hawk = flatten(words[0]), flatten(words[1])
    ep, es = site["eagle"]
    hp, hs = site["hawk"]
    e = tuple(ranks[ep][es + i] for i in range(len(eagle)))
    h = tuple(ranks[hp][hs + i] for i in range(len(hawk)))
    local_e = tuple((cipher - clock * (es + i)) % 83 for i, cipher in enumerate(e))
    local_h = tuple((cipher - clock * (hs + i)) % 83 for i, cipher in enumerate(h))
    forecasts = []
    if kernel(eagle) != kernel(local_e):
        state = "training"
    else:
        for i in shared(words[1]):
            predecessor = eagle.index(hawk[i])
            expected = (e[predecessor] + clock * (hs + i - es - predecessor)) % 83
            forecasts.append((predecessor, i, expected, h[i]))
        if any(expected != actual for _, _, expected, actual in forecasts):
            state = "shared"
        elif kernel(eagle + hawk) == kernel(local_e + local_h):
            state = "pass"
        else:
            state = "extension"
    return state, forecasts, local_e + local_h


def check_grade(record, site, words, clock, ranks):
    state, forecasts, residues = site_result(site, words, clock, ranks)
    assert record["state"] == state
    hs = site["hawk"][1]
    expected = [[h, (expect - clock * (hs + h)) % 83, (actual - clock * (hs + h)) % 83]
                for _, h, expect, actual in forecasts]
    assert record["forecasts"] == expected
    conflict = record["conflict"]
    if state == "pass":
        assert conflict is None
    else:
        i, j, kind = conflict
        tokens = flatten(words[0]) + flatten(words[1])
        assert i != j
        if kind == "letter":
            assert tokens[i] == tokens[j] and residues[i] != residues[j], record
        else:
            assert kind == "glyph" and tokens[i] != tokens[j] and residues[i] == residues[j], record
        eagle_width = len(flatten(words[0]))
        if state == "training":
            assert i < j < eagle_width
        elif state == "shared":
            first = next((e, h + eagle_width) for e, h, expect, actual in forecasts if expect != actual)
            assert (i, j) == first
        else:
            assert j >= eagle_width and j - eagle_width not in shared(words[1])
    return forecasts


def verify_plants():
    started = perf_counter()
    file = RESULTS / "plants.json"
    receipt = load(file.name)
    forms = sources()
    calls, forecast_count = Counter(), 0
    for case in receipt["cases"]:
        words, clock, site = forms[case["units"]], case["clock"], case["site"]
        chart = case["chart"]
        assert len(set(chart.values())) == len(chart)
        for loc, words_on_leg in zip((site["eagle"], site["hawk"]), words):
            panel, first = loc
            sequence = flatten(words_on_leg)
            values = case["positive"][panel]
            assert values[0] == 66 and len(values) == 150 and has_no_double(values)
            assert values[first:first + len(sequence)] == [
                divmod(clock * j + chart[token], 83)[1]
                for j, token in zip(range(first, first + len(sequence)), sequence)
            ]
        ep, _ = site["eagle"]
        hp, hs = site["hawk"]
        assert case["positive"][ep] == case["adverse"][ep]
        hawk_values = case["adverse"][hp]
        assert hawk_values[0] == 66 and has_no_double(hawk_values)
        if case["change"] is not None:
            edited = case["change"]["index"]
            changed = [i for i in range(150) if hawk_values[i] != case["positive"][hp][i]]
            assert changed == [edited] and (edited - hs) in shared(words[1])
            assert (hawk_values[edited] - clock * edited) % 83 == case["change"]["corrected"]
            assert case["change"]["corrected"] not in chart.values()
        else:
            assert all((actual - clock * i) % 83 == case["adverse_chart"][token]
                       for i, (token, actual) in enumerate(
                           zip(flatten(words[1]), hawk_values[hs:]), hs))
        for kind in ("positive", "adverse"):
            state, forecasts, conflict = case[f"{kind}_result"]
            forecast_count += len(check_grade(dict(state=state, forecasts=forecasts, conflict=conflict),
                                               site, words, clock, case[kind]))
            calls[kind] += state == "pass"
    assert calls["positive"] == receipt["positive"] and calls["adverse"] == receipt["adverse"]
    save("plant_replay.json", dict(
        input_sha256=sha256(file.read_bytes()).hexdigest(),
        source_spans=2, positive=calls["positive"], adverse=calls["adverse"],
        forecasts=forecast_count, qualified=calls["positive"] >= 18 and calls["adverse"] <= 2,
        seconds=perf_counter() - started,
    ))
    print(f"Independent replay: 48 plant decisions, {forecast_count} forecasts")


def physical_bodies():
    """Assign each physical pupil to a role, then sort triangles in native order."""
    document = json.loads((ROOT / "data/derived/messages.json").read_bytes())["messages"]
    csv_rows = defaultdict(list)
    with (ROOT / "data/derived/trigrams.csv").open(newline="", encoding="utf-8") as handle:
        for row in csv.DictReader(handle):
            csv_rows[row["message"]].append(row)
    body_ranks, positions = {}, {}
    pupil_roles = (
        ((0, 0), (0, 1), (1, 2)),
        ((0, 2), (1, 1), (1, 0)),
    )
    for panel in PANELS:
        full_name = ("east" if panel[0] == "E" else "west") + panel[1:]
        data = document[full_name]
        groups = defaultdict(dict)
        for pupil in data["glyphs"]:
            r, c, value = (pupil[key] for key in ("row", "col", "orientation"))
            hemi, order = pupil_roles[r % 2][c % 3]
            assert pupil["x2"] == 2 * c + r % 2 and data["rows"][r][c] == value
            slot = groups[(r // 2, c // 3, hemi)]
            assert order not in slot
            slot[order] = (r, c, value)
        assert len(data["glyphs"]) == sum(map(len, data["rows"]))
        assert len(groups) == len(csv_rows[full_name]) == len(data["trigrams"])
        ranks = []
        coordinates = []
        for index, (key, slot) in enumerate(sorted(groups.items())):
            assert set(slot) == {0, 1, 2}
            triple = tuple(slot[order] for order in range(3))
            digits = "".join(str(point[2]) for point in triple)
            value = int(digits, 5)
            csv_row = csv_rows[full_name][index]
            actual = data["trigrams"][index]
            assert csv_row["digits_base5"] == digits and int(csv_row["value"]) == value
            assert int(csv_row["index"]) == index and int(csv_row["row_pair"]) == key[0]
            assert csv_row["type"] == ("up", "down")[key[2]]
            assert actual["coordinates"] == [list(point[:2]) for point in triple]
            assert data["values"][index] == value and actual["value"] == value
            ranks.append(value)
            coordinates.append(triple)
        assert ranks[1] == 66
        body_ranks[panel], positions[panel] = ranks[1:], coordinates[1:]
    return body_ranks, positions


def read_atlas():
    path = ROOT / "notes/EYE_PASSAGE_CONTEXT_ATLAS_20261029.md"
    section = path.read_text(encoding="utf-8").split("## Passage table")[1].split("## Context")[0]
    rows = {}
    for line in section.splitlines():
        if line.startswith("| P"):
            _, identifier, endpoints, offset, width, *_ = (field.strip() for field in line.split("|"))
            regions = []
            for region in endpoints.split(" / "):
                panel, indices = region.split(" ")
                start, stop = map(int, indices.strip("[)").split(","))
                assert stop - start == int(width)
                regions.append((panel, start, stop))
            assert regions[1][1] - regions[0][1] == int(offset)
            rows[identifier] = tuple(regions)
    assert list(rows) == [f"P{i:02d}" for i in range(1, 19)]
    return rows


def exact_score(edges):
    best = 0
    for pairs in edges.values():
        n = len(pairs)
        for count in range(best + 1, min(n, 4) + 1):
            if any(len({panel for edge in group for panel in edge}) == 2 * count
                   for group in combinations(pairs, count)):
                best = count
    return best


def scrambled(forms, seed):
    rng = Random(seed)
    result = {}
    for kind in UNITS:
        lines = []
        for words in forms[kind]:
            row = []
            for word in words:
                permutation = list(range(len(word)))
                rng.shuffle(permutation)
                row.extend(word[k] for k in permutation)
            lines.extend(row)
        result[kind] = kernel(lines)
    return result


def verify_eye():
    started = perf_counter()
    receipt = load("screen.json")
    forms = sources()
    ranks, physical = physical_bodies()
    atlas = read_atlas()
    for path, digest in receipt["hashes"].items():
        assert path in {
            "data/derived/trigrams.csv", "data/derived/messages.json",
            "notes/EYE_PASSAGE_CONTEXT_ATLAS_20261029.md",
            "notes/gather/GATHER_2253.md", "data/reference_texts/kalevala_finnish_pg7000.txt",
        }
        assert sha256((ROOT / path).read_bytes()).hexdigest() == digest
    for left, right in atlas.values():
        assert kernel(ranks[left[0]][left[1]:left[2]]) == kernel(ranks[right[0]][right[1]:right[2]])
    reviewed = {}
    equality_rows = defaultdict(list)
    results, details, edges = defaultdict(Counter), [], defaultdict(set)
    for row in receipt["observed"]["rows"]:
        site = row["site"]
        kind, chart = row["arm"].split("/")
        clock = int(chart == "clock")
        identifier, reverse, offset = site["row"], site["swap"], site["offset"]
        key = (identifier, reverse, offset, kind, chart)
        assert key not in reviewed
        reviewed[key] = True
        regions = atlas[identifier][::-1] if reverse else atlas[identifier]
        for loc, region, leg in zip((site["eagle"], site["hawk"]), regions, forms[kind]):
            panel, lower, upper = region
            assert loc == [panel, lower + offset]
            assert loc[1] + len(flatten(leg)) <= upper
        forecasts = check_grade(row, site, forms[kind], clock, ranks)
        ep, es = site["eagle"]
        hp, hs = site["hawk"]
        _, _, residues = site_result(site, forms[kind], clock, ranks)
        edge = tuple(sorted((ep, hp)))
        equality_rows[(kind, chart)].append((kernel(residues), edge))
        results[row["arm"]][row["state"]] += 1
        if row["state"] == "pass":
            edges[row["arm"]].add(edge)

        locations = [(ep, es + i) for i in range(len(flatten(forms[kind][0])))]
        locations.extend((hp, hs + i) for i in range(len(flatten(forms[kind][1]))))
        conflict = row["conflict"]
        witness = None
        if conflict is not None:
            members = [locations[i] for i in conflict[:2]]
            witness = [
                dict(panel=body, body_index=index, csv_index=index + 1, pupils=physical[body][index],
                     rank=ranks[body][index], residue=residues[in_span])
                for (body, index), in_span in zip(members, conflict[:2])
            ]
        details.append(dict(
            setting=key,
            state=row["state"],
            conflict=witness,
            forecasts=[
                dict(eagle=[ep, es + i, physical[ep][es + i]], hawk=[hp, hs + j, physical[hp][hs + j]],
                     expected_rank=expected, observed_rank=observed)
                for i, j, expected, observed in forecasts
            ],
        ))

    full_menu = set(product(atlas, (False, True), (0, 4), UNITS, ("raw", "clock")))
    assert full_menu == reviewed.keys() and len(full_menu) == receipt["settings"]
    assert results == receipt["observed"]["counts"]
    assert exact_score(edges) == receipt["observed"]["score"]
    null_scores = []
    for seed in receipt["draw_seeds"]:
        kernels = scrambled(forms, seed)
        hits = {}
        for arm, comparisons in equality_rows.items():
            hits[arm] = {edge for kernel_, edge in comparisons if kernel_ == kernels[arm[0]]}
        null_scores.append(exact_score(hits))
    assert null_scores == receipt["draw_scores"]
    assert (1 + sum(score >= exact_score(edges) for score in null_scores)) / 400 == receipt["tail"]
    forecasts = sum(len(row["forecasts"]) for row in details)
    save("physical_replay.json", dict(
        checked_raw_glyphs=sum(len(body) + 1 for body in ranks.values()),
        checked_pupils=3 * sum(len(body) + 1 for body in ranks.values()),
        settings=len(reviewed), forecast_count=forecasts, null_settings=len(reviewed) * len(null_scores),
        conflict_certificates=sum(r["conflict"] is not None for r in details),
        counts=results, details=details, seconds=perf_counter() - started,
    ))
    print(f"Independent replay: {len(reviewed)} Eye decisions, {forecasts} physical forecasts, "
          f"{len(null_scores) * len(reviewed)} null decisions")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("plants", "eyes"))
    stage = parser.parse_args().stage
    (verify_plants if stage == "plants" else verify_eye)()


if __name__ == "__main__":
    main()
