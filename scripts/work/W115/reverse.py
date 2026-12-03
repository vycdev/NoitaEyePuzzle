"""Check both body directions without changing the literal creation clauses."""

import json
from collections import Counter
from itertools import product
from time import perf_counter

from .followups import OUTPUT, read_physical_bodies
from .screen import (QUOTES, Binding, Span, evaluate, fit, forms, matching,
                     enumerate_edge_sets, pairwise_fit, source_nulls, utc)


def body_directions(bodies):
    for panel, glyphs in bodies.items():
        yield "forward", panel, glyphs
        yield "reverse", panel, glyphs[::-1]


def oriented_windows(streams, text):
    reasons = {"forward": Counter(), "reverse": Counter()}
    viable = []
    uncapped = []
    for direction, panel, body in streams:
        for start in range(len(body) - len(text) + 1):
            span = Span(panel, start, body[start:start + len(text)])
            chart, reason = fit(text, span.glyphs)
            assert pairwise_fit(text, span.glyphs) == reason
            reasons[direction][reason] += 1
            if reason != "functionality":
                uncapped.append((direction, span))
            if chart is not None:
                viable.append((direction, Binding(span, chart)))
    return tuple(viable), {key: dict(counts) for key, counts in reasons.items()}, uncapped


def raw_records(cells, direction, span):
    panel = cells[span.body] if direction == "forward" else cells[span.body][::-1]
    records = panel[span.start:span.start + len(span.glyphs)]
    assert tuple(record["glyph"] for record in records) == span.glyphs
    return records


def prepare(streams, quotes):
    return [(form, *oriented_windows(streams, form.loon)) for form in forms(quotes)]


def seal(sources, index):
    return {"packet": index, "arms": {form.arm: [(direction, binding.span.key, binding.chart)
                                                  for direction, binding in rows]
                                      for form, rows, _, _ in sources}}


def evaluate_expanded(streams, cells, prepared, details):
    edges = set()
    by_arm = {}
    for form, sources, source_reasons, source_bare in prepared:
        targets, target_reasons, target_bare = oriented_windows(streams, form.eggs)
        stages = Counter()
        witnesses = []
        for (src_direction, source), (dst_direction, target) in product(sources, targets):
            if source.span.body == target.span.body:
                continue
            stage, witness = evaluate(form, source, target.span)
            stages[stage] += 1
            if stage == "qualified":
                edges.add(tuple(sorted((source.span.body, target.span.body))))
            if witness is not None and details:
                witnesses.append({"stage": stage, "loon_direction": src_direction, "egg_direction": dst_direction,
                                  **witness})
        by_arm[form.arm] = {"source_reasons": source_reasons, "target_reasons": target_reasons,
                            "pair_stages": dict(stages), "witnesses": witnesses}
        if details:
            by_arm[form.arm]["raw_fits"] = {
                role: [{"direction": direction, "span": span.key,
                        "physical_cells": raw_records(cells, direction, span)} for direction, span in bare]
                for role, bare in (("loon", source_bare), ("eggs", target_bare))}
    disjoint = matching(tuple(cells), edges)
    assert len(disjoint) == max(enumerate_edge_sets(sorted(edges)))
    return {"score": len(disjoint), "matching": disjoint, "by_arm": by_arm}


def run():
    started, clock = utc(), perf_counter()
    bodies, cells, hashes = read_physical_bodies()
    streams = tuple(body_directions(bodies))
    planted = prepare(streams, QUOTES)
    initial_seal = {"sealed_utc": utc(), "packets": [seal(planted, 0)]}
    seal_path = OUTPUT / "reverse_sources.json"
    seal_path.write_text(json.dumps(initial_seal, ensure_ascii=False, separators=(",", ":")) + "\n")
    observed = evaluate_expanded(streams, cells, planted, details=True)
    n_pairs = sum(sum(arm["pair_stages"].values()) for arm in observed["by_arm"].values())
    nulls = []
    if n_pairs:
        prepared_nulls = [prepare(streams, quotes) for quotes in source_nulls()]
        null_seal = OUTPUT / "reverse_null_sources.json"
        null_seal.write_text(json.dumps({"sealed_utc": utc(), "packets": [
            seal(packet, index + 1) for index, packet in enumerate(prepared_nulls)]},
            ensure_ascii=False, separators=(",", ":")) + "\n")
        nulls = [evaluate_expanded(streams, cells, packet, details=False)["score"] for packet in prepared_nulls]
    receipt = {"started_utc": started, "finished_utc": utc(), "wall_seconds": perf_counter() - clock,
               "input_sha256": hashes, "observed": observed, "local_pairs_compared": n_pairs, "null_scores": nulls}
    if nulls:
        receipt["inclusive_tail"] = [1 + sum(score >= observed["score"] for score in nulls), 1 + len(nulls)]
    (OUTPUT / "reverse.json").write_text(json.dumps(receipt, ensure_ascii=False, separators=(",", ":")) + "\n")
    print(json.dumps({"arms": {arm: {k: v for k, v in table.items() if k not in ("raw_fits", "witnesses")}
                               for arm, table in observed["by_arm"].items()},
                      "score": observed["score"], "local_pairs_compared": n_pairs,
                      "null_draws": len(nulls), "wall_seconds": receipt["wall_seconds"]}))


if __name__ == "__main__":
    run()
