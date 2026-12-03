"""One-error shared-crib check on the all-start W115 candidates."""

import json
import sys
from collections import Counter
from dataclasses import dataclass
from hashlib import sha256
from itertools import product
from time import perf_counter

from .followups import OUTPUT, read_physical_bodies
from .screen import (QUOTES, Binding, Span, control_packet, fit, forecast, forms,
                     pairwise_fit, round_trip, utc)


@dataclass(frozen=True)
class Repair:
    kind: str
    skip: int
    retained: Binding
    text: str
    alternatives: tuple


def restored(glyphs, index, label):
    return glyphs[:index] + (label,) + glyphs[index:]


def repair_options(chart, text, glyphs, skip, palette, cap):
    neighbors = set(glyphs[max(0, skip - 1):skip + 1])
    mapping = dict(chart)
    letter = text[skip]
    room = letter == " " or sum(token == letter for token in mapping.values()) < cap
    return tuple(glyph for glyph in palette if glyph not in neighbors
                 and (mapping.get(glyph) == letter or (glyph not in mapping and room)))


def make_repair(kind, form, panel, start, skip, raw, palette, cap=3):
    literal = form.loon
    glyphs = raw[:skip] + raw[skip + 1:] if kind != "missing_glyph" else raw
    text = literal if kind == "extra_glyph" else literal[:skip] + literal[skip + 1:]
    chart, stage = fit(text, glyphs, cap=cap)
    assert stage == pairwise_fit(text, glyphs, cap)
    if chart is None:
        return None
    if kind == "extra_glyph":
        alternatives = ()
    else:
        alternatives = repair_options(chart, literal, glyphs, skip, palette, cap)
        if not alternatives:
            return None
    return Repair(kind, skip, Binding(Span(panel, start, glyphs), chart), text, alternatives)


def minimum_alias_cap(form, source, chart, completions):
    counts = Counter(token for _, token in chart if token != " ")
    letter = form.loon[source.skip] if completions else " "
    if letter != " " and set(completions).isdisjoint(dict(chart)):
        counts[letter] += 1
    return max(counts.values())


def assess(form, source, target, palette, cap=3):
    retained = source.retained
    combined, stage = fit(form.eggs, target.glyphs, retained.chart, cap)
    assert stage == pairwise_fit(source.text + form.eggs, retained.span.glyphs + target.glyphs, cap)
    if combined is None:
        return stage, None

    glyphs = retained.span.glyphs
    completions = ()
    if source.kind != "extra_glyph":
        skip = source.skip
        completions = repair_options(combined, form.loon, glyphs, skip, source.alternatives, cap)
        # Try the entire palette without the local fit or the chart shortcut.
        explicit = tuple(label for label in palette
                         if label not in glyphs[max(0, skip - 1):skip + 1]
                         and pairwise_fit(form.loon + form.eggs,
                                          restored(glyphs, skip, label) + target.glyphs, cap) == "legal")
        assert completions == explicit
        if not completions:
            return "no_legal_completion", None

    correct, conflicts, glyph_count, novel = forecast(form, retained, target)
    expected = tuple(j for j, glyph in enumerate(target.glyphs) if form.eggs[j] != " "
                     and any(glyph == present and form.eggs[j] == source.text[i]
                             for i, present in enumerate(glyphs)))
    assert not conflicts and correct == expected
    assert glyph_count == len({target.glyphs[j] for j in expected})
    assert bool(novel) == any(sum(j in left or j in right for j in expected) >= 2 for _, left, right in form.novel)
    stage = "qualified" if len(correct) >= 8 and glyph_count >= 4 and novel else "prediction_or_novelty_floor"
    repaired = glyphs if not completions else restored(glyphs, source.skip, completions[0])
    repaired_chart, _ = fit(form.loon, repaired, combined, cap)
    assert repaired_chart is not None
    minimum_cap = minimum_alias_cap(form, source, combined, completions)
    explicit_cap = min(max(Counter(token for _, token in chart if token != " ").values())
                       for chart in (fit(form.loon, restored(glyphs, source.skip, label), combined, cap)[0]
                                     for label in completions)) if completions else minimum_cap
    assert minimum_cap == explicit_cap
    return stage, {"loon": retained.span.key, "eggs": target.key, "repair": source.kind,
                   "skip": source.skip, "forecast_positions": correct, "forecast_glyphs": glyph_count,
                   "novelty": novel, "completion_labels": completions, "minimum_alias_cap": minimum_cap,
                   "chart": repaired_chart,
                   "loon_alias_indices": round_trip(form.loon, repaired, repaired_chart),
                   "egg_alias_indices": round_trip(form.eggs, target.glyphs, repaired_chart)}


def local_matches(bodies, text, replay=False, cap=3):
    matches = []
    for panel, body in bodies.items():
        for start in range(len(body) - len(text) + 1):
            glyphs = body[start:start + len(text)]
            chart, reason = fit(text, glyphs, cap=cap)
            if replay or chart is not None:
                assert reason == pairwise_fit(text, glyphs, cap)
            if chart is not None:
                matches.append(Span(panel, start, glyphs))
    return matches


def egg_shape_control(bodies, draws):
    outcomes = []
    for index, quote in enumerate((QUOTES, *(tuple(draw["quotes"]) for draw in draws))):
        by_arm = {form.arm: local_matches(bodies, form.eggs, replay=index in (0, 1, 200, 399)) for form in forms(quote)}
        outcomes.append({"fits": {arm: len(matches) for arm, matches in by_arm.items()},
                         "panels": sorted({span.body for matches in by_arm.values() for span in matches})})
    observed, *nulls = outcomes
    count = sum(observed["fits"].values())
    return {"observed": observed, "nulls": nulls,
            "inclusive_tail": [1 + sum(sum(row["fits"].values()) >= count for row in nulls), 1 + len(nulls)]}


def source_candidates(bodies, sweep, palette, cap):
    prepared = []
    for form in forms(QUOTES):
        outcome = sweep[f"loon_{form.arm}"]
        candidates = []
        width = len(form.loon)
        for panel, start, distance in outcome["distance_at_most_one"]:
            assert distance == 1
            raw = bodies[panel][start:start + width]
            candidates.extend(("wrong_glyph", panel, start, skip, raw) for skip in range(width))
        for label, kind, delta in (("quote_omission", "missing_glyph", -1), ("extra_glyph", "extra_glyph", 1)):
            for record in outcome["indel_witnesses"][label]:
                panel, start, skip = (record[key] for key in ("panel", "start", "skip"))
                candidates.append((kind, panel, start, skip, bodies[panel][start:start + width + delta]))
        rows = [make_repair(kind, form, panel, start, skip, raw, palette, cap)
                for kind, panel, start, skip, raw in candidates]
        prepared.append((form, tuple(row for row in rows if row is not None)))
    return tuple(prepared)


def controls():
    _, arm, nominations, bodies, _ = control_packet(0, True)
    (loon_panel, loon_start), (egg_panel, egg_start) = nominations[0]
    form = next(form for form in forms(QUOTES) if form.arm == arm)
    loon = bodies[loon_panel][loon_start:loon_start + len(form.loon)]
    eggs = bodies[egg_panel][egg_start:egg_start + len(form.eggs)]
    skip = len(loon) // 2
    foreign = next(glyph for i, glyph in enumerate(loon) if form.loon[i] != form.loon[skip]
                   and glyph not in loon[skip - 1:skip + 2])
    shorter = loon[:skip] + loon[skip + 1:]
    cases = {"wrong_glyph": restored(shorter, skip, foreign), "missing_glyph": shorter,
             "extra_glyph": restored(loon, skip, foreign)}
    for kind, corrupted in cases.items():
        repair = make_repair(kind, form, loon_panel, loon_start, skip, corrupted, tuple(range(83)))
        assert repair is not None and (kind == "extra_glyph" or loon[skip] in repair.alternatives)
        stage, witness = assess(form, repair, Span(egg_panel, egg_start, eggs), tuple(range(83)))
        assert stage == "qualified" and (kind == "extra_glyph" or loon[skip] in witness["completion_labels"])
    return tuple(cases)


def run(cap):
    started, clock = utc(), perf_counter()
    positive = controls()
    bodies, cells, hashes = read_physical_bodies()
    sweep = json.loads((OUTPUT / "all_starts.json").read_bytes())["forms"]
    palette = tuple(sorted({glyph for body in bodies.values() for glyph in body}))
    assert len(palette) == 83
    prepared = source_candidates(bodies, sweep, palette, cap)
    source_seal = {form.arm: [{"kind": row.kind, "skip": row.skip, "span": row.retained.span.key,
                              "chart": row.retained.chart, "repair_labels": row.alternatives} for row in repairs]
                   for form, repairs in prepared}
    prefix = "repair" if cap == 3 else "repair_uncapped"
    seal = OUTPUT / f"{prefix}_sources.json"
    seal.write_text(json.dumps({"sealed_utc": utc(), "arms": source_seal},
                               ensure_ascii=False, separators=(",", ":")) + "\n")
    result = {}
    for form, repairs in prepared:
        targets = local_matches(bodies, form.eggs, replay=True, cap=cap)
        swept = sweep[f"eggs_{form.arm}"]
        expected = swept["capped_exact"] if cap == 3 else [
            [panel, start] for panel, start, distance in swept["distance_at_most_one"] if distance == 0]
        assert [list(target.key) for target in targets] == expected
        counts = Counter()
        witnesses = []
        for source, target in product(repairs, targets):
            if source.retained.span.body != target.body:
                stage, witness = assess(form, source, target, palette, cap)
                counts[stage] += 1
                if witness is not None:
                    panel, start = source.retained.span.key
                    raw_width = len(form.loon) + (source.kind == "extra_glyph") - (source.kind == "missing_glyph")
                    witness.update(loon_raw=cells[panel][start:start + raw_width],
                                   egg_raw=cells[target.body][target.start:target.start + len(form.eggs)])
                    witnesses.append({"stage": stage, **witness})
        result[form.arm] = {"source_repairs": dict(Counter(source.kind for source in repairs)),
                            "target_spans": [target.key for target in targets],
                            "stage_counts": dict(counts), "completed_unions": witnesses}
    receipt = {"positive_repairs": positive, "arms": result, "cap": cap,
               "input_sha256": hashes, "start_utc": started, "end_utc": utc(), "wall_seconds": perf_counter() - clock,
               "source_seal_sha256": sha256(seal.read_bytes()).hexdigest()}
    if cap == 3:
        nulls = json.loads((OUTPUT / "conditional_null.json").read_bytes())["draws"]
        receipt["egg_control"] = egg_shape_control(bodies, nulls)
        receipt["end_utc"] = utc()
        receipt["wall_seconds"] = perf_counter() - clock
    (OUTPUT / f"{prefix}.json").write_text(json.dumps(receipt, ensure_ascii=False, separators=(",", ":")) + "\n")
    print(json.dumps({"arms": {arm: {k: v for k, v in summary.items() if k != "completed_unions"}
                               for arm, summary in result.items()}, "wall_seconds": receipt["wall_seconds"]}))


if __name__ == "__main__":
    if sys.argv[1:] == ["--uncapped"]:
        run(83)
    else:
        assert not sys.argv[1:]
        run(3)
