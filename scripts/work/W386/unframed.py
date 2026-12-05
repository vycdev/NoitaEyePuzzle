#!/usr/bin/env python3
"""Join all nonoverlapping positions of the title and two copies of the music hint."""

import argparse
from collections import Counter, defaultdict
from functools import lru_cache
import gzip
from itertools import combinations
import json
import random
import time

from framing import (
    MAX_HINT, MIN_HINT, TITLE_WIDTHS, compressed_catalogue, full_targets, pools,
    receiver_shapes, reference_catalogue, shuffled_packet,
)
from join import SharedChartJoin
from replay import TitleSupport, masks, physical, word_locations
from screen import GEN, HINT, MODELS, RESULTS, TITLE, compact, digest, shape, utc, width_range, write


MIN_TITLE = TITLE_WIDTHS[0]
MAX_TITLE = TITLE_WIDTHS[-1]


def controls():
    rng = random.Random(386308)
    title = ("A", "C", "U", "N", "NI", "N", "G") + tuple(TITLE[-1])
    hint = tuple("".join(HINT))
    for i in range(8):
        body = [[None] * 84 for _ in range(9)]
        p, s = i, 36 + i
        receiver = ((i + 1) % 9, 51 - i)
        local = (p if i < 4 else (i + 2) % 9, 3 + i)
        units = sorted(set(title + hint))
        chart = dict(zip(units, rng.sample(range(83), len(units))))
        for (panel, start), cut in (((p, s), title), (local, hint), (receiver, hint)):
            body[panel][start:start + len(cut)] = [chart[unit] for unit in cut]
        for sequence in body:
            for index in range(len(sequence)):
                if sequence[index] is None:
                    forbidden = set(sequence[max(0, index - 1):index + 2])
                    sequence[index] = rng.choice(sorted(set(range(83)) - forbidden))
        for status in ("positive", "split"):
            bodies = [sequence.copy() for sequence in body]
            if status == "split":
                r, t = receiver
                index = next(j for j, unit in enumerate(hint) if hint.count(unit) > 1)
                site = t + index
                unavailable = set(chart.values()) | set(bodies[r][site - 1:site + 2])
                bodies[r][site] = min(set(range(83)) - unavailable)
            assert all(all(a != b for a, b in zip(sequence, sequence[1:])) for sequence in bodies)
            truth = dict(title=title, hint=hint, train=(p, s), left=local, right=receiver, status=status)
            yield f"plant:{i}:{status}", bodies, truth


def all_cases():
    yield from controls()
    bodies, _ = physical()
    yield "eye", bodies, None
    rng = random.Random(386224)
    for i in range(199):
        controls_at_case = [body for body, _ in shuffled_packet(bodies, rng)]
        yield f"null:{i}", controls_at_case, None


def prefixes(bodies):
    return [(p, s, body[s:s + MAX_TITLE]) for p, body in enumerate(bodies)
            for s in range(len(body) - MIN_TITLE + 1)]


def projected_catalogue(catalogue, independent=False):
    @lru_cache(maxsize=None)
    def common_pairs(stamp):
        if independent:
            owner = {i: (group & -group).bit_length() - 1
                     for group in stamp for i in range(group.bit_length()) if group & (1 << i)}
            labels = tuple(owner[i] for i in range(len(owner)))
        else:
            labels = stamp
        cuts = catalogue.get(stamp, ())
        if not cuts:
            return None
        forced = set(zip(cuts[0], labels))
        for cut in cuts[1:]:
            forced.intersection_update(zip(cut, labels))
        return forced

    @lru_cache(maxsize=16384)
    def plans(prefix_signature):
        results = []
        for model in MODELS:
            all_widths = []
            forced = None
            for n in TITLE_WIDTHS:
                if n > len(prefix_signature) or (model == "letter" and n != MAX_TITLE):
                    continue
                physical = prefix_signature[:n]
                stamp = masks(physical) if independent else physical
                supported = common_pairs(stamp)
                if supported is None:
                    continue
                all_widths.append(n)
                forced = set(supported) if forced is None else forced & supported
            if all_widths:
                results.append((model, tuple(all_widths), sorted(forced or ())))
        return results

    def project(prefix):
        if independent:
            first = {}
            trace = tuple(first.setdefault(g, i) for i, g in enumerate(prefix))
            physical = prefix
        else:
            trace = shape(prefix)
            physical = list(dict.fromkeys(prefix))
        return [(model, widths, [(unit, physical[site]) for unit, site in forced])
                for model, widths, forced in plans(trace)]

    return project


def exact_repeats(bodies, independent=False):
    if independent:
        return {key[1]: options for key, options in full_targets(bodies).items()
                if len({p for p, _ in options}) >= 2}
    repeated = {}
    for signature, pairs in receiver_shapes(bodies).items():
        if len({p for p, _ in pairs}) < 2:
            continue
        repeated[signature] = pairs
        wave = {signature: pairs}
        for n in range(MIN_HINT, MAX_HINT):
            deeper = defaultdict(list)
            for prefix, occurrences in wave.items():
                for panel, start in occurrences:
                    if start + n < len(bodies[panel]):
                        deeper[prefix + (bodies[panel][start + n],)].append((panel, start))
            wave = {prefix: found for prefix, found in deeper.items()
                    if len({p for p, _ in found}) >= 2}
            repeated.update(wave)
    return repeated


def pairs(locations, panel, start, n, hint_n):
    eligible = [(p, s) for p, s in locations
                if p != panel or s + hint_n <= start or start + n <= s]
    return [(a, b) for a, b in combinations(sorted(eligible), 2) if a[0] != b[0]]


def nominal_layouts(lengths):
    counts = {}
    for model in MODELS:
        title_widths = (MAX_TITLE,) if model == "letter" else TITLE_WIDTHS
        hint_widths = (MAX_HINT,) if model == "letter" else width_range(HINT)
        total = 0
        for n in title_widths:
            for m in hint_widths:
                possible = [max(0, length - m + 1) for length in lengths]
                all_pairs = sum(a * b for a, b in combinations(possible, 2))
                for panel, length in enumerate(lengths):
                    same = possible[panel]
                    elsewhere = sum(possible) - same
                    for start in range(length - n + 1):
                        excluded = max(0, min(same - 1, start + n - 1) - max(0, start - m + 1) + 1)
                        total += all_pairs - elsewhere * excluded
        counts[model] = total
    return counts


def training_rows(sealed, projection):
    rows = []
    posting = defaultdict(set)
    for panel, start, prefix in sealed:
        for model, widths, bindings in projection(prefix):
            if len(bindings) < 2:
                # The most frequent possible shared unit has only three hint occurrences.
                continue
            index = len(rows)
            rows.append((panel, start, prefix, model, widths, dict(bindings)))
            for pair in bindings:
                posting[pair].add(index)
    return rows, posting


def reference_hint_pool():
    options = {}
    for signature, cuts in reference_catalogue(HINT).items():
        rows = []
        for cut in cuts:
            hosts = word_locations(HINT, cut)
            host_count = Counter(unit for unit, _ in set(zip(cut, hosts)))
            rows.append((cut, {unit for unit, count in host_count.items() if count > 1}))
        options[signature] = rows
    return options


def score_case(bodies, seal, title, hint, projection, independent=False):
    rows, posting = training_rows(seal, projection)
    repeated = exact_repeats(bodies, independent)
    sig = masks if independent else shape
    stats = Counter(repeated_types=len(repeated), training_rows=len(rows))
    best = None
    title_indexes = {}
    hints = {unit for word in HINT for left in range(len(word))
             for right in range(left + 1, min(len(word), left + 3) + 1) for unit in (word[left:right],)}
    for glyphs, locations in sorted(repeated.items()):
        group = hint.get(sig(glyphs), ())
        options = group if independent else [(cut, repeated_units) for cut, _, repeated_units in group]
        for hc, cross_reuse in options:
            if not cross_reuse:
                continue
            possible_rows = set()
            for unit, glyph in set(zip(hc, glyphs)):
                if unit in cross_reuse:
                    possible_rows.update(posting.get((unit, glyph), ()))
            for i in possible_rows:
                panel, start, prefix, model, widths, forced = rows[i]
                if model == "letter" and len(hc) != MAX_HINT:
                    continue
                calls = tuple(j for j, (unit, glyph) in enumerate(zip(hc, glyphs))
                              if forced.get(unit) == glyph)
                if len(calls) < 4:
                    continue
                for n in widths:
                    allowed = pairs(locations, panel, start, n, len(hc))
                    if not allowed:
                        continue
                    if (i, n) not in title_indexes:
                        candidates = sorted(title[sig(prefix[:n])])
                        index = (TitleSupport(prefix[:n], candidates) if independent
                                 else SharedChartJoin(prefix[:n], candidates, hints))
                        title_indexes[i, n] = candidates, index
                    candidates, index = title_indexes[i, n]
                    if independent:
                        matching = index.matching(glyphs, hc)
                        if not matching:
                            continue
                        count = bin(matching).count("1")
                        tc = candidates[(matching & -matching).bit_length() - 1]
                        assert masks(tc + hc) == masks(tuple(prefix[:n]) + glyphs)
                    else:
                        count, tc = index.match(dict(zip(glyphs, hc)))
                        if not count:
                            continue
                    stats["qualified"] += count * len(allowed)
                    stats["score"] = max(stats["score"], len(calls))
                    rank = (-len(calls), panel, start, model, tc, hc, min(allowed))
                    if best is None or rank < best[0]:
                        best = (rank, dict(panel=panel, start=start, model=model, title=tc,
                                           hint=hc, pair=min(allowed), calls=calls,
                                           forced=sorted(forced.items())))
    return dict(stats), None if best is None else best[1]


def check_witness(bodies, witness):
    p, s = witness["panel"], witness["start"]
    tc, hc = witness["title"], witness["hint"]
    a, b = witness["pair"]
    t = bodies[p][s:s + len(tc)]
    h1 = bodies[a[0]][a[1]:a[1] + len(hc)]
    h2 = bodies[b[0]][b[1]:b[1] + len(hc)]
    assert (a, b) in pairs((a, b), p, s, len(tc), len(hc))
    chart = dict(zip(tc + hc, t + h1))
    assert len(chart) == len(set(chart.values()))
    assert [chart[unit] for unit in tc + hc + hc] == t + h1 + h2
    assert "".join(tc) == "".join(TITLE) and "".join(hc) == "".join(HINT)
    word_locations(TITLE, tc)
    hosts = word_locations(HINT, hc)
    forced = dict(witness["forced"])
    calls = [i for i, (unit, glyph) in enumerate(zip(hc, h1)) if forced.get(unit) == glyph]
    assert len(calls) >= 4 and calls == list(witness["calls"])
    assert len({hc[i] for i in calls}) < len({(hc[i], hosts[i]) for i in calls})
    return len(chart)


def verify_plant(bodies, truth, projection):
    tc, hc = truth["title"], truth["hint"]
    p, s = truth["train"]
    a, b = truth["left"], truth["right"]
    glyphs = [bodies[r][start:start + n] for (r, start), n in
              zip(((p, s), a, b), (len(tc), len(hc), len(hc)))]
    assert masks(tc + hc) == masks(glyphs[0] + glyphs[1])
    exact = masks(tc + hc + hc) == masks(sum(glyphs, []))
    assert exact == (truth["status"] == "positive")
    _, widths, forced = next(plan for plan in projection(bodies[p][s:s + MAX_TITLE])
                             if plan[0] == "bounded")
    assert len(tc) in widths
    calls = [i for i, pair in enumerate(zip(hc, glyphs[1])) if pair in forced]
    assert len(calls) >= 4
    return len(calls), exact


def run(independent, resume, budget):
    began, before = utc(), time.process_time()
    seal = GEN / "unframed_title_seal.jsonl.gz"
    catalogue_path = GEN / "frame_catalogue.json.gz"
    if independent:
        title, hint = reference_catalogue(TITLE), reference_hint_pool()
        expected = json.loads((RESULTS / "unframed.json").read_text())
        assert digest(seal) == expected["sha256"]
        assert digest(catalogue_path) == expected["title_catalogue_sha256"]
    else:
        if not catalogue_path.exists():
            catalogue_path, _ = compressed_catalogue()
        with gzip.open(catalogue_path, "rt", encoding="utf-8") as handle:
            title = {tuple(key): list(map(tuple, values)) for key, values in map(json.loads, handle)}
        if resume:
            commitment = json.loads((RESULTS / "unframed_seal.json").read_text())
            assert digest(seal) == commitment["sha256"]
            assert digest(catalogue_path) == commitment["title_catalogue_sha256"]
        else:
            with gzip.open(seal, "wt", encoding="utf-8") as handle:
                for tag, bodies, _ in all_cases():
                    handle.write(compact([tag, prefixes(bodies)]) + "\n")
            commitment = dict(started=began, sealed=utc(), sha256=digest(seal), bytes=seal.stat().st_size,
                              title_catalogue_sha256=digest(catalogue_path))
            write(RESULTS / "unframed_seal.json", commitment)
        hint = pools()
    projection = projected_catalogue(title, independent)
    rows = []
    checks = Counter()
    with gzip.open(seal, "rt", encoding="utf-8") as handle:
        for (tag, bodies, truth), line in zip(all_cases(), handle):
            if time.process_time() - before > budget:
                raise TimeoutError("unframed CPU cap")
            label, sealed = json.loads(line)
            assert tag == label
            if independent:
                assert sealed == json.loads(compact(prefixes(bodies)))
            totals, witness = score_case(bodies, sealed, title, hint, projection, independent)
            record = dict(id=tag, totals=totals, best=witness, title_starts=len(sealed))
            if witness is not None:
                checks["selected_bindings"] += check_witness(bodies, witness)
            if truth is not None:
                calls, exact = verify_plant(bodies, truth, projection)
                record.update(plant_forecasts=calls, plant_exact=exact)
                if exact:
                    assert totals["score"] >= calls
            if independent:
                assert json.loads(compact(record)) == expected["rows"][len(rows)], tag
            rows.append(record)
    assert len(rows) == 216
    if independent:
        write(RESULTS / "unframed_replay.json", dict(started=began, finished=utc(),
                                                     cpu=time.process_time() - before,
                                                     cases=len(rows), checks=checks,
                                                     nominal=nominal_layouts(list(map(len, physical()[0])))))
    else:
        eye = next(row for row in rows if row["id"] == "eye")
        nulls = Counter(row["totals"].get("score", 0) for row in rows if row["id"].startswith("null:"))
        count = 1 + sum(n for score, n in nulls.items() if score >= eye["totals"].get("score", 0))
        write(RESULTS / "unframed.json", dict(commitment, grade_started=began,
                                              finished=utc(), cpu=time.process_time() - before,
                                              rows=rows, null_scores=nulls, numerator=count,
                                              denominator=1 + sum(nulls.values())))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("run", "replay"))
    parser.add_argument("--resume", action="store_true")
    parser.add_argument("--budget", type=int, default=600)
    args = parser.parse_args()
    run(args.stage == "replay", args.resume, args.budget)
