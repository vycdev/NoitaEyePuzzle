"""Screen one printed Kalevala couplet at registered paired Eye boundaries."""

import argparse
from collections import defaultdict
from dataclasses import dataclass
import hashlib
from itertools import combinations, groupby, permutations, product
import json
from pathlib import Path
import random
import re
import time
import unicodedata

from scripts.work.W281.inputs import NAMES, atlas_rows, load
from scripts.work.W328.metre import PARSERS, syllabify


ROOT = Path(__file__).resolve().parents[3]
SOURCE = ROOT / "data/reference_texts/kalevala_finnish_pg7000.txt"
RESULTS = ROOT / "results/work/W361"
PROFILES = ("letters", *PARSERS)
FAMILIES = ("row", "atlas")
LIMIT = 24
FROZEN = (("SAIN", "SANAT", "SALASTA", "ILMI"), ("JULKI", "LUOTTEHET", "LOVESTA"))
FLOORS = {"letters": 4, "older": 2, "open": 2}


def rng_for(role):
    digest = hashlib.sha256(f"W361|{role}".encode("ascii")).digest()
    return random.Random(int.from_bytes(digest, "big"))


def normalized_words(line):
    line = unicodedata.normalize("NFC", line)
    return tuple(re.findall("[A-ZÅÄÖ]+", unicodedata.normalize("NFC", line.upper())))


def reference():
    raw = SOURCE.read_bytes()
    lines = raw.decode("utf-8-sig").splitlines()
    begin = next(i for i, line in enumerate(lines) if line.strip() == "Seitsemästoista runo")
    stop = next(i for i, line in enumerate(lines) if line.strip() == "Kahdeksastoista runo")
    cleaned = [normalized_words(line) for line in lines[begin + 1:stop]]
    hits = [begin + 1 + i for i in range(len(cleaned) - 1) if tuple(cleaned[i:i + 2]) == FROZEN]
    assert len(hits) == 1
    i = hits[0]
    return {
        "runo": 17,
        "line_numbers": [i + 1, i + 2],
        "printed": lines[i:i + 2],
        "words": FROZEN,
        "sha256": hashlib.sha256(raw).hexdigest(),
        "bytes": len(raw),
    }


def tokenize(words, profile):
    if profile == "letters":
        return tuple(tuple("".join(line)) for line in words)
    return tuple(
        tuple(syllable.text.upper() for word in line for syllable in syllabify(word.lower(), profile))
        for line in words
    )


def source_properties(tokens):
    first, second = tokens
    old_offsets = [i for i, token in enumerate(second) if token in first]
    return {
        "tokens": tokens,
        "widths": [len(first), len(second)],
        "old_offsets": old_offsets,
        "old_types": sorted(set(first) & set(second)),
        "head_surplus": len(first) - len(set(first)),
        "combined_surplus": len(first) + len(second) - len(set(first + second)),
        "adjacent_doubles": [
            [line, i - 1, i, tokens[line][i]] for line in (0, 1)
            for i in range(1, len(tokens[line])) if tokens[line][i - 1] == tokens[line][i]
        ],
    }


def row_intervals(physical):
    return {
        panel: {
            key: (group[0][0], group[-1][0] + 1)
            for key, items in groupby(enumerate(cells), key=lambda item: item[1]["row_pair"])
            for group in [list(items)]
        }
        for panel, cells in physical.items()
    }


@dataclass(frozen=True, order=True)
class Placement:
    panel: str
    first: int
    second: int

    def key(self):
        return self.panel, self.first, self.second

    def extract(self, packet, widths):
        body = packet[self.panel]
        return body[self.first:self.first + widths[0]] + body[self.second:self.second + widths[1]]


@dataclass
class Menu:
    origins: list
    placements: tuple
    pairs: dict


def build_menus(widths, sizes, rows, atlas):
    first_width, second_width = widths
    row_origins = []
    row_sites = defaultdict(list)
    for panel in NAMES:
        for ordinal, (start, _) in rows[panel].items():
            if ordinal + 1 not in rows[panel] or start < LIMIT:
                continue
            second, second_end = rows[panel][ordinal + 1]
            site = Placement(panel, start, second)
            reasons = []
            if first_width > second - start:
                reasons.append("head_crosses_second_start")
            if second + second_width > sizes[panel]:
                reasons.append("tail_overruns_body")
            row_origins.append({
                "site": site.key(), "ordinal": ordinal, "reasons": reasons,
                "tail_in_pair": second + second_width <= second_end,
            })
            if not reasons:
                row_sites[ordinal].append(site)
    row_pairs = defaultdict(list)
    for ordinal, sites in row_sites.items():
        for pair in combinations(sorted(sites), 2):
            row_pairs[pair].append(ordinal)

    atlas_origins = []
    atlas_sites = set()
    atlas_pairs = defaultdict(list)
    for identifier, legs in atlas:
        legal = []
        for panel, start, end in legs:
            assert 0 <= start < end <= sizes[panel]
            site = Placement(panel, start, start + first_width)
            reasons = []
            if start < LIMIT:
                reasons.append("pre_mask")
            if site.second + second_width > sizes[panel]:
                reasons.append("tail_overruns_body")
            atlas_origins.append({
                "site": site.key(), "entry": identifier, "reasons": reasons,
                "inside_leg": site.second + second_width <= end,
            })
            if not reasons:
                atlas_sites.add(site)
                legal.append(site)
        if len(legal) == 2:
            assert legal[0].panel != legal[1].panel
            atlas_pairs[tuple(sorted(legal))].append(identifier)

    return {
        "row": Menu(row_origins, tuple(sorted({site for sites in row_sites.values() for site in sites})),
                    dict(row_pairs)),
        "atlas": Menu(atlas_origins, tuple(sorted(atlas_sites)), dict(atlas_pairs)),
    }


def inject(tokens, glyphs, start, stop, forward, inverse):
    """Return the first bad binding and leave a witness for each old mapping."""
    for i in range(start, stop):
        token, glyph = tokens[i], glyphs[i]
        if token in forward:
            first = forward[token]
            if glyph != glyphs[first]:
                return {"offset": i, "related": first, "kind": "forward"}
        elif glyph in inverse:
            return {"offset": i, "related": inverse[glyph], "kind": "inverse"}
        else:
            forward[token] = i
            inverse[glyph] = i
    return None


def grade(tokens, glyphs, floor):
    head, tail = tokens
    all_tokens = head + tail
    assert len(all_tokens) == len(glyphs)
    forward, inverse = {}, {}
    first_bad = inject(all_tokens, glyphs, 0, len(head), forward, inverse)
    trace = {
        "head_conflict": first_bad, "forecast": [], "tail_conflict": None,
        "floor_ok": False, "chart": None,
    }
    if first_bad is not None:
        return trace

    predictions = [
        (i, glyphs[forward[token]], glyphs[i])
        for i, token in enumerate(tail, len(head)) if token in forward
    ]
    trace["forecast"] = predictions
    trace["floor_ok"] = sum(expected == actual for _, expected, actual in predictions) >= floor
    trace["tail_conflict"] = inject(all_tokens, glyphs, len(head), len(all_tokens), forward, inverse)
    if trace["tail_conflict"] is None:
        chart = {token: glyphs[index] for token, index in forward.items()}
        assert tuple(chart[token] for token in all_tokens) == glyphs
        assert tuple(all_tokens[inverse[glyph]] for glyph in glyphs) == all_tokens
        trace["chart"] = chart
    return trace


def score_arm(packet, tokens, floor, menu, detail=False):
    widths = tuple(map(len, tokens))
    template = tokens[0] + tokens[1]
    glyphs = {placement: placement.extract(packet, widths) for placement in menu.placements}
    grades = {placement: grade(tokens, data, floor) for placement, data in glyphs.items()}
    successes = []
    directions = []
    unqualified = 0
    for pair, origins in sorted(menu.pairs.items()):
        exact_at_pair = False
        for source, target in (pair, pair[::-1]):
            trace = grades[source]
            chart = trace["chart"]
            if chart is None:
                result = {"first_mismatch": None, "scored": False, "exact": False}
            else:
                predicted = tuple(chart[token] for token in template)
                target_glyphs = glyphs[target]
                mismatch = next(
                    (i for i, (expected, actual) in enumerate(zip(predicted, target_glyphs))
                     if expected != actual), None
                )
                result = {"first_mismatch": mismatch, "scored": True, "exact": mismatch is None}
                if mismatch is None:
                    inverse = {glyph: token for token, glyph in chart.items()}
                    assert tuple(inverse[glyph] for glyph in target_glyphs) == template
                    exact_at_pair = True
            if detail:
                directions.append({
                    "train": source.key(), "predict": target.key(), "origins": origins,
                    "qualified": result["exact"] and trace["floor_ok"], **result,
                })
        if exact_at_pair:
            if grades[pair[0]]["floor_ok"]:
                successes.append(pair)
            else:
                unqualified += 1
    stats = {
        "placements": len(menu.placements),
        "pair_count": len(menu.pairs),
        "head_fits": sum(trace["head_conflict"] is None for trace in grades.values()),
        "old_floor_fits": sum(trace["floor_ok"] for trace in grades.values()),
        "local_fits": sum(trace["chart"] is not None for trace in grades.values()),
        "qualified_local_fits": sum(trace["chart"] is not None and trace["floor_ok"]
                                    for trace in grades.values()),
        "complete_unqualified_pairs": unqualified,
        "success_count": len(successes),
        "successes": [tuple(site.key() for site in pair) for pair in successes],
    }
    if detail:
        stats.update({
            "origins": menu.origins,
            "directions": directions,
            "local_traces": [
                {"site": site.key(), "glyphs": glyphs[site], **grades[site]} for site in menu.placements
            ],
        })
    return stats


def score_packet(packet, templates, floors, menus, detail=False):
    result = {
        profile: {
            family: score_arm(packet, tokens, floors[profile], menus[profile][family], detail)
            for family in FAMILIES
        }
        for profile, tokens in templates.items()
    }
    return result, max(arm["success_count"] for profile in result.values() for arm in profile.values())


def no_double_background(rng, sizes):
    packets = {}
    for panel, size in sizes.items():
        body = [66]
        for _ in range(1, size):
            value = rng.randrange(82)
            body.append(value + int(value >= body[-1]))
        packets[panel] = body
    return packets


def exact_plant(rng, template, sizes, pair):
    """Keep the entire synthetic background except the two registered spans."""
    population = tuple(sorted(set(template[0] + template[1])))
    packets = no_double_background(rng, sizes)
    shared = dict(zip(population, rng.sample(range(83), len(population))))
    independent = dict(zip(population, rng.sample(range(83), len(population))))
    widths = tuple(map(len, template))
    forecast = pair[1]
    for site in pair:
        body = packets[site.panel]
        body[site.first:site.first + widths[0]] = [shared[token] for token in template[0]]
        body[site.second:site.second + widths[1]] = [shared[token] for token in template[1]]
    positive = {panel: tuple(body) for panel, body in packets.items()}
    body = packets[forecast.panel]
    body[forecast.first:forecast.first + widths[0]] = [independent[token] for token in template[0]]
    body[forecast.second:forecast.second + widths[1]] = [independent[token] for token in template[1]]
    negative = {panel: tuple(body) for panel, body in packets.items()}
    return positive, negative, shared, independent


def plant_trials(templates, floors, menus, sizes, profile="letters", stage="primary"):
    plants = []
    families = [family for family in FAMILIES if menus[profile][family].pairs]
    if not families:
        return plants
    for i in range(24):
        rng = rng_for(f"{stage}|plant|{profile}|{i}")
        family = families[i % len(families)]
        pair = rng.choice(sorted(menus[profile][family].pairs))
        positive, negative, shared, independent = exact_plant(rng, templates[profile], sizes, pair)
        true_result, true_max = score_packet(positive, templates, floors, menus)
        false_result, false_max = score_packet(negative, templates, floors, menus)
        pair_key = tuple(site.key() for site in pair)
        for site in pair:
            expected = tuple(shared[token] for line in templates[profile] for token in line)
            assert site.extract(positive, tuple(map(len, templates[profile]))) == expected
        plants.append({
            "trial": i, "family": family, "pair": pair_key,
            "true": pair_key in true_result[profile][family]["successes"],
            "control": false_max > 0, "positive_max": true_max, "control_max": false_max,
            "positive_arms": counts(true_result), "control_arms": counts(false_result),
            "shared_key": shared, "independent_key": independent,
        })
    return plants


def counts(result):
    return {profile: {family: arm["success_count"] for family, arm in arms.items()}
            for profile, arms in result.items()}


def orders():
    return product(permutations(range(4)), permutations(range(3)))


def reorder(order):
    return tuple(tuple(line[i] for i in sequence) for line, sequence in zip(FROZEN, order))


def shuffle_draws():
    rng = rng_for("primary|word_order")
    return [(tuple(rng.sample(range(4), 4)), tuple(rng.sample(range(3), 3))) for _ in range(399)]


def score_orders(packet, floors, menus, convert, profiles, draws):
    cache = {}
    scored = []
    for order in draws:
        if order not in cache:
            words = reorder(order)
            templates = {profile: convert(words, profile) for profile in profiles}
            result, maximum = score_packet(packet, templates, floors, menus)
            cache[order] = {"arms": counts(result), "max": maximum}
        scored.append({"order": order, **cache[order]})
    return scored


def tail(scored, value):
    exceed = sum(row["max"] >= value for row in scored)
    return {"at_least": exceed, "total": len(scored), "inclusive": (exceed + 1) / (len(scored) + 1)}


def load_experiment():
    receipts, _, atlas_text, physical = load()
    geometry = row_intervals(physical)
    atlas = atlas_rows(atlas_text)
    packet = {panel: tuple(cell["value"] for cell in physical[panel]) for panel in NAMES}
    sizes = {panel: len(body) for panel, body in packet.items()}
    return receipts, geometry, atlas, packet, sizes


def write(path, result, force=False):
    with path.open("w" if force else "x", encoding="utf-8") as handle:
        json.dump(result, handle, ensure_ascii=False, sort_keys=True, separators=(",", ":"))
        handle.write("\n")


def primary(force=False):
    started = time.perf_counter()
    source = reference()
    receipts, geometry, atlas, packet, sizes = load_experiment()
    templates = {profile: tokenize(FROZEN, profile) for profile in PROFILES}
    menus = {profile: build_menus(tuple(map(len, tokens)), sizes, geometry, atlas)
             for profile, tokens in templates.items()}
    plants = plant_trials(templates, FLOORS, menus, sizes)
    actual, value = score_packet(packet, templates, FLOORS, menus, detail=True)
    draws = shuffle_draws()
    exact = score_orders(packet, FLOORS, menus, tokenize, PROFILES, tuple(orders()))
    by_order = {row["order"]: row for row in exact}
    null = [by_order[order] for order in draws]
    receipt = {
        "source": source, "input_receipts": receipts, "body_sizes": sizes, "row_intervals": geometry,
        "no_double": {panel: all(a != b for a, b in zip(body, body[1:]))
                      for panel, body in packet.items()},
        "profiles": {profile: {"floor": FLOORS[profile], **source_properties(tokens)}
                     for profile, tokens in templates.items()},
        "eye": actual, "eye_max": value, "plants": plants,
        "shuffles": null, "exact_orders": exact,
        "tail": tail(null, value),
        "exact_tail": {"at_least": sum(row["max"] >= value for row in exact), "total": len(exact)},
        "elapsed_seconds": time.perf_counter() - started,
    }
    write(RESULTS / "primary.json", receipt, force)
    return receipt


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--force", action="store_true", help="regenerate this item's own receipt")
    args = parser.parse_args()
    result = primary(args.force)
    print(json.dumps({
        "eye": counts(result["eye"]), "max": result["eye_max"], "tail": result["tail"],
        "true": sum(row["true"] for row in result["plants"]),
        "controls": sum(row["control"] for row in result["plants"]),
        "seconds": result["elapsed_seconds"],
    }))
