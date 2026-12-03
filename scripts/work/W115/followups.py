"""All-offset robustness and a conditioned whole-menu distance comparison."""

import csv
import io
import json
import random
import sys
from collections import Counter, defaultdict
from dataclasses import dataclass
from hashlib import sha256
from itertools import combinations, product
from time import perf_counter

from .screen import BODY_NAMES, CSV_NAMES, QUOTES, ROOT, STARTS, fit, forms, utc

sys.path.insert(0, str(ROOT / "scripts/work/W095"))
from scripts.work.W095.transfer_controls import Unit, adjacency_null

OUTPUT = ROOT / "results/work/W115"
NULL_SEED = 2026120311699
NULL_REPLAYS = (0, 199, 398)


def read_physical_bodies():
    paths = [ROOT / "data/derived" / name for name in ("messages.json", "trigrams.csv")]
    raw_json, raw_csv = [path.read_bytes() for path in paths]
    source = json.loads(raw_json)["messages"]
    by_csv_name = defaultdict(list)
    for row in csv.DictReader(io.StringIO(raw_csv.decode())):
        rows = by_csv_name[row["message"]]
        assert int(row["index"]) == len(rows)
        rows.append(row)

    bodies, body_cells = {}, {}
    for panel, name in zip(BODY_NAMES, CSV_NAMES):
        entry = source[name]
        used, records = set(), []
        for r, line in enumerate(entry["rows"]):
            if r % 2:
                continue
            for c in range(len(line)):
                if c % 3 == 0:
                    coordinates = ((r, c), (r, c + 1), (r + 1, c))
                    direction = "up"
                elif c % 3 == 2:
                    coordinates = ((r + 1, c), (r + 1, c - 1), (r, c))
                    direction = "down"
                else:
                    continue
                assert used.isdisjoint(coordinates)
                used.update(coordinates)
                digits = "".join(str(entry["rows"][row][col]) for row, col in coordinates)
                glyph = int(digits, 5)
                index = len(records)
                csv_row = by_csv_name[name][index]
                assert (digits, glyph, direction, r // 2) == (
                    csv_row["digits_base5"], int(csv_row["value"]), csv_row["type"], int(csv_row["row_pair"]))
                assert entry["values"][index] == glyph
                assert entry["trigrams"][index]["coordinates"] == [list(pair) for pair in coordinates]
                records.append({"stored_index": index, "coordinates": coordinates, "digits": digits, "glyph": glyph})
        assert len(records) == len(by_csv_name[name]) == len(entry["trigrams"])
        assert used == {(r, c) for r, row in enumerate(entry["rows"]) for c in range(len(row))}
        body_cells[panel] = records[1:]
        bodies[panel] = tuple(record["glyph"] for record in body_cells[panel])
    hashes = {path.name: sha256(raw).hexdigest() for path, raw in zip(paths, (raw_json, raw_csv))}
    return bodies, body_cells, hashes


def position_counts(text, glyphs):
    groups = defaultdict(Counter)
    for letter, glyph in zip(text, glyphs):
        groups[glyph][letter] += 1
    return groups


def majority_distance(text, glyphs):
    return len(text) - sum(max(counts.values()) for counts in position_counts(text, glyphs).values())


def pairwise_cover_distance(text, glyphs):
    """Find a minimum vertex cover of each conflicting repeated-glyph component."""
    positions = defaultdict(list)
    for index, glyph in enumerate(glyphs):
        positions[glyph].append(index)
    distance = 0
    for members in positions.values():
        if len(members) < 2:
            continue
        edges = [(1 << i) | (1 << j) for i, j in combinations(range(len(members)), 2)
                 if text[members[i]] != text[members[j]]]
        if edges:
            ordered_masks = sorted(range(1, 1 << len(members)), key=lambda mask: bin(mask).count("1"))
            cover = next(mask for mask in ordered_masks if all(edge & mask for edge in edges))
            distance += bin(cover).count("1")
    return distance


def single_omissions(text, glyphs, omit_quote):
    if omit_quote:
        assert len(text) == len(glyphs) + 1
        return tuple(j for j in range(len(text)) if not majority_distance(text[:j] + text[j + 1:], glyphs))
    assert len(glyphs) == len(text) + 1
    return tuple(j for j in range(len(glyphs)) if not majority_distance(text, glyphs[:j] + glyphs[j + 1:]))


def mask_omissions(text, glyphs, omit_quote):
    """A pair's endpoints shift together, separately or never as the skip moves."""
    n = min(len(text), len(glyphs))
    full = (1 << (n + 1)) - 1
    allowed = full
    if omit_quote:
        fixed, shifted = glyphs, text
    else:
        fixed, shifted = text, glyphs
    for i, j in combinations(range(n), 2):
        fixed_equal = fixed[i] == fixed[j]
        if fixed_equal != omit_quote:
            continue
        low, middle, high = (1 << (i + 1)) - 1, (1 << (j + 1)) - 1, full
        if (shifted[i + 1] == shifted[j + 1]) != omit_quote:
            allowed &= ~low
        if (shifted[i] == shifted[j + 1]) != omit_quote:
            allowed &= ~(middle ^ low)
        if (shifted[i] == shifted[j]) != omit_quote:
            allowed &= ~(high ^ middle)
        if not allowed:
            return ()
    return tuple(j for j in range(n + 1) if allowed & (1 << j))


def exhaustive_tiny():
    counts = Counter()
    for n in range(1, 7):
        alphabet = list(product(range(2), repeat=n))
        for a, b in product(alphabet, repeat=2):
            assert majority_distance(a, b) == pairwise_cover_distance(a, b)
            counts["equal_length"] += 1
            for omit_quote, text, glyphs in ((True, a, b[:-1]), (False, a[:-1], b)):
                assert single_omissions(text, glyphs, omit_quote) == mask_omissions(text, glyphs, omit_quote)
                counts["omission_vectors"] += 1
    return dict(counts)


def conflicts(text, cells):
    return [{"positions": (i, j), "characters": (text[i], text[j]), "physical_cells": (cells[i], cells[j])}
            for i, j in combinations(range(len(text)), 2)
            if cells[i]["glyph"] == cells[j]["glyph"] and text[i] != text[j]]


def sweep(bodies, body_cells):
    by_form = {}
    witness_cells = {}
    for form in forms(QUOTES):
        for role, text in (("loon", form.loon), ("eggs", form.eggs)):
            width = len(text)
            distances = Counter()
            minima, swaps = [], []
            capped_exact = []
            indels = {"quote_omission": [], "extra_glyph": []}
            indel_totals = Counter()
            per_panel = {}
            for panel, body in bodies.items():
                panel_distances = Counter()
                for start in range(len(body) - width + 1):
                    glyphs = body[start:start + width]
                    distance = majority_distance(text, glyphs)
                    assert pairwise_cover_distance(text, glyphs) == distance
                    panel_distances[distance] += 1
                    distances[distance] += 1
                    if not minima or distance <= minima[0][0]:
                        if minima and distance < minima[0][0]:
                            minima = []
                        minima.append((distance, panel, start))
                    if distance <= 1:
                        swaps.append((panel, start, distance))
                    if fit(text, glyphs)[0] is not None:
                        assert not distance
                        capped_exact.append((panel, start))
                per_panel[panel] = dict(panel_distances)
                for label, glyph_width, omit in (("quote_omission", width - 1, True), ("extra_glyph", width + 1, False)):
                    for start in range(len(body) - glyph_width + 1):
                        glyphs = body[start:start + glyph_width]
                        answer = single_omissions(text, glyphs, omit)
                        assert answer == mask_omissions(text, glyphs, omit)
                        indel_totals[f"{label}_windows"] += 1
                        indel_totals[f"{label}_skip_trials"] += max(width, glyph_width)
                        for skip in answer:
                            cells = body_cells[panel][start:start + glyph_width]
                            remain = cells if omit else cells[:skip] + cells[skip + 1:]
                            remain_text = text[:skip] + text[skip + 1:] if omit else text
                            assert not conflicts(remain_text, remain)
                            indels[label].append({"panel": panel, "start": start, "skip": skip})
                            for record in cells:
                                witness_cells[panel, record["stored_index"]] = {"panel": panel, **record}
            by_form[f"{role}_{form.arm}"] = {
                "length": width, "histogram": dict(distances), "per_panel_histograms": per_panel,
                "capped_exact": capped_exact, "distance_at_most_one": swaps,
                "minimum": minima[0][0], "minimum_witnesses": [
                    {"panel": panel, "start": start,
                     "conflicts": conflicts(text, body_cells[panel][start:start + width])}
                    for _, panel, start in minima], "indel_totals": dict(indel_totals), "indel_witnesses": indels,
            }
    return by_form, list(witness_cells.values())


@dataclass(frozen=True)
class WindowProfile:
    start: int
    depth: int
    groups: dict
    maxima: dict


def profiles(body, text):
    rows = []
    for start in STARTS:
        glyphs = body[start:start + len(text)]
        if len(glyphs) == len(text):
            groups = position_counts(text, glyphs)
            maxima = {glyph: max(counts.values()) for glyph, counts in groups.items()}
            rows.append(WindowProfile(start, len(text) - sum(maxima.values()), groups, maxima))
    return sorted(rows, key=lambda row: row.depth)


def merged_distance(loon, eggs, upper):
    distance = loon.depth + eggs.depth
    for glyph, left in loon.groups.items():
        right = eggs.groups.get(glyph)
        if right:
            before = loon.maxima[glyph] + eggs.maxima[glyph]
            after = max(loon.maxima[glyph], eggs.maxima[glyph],
                        max(count + right.get(char, 0) for char, count in left.items()))
            distance += before - after
            if distance >= upper:
                break
    return distance


def distance_edges(bodies, quotes):
    edges = {}
    for form in forms(quotes):
        left = {panel: profiles(body, form.loon) for panel, body in bodies.items()}
        right = {panel: profiles(body, form.eggs) for panel, body in bodies.items()}
        for origin, target in product(bodies, repeat=2):
            if origin == target:
                continue
            key = tuple(sorted((origin, target)))
            upper = edges.get(key, (float("inf"),))[0]
            for loon in left[origin]:
                for eggs in right[target]:
                    if loon.depth + eggs.depth >= upper:
                        break
                    cost = merged_distance(loon, eggs, upper)
                    if cost < upper:
                        edges[key] = cost, form.arm, origin, loon.start, target, eggs.start
                        upper = cost
    return edges


def replay_edges(bodies, quotes):
    costs = {}
    count = 0
    for form in forms(quotes):
        for origin, target, loon_start, egg_start in product(bodies, bodies, STARTS, STARTS):
            if origin == target:
                continue
            loon = bodies[origin][loon_start:loon_start + len(form.loon)]
            eggs = bodies[target][egg_start:egg_start + len(form.eggs)]
            if len(loon) == len(form.loon) and len(eggs) == len(form.eggs):
                cost = pairwise_cover_distance(form.loon + form.eggs, loon + eggs)
                key = tuple(sorted((origin, target)))
                costs[key] = min(cost, costs.get(key, cost))
                count += 1
    return costs, count


def disjoint_distance(edges):
    ordered = sorted(edges, key=lambda edge: (edges[edge][0], edge))
    for index, edge in enumerate(ordered[1:], 1):
        other = next((other for other in ordered[:index] if set(edge).isdisjoint(other)), None)
        if other is not None:
            return edges[edge][0], (edge, other)
    raise ValueError("pair-cost menu has no two disjoint edges")


def verify_distance(edges, value):
    assert value == min(max(edges[first][0], edges[second][0]) for first, second in combinations(edges, 2)
                        if set(first).isdisjoint(second))


def conditional_null(bodies):
    rng = random.Random(NULL_SEED)
    quotes = [Unit(role, "game", quote) for role, quote in zip(("loon", "eggs"), QUOTES)]
    observed_edges = distance_edges(bodies, QUOTES)
    observed_cost, observed_matching = disjoint_distance(observed_edges)
    verify_distance(observed_edges, observed_cost)
    replay_costs, replayed = replay_edges(bodies, QUOTES)
    assert replay_costs == {key: value[0] for key, value in observed_edges.items()}

    draws = []
    for index in range(399):
        pair = [adjacency_null(quote, rng) for quote in quotes]
        null = tuple(unit.text for unit, _ in pair)
        edges = distance_edges(bodies, null)
        cost, _ = disjoint_distance(edges)
        verify_distance(edges, cost)
        if index in NULL_REPLAYS:
            replay_costs, replay_count = replay_edges(bodies, null)
            assert replay_costs == {key: value[0] for key, value in edges.items()}
            replayed += replay_count
        draws.append({"quotes": null, "proposals": [tries for _, tries in pair], "cost": cost})

    return {"seed": NULL_SEED, "observed_cost": observed_cost, "observed_matching": observed_matching,
            "observed_edges": list(observed_edges.values()), "pairs_replayed": replayed,
            "draws": draws, "null_histogram": dict(Counter(draw["cost"] for draw in draws)),
            "inclusive_lower_tail": [1 + sum(draw["cost"] <= observed_cost for draw in draws), 1 + len(draws)]}


def main():
    started, clock = utc(), perf_counter()
    if sys.argv[1:] == ["--sweep"]:
        tiny = exhaustive_tiny()
        bodies, cells, hashes = read_physical_bodies()
        outcomes, indel_cells = sweep(bodies, cells)
        result = {"tiny": tiny, "forms": outcomes, "indel_physical_cells": indel_cells,
                  "physical_trigrams": sum(map(len, cells.values())) + len(cells)}
        filename = "all_starts.json"
        print(json.dumps({arm: {"minimum": row["minimum"], "histogram": row["histogram"],
                                "indels": {key: len(found) for key, found in row["indel_witnesses"].items()}}
                          for arm, row in outcomes.items()}))
    elif sys.argv[1:] == ["--conditional-null"]:
        bodies, _, hashes = read_physical_bodies()
        result = conditional_null(bodies)
        filename = "conditional_null.json"
        print(json.dumps({key: result[key] for key in ("observed_cost", "observed_matching", "null_histogram",
                                                       "pairs_replayed", "inclusive_lower_tail")}))
    else:
        raise SystemExit("specify --sweep or --conditional-null")
    result.update(started_utc=started, finished_utc=utc(), wall_seconds=perf_counter() - clock,
                  input_sha256=hashes, script_sha256=sha256(open(__file__, "rb").read()).hexdigest())
    (OUTPUT / filename).write_text(json.dumps(result, ensure_ascii=False, sort_keys=True,
                                             separators=(",", ":")) + "\n")
    print(filename, result["wall_seconds"])


if __name__ == "__main__":
    main()
