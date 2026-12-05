"""Index-combination replay for W399's robust stationary-chart checks."""

from __future__ import annotations

import json
from collections import Counter
from functools import lru_cache
from itertools import combinations, product
from time import perf_counter

from scripts.work.W263 import replay as published
from scripts.work.W399 import indels, screen as run
from scripts.work.W399.homophone_replay import orders
from scripts.work.W399.replay import canonical


def physical_starts(atlas, bodies):
    coordinates = {}
    clipped = 0
    for name, legs in atlas.items():
        width = legs[0][2] - legs[0][1]
        for move in range(width - 8):
            legs_at_move = tuple((panel, begin + move) for panel, begin, _ in legs)
            if any(start + 36 > len(bodies[panel]) for panel, start in legs_at_move):
                clipped += 4
                continue
            for rev, oriented in enumerate((legs_at_move, legs_at_move[::-1])):
                for order in ("matched", "crossed"):
                    coordinates[(name, rev, order, move)] = oriented
    return coordinates, clipped


@lru_cache(maxsize=None)
def indexed_edits(width, n, stem, budget):
    result = []
    for deleted_count in range(budget + 1):
        for skipped_count in range(budget + 1 - deleted_count):
            consumed = n - deleted_count + skipped_count
            if consumed > width:
                continue
            keep_raw = [(skipped, tuple(i for i in range(stem, consumed) if i not in skipped))
                        for skipped in combinations(range(stem, consumed - 1), skipped_count)]
            for deleted in combinations(range(stem, n), deleted_count):
                text_indices = tuple(i for i in range(stem, n) if i not in deleted)
                for skipped, raw_indices in keep_raw:
                    result.append((deleted, skipped, consumed, text_indices, raw_indices))
    return result


def reference_paths(raw, word, stem=9, budget=3):
    if len(raw) < stem:
        return []
    prefix = dict(zip(raw[:stem], word[:stem]))
    if any(prefix[glyph] != letter for glyph, letter in zip(raw[:stem], word[:stem])):
        return []
    found = []
    for deleted, skipped, consumed, plain_indices, rank_indices in indexed_edits(len(raw), len(word), stem, budget):
        inverse = prefix.copy()
        for i, j in zip(plain_indices, rank_indices):
            glyph, char = raw[j], word[i]
            if inverse.get(glyph, char) != char:
                break
            inverse[glyph] = char
        else:
            pairs = tuple((i, i) for i in range(stem)) + tuple(zip(plain_indices, rank_indices))
            found.append((pairs, deleted, skipped, consumed))
    return found


def raw_cells(tape, word, path, shift=0):
    return [((tape[j] + 83 - shift) % 83, word[i], i) for i, j in path[0]]


def grade(left, right):
    glyph_to_char = {}
    training = {}
    for side in (left, right):
        for glyph, letter, source_index in side:
            if glyph_to_char.setdefault(glyph, letter) != letter:
                return None
            if source_index < 18:
                training[glyph] = letter
    return tuple(sum(source_index >= 18 and training.get(glyph) == letter for glyph, letter, source_index in side)
                 for side in (left, right))


def match(reference, texts, coords, bodies, expected_counts=None):
    cache = {}
    counters = {name: Counter() for name in ("all", "matched", "crossed")}
    support = {f"{order}/{law}": {} for order, law in product(("matched", "crossed"), ("common", "shift"))}
    for key, sources in coords.items():
        order = key[2]
        words = texts[order]
        hypotheses = []
        tapes = []
        for (panel, start), word in zip(sources, words):
            tape = bodies[panel][start:start + 42]
            tapes.append(tape)
            index = panel, start, word
            if index not in cache:
                cache[index] = reference(tape, word)
                if expected_counts is not None and len(cache[index]) != expected_counts[index]:
                    raise ValueError(f"Canonical edit-path counts disagree at {index}")
            hypotheses.append(cache[index])
        for counter in (counters[order], counters["all"]):
            counter["paired_geometry"] += 1
            counter["independent_locations"] += bool(hypotheses[0] and hypotheses[1])
            counter["independent_path_pairs"] += len(hypotheses[0]) * len(hypotheses[1])
        fit_laws = set()
        for a, b in product(*hypotheses):
            left = raw_cells(tapes[0], words[0], a)
            for shift in range(83):
                right = raw_cells(tapes[1], words[1], b, shift)
                counts = grade(left, right)
                if counts is None:
                    continue
                for law in (("shift", "common") if shift == 0 else ("shift",)):
                    fit_laws.add(law)
                    for counter in (counters[order], counters["all"]):
                        counter[f"{law}_path_fits"] += 1
                    if min(counts) >= 5:
                        for counter in (counters[order], counters["all"]):
                            counter[f"{law}_qualifying_paths"] += 1
                        points = frozenset((p, pos) for (p, start), path in zip(sources, (a, b))
                                           for pos in range(start, start + path[3]))
                        support[f"{order}/{law}"].setdefault(points, key)
        for law in fit_laws:
            for counter in (counters[order], counters["all"]):
                counter[f"{law}_locations"] += 1
    outcomes = {}
    for arm, spans in support.items():
        pair = next(([spans[a], spans[b]] for a, b in combinations(spans, 2) if a.isdisjoint(b)), None)
        outcomes[arm] = {"score": bool(spans) + bool(pair), "has_disjoint": bool(pair), "spans": len(spans)}
    return counters, outcomes, len(cache)


def audit_controls(path, source, coords):
    data = json.loads(path.read_text(encoding="utf-8"))
    controls = {(row["order"], row["law"], row["ordinal"]): row for row in data["cases"]}
    hist = Counter()
    clean_path_cases = 0
    for item in controls.values():
        body = item["bodies"]
        if any(a == b for leg in body.values() for a, b in zip(leg, leg[1:])):
            raise ValueError("An indel control contains an adjacent repeat")
        occupied = set()
        for truth in item["truth"]:
            key = tuple(truth["key"])
            words = source[key[2]]
            assigned = {g for glyphs in truth["chart"].values() for g in glyphs}
            if len(assigned) != 3 * len(truth["chart"]):
                raise ValueError("Invalid homophone classes in an edit control")
            cells = []
            for side, ((panel, start), path, word) in enumerate(zip(coords[key], truth["paths"], words)):
                pairs, deleted, skipped, consumed = path
                delta = truth["delta"] if side else 0
                tape = body[panel][start:start + consumed]
                live_source = sorted(set(range(39)) - set(deleted))
                live_cipher = sorted(set(range(consumed)) - set(skipped))
                if (pairs != [[a, b] for a, b in zip(live_source, live_cipher)] or len(live_source) != len(live_cipher)
                        or len(deleted) + len(skipped) != 3 or any(i < 9 for i in deleted + skipped)):
                    raise ValueError("Synthetic omitted-letter/extra-glyph paths do not replay")
                for i, j in pairs:
                    if (tape[j] - delta) % 83 not in truth["chart"][word[i]]:
                        raise ValueError("Synthesized selected homophone does not re-encode")
                if any((tape[j] - delta) % 83 in assigned for j in skipped):
                    raise ValueError("Control extraneous ranks are not spare")
                cells.append(raw_cells(tape, word, path, delta))
                physical = {(panel, i) for i in range(start, start + consumed)}
                if occupied & physical:
                    raise ValueError("Synthetic edit placements overlap")
                occupied |= physical
                hist[(len(deleted), len(skipped))] += 1
                if reference_paths(tape, word, budget=0):
                    clean_path_cases += 1
            if list(grade(*cells)) != truth["forecast_counts"] or min(truth["forecast_counts"]) < 5:
                raise ValueError("Independent synthetic forecasts disagree")
    for negative in data["negative"]:
        item = controls[(negative["order"], negative["law"], negative["ordinal"])]
        key = tuple(negative["key"])
        panel, start = coords[key][0]
        tape = item["bodies"][panel][start:start + 42]
        a, b = negative["copy"]
        tape[b] = tape[a]
        if any(l == r for l, r in zip(tape, tape[1:])) or reference_paths(tape, source[key[2]][0]):
            raise ValueError("Pinned-stem negative did not replay")
    return {"packets": len(controls), "negatives": len(data["negative"]), "unedited_single_leg_paths": clean_path_cases,
            "edits": [[*k, n] for k, n in sorted(hist.items())]}


def tiny_oracle():
    checked = 0
    for n, width in ((3, 3), (3, 4), (4, 4), (4, 5), (5, 5)):
        for text in product("AB", repeat=n):
            for tape in product(range(3), repeat=width):
                for budget in (0, 1, 2):
                    direct = set(indels.alignments(tape, text, budget, 1))
                    independent = set(reference_paths(tape, text, 1, budget))
                    if direct != independent:
                        raise ValueError(f"Tiny path mismatch for {text}, {tape}, budget {budget}")
                    checked += 1
    return checked


def main():
    start = perf_counter()
    atlas, (bodies, trigrams) = published.load_atlas(), published.physical_bodies()
    coords, clipped = physical_starts(atlas, bodies)
    primary = json.loads((run.OUT / "PRIMARY.json").read_text(encoding="utf-8"))
    receipt = json.loads((run.OUT / "INDELS.json").read_text(encoding="utf-8"))
    source = {order: tuple(a + b for a, b in zip(heads, tails))
              for order, (heads, tails) in orders(primary["quotes"]).items()}
    expected_counts = {(panel, start, word): count for panel, start, word, count in receipt["leg_path_counts"]}
    counters, summaries, cache_size = match(reference_paths, source, coords, bodies, expected_counts)
    expected_summaries = {arm: {"score": row["score"], "has_disjoint": bool(row["pairs"]), "spans": row["spans"]}
                          for arm, row in receipt["scores"].items()}
    if canonical(counters) != receipt["counts"] or summaries != expected_summaries or cache_size != len(expected_counts):
        raise ValueError("Independent edit census disagrees")
    for item, expected in zip(primary["nulls"], receipt["null_scores"]):
        decoy = {order: tuple(a + b for a, b in zip(heads, tails)) for order, (heads, tails) in orders(item["quotes"]).items()}
        comparison, outcome, _ = match(reference_paths, decoy, coords, bodies)
        if max(arm["score"] for arm in outcome.values()) != expected:
            raise ValueError("An indel null disagrees")
    path = run.GENERATED / "indel_controls.json"
    if run.digest(path) != receipt["controls_checksum"]:
        raise ValueError("Control checksum changed")
    controls = audit_controls(path, source, coords)
    tests = tiny_oracle()
    out = {"physical_trigrams": trigrams, "eligible_and_clipped_windows": [len(coords), clipped],
           "unique_leg_paths_replayed": cache_size, "checked_tiny_paths": tests,
           "replayed_control_counts": controls, "replayed_nulls": len(receipt["null_scores"]),
           "runtime_seconds": perf_counter() - start}
    run.write_json(run.OUT / "INDEL_REPLAY.json", out)
    print(json.dumps(out))


if __name__ == "__main__":
    main()
