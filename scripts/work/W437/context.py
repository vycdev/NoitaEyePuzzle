"""Finite shared-word and bounded plaintext context tests for W437."""

from __future__ import annotations

import json
import random
from collections import defaultdict
from itertools import product
from time import perf_counter
from typing import NamedTuple

from scripts.work.W399.screen import ATLAS, write_json
from scripts.work.W437.replay import OUT, independent_verse, load_json
from scripts.work.W437.screen import canonical_digest, fill_bodies, read_carrier


RESULT = OUT / "CONTEXT.json"
NULL_SEED = 437225324


class Site(NamedTuple):
    key: tuple
    teacher: str
    question: int
    answer: int
    heldout: str
    creator: int
    first_core: int
    second_core: int
    second_stop: int


def contexts(words, depth, clock):
    chunks = ["".join(words)] if clock == "line" else words
    return tuple(chunk[max(0, i - depth):i + 1] for chunk in chunks for i in range(len(chunk)))


def scan_sites(catalogue, bodies, seams, widths):
    q, a, h = widths
    for row in catalogue:
        for direction in (0, 1):
            teacher, heldout = row["bodies"][direction], row["bodies"][1 - direction]
            first, stop = row["coordinates"][direction]
            other, end = row["coordinates"][1 - direction]
            for question in range(first, min(stop, len(bodies[teacher]) - q + 1)):
                native = next((seam for seam in seams[teacher] if seam > question), None)
                for layout, answer in (("adjacent", question + q), ("row_pair", native)):
                    if answer is None or answer < question + q or answer + a > len(bodies[teacher]):
                        continue
                    for creator in range(other, min(end, len(bodies[heldout]) - h + 1)):
                        key = (row["id"], direction, layout, question, answer, creator)
                        yield Site(key, teacher, question, answer, heldout, creator, first, other, end)


def site_modes(sites, catalogue, bodies, h_width):
    transports = {(row["id"], direction): dict(row["inverse_map"] if direction == 0 else row["forward_map"])
                  for row in catalogue for direction in (0, 1)}
    for site in sites:
        held = bodies[site.heldout][site.creator:site.creator + h_width]
        yield site, "raw", held, None
        if site.creator + h_width <= site.second_stop:
            mapping = transports[site.key[:2]]
            homologous = site.first_core + site.creator - site.second_core
            yield site, "transport", [mapping[rank] for rank in held], homologous


def word_locations(words):
    return tuple(sum(map(len, line[:line.index("SILMÄT")])) for line in (words[0], words[2]))


def word_census(modes, bodies, words):
    q, h = word_locations(words)
    audit = {arm: {"anchored": 0, "released": 0, "same_offset": 0, "different_offset": 0,
                   "anchored_match": 0, "raw_matches": [], "other_transport_matches": []}
             for arm in ("raw", "transport")}
    for site, arm, creator, _ in modes:
        record = audit[arm]
        anchored = site.question == site.first_core and site.creator == site.second_core
        record["anchored"] += anchored
        record["released"] += 1
        i = site.question + q
        if bodies[site.teacher][i:i + 6] != creator[h:h + 6]:
            continue
        aligned = i - site.first_core == site.creator + h - site.second_core
        record["same_offset" if aligned else "different_offset"] += 1
        record["anchored_match"] += anchored
        if arm == "raw":
            record["raw_matches"].append(site.key)
        elif not aligned:
            record["other_transport_matches"].append(site.key)
    return audit


def learn(tokens, tape):
    chart = {}
    for i, (token, rank) in enumerate(zip(tokens, tape)):
        old = chart.setdefault(token, rank)
        if old != rank:
            return None, (i, old, rank)
    return chart, None


def evaluate(question, answer, creator, chart, site, observed, homologous):
    new = {}
    credit = []
    for i, (token, rank) in enumerate(zip(creator, observed)):
        if token not in chart:
            old = new.setdefault(token, rank)
            if old != rank:
                return (i, old, rank), ()
            continue
        if chart[token] != rank:
            return (i, chart[token], rank), ()
        if homologous is not None:
            q_index = homologous + i - site.question
            a_index = homologous + i - site.answer
            if ((0 <= q_index < len(question) and question[q_index] == token)
                    or (0 <= a_index < len(answer) and answer[a_index] == token)):
                continue
        credit.append(i)
    return None, tuple(credit)


def teacher_cache(modes, bodies, question, answer):
    charts = {}
    for site, arm, held, homologous in modes:
        key = site.teacher, site.question, site.answer
        if key not in charts:
            q, a = site.question, site.answer
            tape = bodies[site.teacher]
            observed = tape[q:q + len(question)] + tape[a:a + len(answer)]
            charts[key] = learn(question + answer, observed)
        chart, conflict = charts[key]
        yield site, arm, held, homologous, chart, conflict


def eye_census(candidates, q, a, hold):
    trace = []
    fits = defaultdict(list)
    anchored_fits = defaultdict(int)
    for site, arm, observed, homologous, chart, conflict in candidates:
        if conflict is not None:
            trace.append((site.key, arm, "teacher", conflict))
            continue
        clash, credit = evaluate(q, a, hold, chart, site, observed, homologous)
        if clash is not None:
            trace.append((site.key, arm, "holdout", clash))
            continue
        count = len({hold[i] for i in credit})
        fits[arm].append((site.key, credit, count))
        anchored_fits[arm] += site.question == site.first_core and site.creator == site.second_core
        trace.append((site.key, arm, "fit", (credit, count)))
    outputs = {}
    for arm in ("raw", "transport"):
        values = fits[arm]
        called = [row for row in values if len(row[1]) >= 5 and row[2] >= 3]
        outputs[arm] = {"fits": len(values), "anchors": anchored_fits[arm],
                        "qualifying": len(called), "score": max((len(row[1]) for row in values if row[2] >= 3), default=0),
                        "first_qualifiers": called[:8]}
    return outputs, canonical_digest(sorted(trace))


def shuffle_hold(hold, learned, rng):
    perm = {}
    for condition in (True, False):
        originals = sorted(token for token in set(hold) if (token in learned) == condition)
        shuffled = originals.copy()
        rng.shuffle(shuffled)
        perm.update(zip(originals, shuffled))
    return tuple(perm[token] for token in hold)


def maximum(candidates, q, a, hold, known):
    if len(set(hold) & known) < 3:
        return 0
    best = 0
    for site, _, observed, homologous, chart, _ in candidates:
        clash, credit = evaluate(q, a, hold, chart, site, observed, homologous)
        if clash is None and len(credit) > best and len({hold[i] for i in credit}) >= 3:
            best = len(credit)
    return best


def calibration(models):
    rng = random.Random(43720261212)
    all_controls = []
    for model, (q, a, h) in models.items():
        types = sorted(set(q + a + h))
        chart = dict(zip(types, rng.sample(range(83), len(types))))
        planted_slices = [[chart[token] for token in part] for part in (q, a, h)]
        teacher, conflict = learn(q + a, planted_slices[0] + planted_slices[1])
        assert conflict is None
        site = Site(("control", 0, "adjacent", 3, 26, 63), "S", 3, 26, "T", 63, 3, 3, 103)
        pinned = {("S", 0): 66}
        for start, tape in zip((3, 26, 63), planted_slices):
            pinned.update({("S", i): rank for i, rank in enumerate(tape, start)})
        first = fill_bodies({"S": 107}, pinned, rng)["S"]
        perm = list(range(83))
        rng.shuffle(perm)
        second = [66, 0, 1] + [perm[rank] for rank in first[3:103]] + [8] * 4
        inverse = {value: rank for rank, value in enumerate(perm)}
        changed = []
        for name, tape, hom in (("raw", planted_slices[2], None),
                                ("transport", [inverse[r] for r in second[63:63 + len(h)]], 63)):
            clash, exposed = evaluate(q, a, h, teacher, site, tape, hom)
            assert clash is None
            if exposed:
                idx = exposed[0]
                broken = tape.copy()
                broken[idx] = (broken[idx] + 1) % 83
                bad, _ = evaluate(q, a, h, teacher, site, broken, hom)
                assert bad and bad[0] == idx
                changed.append((name, idx))
        all_controls.append({"model": model, "chart": sorted(chart.items()), "first": first, "second": second,
                             "permutation": perm, "changed": changed})
    guard = Site(("sync", 0, "adjacent", 3, 7, 3), "S", 3, 7, "T", 3, 3, 3, 22)
    q, a = tuple("ABCD"), tuple("EFGH")
    seen = dict(zip(q + a, range(8)))
    assert evaluate(q, a, q, seen, guard, [0, 1, 2, 3], 3) == (None, ())
    assert evaluate(q, a, q, seen, guard, [0, 1, 2, 3], None) == (None, (0, 1, 2, 3))
    return all_controls


def main():
    began = perf_counter()
    _, words = independent_verse()
    bodies, seams = read_carrier()
    catalogue = load_json(ATLAS)["rows"]
    sizes = [sum(map(len, row)) for row in words]
    sites = list(scan_sites(catalogue, bodies, seams, sizes))
    modes = list(site_modes(sites, catalogue, bodies, sizes[2]))
    word_relative = word_census(modes, bodies, words)
    models = {f"{clock}:{depth}": tuple(contexts(line, depth, clock) for line in words)
              for clock, depth in product(("line", "word"), range(1, 6))}
    candidates = {}
    observed = {}
    for model, (q, a, h) in models.items():
        all_cases = list(teacher_cache(modes, bodies, q, a))
        results, sha = eye_census(all_cases, q, a, h)
        observed[model] = {"source_opportunities": sum(token in q + a for token in h),
                           "source_types": len(set(h) & set(q + a)), "by_arm": results, "trace_sha256": sha}
        candidates[model] = [row for row in all_cases if row[-1] is None]
    rng = random.Random(NULL_SEED)
    draws = []
    for _ in range(99):
        holdouts = {model: shuffle_hold(h, set(q + a), rng) for model, (q, a, h) in models.items()}
        maxima = {model: maximum(candidates[model], q, a, holdouts[model], set(q + a))
                  for model, (q, a, _) in models.items()}
        draws.append({"holdouts": holdouts, "maxima": maxima, "score": max(maxima.values())})
    score = max(arm["score"] for model in observed.values() for arm in model["by_arm"].values())
    result = {"word": word_relative, "modes": len(modes), "models": observed,
              "controls": calibration(models), "eye_score": score, "null_seed": NULL_SEED,
              "null": draws, "tail": [1 + sum(draw["score"] >= score for draw in draws), 100],
              "wall_seconds": perf_counter() - began}
    write_json(RESULT, result)
    print(json.dumps({"word": word_relative, "eye_score": score, "tail": result["tail"],
                      "wall_seconds": result["wall_seconds"]}, ensure_ascii=False))


if __name__ == "__main__":
    main()
