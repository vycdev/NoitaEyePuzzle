#!/usr/bin/env python3
"""Vary native starts and held-out locations under a prefix-preserving glyph null."""

import argparse
from collections import Counter, defaultdict
from functools import lru_cache
import gzip
from itertools import product
import json
import random
import time

from join import SharedChartJoin
from replay import TitleSupport, domain, masks, physical, word_locations
from screen import (
    GEN, HINT, MODELS, RESULTS, TITLE, catalogue, compact, digest, shape, utc, width_range,
    word_cuts, write,
)


MIN_HINT = min(width_range(HINT))
MAX_HINT = max(width_range(HINT))
TITLE_WIDTHS = tuple(width_range(TITLE))
SCOPES = ("original", "receivers", "titles", "both")


def cross_word_units():
    hosts = Counter()
    for word in HINT:
        hosts.update({word[start:end] for start in range(len(word))
                      for end in range(start + 1, min(len(word), start + 3) + 1)})
    return {unit for unit, count in hosts.items() if count > 1}


def title_origins(bodies, starts):
    for panel, body in enumerate(bodies):
        for origin in [0] + starts[panel]:
            for start in range(origin, min(origin + 2, len(body))):
                yield panel, origin, start


def cut_catalogue(words):
    return catalogue(words, {shape(sum(words_cut, ())) for words_cut in
                             product(*(tuple(word_cuts(word)) for word in words))})


def compressed_catalogue():
    path = GEN / "frame_catalogue.json.gz"
    title = cut_catalogue(TITLE)
    with gzip.open(path, "wt", encoding="utf-8") as handle:
        for signature, cuts in sorted(title.items()):
            handle.write(compact([signature, sorted(cuts)]) + "\n")
    return path, title


def seal_prefixes(bodies, starts, title):
    @lru_cache(maxsize=16384)
    def projected(signature):
        widths = []
        forced = None
        letter_forced = ()
        for width in TITLE_WIDTHS:
            if width > len(signature):
                break
            slots = signature[:width]
            cuts = title.get(slots, ())
            if not cuts:
                continue
            widths.append((width, len(cuts)))
            for cut in cuts:
                pairs = set(zip(cut, slots))
                forced = pairs if forced is None else forced & pairs
                if width == TITLE_WIDTHS[-1]:
                    letter_forced = sorted(pairs)
        return widths, sorted(forced or ()), letter_forced

    rows = []
    for panel, origin, start in title_origins(bodies, starts):
        prefix = bodies[panel][start:start + TITLE_WIDTHS[-1]]
        plan = list(dict.fromkeys(prefix))
        widths, bounded, letter = projected(shape(prefix))
        rows.append(dict(panel=panel, origin=origin, start=start, prefix=prefix, counts=widths,
                         bounded=[(u, plan[g]) for u, g in bounded],
                         letter=[(u, plan[g]) for u, g in letter]))
    return rows


def tracks(starts, origin, stop):
    yield "immediate", stop
    boundary = next((point for point in starts if point >= stop), None)
    if boundary is not None and boundary < origin + 32:
        yield "row", boundary


def shuffled_packet(bodies, rng):
    for body in bodies:
        held, suffix = body[:24], body[24:]
        for attempt in range(1, 10001):
            trial = suffix.copy()
            rng.shuffle(trial)
            if all(a != b for a, b in zip(held[-1:] + trial, trial)):
                yield held + trial, attempt
                break
        else:
            raise RuntimeError("no-double structure-matched draw exhausted")


def plants():
    rng = random.Random(386212)
    title = ("A", "C", "U", "N", "NI", "N", "G") + tuple(TITLE[-1])
    hint = tuple("".join(HINT))
    for placement in ("receivers", "titles", "both"):
        for case in range(4):
            panel, other = (case + 2) % 9, (case + 5) % 9
            base = 0 if placement == "receivers" else 22
            start = base + (case % 2)
            target = case % 2 if placement == "titles" else 33 + case
            track = ("immediate", "row")[case // 2]
            starts = [[22, 44, 66] for _ in range(9)]
            offset = dict(tracks(starts[panel], base, start + len(title)))[track]
            bodies = [[None] * 81 for _ in range(9)]
            units = sorted(set(title + hint))
            chart = dict(zip(units, rng.sample(range(83), len(units))))
            title_ct, hint_ct = [[chart[x] for x in cut] for cut in (title, hint)]
            bodies[panel][start:start + len(title)] = title_ct
            bodies[panel][offset:offset + len(hint)] = hint_ct
            bodies[other][target:target + len(hint)] = hint_ct
            for body in bodies:
                for i, g in enumerate(body):
                    if g is None:
                        choices = set(range(83)) - set(body[max(0, i - 1):i + 2])
                        body[i] = rng.choice(sorted(choices))
            for arm in ("positive", "collision"):
                packet = [body.copy() for body in bodies]
                if arm == "collision":
                    if case % 2:
                        j = next(i for i, unit in enumerate(hint) if unit != hint[0])
                        packet[other][target + j] = hint_ct[0]
                    else:
                        j = next(i for i, unit in enumerate(hint) if hint.count(unit) > 1)
                        packet[other][target + j] = min(set(range(83)) - set(chart.values()))
                truth = dict(p=panel, s=start, h=offset, r=other, t=target, location=placement,
                             arm=arm, title=title, hint=hint)
                yield f"{placement}:{case}:{arm}", packet, starts, truth


def collect_cases():
    yield from plants()
    bodies, starts = physical()
    assert all(all(a != b for a, b in zip(body, body[1:])) for body in bodies)
    yield "eye", bodies, starts, None
    rng = random.Random(386224)
    for i in range(199):
        sequences, tries = zip(*shuffled_packet(bodies, rng))
        assert all(Counter(src) == Counter(new) and src[:24] == new[:24]
                   for src, new in zip(bodies, sequences))
        yield f"null:{i}", sequences, starts, tries


def receiver_shapes(bodies):
    index = defaultdict(list)
    for panel, body in enumerate(bodies):
        for start in range(len(body) - MIN_HINT + 1):
            index[tuple(body[start:start + MIN_HINT])].append((panel, start))
    return index


def plan_widths(model, counts):
    return (width for width, n in counts if n and
            (model == "bounded" or width == TITLE_WIDTHS[-1]))


def nominal_layouts(bodies, starts, rows):
    counts = Counter()
    for row in rows:
        source, origin, start = (row[k] for k in ("panel", "origin", "start"))
        for model in MODELS:
            title_widths = [TITLE_WIDTHS[-1]] if model == "letter" else TITLE_WIDTHS
            hint_widths = [MAX_HINT] if model == "letter" else width_range(HINT)
            for width in title_widths:
                if start + width > len(bodies[source]):
                    continue
                for _, offset in tracks(starts[source], origin, start + width):
                    for hint_width in hint_widths:
                        if offset + hint_width <= len(bodies[source]):
                            for neighbor, body in enumerate(bodies):
                                if neighbor == source:
                                    continue
                                choices = max(0, len(body) - hint_width + 1)
                                counts["both"] += choices
                                counts["titles"] += min(choices, 2)
                                if origin == 0:
                                    counts["receivers"] += choices
                                    counts["original"] += min(choices, 2)
    return counts


def pools():
    hint = cut_catalogue(HINT)
    choices = {}
    for signature, cuts in hint.items():
        rows = []
        for cut in sorted(cuts):
            hosts = word_locations(HINT, cut)
            counts = Counter(cut)
            shared = {u for u in set(cut) if len({w for v, w in zip(cut, hosts) if u == v}) > 1}
            rows.append((cut, counts, shared))
        choices[signature] = rows
    return choices


def score(bodies, starts, sealed, title, hint, targets, score_only=False):
    summary = {scope: Counter() for scope in SCOPES}
    best = {}
    hint_units = {unit for options in hint.values() for _, counts, _ in options for unit in counts}
    repeatable = cross_word_units()
    for row in sealed:
        p, origin, start = row["panel"], row["origin"], row["start"]
        for model in MODELS:
            forced = dict(row[model])
            if score_only and not forced.keys() & repeatable:
                continue
            for width in plan_widths(model, row["counts"]):
                tg = row["prefix"][:width]
                candidates = title[shape(tg)]
                join = None
                for track, offset in tracks(starts[p], origin, start + width):
                    available = targets(p, offset)
                    for cipher, eligible in available:
                        if model == "letter" and len(cipher) != MAX_HINT:
                            continue
                        for hc, _, reuse_units in hint.get(shape(cipher), ()):
                            if score_only and not forced.keys() & reuse_units:
                                continue
                            glyph_to_unit = dict(zip(cipher, hc))
                            cells = [i for i, (u, g) in enumerate(zip(hc, cipher)) if forced.get(u) == g]
                            cross = bool(reuse_units & {hc[i] for i in cells})
                            merit = len(cells) if cross else 0
                            if score_only and not merit:
                                continue
                            if join is None:
                                join = SharedChartJoin(tg, candidates, hint_units)
                            count, tc = join.match(glyph_to_unit)
                            if not count:
                                continue
                            for r, second in eligible:
                                scopes = ["both"]
                                if origin == 0:
                                    scopes.append("receivers")
                                if second <= 1:
                                    scopes.append("titles")
                                    if origin == 0:
                                        scopes.append("original")
                                for scope in scopes:
                                    counts_for_scope = summary[scope]
                                    counts_for_scope["transfer"] += count
                                    counts_for_scope["qualified"] += count * (merit >= 4)
                                    counts_for_scope["score"] = max(counts_for_scope["score"], merit)
                                    location = (p, start, track, offset, r, second, model, tc, hc)
                                    ranking = (-merit, -len(cells), location)
                                    if scope not in best or ranking < best[scope][0]:
                                        best[scope] = (ranking, dict(
                                            source=p, origin=origin, start=start, track=track,
                                            offset=offset, receiver=r, second=second, model=model,
                                            title=tc, hint=hc, forced=row[model], cells=cells,
                                            word_reuse=cross))
    return summary, {scope: value for scope, (_, value) in best.items()}


def fast_targets(bodies):
    seeds = receiver_shapes(bodies)

    @lru_cache(maxsize=None)
    def at(panel, offset):
        body = bodies[panel]
        seed = tuple(body[offset:offset + MIN_HINT])
        options = [(p, s) for p, s in seeds.get(seed, ()) if p != panel]
        values = []
        for width in range(MIN_HINT, MAX_HINT + 1):
            if not options or offset + width > len(body):
                break
            cipher = tuple(body[offset:offset + width])
            options = [(p, s) for p, s in options if tuple(bodies[p][s:s + width]) == cipher]
            if options:
                values.append((cipher, options))
        return values

    return at


def plant_binding(truth, bodies, sealed):
    title, hint = truth["title"], truth["hint"]
    row = next(row for row in sealed if (row["panel"], row["start"]) == (truth["p"], truth["s"]))
    source, target = bodies[truth["p"]], bodies[truth["r"]]
    c1 = source[truth["s"]:truth["s"] + len(title)]
    c2 = source[truth["h"]:truth["h"] + len(hint)]
    c3 = target[truth["t"]:truth["t"] + len(hint)]
    assert masks(title + hint) == masks(c1 + c2)
    exact = masks(title + hint + hint) == masks(c1 + c2 + c3)
    assert exact == (truth["arm"] == "positive")
    forced = dict(row["bounded"])
    calls = [(u, word) for u, glyph, word in zip(hint, c2, word_locations(HINT, hint))
             if forced.get(u) == glyph]
    assert len(calls) >= 4 and len(set(calls)) > len({unit for unit, _ in calls})
    return len(calls), exact


def run(resume, budget, score_only):
    started, before = utc(), time.process_time()
    staged = list(collect_cases())
    catalogue_path = GEN / "frame_catalogue.json.gz"
    seal = GEN / "frame_title_seal.jsonl.gz"
    if resume:
        receipt = json.loads((RESULTS / "frame_seal.json").read_text())
        assert receipt["cases"] == len(staged) and digest(seal) == receipt["sha256"]
        assert digest(catalogue_path) == receipt["catalogue_sha256"]
        with gzip.open(catalogue_path, "rt", encoding="utf-8") as handle:
            title = {tuple(key): list(map(tuple, values)) for key, values in map(json.loads, handle)}
    else:
        catalogue_path, title = compressed_catalogue()
        with gzip.open(seal, "wt", encoding="utf-8") as handle:
            for tag, bodies, starts, _ in staged:
                if time.process_time() - before > budget:
                    raise TimeoutError("frame title stage CPU cap")
                handle.write(compact([tag, seal_prefixes(bodies, starts, title)]) + "\n")
        receipt = dict(stage="frame", started=started, sealed=utc(), cases=len(staged),
                       title_cpu=time.process_time() - before, bytes=seal.stat().st_size,
                       sha256=digest(seal), catalogue_sha256=digest(catalogue_path),
                       catalogue_bytes=catalogue_path.stat().st_size)
        write(RESULTS / "frame_seal.json", receipt)
    cases = []
    hint = pools()
    with gzip.open(seal, "rt", encoding="utf-8") as handle:
        for (tag, bodies, starts, meta), line in zip(staged, handle):
            if time.process_time() - before > budget:
                raise TimeoutError("frame hint stage CPU cap")
            label, rows = json.loads(line)
            assert tag == label
            outcome, best = score(bodies, starts, rows, title, hint, fast_targets(bodies),
                                  score_only=score_only and tag.startswith("null:"))
            record = dict(id=tag, totals=outcome)
            if tag == "eye":
                record.update(best=best, nominal=nominal_layouts(bodies, starts, rows),
                              origins=[sum(r["panel"] == p for r in rows) for p in range(len(bodies))])
            elif tag.startswith("null:"):
                record["shuffle_tries"] = list(meta)
            else:
                calls, exact = plant_binding(meta, bodies, rows)
                record.update(best=best, true_calls=calls, true_exact=exact)
                if exact:
                    assert outcome[meta["location"]]["qualified"] > 0
            cases.append(record)
    assert len(cases) == len(staged) and digest(seal) == receipt["sha256"]
    eye = next(record for record in cases if record["id"] == "eye")
    nulls = [record["totals"]["both"].get("score", 0) for record in cases
             if record["id"].startswith("null:")]
    receipt.update(cases_scored=cases, null_scores=Counter(nulls), null_positive_merit_only=score_only,
                   grade_started=started if resume else receipt["sealed"], grade_resumed=resume,
                   finished=utc(), cpu=time.process_time() - before + (receipt["title_cpu"] if resume else 0),
                   numerator=1 + sum(value >= eye["totals"]["both"].get("score", 0) for value in nulls),
                   denominator=1 + len(nulls))
    write(RESULTS / "frame.json", receipt)


def full_targets(bodies):
    locations = defaultdict(list)
    for panel, body in enumerate(bodies):
        for width in width_range(HINT):
            for start in range(len(body) - width + 1):
                locations[width, tuple(body[start:start + width])].append((panel, start))
    return locations


def reference(bodies, starts, sealed, title, hint, score_only=False):
    target_index = full_targets(bodies)
    summary = {scope: Counter() for scope in SCOPES}
    repeatable = cross_word_units()
    for row in sealed:
        p, origin, start = row["panel"], row["origin"], row["start"]
        assert row["prefix"] == bodies[p][start:start + TITLE_WIDTHS[-1]]
        assert origin in [0] + starts[p] and start in (origin, origin + 1)
        versions = defaultdict(list)
        for n in TITLE_WIDTHS:
            if len(row["prefix"]) >= n:
                versions[n] = title.get(masks(row["prefix"][:n]), [])
        assert row["counts"] == [[n, len(cuts)] for n, cuts in versions.items() if cuts]
        for model in MODELS:
            cuts = [tc for n, alternatives in versions.items() for tc in alternatives
                    if model == "bounded" or n == TITLE_WIDTHS[-1]]
            if not cuts:
                assert not row[model]
                continue
            bound = set(zip(cuts[0], row["prefix"]))
            for tc in cuts[1:]:
                bound.intersection_update(zip(tc, row["prefix"]))
            assert sorted(bound) == [tuple(pair) for pair in row[model]]
            if score_only and not any(unit in repeatable for unit, _ in bound):
                continue
            by_width = defaultdict(list)
            for tc in cuts:
                by_width[len(tc)].append(tc)
            for n, candidates in by_width.items():
                title_glyphs = tuple(row["prefix"][:n])
                truth = TitleSupport(title_glyphs, candidates)
                end = start + n
                following_rows = [s for s in starts[p] if end <= s < origin + 32]
                hint_spans = [end] + ([min(following_rows)] if following_rows else [])
                for offset in hint_spans:
                    for length in width_range(HINT):
                        if offset + length > len(bodies[p]) or model == "letter" and length != MAX_HINT:
                            continue
                        glyphs = tuple(bodies[p][offset:offset + length])
                        receivers = [(r, s) for r, s in target_index.get((length, glyphs), ()) if r != p]
                        if not receivers:
                            continue
                        eligible = {scope: 0 for scope in SCOPES}
                        early = sum(s <= 1 for _, s in receivers)
                        eligible.update(both=len(receivers), titles=early)
                        if origin == 0:
                            eligible.update(original=early, receivers=len(receivers))
                        for hc in hint.get(masks(glyphs), ()):
                            hosts = word_locations(HINT, hc)
                            forecasts = [(u, host) for (u, g), host in zip(zip(hc, glyphs), hosts)
                                         if (u, g) in bound]
                            reuse = len({u for u, _ in forecasts}) < len(set(forecasts))
                            value = len(forecasts) if reuse else 0
                            if score_only and not value:
                                continue
                            valid = truth.matching(glyphs, hc)
                            if valid:
                                first = (valid & -valid).bit_length() - 1
                                assert masks(candidates[first] + hc) == masks(title_glyphs + glyphs)
                                count = bin(valid).count("1")
                                for scope, k in eligible.items():
                                    if k:
                                        summary[scope]["transfer"] += count * k
                                        summary[scope]["qualified"] += count * k * (value >= 4)
                                        summary[scope]["score"] = max(summary[scope]["score"], value)
    return summary


def check_row(bodies, starts, row):
    tc, hc = row["title"], row["hint"]
    p, at, offset, r, second = (row[k] for k in ("source", "start", "offset", "receiver", "second"))
    assert p != r and (row["track"], offset) in tracks(starts[p], row["origin"], at + len(tc))
    first = bodies[p][at:at + len(tc)]
    local = bodies[p][offset:offset + len(hc)]
    remote = bodies[r][second:second + len(hc)]
    assert masks(tc + hc + hc) == masks(first + local + remote)
    chart = dict(zip(tc + hc, first + local))
    assert first + local + remote == [chart[u] for u in tc + hc + hc]
    assert "".join(tc) == "".join(TITLE) and "".join(hc) == "".join(HINT)
    word_locations(TITLE, tc)
    hosts = word_locations(HINT, hc)
    forced = dict(row["forced"])
    calls = [i for i, (u, g) in enumerate(zip(hc, remote)) if forced.get(u) == g]
    assert calls == row["cells"]
    assert row["word_reuse"] == (len({hc[i] for i in calls}) < len({(hc[i], hosts[i]) for i in calls}))
    return len(chart)


def reference_catalogue(words):
    from replay import segment_word
    accepted = {masks(sum(cuts, ())) for cuts in product(
        *(tuple(segment_word(word)) for word in words))}
    return domain(words, accepted)


def replay():
    began, before = utc(), time.process_time()
    result = json.loads((RESULTS / "frame.json").read_text())
    seal = GEN / "frame_title_seal.jsonl.gz"
    catalogue_path = GEN / "frame_catalogue.json.gz"
    assert digest(seal) == result["sha256"]
    assert digest(catalogue_path) == result["catalogue_sha256"]
    title, hint = [reference_catalogue(words) for words in (TITLE, HINT)]
    reuse = set()
    for cuts in hint.values():
        for cut in cuts:
            hosts = word_locations(HINT, cut)
            unit_hosts = Counter(unit for unit, _ in set(zip(cut, hosts)))
            reuse.update(unit for unit, count in unit_hosts.items() if count > 1)
    assert reuse == cross_word_units()
    with gzip.open(catalogue_path, "rt", encoding="utf-8") as handle:
        manifest = {masks(signature): sorted(map(tuple, alternatives))
                    for signature, alternatives in map(json.loads, handle)}
    assert manifest == {pattern: sorted(cuts) for pattern, cuts in title.items()}
    checked = Counter()
    with gzip.open(seal, "rt", encoding="utf-8") as handle:
        for (tag, bodies, starts, meta), row, line in zip(collect_cases(), result["cases_scored"], handle):
            if time.process_time() - before > 600:
                raise TimeoutError("frame replay CPU cap")
            label, sealed = json.loads(line)
            assert tag == label == row["id"]
            checked["cases"] += 1
            checked["training_placements"] += len(sealed)
            assert [(r["panel"], r["origin"], r["start"]) for r in sealed] == list(
                title_origins(bodies, starts))
            totals = reference(bodies, starts, sealed, title, hint,
                               score_only=result["null_positive_merit_only"] and tag.startswith("null:"))
            for scope in SCOPES:
                assert dict(totals[scope]) == row["totals"][scope], (tag, scope, totals, row)
            for record in row.get("best", {}).values():
                checked["selected_bindings"] += check_row(bodies, starts, record)
            if tag == "eye":
                assert dict(nominal_layouts(bodies, starts, sealed)) == row["nominal"]
    assert checked["cases"] == result["cases"]
    write(RESULTS / "frame_replay.json", dict(started=began, finished=utc(), cpu=time.process_time() - before,
                                             totals=checked, seal_sha256=result["sha256"]))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("run", "replay"))
    parser.add_argument("--resume", action="store_true")
    parser.add_argument("--budget", type=int, default=600)
    parser.add_argument("--null-score-only", action="store_true")
    args = parser.parse_args()
    if args.stage == "run":
        run(args.resume, args.budget, args.null_score_only)
    else:
        replay()
