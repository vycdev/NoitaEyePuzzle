"""Rebuild the W361 experiment from raw saved pupil rows and equality partitions."""

import argparse
from collections import Counter
import csv
import hashlib
from itertools import accumulate, combinations, permutations, product
import json
from pathlib import Path
import random
import re
import time

from scripts.work.W281.replay import physical_cells
from scripts.work.W328.replay import phonology, rune_source


ROOT = Path(__file__).resolve().parents[3]
OUT = ROOT / "results/work/W361"
PANELS = ("E1", "W1", "E2", "W2", "E3", "W3", "E4", "W4", "E5")
PROFILES = ("letters", "older", "open")
FAMILIES = ("row", "atlas")
FLOOR = {"letters": 4, "older": 2, "open": 2}


def plain(value):
    return json.loads(json.dumps(value))


def load_inputs():
    json_path = ROOT / "data/derived/messages.json"
    csv_path = ROOT / "data/derived/trigrams.csv"
    atlas_path = ROOT / "notes/EYE_PASSAGE_CONTEXT_ATLAS_20261029.md"
    data = json.loads(json_path.read_bytes())["messages"]
    atlas = atlas_path.read_text(encoding="utf-8")
    canonical = {}
    with csv_path.open(encoding="utf-8", newline="") as handle:
        for row in csv.DictReader(handle):
            canonical[row["message"], int(row["index"])] = (
                int(row["row_pair"]), row["type"], row["digits_base5"], int(row["value"])
            )
    bodies, intervals, points = {}, {}, {}
    for name in PANELS:
        json_name = ("east" if name[0] == "E" else "west") + name[1]
        message = data[json_name]
        rows = message["rows"]
        cells = physical_cells(rows)
        assert cells == message["trigrams"]
        assert len(cells) == len(message["values"])
        for i, cell in enumerate(cells):
            digits = "".join(str(digit) for digit in cell["digits"])
            row = canonical.pop((json_name, i))
            assert row == (cell["row_pair"], cell["type"], digits, message["values"][i])
            assert row[-1] == int(digits, 5)
        widths = [(len(upper) + len(lower)) // 3 for upper, lower in zip(rows[::2], rows[1::2])]
        ends = list(accumulate(widths))
        intervals[name] = [(max(0, begin - 1), end - 1) for begin, end in zip([0] + ends, ends)]
        bodies[name] = tuple(cell["value"] for cell in cells[1:])
        points[name] = cells[1:]
        assert intervals[name][-1][-1] == len(bodies[name])
    assert not canonical
    pattern = (r"^\| (P\d{2}) \| ([EW]\d) \[(\d+),(\d+)\) / "
               r"([EW]\d) \[(\d+),(\d+)\) \|")
    passages = [(key, [(a, int(lo), int(hi)), (b, int(other_lo), int(other_hi))])
                for key, a, lo, hi, b, other_lo, other_hi in re.findall(pattern, atlas, flags=re.M)]
    assert len(passages) == 18
    fingerprints = {}
    for path in (json_path, csv_path, atlas_path):
        blob = path.read_bytes()
        fingerprints[str(path.relative_to(ROOT))] = {
            "bytes": len(blob), "sha256": hashlib.sha256(blob).hexdigest(),
        }
    return bodies, intervals, passages, points, fingerprints


def independent_source():
    rune = rune_source()[17]
    matches = [
        (a, b, (tuple(word.upper() for word in first), tuple(word.upper() for word in second)))
        for (a, first), (b, second) in zip(rune, rune[1:])
        if " ".join(first) == "sain sanat salasta ilmi" and " ".join(second) == "julki luottehet lovesta"
    ]
    assert len(matches) == 1
    first, second, words = matches[0]
    assert second == first + 1
    return (first, second), words


def independent_tokenize(words, profile):
    if profile == "letters":
        return tuple(tuple(character for word in line for character in word) for line in words)
    return tuple(
        tuple(text.upper() for word in line for text, _ in phonology(word.lower(), profile))
        for line in words
    )


def arrange(widths, sizes, intervals, passages):
    n, m = widths
    row_sites, atlas_sites = set(), set()
    row_records, atlas_records = [], []
    row_pairs, atlas_pairs = {}, {}
    for physical_row in range(1, max(map(len, intervals.values())) - 1):
        sites = []
        for panel in PANELS:
            bounds = intervals[panel]
            if physical_row + 1 >= len(bounds):
                continue
            start, second = bounds[physical_row]
            if start < 24:
                continue
            assert second == bounds[physical_row + 1][0]
            site = panel, start, second
            reasons = []
            if start + n > second:
                reasons.append("head_crosses_second_start")
            if second + m > sizes[panel]:
                reasons.append("tail_overruns_body")
            row_records.append({
                "site": site, "ordinal": physical_row, "reasons": reasons,
                "tail_in_pair": second + m <= bounds[physical_row + 1][1],
            })
            if not reasons:
                sites.append(site)
                row_sites.add(site)
        for pair in combinations(sorted(sites), 2):
            row_pairs.setdefault(pair, []).append(physical_row)
    for name, legs in passages:
        pair = []
        for panel, start, end in legs:
            site = panel, start, start + n
            reasons = []
            if start < 24:
                reasons.append("pre_mask")
            if start + n + m > sizes[panel]:
                reasons.append("tail_overruns_body")
            atlas_records.append({
                "site": site, "entry": name, "reasons": reasons, "inside_leg": start + n + m <= end,
            })
            if not reasons:
                pair.append(site)
                atlas_sites.add(site)
        if len(pair) == 2:
            atlas_pairs.setdefault(tuple(sorted(pair)), []).append(name)
    row_records.sort(key=lambda row: (PANELS.index(row["site"][0]), row["ordinal"]))
    return {
        "row": (row_sites, row_pairs, row_records),
        "atlas": (atlas_sites, atlas_pairs, atlas_records),
    }


def projection(bodies, site, tokens):
    panel, a, b = site
    positions = [a + i for i in range(len(tokens[0]))] + [b + i for i in range(len(tokens[1]))]
    return tuple(bodies[panel][i] for i in positions)


def first_conflict(text, glyphs, lo, hi):
    for j in range(lo, hi):
        same_text = next((i for i in range(j) if text[i] == text[j]), None)
        if same_text is not None and glyphs[same_text] != glyphs[j]:
            return {"offset": j, "related": same_text, "kind": "forward"}
        same_glyph = next((i for i in range(j) if glyphs[i] == glyphs[j]), None)
        if same_glyph is not None and text[same_glyph] != text[j]:
            return {"offset": j, "related": same_glyph, "kind": "inverse"}
    return None


def signature(sequence):
    return tuple(sequence.index(token) for token in sequence)


def check_arm(bodies, tokens, floor, menu, recorded=None):
    sites, pairs, origins = menu
    head, ending = tokens
    text = head + ending
    split = len(head)
    head_signature, joint_signature = signature(head), signature(text)
    raw = {site: projection(bodies, site, tokens) for site in sites}
    complete = {site for site, glyphs in raw.items() if signature(glyphs) == joint_signature}
    high_floor = sum(token in head for token in ending) >= floor
    successes = {pair for pair in pairs if pair[0] in complete and raw[pair[0]] == raw[pair[1]]}
    if recorded is None:
        return len(successes) if high_floor else 0

    assert plain(origins) == recorded["origins"]
    assert len(sites) == recorded["placements"]
    assert len(pairs) == recorded["pair_count"]
    assert len(successes) == recorded["success_count" if high_floor else "complete_unqualified_pairs"]
    assert recorded["successes"] == plain(sorted(successes) if high_floor else [])
    trace_sites = {}
    head_count = floor_count = 0
    for trace in recorded["local_traces"]:
        site = tuple(trace["site"])
        glyphs = raw[site]
        assert list(glyphs) == trace["glyphs"]
        head_fit = signature(glyphs[:split]) == head_signature
        first = first_conflict(text, glyphs, 0, split)
        assert first == trace["head_conflict"]
        assert head_fit == (first is None)
        if head_fit:
            head_count += 1
            forecast = [
                (j, glyphs[head.index(token)], glyphs[j])
                for j, token in enumerate(ending, split) if token in head
            ]
            prediction_floor = sum(expected == actual for _, expected, actual in forecast) >= floor
            floor_count += prediction_floor
            assert plain(forecast) == trace["forecast"]
            assert prediction_floor == trace["floor_ok"]
            second = first_conflict(text, glyphs, split, len(text))
            assert second == trace["tail_conflict"]
            assert (second is None) == (site in complete)
        else:
            assert trace["forecast"] == [] and trace["tail_conflict"] is None and not trace["floor_ok"]
        if site in complete:
            inverse = dict(zip(glyphs, text))
            forward = {token: glyph for glyph, token in inverse.items()}
            assert forward == trace["chart"]
            assert tuple(inverse[glyph] for glyph in glyphs) == text
            assert tuple(forward[token] for token in text) == glyphs
        else:
            assert trace["chart"] is None
        trace_sites[site] = trace
    assert set(trace_sites) == sites
    assert recorded["head_fits"] == head_count
    assert recorded["old_floor_fits"] == floor_count
    assert recorded["local_fits"] == len(complete)
    assert recorded["qualified_local_fits"] == (len(complete) if high_floor else 0)
    seen = set()
    for direction in recorded["directions"]:
        a, b = tuple(direction["train"]), tuple(direction["predict"])
        assert a != b and a[0] != b[0]
        assert direction["origins"] == pairs[tuple(sorted((a, b)))]
        seen.add((a, b))
        assert (a in complete) == direction["scored"]
        mismatch = next((i for i, (x, y) in enumerate(zip(raw[a], raw[b])) if x != y), None)
        assert direction["first_mismatch"] == (mismatch if a in complete else None)
        assert direction["exact"] == (a in complete and mismatch is None)
        assert direction["qualified"] == (direction["exact"] and high_floor)
        if direction["exact"]:
            key = trace_sites[a]["chart"]
            assert tuple(key[token] for token in text) == raw[b]
    assert seen == {direction for pair in pairs for direction in (pair, pair[::-1])}
    return len(successes) if high_floor else 0


def independent_counts(bodies, templates, floors, menus):
    return {
        profile: {family: check_arm(bodies, parsed, floors[profile], menus[profile][family])
                  for family in FAMILIES}
        for profile, parsed in templates.items()
    }


def maximum(arms):
    return max(value for family in arms.values() for value in family.values())


def independent_rng(role):
    seed = int(hashlib.sha256(("W361|" + role).encode("ascii")).hexdigest(), 16)
    return random.Random(seed)


def independent_plant(sizes, templates, role, pair, expected_menu):
    rng = independent_rng(role)
    assert pair == expected_menu[rng.randrange(len(expected_menu))]
    background = {}
    for panel in PANELS:
        values = [66]
        while len(values) < sizes[panel]:
            draw = rng.randrange(82)
            labels = list(range(83))
            labels.remove(values[-1])
            values.append(labels[draw])
        background[panel] = tuple(values)
    first, second = templates
    letters = sorted(set(first + second))
    left = dict(zip(letters, rng.sample(range(83), len(letters))))
    right = dict(zip(letters, rng.sample(range(83), len(letters))))

    def populate(second_chart):
        copy = dict(background)
        for site, key in zip(pair, (left, second_chart)):
            panel, head, tail = site
            body = list(background[panel])
            for start, line in ((head, first), (tail, second)):
                for i, symbol in enumerate(line):
                    body[start + i] = key[symbol]
            copy[panel] = tuple(body)
            assert projection(copy, site, templates) == tuple(key[symbol] for symbol in first + second)
        return copy

    return populate(left), populate(right), left, right


def check_reference(receipt):
    lines, words = independent_source()
    assert list(lines) == receipt["source"]["line_numbers"]
    assert plain(words) == receipt["source"]["words"]
    source_path = ROOT / "data/reference_texts/kalevala_finnish_pg7000.txt"
    raw = source_path.read_bytes()
    assert hashlib.sha256(raw).hexdigest() == receipt["source"]["sha256"]
    assert len(raw) == receipt["source"]["bytes"]
    assert [raw.decode("utf-8-sig").splitlines()[i - 1] for i in lines] == receipt["source"]["printed"]
    templates = {profile: independent_tokenize(words, profile) for profile in PROFILES}
    for profile, (head, tail) in templates.items():
        metadata = receipt["profiles"][profile]
        assert plain((head, tail)) == metadata["tokens"]
        assert list(map(len, (head, tail))) == metadata["widths"]
        assert sorted(set(tail).intersection(head)) == metadata["old_types"]
        assert [i for i, token in enumerate(tail) if token in head] == metadata["old_offsets"]
        assert metadata["head_surplus"] == len(head) - len(Counter(head))
        assert metadata["combined_surplus"] == len(head + tail) - len(Counter(head + tail))
        assert plain([(k, i, i + 1, a) for k, line in enumerate((head, tail))
                      for i, (a, b) in enumerate(zip(line, line[1:])) if a == b]) == metadata["adjacent_doubles"]
    return words, templates


def replay():
    started = time.perf_counter()
    receipt = json.loads((OUT / "primary.json").read_bytes())
    words, templates = check_reference(receipt)
    bodies, intervals, passages, points, fingerprints = load_inputs()
    assert receipt["input_receipts"] == fingerprints
    assert receipt["row_intervals"] == plain({
        panel: dict(enumerate(bounds)) for panel, bounds in intervals.items()
    })
    assert receipt["no_double"] == {p: not any(x == y for x, y in zip(body, body[1:]))
                                     for p, body in bodies.items()}
    sizes = {panel: len(body) for panel, body in bodies.items()}
    assert sizes == receipt["body_sizes"]
    menus = {profile: arrange(tuple(map(len, tokens)), sizes, intervals, passages)
             for profile, tokens in templates.items()}
    actual = {
        profile: {family: check_arm(bodies, parsed, FLOOR[profile], menus[profile][family],
                                   receipt["eye"][profile][family])
                  for family in FAMILIES}
        for profile, parsed in templates.items()
    }
    assert maximum(actual) == receipt["eye_max"]
    exact_scores = {}
    all_orders = product(permutations(range(4)), permutations(range(3)))
    for expected, row in zip(all_orders, receipt["exact_orders"]):
        order = tuple(tuple(index) for index in row["order"])
        assert order == expected
        permuted = tuple(tuple(line[i] for i in indexes) for line, indexes in zip(words, order))
        assert [Counter(line) for line in permuted] == [Counter(line) for line in words]
        parsed = {profile: independent_tokenize(permuted, profile) for profile in PROFILES}
        check = independent_counts(bodies, parsed, FLOOR, menus)
        assert check == row["arms"]
        assert maximum(check) == row["max"]
        exact_scores[order] = row
    assert len(exact_scores) == len(receipt["exact_orders"]) == 144
    assert receipt["exact_tail"] == {
        "at_least": sum(row["max"] >= receipt["eye_max"] for row in exact_scores.values()),
        "total": len(exact_scores),
    }
    shuffle_rng = independent_rng("primary|word_order")
    for row in receipt["shuffles"]:
        order = (tuple(shuffle_rng.sample(range(4), 4)), tuple(shuffle_rng.sample(range(3), 3)))
        assert exact_scores[order] == row
    size = len(receipt["shuffles"])
    exceed = sum(row["max"] >= receipt["eye_max"] for row in receipt["shuffles"])
    assert size == 399
    assert receipt["tail"] == {"at_least": exceed, "total": size, "inclusive": (exceed + 1) / (size + 1)}
    for plant in receipt["plants"]:
        family = plant["family"]
        pair = tuple(tuple(site) for site in plant["pair"])
        positive, negative, shared, independent = independent_plant(
            sizes, templates["letters"], f"primary|plant|letters|{plant['trial']}",
            pair, sorted(menus["letters"][family][1]),
        )
        assert shared == plant["shared_key"] and independent == plant["independent_key"]
        for packet, kind in ((positive, "positive"), (negative, "control")):
            grades = independent_counts(packet, templates, FLOOR, menus)
            assert grades == plant[f"{kind}_arms"]
            assert maximum(grades) == plant[f"{kind}_max"]
        width = templates["letters"]
        assert (projection(positive, pair[0], width) == projection(positive, pair[1], width)) == plant["true"]
        assert plant["control"] == (plant["control_max"] > 0)

    return {
        "source_lines": list(receipt["source"]["line_numbers"]),
        "raw_trigrams": sum(len(values) + 1 for values in points.values()),
        "trigram_pupils": 3 * sum(len(values) + 1 for values in points.values()),
        "local_traces": sum(arm["placements"] for setting in receipt["eye"].values() for arm in setting.values()),
        "directed_traces": sum(len(arm["directions"]) for setting in receipt["eye"].values()
                               for arm in setting.values()),
        "shuffles": size, "exact_orders": len(exact_scores), "plant_packets": 2 * len(receipt["plants"]),
        "elapsed_seconds": time.perf_counter() - started,
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--force", action="store_true", help="regenerate this item's own receipt")
    args = parser.parse_args()
    result = replay()
    with (OUT / "replay.json").open("w" if args.force else "x", encoding="utf-8") as handle:
        json.dump(result, handle, sort_keys=True)
        handle.write("\n")
    print(json.dumps(result))
