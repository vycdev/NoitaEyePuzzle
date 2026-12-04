"""Fixed W221 paired-crib screen. Run from the repository with python3 -B."""

from __future__ import annotations

import json
import sys
from collections import Counter
from dataclasses import dataclass
from functools import lru_cache
from itertools import combinations
from pathlib import Path
from random import Random
from time import perf_counter
from unicodedata import normalize

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "W134"))
import framing


SOURCE = "data/reference_texts/kalevala_finnish_pg7000.txt"
CONTEXT = "notes/gather/GATHER_2253.md"
OUTPUT = framing.ROOT / "results/work/W221"
ARMS = (0, 1)
ORDERS = ("AB", "BA", "AA", "BB")
OFFSETS = (4, 8)
MODULUS = 83
WORD_LINES = (
    ("kävi kuuta katsomahan,", "päiveä kerittämähän"),
    ("Käypä kuuta katsomahan,", "päiveä tähyämähän!"),
)


def letters(text):
    return "".join(c for c in normalize("NFC", text.upper()) if c.isalpha())


@dataclass(frozen=True)
class Source:
    lead: str
    clause: str
    noun: str
    verb: str

    @property
    def full(self):
        return self.lead + self.clause + self.noun + self.verb

    @property
    def start(self):
        return -len(self.lead)

    @property
    def stop(self):
        return self.start + len(self.full)


@dataclass(frozen=True)
class Site:
    identifier: str
    offset: int
    legs: tuple


@dataclass(frozen=True)
class Probe:
    bounds: bool
    training: bool = False
    exact: bool = False
    conflict: tuple | None = None
    predictions: tuple = ()


def load_sources(hashes):
    lines = framing.load_text(SOURCE, hashes).splitlines()
    assert "F2253-23" in framing.load_text(CONTEXT, hashes)
    normalized = {}
    source_lines = {}
    for version, (first, second) in zip("AB", WORD_LINES):
        i, = (i for i, line in enumerate(lines) if line.strip() == first)
        assert lines[i + 1].strip() == second
        lead, kuuta, katsomahan = map(letters, first.split())
        noun, verb = map(letters, second.split())
        assert kuuta + katsomahan == "KUUTAKATSOMAHAN" and noun == "PÄIVEÄ"
        normalized[version] = Source(lead, kuuta + katsomahan, noun, verb)
        source_lines[version] = {"line_numbers": [i + 1, i + 2], "lines": [first, second]}
    return normalized, source_lines


def sites(rows):
    for row in rows:
        for offset in OFFSETS:
            yield Site(row.identifier, offset, tuple((body, start + offset) for body, start in row.legs))


def add_binding(letter, name, pos, forward, inverse):
    if letter in forward and forward[letter][0] != name:
        return (forward[letter][1], pos, "letter")
    if name in inverse and inverse[name][0] != letter:
        return (inverse[name][1], pos, "glyph")
    forward.setdefault(letter, (name, pos))
    inverse.setdefault(name, (letter, pos))
    return None


def bind(source, anchor, observed, arm):
    if not 0 <= anchor + source.start <= anchor + source.stop <= len(observed):
        return Probe(False)

    def corrected(rel):
        t = anchor + rel
        return (observed[t] - arm * t) % MODULUS

    forward, inverse = {}, {}
    for rel, letter in enumerate(source.clause):
        conflict = add_binding(letter, corrected(rel), rel, forward, inverse)
        if conflict:
            return Probe(True, conflict=conflict)

    held = tuple(enumerate(source.lead, source.start)) + tuple(
        enumerate(source.noun + source.verb, len(source.clause))
    )
    predictions = tuple(
        (rel, (forward[letter][0] + arm * (anchor + rel)) % MODULUS, observed[anchor + rel])
        for rel, letter in held if letter in forward
    )
    for rel, letter in held:
        conflict = add_binding(letter, corrected(rel), rel, forward, inverse)
        if conflict:
            return Probe(True, True, conflict=conflict, predictions=predictions)
    return Probe(True, True, True, predictions=predictions)


def discriminating(left, right):
    alt = {rel: glyph for rel, glyph, _ in right.predictions}
    return tuple(rel for rel, glyph, _ in left.predictions if rel in alt and alt[rel] != glyph)


def assess(source, site, bodies, arm):
    probes = [
        {key: bind(text, anchor, bodies[panel], arm) for key, text in source.items()}
        for panel, anchor in site.legs
    ]
    differences = [discriminating(probe["A"], probe["B"]) for probe in probes]
    verdicts = {}
    for order in ORDERS:
        legs = [probe[key] for probe, key in zip(probes, order)]
        exact = all(leg.exact for leg in legs)
        verdicts[order] = {
            "bounds": all(leg.bounds for leg in legs),
            "training": all(leg.training for leg in legs),
            "exact": exact,
            "qualified": exact and order[0] != order[1] and any(differences)
            and all(len(leg.predictions) >= 3 for leg in legs),
        }
    return probes, differences, verdicts


def maximum_disjoint_bodies(edges):
    edges = tuple(sorted(set(edges)))

    @lru_cache(maxsize=None)
    def count(remaining):
        if not remaining:
            return 0
        edge, *later = remaining
        available = tuple(pair for pair in later if all(body not in edge for body in pair))
        return max(count(tuple(later)), 1 + count(available))

    return count(edges)


def menu(source, menu_sites, bodies, details=False):
    arms = {str(arm): Counter() for arm in ARMS}
    receipt = []
    hits = []
    for site in menu_sites:
        for arm in ARMS:
            probes, differences, verdicts = assess(source, site, bodies, arm)
            count = arms[str(arm)]
            for probe, difference in zip(probes, differences):
                count["leg_distinct_forecast"] += bool(difference)
                for version, leg in probe.items():
                    count[f"{version}_leg_bounds"] += leg.bounds
                    count[f"{version}_leg_training"] += leg.training
                    count[f"{version}_leg_3_forecasts"] += len(leg.predictions) >= 3
                    count[f"{version}_leg_exact"] += leg.exact
            for order, outcome in verdicts.items():
                for key, ok in outcome.items():
                    count[f"{order}_{key}"] += ok
                if outcome["qualified"]:
                    hits.append((site, arm, order))
            if details:
                receipt.append({"site": vars(site), "arm": arm,
                                "legs": [{v: vars(p) for v, p in leg.items()} for leg in probes],
                                "different_positions": differences, "assignments": verdicts})

    def physical_cells(hit):
        site, _, order = hit
        return {(panel, anchor + rel) for (panel, anchor), v in zip(site.legs, order)
                for rel in range(source[v].start, source[v].stop)}

    cells = {frozenset(physical_cells(hit)) for hit in hits}
    edges = {tuple(sorted(body for body, _ in site.legs)) for site, _, _ in hits}
    return {
        "arms": arms,
        "score": maximum_disjoint_bodies(edges),
        "distinct_body_pairs": sorted(edges),
        "qualified_rows": sorted({site.identifier for site, _, _ in hits}),
        "physical_disjoint_pairs": sum(a.isdisjoint(b) for a, b in combinations(cells, 2)),
        "details": receipt,
    }


def permute_sources(source, rng):
    shuffled = {}
    for version, text in source.items():
        lead, verb = list(text.lead), list(text.verb)
        rng.shuffle(lead)
        rng.shuffle(verb)
        shuffled[version] = Source("".join(lead), text.clause, text.noun, "".join(verb))
    return shuffled


def source_controls(source, menu_sites, bodies, real_score):
    rng = Random(2212263)
    counts = {str(arm): Counter() for arm in ARMS}
    scores = []
    distinct = set()
    for _ in range(399):
        permuted = permute_sources(source, rng)
        distinct.add(tuple(text.full for text in permuted.values()))
        outcome = menu(permuted, menu_sites, bodies)
        scores.append(outcome["score"])
        for arm, totals in outcome["arms"].items():
            counts[arm].update(totals)
    extreme = sum(score >= real_score for score in scores)
    return {"scores": scores, "distinct_sources": len(distinct), "aggregate_arms": counts,
            "inclusive_tail": [1 + extreme, 400]}


def plants(source):
    rng = Random(2210049)
    result = []
    for arm in ARMS:
        for order in ORDERS[:2]:
            for i in range(6):
                site = Site(f"plant-{arm}-{order}-{i}", OFFSETS[i % 2],
                            (("E1", 30 + 11 * i), ("W1", 42 + 7 * i)))
                bodies, charts, excerpts = {}, [], []
                for (body, anchor), version in zip(site.legs, order):
                    text = source[version]
                    alphabet = sorted(set(text.full))
                    chart = dict(zip(alphabet, rng.sample(range(MODULUS), len(alphabet))))
                    observed = [rng.randrange(MODULUS) for _ in range(anchor + max(s.stop for s in source.values()))]
                    first = anchor + text.start
                    encoded = [(chart[letter] + arm * t) % MODULUS
                               for t, letter in enumerate(text.full, first)]
                    observed[first:first + len(encoded)] = encoded
                    bodies[body] = observed
                    charts.append(chart)
                    excerpts.append(encoded)
                scored = menu(source, (site,), bodies, details=True)
                result.append({"true_arm": arm, "true_order": order, "site": vars(site),
                               "charts": charts, "excerpts": excerpts, "bodies": bodies,
                               "no_doubles": [all(a != b for a, b in zip(s, s[1:])) for s in excerpts],
                               "scores": scored})
    return result


def main():
    started = perf_counter()
    hashes = {}
    source, source_lines = load_sources(hashes)
    menu_sites = tuple(sites(framing.passages(hashes)))
    controls = plants(source)
    assert all(plant["scores"]["details"][plant["true_arm"]]["assignments"][plant["true_order"]]["qualified"]
               for plant in controls)
    synthetic_seconds = perf_counter() - started

    bodies = framing.eye_bodies(hashes)
    assert {glyph for body in bodies.values() for glyph in body} == set(range(MODULUS))
    framing.atlas_windows(bodies, framing.passages(hashes))
    marks = menu(source, menu_sites, bodies, details=True)
    eye_seconds = perf_counter() - started - synthetic_seconds
    null = source_controls(source, menu_sites, bodies, marks["score"])
    result = {
        "input_sha256": hashes,
        "source_lines": source_lines,
        "sources": {version: vars(s) for version, s in source.items()},
        "body_lengths": {panel: len(body) for panel, body in bodies.items()},
        "eyes": marks,
        "source_null": null,
        "seconds": {"setup_and_plants": synthetic_seconds, "eye": eye_seconds,
                    "source_null": perf_counter() - started - synthetic_seconds - eye_seconds},
    }
    (OUTPUT / "primary.json").write_text(json.dumps(result, ensure_ascii=False, separators=(",", ":")) + "\n")
    (OUTPUT / "plants.json").write_text(json.dumps(controls, ensure_ascii=False, separators=(",", ":")) + "\n")
    print(json.dumps({"eye_score": marks["score"], "eye_arm_counts": marks["arms"],
                      "null_tail": null["inclusive_tail"], "plants": len(controls), "seconds": result["seconds"]}, indent=2))


if __name__ == "__main__":
    main()
