"""Replay the two literal moon-watching excerpts under the fixed W099 tag."""

from __future__ import annotations

import argparse
import json
import sys
from collections import Counter
from dataclasses import dataclass
from pathlib import Path
from random import Random
from time import perf_counter

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT))
from scripts.work.W099 import model
from scripts.work.W221 import screen as prior

framing = prior.framing
OUT = ROOT / "results/work/W235"
ORDERS = ("AB", "BA", "AA", "BB")
PLANT_SEED = 2350049
SOURCE_SEED = 2352263
DRAWS = 399


@dataclass(frozen=True)
class Check:
    bounds: bool
    clause: bool = False
    exact: bool = False
    predictions: tuple = ()
    conflict: tuple | None = None


def types(sources):
    return {
        version: dict(enumerate(model.tagged(source.full)[2:], source.start + 2))
        for version, source in sources.items()
    }


def training_positions(source):
    return range(len(source.clause))


def no_doubles(values):
    return all(a != b for a, b in zip(values, values[1:]))


def at_leg(source, tagged, anchor, body):
    if not 0 <= anchor + source.start <= anchor + source.stop <= len(body):
        return Check(False)
    forward, inverse = {}, {}
    clause = training_positions(source)
    for relative in clause:
        fault = prior.add_binding(tagged[relative], body[anchor + relative], relative, forward, inverse)
        if fault is not None:
            return Check(True, conflict=fault)
    held = tuple(relative for relative in tagged if relative not in clause)
    forecasts = tuple(
        (relative, forward[tagged[relative]][0], body[anchor + relative])
        for relative in held if tagged[relative] in forward
    )
    for relative in held:
        fault = prior.add_binding(tagged[relative], body[anchor + relative], relative, forward, inverse)
        if fault is not None:
            return Check(True, True, predictions=forecasts, conflict=fault)
    return Check(True, True, True, forecasts)


def grade(sources, tagged, site, bodies):
    legs = [{v: at_leg(sources[v], tagged[v], anchor, bodies[panel]) for v in "AB"}
            for panel, anchor in site.legs]
    distinct = [prior.discriminating(leg["A"], leg["B"]) for leg in legs]
    grades = {}
    for order in ORDERS:
        left, right = (leg[v] for leg, v in zip(legs, order))
        exact = left.exact and right.exact
        grades[order] = dict(
            bounds=left.bounds and right.bounds, clause=left.clause and right.clause,
            exact=exact,
            qualified=exact and order in ORDERS[:2] and any(distinct)
            and len(left.predictions) >= 2 and len(right.predictions) >= 2,
        )
    return {"site": vars(site), "legs": [{v: vars(c) for v, c in leg.items()} for leg in legs],
            "different": distinct, "assignments": grades}


def menu(sources, sites, bodies, details=False):
    tagged = types(sources)
    grades = [grade(sources, tagged, site, bodies) for site in sites]
    counts = {order: Counter() for order in ORDERS}
    legs = {version: Counter() for version in "AB"}
    hits = []
    exact = []
    for record, site in zip(grades, sites):
        for leg in record["legs"]:
            for version, check in leg.items():
                for key in ("bounds", "clause", "exact"):
                    legs[version][key] += check[key]
                legs[version]["two_forecasts"] += len(check["predictions"]) >= 2
        for order, outcome in record["assignments"].items():
            counts[order].update({key: int(ok) for key, ok in outcome.items()})
            hit = (site.identifier, site.offset, order)
            if outcome["exact"]:
                exact.append(hit)
            if outcome["qualified"]:
                hits.append(hit)
    edges = {tuple(sorted(body for body, _ in site.legs)) for site, record in zip(sites, grades)
             if any(item["qualified"] for item in record["assignments"].values())}
    return dict(score=prior.maximum_disjoint_bodies(edges), unique_edges=sorted(edges),
                exact=exact, hits=hits, assignments=counts, legs=legs,
                detail=grades if details else [])


def repeat_neighbors(tagged):
    return {version: [position for position in seq
                      if position - 1 in seq and seq[position] == seq[position - 1]]
            for version, seq in tagged.items()}


def synthetic_body(source, anchor, alphabet, rng):
    inventory = [(letter, tag) for letter in alphabet for tag in range(3)]
    chart = dict(zip(inventory, rng.sample(range(83), len(inventory))))
    incoming = "".join(rng.choice(tuple(model.RANK)) for _ in range(2))
    tagged = model.tagged(incoming + source.full)[2:]
    encoded = tuple(chart[item] for item in tagged)
    begin = anchor + source.start
    prefix = []
    for position in range(begin):
        excluded = set(prefix[-1:])
        if position == begin - 1:
            excluded.add(encoded[0])
        prefix.append(rng.choice([glyph for glyph in range(83) if glyph not in excluded]))
    body = prefix + list(encoded)
    while len(body) < 64:
        body.append(rng.choice([glyph for glyph in range(83) if glyph != body[-1]]))
    return tuple(body), incoming, [(letter, tag, chart[(letter, tag)]) for letter, tag in inventory]


def plant_pair(sources, row, offset, order, rng, *, shifted=False, require_clean=False):
    core_start = 8
    anchor = core_start + offset
    site = prior.Site(row.identifier, offset, (("L", anchor), ("R", anchor)))
    alphabet = sorted(set("".join(source.full for source in sources.values())), key=model.RANK.get)
    for attempt in range(1, (256 if require_clean else 1) + 1):
        inputs = [synthetic_body(sources[version], anchor + (shifted and panel == "R"), alphabet, rng)
                  for (panel, _), version in zip(site.legs, order)]
        bodies = {panel: entry[0] for (panel, _), entry in zip(site.legs, inputs)}
        clean = all(no_doubles(body) for body in bodies.values())
        if not require_clean or clean:
            left, right = (body[core_start:core_start + row.width] for body in bodies.values())
            assert len(left) == len(right) == row.width
            return dict(row=row.identifier, width=row.width, offset=offset, order=order, shifted=shifted,
                        attempt=attempt, clean=clean, isomorphic=model.pattern(left) == model.pattern(right),
                        inputs=inputs, grade=grade(sources, types(sources), site, bodies))
    return None


def qualification(sources, rows):
    by_id = {row.identifier: row for row in rows}
    schedule = rows + [by_id[name] for name in ("P01", "P03", "P04", "P09", "P10", "P11")]
    mixed_schedule = ((4, "AB"), (8, "BA"), (4, "BA"), (8, "AB"))
    repeats = repeat_neighbors(types(sources))
    rng = Random(PLANT_SEED)
    clean_cases, failures = [], []
    for index, row in enumerate(schedule):
        offset, order = mixed_schedule[index % 4]
        if any(repeats[version] for version in order):
            failures.append((index, "mandatory-double"))
            continue
        case = plant_pair(sources, row, offset, order, rng, require_clean=True)
        if case is None:
            failures.append((index, "cap"))
        else:
            clean_cases.append(case)

    # Use the same width/offset/role schedule for the diagnostic cohort and controls.
    diagnostic, same, shifted = [], [], []
    for index, row in enumerate(schedule):
        offset, order = mixed_schedule[index % 4]
        if failures:
            diagnostic.append(plant_pair(sources, row, offset, order, rng))
        same.append(plant_pair(sources, row, offset, "AA" if index % 2 == 0 else "BB", rng))
        shifted.append(plant_pair(sources, row, offset, order, rng, shifted=True))
    correct = sum(case["grade"]["assignments"][case["order"]]["qualified"] for case in clean_cases)
    return dict(seed=PLANT_SEED, repeats=repeats, clean=clean_cases, failures=failures, diagnostic=diagnostic,
                same=same, shifted=shifted, correct_clean=correct, qualified=correct >= 18)


def shuffle_controls(sources, sites, bodies, observed_score):
    rng = Random(SOURCE_SEED)
    draws = [prior.permute_sources(sources, rng) for _ in range(DRAWS)]
    outcomes = [menu(draw, sites, bodies) for draw in draws]
    scores = [item["score"] for item in outcomes]
    return dict(seed=SOURCE_SEED, scores=scores,
                unique_source_pairs=len({tuple(draw[v].full for v in "AB") for draw in draws}),
                exact_totals=[len(outcome["exact"]) for outcome in outcomes],
                tail=[1 + sum(score >= observed_score for score in scores), 1 + DRAWS])


def save(name, value):
    (OUT / name).write_text(json.dumps(value, ensure_ascii=False, separators=(",", ":"), sort_keys=True) + "\n",
                            encoding="utf-8")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("qualify", "eyes"))
    stage = parser.parse_args().stage
    started = perf_counter()
    hashes = {}
    sources, source_lines = prior.load_sources(hashes)
    rows = framing.passages(hashes)
    if stage == "qualify":
        outcome = qualification(sources, rows)
        save("qualification.json", dict(input_sha256=hashes, source_lines=source_lines,
                                        wall_seconds=perf_counter() - started, **outcome))
        for key in ("clean", "diagnostic", "same", "shifted"):
            cases = outcome[key]
            print(key, len(cases), "clean", sum(c["clean"] for c in cases),
                  "isomorphic", sum(c["isomorphic"] for c in cases),
                  "true exact", sum(c["grade"]["assignments"][c["order"]]["exact"] for c in cases),
                  "true mixed", sum(c["grade"]["assignments"][c["order"]]["qualified"] for c in cases),
                  "any mixed", sum(any(v["qualified"] for v in c["grade"]["assignments"].values()) for c in cases))
        print("mandatory double positions", outcome["repeats"], "qualified", outcome["qualified"])
    else:
        qualifier = json.loads((OUT / "qualification.json").read_text(encoding="utf-8"))
        assert all(qualifier["input_sha256"][path] == digest for path, digest in hashes.items())
        bodies = framing.eye_bodies(hashes)
        framing.atlas_windows(bodies, rows)
        sites = tuple(prior.sites(rows))
        observed = menu(sources, sites, bodies, details=True)
        controls = shuffle_controls(sources, sites, bodies, observed["score"])
        lead = qualifier["qualified"] and observed["score"] >= 2 and controls["tail"][0] <= 20
        save("primary.json", dict(input_sha256=hashes, source_lines=source_lines, observed=observed,
                                  controls=controls, lead_before_replay=lead,
                                  wall_seconds=perf_counter() - started))
        print(observed["assignments"], observed["legs"], "score", observed["score"],
              "inclusive tail", controls["tail"])


if __name__ == "__main__":
    main()
