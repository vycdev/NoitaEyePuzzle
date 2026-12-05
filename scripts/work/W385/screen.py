"""Fixed shared-chart crib placements for the two quoted bear-eye charms."""

import argparse
from collections import Counter
import json
from itertools import permutations, product
from pathlib import Path
from random import Random
import re
import sys
from time import perf_counter

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT))
from scripts.work.W134 import framing
from scripts.work.W221.screen import add_binding

OUT = ROOT / "results/work/W385"
GATHER = "notes/gather/GATHER_2253.md"
CHECK = "notes/check/CHECK_2253.md"
FACTS = "notes/EYE_FACTS.md"
FORKS = "notes/DIVERGENCE_PROFILES_AND_TEXT_HUNT_20261023.md"
QUOTES = (
    "I'll take old Bruin's eyes along with the eye before, but not to be the only one",
    "I'll take old Bruin's eye and leave him with no sight",
)
LENGTHS = (98, 102, 117, 101, 136, 123, 118, 119, 113)
TRIPLES = (("E1", "W1", "E2"), ("E4", "W4", "E5"))
OFFSETS = ((0, 1, 24), (0, 1, 20))
STEM = "ILLTAKEOLDBRUINSEYE"
SOURCE = tuple(re.sub("[^A-Z]", "", quote.upper()) for quote in QUOTES)
SINGULARIZED = (SOURCE[0][:len(STEM)] + SOURCE[0][len(STEM) + 1:], SOURCE[1])
NULL_DRAWS = 999
NULL_SEED = 3852253
PLANT_SEED = 3852266
MIN_FORECASTS = 8


def write(name, payload, *, compact=False):
    formatting = {"separators": (",", ":")} if compact else {"indent": 2}
    (OUT / name).write_text(json.dumps(payload, **formatting) + "\n", encoding="utf-8")


def validate_documents(hashes):
    def row(path, lead):
        note = framing.load_text(path, hashes)
        return next(line for line in note.splitlines() if line.startswith(lead))

    fact = row(GATHER, "| F2253-24 |")
    check = row(CHECK, "| F2253-24 |")
    assert all(f'"{quote}"' in fact for quote in QUOTES)
    assert all(word in check for word in ("sight", "deprives", "bear’s senses"))
    assert next(i for i, (a, b) in enumerate(zip(*SOURCE)) if a != b) == len(STEM)
    assert all(text.startswith(STEM) for text in SOURCE)
    assert tuple(text[len(STEM)] for text in SOURCE) == ("S", "A")
    facts = framing.load_text(FACTS, hashes)
    assert "1,027-character, header-removed" in facts and "no adjacent equal output glyphs" in facts
    table = framing.load_text(FORKS, hashes)
    for group, offsets in zip(TRIPLES, OFFSETS):
        assert f"| {'/'.join(group)} | {offsets[-1]} | Three different next symbols |" in table


def validate_bodies(bodies):
    assert tuple(bodies) == framing.ORDER
    assert tuple(map(len, bodies.values())) == LENGTHS
    for triple, offsets in zip(TRIPLES, OFFSETS):
        for left, right in permutations(triple, 2):
            first = next(i for i, (a, b) in enumerate(zip(bodies[left], bodies[right])) if a != b)
            assert first == offsets[-1]


def make_sites(crossed=False):
    sites = []
    for triple, offsets in zip(TRIPLES, OFFSETS):
        starts = product(offsets, repeat=2) if crossed else ((start, start) for start in offsets)
        for left, right in starts:
            sites.extend(((h, left), (c, right)) for h, c in permutations(triple, 2))
    return sites


def split_cells(bodies, site, texts):
    spans = []
    for (panel, start), source in zip(site, texts):
        glyphs = bodies[panel][start:start + len(source)]
        assert len(glyphs) == len(source)
        spans.append(tuple((a, g, (panel, start + i)) for i, (a, g) in enumerate(zip(source, glyphs))))
    return spans


def assess(bodies, site, texts, stem=STEM):
    hunting, cultivating = split_cells(bodies, site, texts)
    size = len(stem)
    training = hunting[:size]
    held = (hunting[size:], cultivating[size:])
    forward, inverse = {}, {}
    record = {"site": site, "exact": False, "qualified": False, "predictions": None}
    for a, g, pos in training:
        conflict = add_binding(a, g, pos, forward, inverse)
        if conflict:
            return dict(record, stage="hunting_stem", conflict=conflict)

    predictions = [[(pos, a, forward[a][0], g) for a, g, pos in span if a in forward] for span in held]
    record["predictions"] = predictions
    for a, g, pos in cultivating[:size]:
        conflict = add_binding(a, g, pos, forward, inverse)
        if conflict:
            return dict(record, stage="cultivating_stem", conflict=conflict)

    for stage, span in zip(("hunting_suffix", "cultivating_suffix"), held):
        for a, g, pos in span:
            conflict = add_binding(a, g, pos, forward, inverse)
            if conflict:
                return dict(record, stage=stage, conflict=conflict)

    chart = {a: entry[0] for a, entry in sorted(forward.items())}
    assert all(chart[a] == g for span in (hunting, cultivating) for a, g, _ in span)
    return dict(record, exact=True, qualified=all(len(p) >= MIN_FORECASTS for p in predictions),
                stage="complete", conflict=None, chart=chart, text=texts)


def equality_signature(values):
    order = {}
    return tuple(order.setdefault(value, len(order)) for value in values)


def generate_nulls():
    rng = Random(NULL_SEED)
    tails = [list(text[len(STEM):]) for text in SOURCE]
    for _ in range(NULL_DRAWS):
        shuffled = [tail.copy() for tail in tails]
        for original, copy in zip(tails, shuffled):
            rng.shuffle(copy)
            assert Counter(copy) == Counter(original)
        yield tuple(STEM + "".join(tail) for tail in shuffled)


def fast_counts(bodies, sites, forms, stem=STEM):
    reference = forms[0]
    support = tuple(sum(a in stem for a in text[len(stem):]) for text in reference)
    assert min(support) >= MIN_FORECASTS
    signatures = Counter()
    widths = tuple(map(len, reference))
    for site in sites:
        spans = [bodies[panel][start:start + width] for (panel, start), width in zip(site, widths)]
        signatures[equality_signature(spans[0] + spans[1])] += 1
    return [signatures[equality_signature("".join(texts))] for texts in forms]


def grade(bodies, sites, texts=SOURCE, stem=STEM, *, details=True):
    rows = [assess(bodies, site, texts, stem) for site in sites]
    result = {"settings": len(rows), "exact": sum(row["exact"] for row in rows),
              "score": sum(row["qualified"] for row in rows)}
    if details:
        return dict(result, rows=rows)
    return dict(result, rows=[row for row in rows if row["exact"]],
                stages=dict(Counter(row["stage"] for row in rows)))


def null_test(bodies, sites, score):
    draws = list(generate_nulls())
    counts = fast_counts(bodies, sites, [SOURCE] + draws)
    assert counts[0] == score
    exceed = sum(n >= score for n in counts[1:])
    return {"seed": NULL_SEED, "scores": counts[1:], "ge": exceed, "p": (1 + exceed) / len(counts),
            "distinct_source_pairs": len(set(draws)), "identity_draws": draws.count(SOURCE)}


def different_rank(rng, excluded):
    return rng.choice([rank for rank in range(83) if rank not in excluded])


def make_packet(site, texts, key, backgrounds, rng):
    bodies = {panel: list(body) for panel, body in backgrounds.items()}
    for (panel, start), text in zip(site, texts):
        span = [key[a] for a in text]
        last = start + len(span)
        body = bodies[panel]
        body[start:last] = span
        if start > 1 and body[start - 1] == span[0]:
            body[start - 1] = different_rank(rng, (body[start - 2], span[0]))
        if body[last] == span[-1]:
            body[last] = different_rank(rng, (span[-1], body[last + 1]))
    return {panel: tuple(body) for panel, body in bodies.items()}


def plants(sites):
    rng = Random(PLANT_SEED)
    tickets = []
    for site in (("E1", 0), ("W4", 20)):
        h, start = site
        c = {"E1": "W1", "W4": "E5"}[h]
        ordered = ((h, start), (c, start))
        swapped = ordered[::-1]
        names = rng.sample([rank for rank in range(83) if rank != 66], 25)
        keys = dict(zip("ABCDEFGHJKLMNOPQRSTUVWXYZ", names))
        keys["I"] = 66
        backgrounds = {}
        for panel, length in zip(framing.ORDER, LENGTHS):
            body = [66]
            for _ in range(1, length):
                body.append(different_rank(rng, (body[-1],)))
            backgrounds[panel] = body

        arms = []
        for kind, planted_site, planted_text, scored_text in (
            ("intact", ordered, SOURCE, SOURCE),
            ("swapped", swapped, SOURCE, SOURCE),
            ("singularized_source", ordered, SOURCE, SINGULARIZED),
            ("singularized_plant", ordered, SINGULARIZED, SOURCE),
        ):
            body = make_packet(planted_site, planted_text, keys, backgrounds, rng)
            for panel, values in body.items():
                assigned = dict(planted_site)
                if panel in assigned:
                    i = next(i for i, leg in enumerate(planted_site) if leg[0] == panel)
                    start = assigned[panel]
                    assert all((a == b) == (start <= j < start + len(planted_text[i]) - 1
                                           and planted_text[i][j - start] == planted_text[i][j - start + 1])
                               for j, (a, b) in enumerate(zip(values, values[1:])))
                else:
                    assert all(a != b for a, b in zip(values, values[1:]))
            result = grade(body, sites, scored_text)
            checked = {tuple(tuple(leg) for leg in row["site"]): row for row in result["rows"]}
            assert checked[planted_site]["exact"] == (kind in ("intact", "swapped"))
            if kind in ("intact", "swapped"):
                assert checked[planted_site]["qualified"]
                assert checked[planted_site]["chart"] == {a: keys[a] for a in set("".join(planted_text))}
                assert not checked[planted_site[::-1]]["exact"]
            if kind == "intact":
                result["null"] = null_test(body, sites, result["score"])
                assert result["null"]["p"] <= .01
            arms.append({"kind": kind, "site": planted_site, "planted_text": planted_text,
                         "scored_text": scored_text, "bodies": body, "result": result})
        tickets.append({"key": keys, "arms": arms})
    return tickets


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("plants", "eyes", "crossed"))
    stage = parser.parse_args().stage
    start = perf_counter()
    hashes = {}
    validate_documents(hashes)
    sites = make_sites(crossed=stage == "crossed")
    assert len(sites) == len(set(sites)) == (108 if stage == "crossed" else 36)
    payload = {"inputs": hashes, "quotes": QUOTES, "source": SOURCE, "stem": STEM,
               "forecast_opportunities": [sum(a in STEM for a in t[len(STEM):]) for t in SOURCE]}
    if stage == "plants":
        payload.update(seed=PLANT_SEED, packets=plants(sites))
    else:
        bodies = framing.eye_bodies(hashes)
        validate_bodies(bodies)
        result = grade(bodies, sites)
        payload.update(result=result, null=null_test(bodies, sites, result["score"]))
        if stage == "crossed":
            prior = json.loads((OUT / "primary_plants.json").read_bytes())
            controls = []
            for ticket in prior["packets"]:
                for arm in ticket["arms"]:
                    grade_arm = grade(arm["bodies"], sites, arm["scored_text"])
                    controls.append({"arm": arm["kind"], "planted_site": arm["site"],
                                     "exact_sites": [row["site"] for row in grade_arm["rows"] if row["exact"]],
                                     "score": grade_arm["score"]})
                    if arm["kind"] == "intact":
                        controls[-1]["null"] = null_test(arm["bodies"], sites, grade_arm["score"])
            payload["controls"] = controls
    payload["seconds"] = perf_counter() - start
    write(f"primary_{stage}.json", payload)
    print(stage, payload.get("result", {}).get("exact", "2/2 intact plants passed"), payload["seconds"])


if __name__ == "__main__":
    main()
