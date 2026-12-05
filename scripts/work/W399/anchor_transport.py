"""Arbitrary glyph naming on W399's independently compatible edited anchors."""

from __future__ import annotations

import argparse
import json
import random
from collections import Counter, defaultdict
from itertools import combinations
from time import perf_counter

from scripts.work.W263 import replay as published
from scripts.work.W399 import anchor_edits, indels, screen as run
from scripts.work.W399.indel_replay import physical_starts
from scripts.work.W399.replay import canonical


def perfect_transport(snake, net):
    """Match every net rank to an allowed snake rank through augmenting paths."""
    adjacency = {b: [a for a in range(83) if a not in snake or b not in net or snake[a] == net[b]]
                 for b in range(83)}
    if min(map(len, adjacency.values())) < 44 or min(sum(a in allowed for allowed in adjacency.values())
                                                    for a in range(83)) < 44:
        raise ValueError("An anchor exceeded the proved graph-degree bound")
    inverse = {}

    def augment(source, passed):
        for target in adjacency[source]:
            if target not in passed:
                passed.add(target)
                if target not in inverse or augment(inverse[target], passed):
                    inverse[target] = source
                    return True
        return False

    for source in sorted(adjacency, key=lambda a: len(adjacency[a])):
        if not augment(source, set()):
            raise ValueError("A graph satisfying the Hall bound did not match")
    return {source: target for target, source in inverse.items()}


def confirmed_forecasts(path, raw, word, replay):
    if replay:
        teacher_sites = {raw[j] for i, j in path.pairs if i < 18}
        known = Counter(raw[j] for i, j in path.pairs if i >= 18)
        return sum(known[rank] for rank in teacher_sites)
    _, _, head, tail = indels.typed_alignment(raw, word, path)
    return sum(head.get(rank) == char for rank, char in tail)


def score(rows, sites, words, bodies, replay=False):
    histograms = []
    possible = defaultdict(set)
    for key, anchor in rows:
        results = []
        current = words[key[2]]
        for side, ((panel, begin), word) in enumerate(zip(sites[key], current)):
            cap = 3 if side == anchor else 5
            raw = bodies[panel][begin:begin + 39 + cap]
            paths = [*anchor_edits.quotient_paths(raw, word, cap)] if replay else list(indels.alignments(raw, word, cap))
            facts = [(path, confirmed_forecasts(path, raw, word, replay)) for path in paths]
            results.append((facts, raw, word))
        if not all(results[side][0] for side in range(2)):
            continue
        locations = []
        controls = []
        pair_count = 1
        for records, raw, word in results:
            hist = Counter(n for _, n in records)
            pair_count *= len(records)
            best, _ = max(records, key=lambda result: result[1])
            chart = {raw[j]: word[i] for i, j in best.pairs}
            controls.append((best, chart, raw, word))
            locations.append({"path_count": len(records), "forecast_histogram": dict(hist)})
        path_left, snake, left_raw, left_word = controls[0]
        path_right, net, right_raw, right_word = controls[1]
        transport = perfect_transport(snake, net)
        translated = {transport[rank]: letter for rank, letter in net.items()}
        if any(snake.get(glyph, letter) != letter for glyph, letter in translated.items()):
            raise ValueError("A concrete arbitrary renaming conflicts with the local inverse charts")
        shared = snake | translated
        if (any(shared[left_raw[j]] != left_word[i] for i, j in path_left.pairs)
                or any(shared[transport[right_raw[j]]] != right_word[i] for i, j in path_right.pairs)):
            raise ValueError("Arbitrary transport witness could not exactly re-encode")
        chosen = indels.typed_alignment(left_raw, left_word, path_left), indels.typed_alignment(right_raw, right_word, path_right)
        if any(sum(chart.get(rank) == letter for rank, letter in held) != max(side["forecast_histogram"])
               for (_, _, chart, held), side in zip(chosen, locations)):
            raise ValueError("Selected full renaming did not have the stated transfer count")
        qualifying_count = 1
        widths = []
        for records, _, _ in results:
            qualifying_count *= sum(count >= 5 for _, count in records)
            widths.append(sorted({path.consumed for path, count in records if count >= 5}))
        for left_end in widths[0]:
            for right_end in widths[1]:
                coords = frozenset((panel, i) for (panel, start), width in zip(sites[key], (left_end, right_end))
                                   for i in range(start, start + width))
                possible[key[2]].add(coords)
        histograms.append({"key": key, "legs": locations, "path_pairs": pair_count, "qualifying_pairs": qualifying_count,
                           "witness": {"net_to_snake": [transport[rank] for rank in range(83)],
                                       "alignment": [{"consumed": path.consumed, "omitted": path.deleted,
                                                      "skipped": path.skipped} for path in (path_left, path_right)]}})
    outcomes = {order: int(bool(possible[order])) + int(any(a.isdisjoint(b) for a, b in combinations(possible[order], 2)))
                for order in run.ORDERS}
    return histograms, outcomes


def control_summary(cases, table, words):
    rng = random.Random(39920261214)
    hist = Counter()
    count = 0
    for case in cases:
        key = tuple(case["key"])
        permutation = rng.sample(range(83), 83)
        inverse = {new: old for old, new in enumerate(permutation)}
        taught = []
        for side, ((panel, start), raw_path, word) in enumerate(zip(table[key], case["paths"], words[key[2]])):
            pairs, deleted, skipped, n = raw_path
            path = indels.Alignment(tuple(map(tuple, pairs)), tuple(deleted), tuple(skipped), n)
            raw = case["bodies"][panel]
            changed = [permutation[rank] for rank in raw] if side else raw
            if any(a == b for a, b in zip(changed, changed[1:])):
                raise ValueError("A phase-free permutation introduced an adjacent repeat")
            for i, j in pairs:
                rank = inverse[changed[start + j]] if side else changed[start + j]
                if (rank - (case["shift"] if side else 0)) % 83 not in case["chart"][word[i]]:
                    raise ValueError("A supplied arbitrary renaming did not re-encode")
            old = confirmed_forecasts(path, raw[start:start + n], word, replay=False)
            new = confirmed_forecasts(path, changed[start:start + n], word, replay=True)
            if old != new:
                raise ValueError("Arbitrary relative renaming moved a same-leg forecast")
            taught.append(new)
        hist[tuple(taught)] += 1
        count += 1
    return {"controls": count, "forecast_histogram": [[*k, n] for k, n in sorted(hist.items())],
            "both_qualify": sum(n for k, n in hist.items() if min(k) >= 5)}


def verify_witnesses(receipt, sites, words, bodies):
    for row in receipt["observed"]:
        key = tuple(row["key"])
        witness = row["witness"]
        permutation = witness["net_to_snake"]
        if sorted(permutation) != list(range(83)):
            raise ValueError("A recorded transport is not bijective")
        normalized_inverse = {}
        for side, ((panel, start), edits, word, expected) in enumerate(zip(
                sites[key], witness["alignment"], words[key[2]], row["legs"])):
            raw = bodies[panel][start:start + edits["consumed"]]
            kept_source = sorted(set(range(39)) - set(edits["omitted"]))
            kept_glyphs = sorted(set(range(edits["consumed"])) - set(edits["skipped"]))
            if len(kept_source) != len(kept_glyphs) or kept_source[:9] != list(range(9)) or kept_glyphs[:9] != list(range(9)):
                raise ValueError("A recorded alignment damaged a stem or mismatched tape lengths")
            teachers = set()
            forecasts = 0
            for i, j in zip(kept_source, kept_glyphs):
                rank = permutation[raw[j]] if side else raw[j]
                if normalized_inverse.setdefault(rank, word[i]) != word[i]:
                    raise ValueError("A recorded permutation failed independent literal decoding")
                if i < 18:
                    teachers.add(raw[j])
                else:
                    forecasts += raw[j] in teachers
            if forecasts != max(map(int, expected["forecast_histogram"])):
                raise ValueError("A recorded witness has incorrect forecast counts")
    return len(receipt["observed"])


def main():
    args = argparse.ArgumentParser(description=__doc__)
    args.add_argument("--replay", action="store_true")
    args.add_argument("--verify-witnesses", action="store_true")
    options = args.parse_args()
    replay = options.replay
    start = perf_counter()
    if replay or options.verify_witnesses:
        bodies, physical_count = published.physical_bodies()
        index, _ = physical_starts(published.load_atlas(), bodies)
    else:
        bodies = run.read_csv()
        index = dict(indels.geometry(run.read_atlas(), {p: len(tape) for p, tape in bodies.items()}))
    prior = json.loads((run.OUT / "ANCHOR_EDITS.json").read_text(encoding="utf-8"))
    cells = [(tuple(row["key"]), row["anchor"]) for row in prior["rows"] if all(row["paths"])]
    quotes = run.read_quotes()
    words = anchor_edits.words_by_order(quotes)
    if options.verify_witnesses:
        saved = json.loads((run.OUT / "ANCHOR_TRANSPORT.json").read_text(encoding="utf-8"))
        print(f"Verified {verify_witnesses(saved, index, words, bodies)} serialized transport and alignment witnesses.")
        return
    histograms, outcomes = score(cells, index, words, bodies, replay)
    if max(outcomes.values()) == 2:
        primary = json.loads((run.OUT / "PRIMARY.json").read_text(encoding="utf-8"))
        null_scores = []
        for sample in primary["nulls"]:
            decoy = anchor_edits.words_by_order(sample["quotes"])
            chosen = anchor_edits.selected_from_paths(decoy, index, bodies)
            _, result = score(list(chosen.items()), index, decoy, bodies, replay)
            null_scores.append(max(result.values()))
    else:
        null_scores = []
    cases = json.loads((run.GENERATED / "anchor_controls.json").read_text(encoding="utf-8"))
    tests = control_summary(cases, index, words)
    state = {"observed": histograms, "scores": outcomes, "null_scores": null_scores, "synthetic": tests}
    if replay:
        saved = json.loads((run.OUT / "ANCHOR_TRANSPORT.json").read_text(encoding="utf-8"))
        for row in histograms:
            row.pop("witness")
        for row in saved["observed"]:
            row.pop("witness")
        if any(canonical(value) != saved[key] for key, value in state.items()):
            raise ValueError("Independent arbitrary naming forecast result differs")
        state = {"physical_trigrams": physical_count, "paired_paths": sum(row["path_pairs"] for row in histograms),
                 "replayed_rows": len(histograms), "replayed_controls": tests["controls"], "nulls": len(null_scores)}
    state["runtime_seconds"] = perf_counter() - start
    run.write_json(run.OUT / ("ANCHOR_TRANSPORT_REPLAY.json" if replay else "ANCHOR_TRANSPORT.json"), state)
    print(json.dumps({key: [{a: b for a, b in row.items() if a != "witness"} for row in value] if key == "observed" else value
                      for key, value in state.items() if key != "null_scores"}))


if __name__ == "__main__":
    main()
