"""Extend only the stationary-chart indel anchors where the mate failed."""

from __future__ import annotations

import argparse
import json
import random
from collections import Counter
from itertools import combinations
from time import perf_counter

from scripts.work.W263 import replay as published
from scripts.work.W399 import homophones, indels, screen as run
from scripts.work.W399.homophone_replay import orders
from scripts.work.W399.indel_replay import physical_starts
from scripts.work.W399.replay import canonical


def words_by_order(quotes):
    return {order: tuple(a + b for a, b in zip(heads, tails)) for order, (heads, tails) in orders(quotes).items()}


def selected_from_paths(words, index, bodies, receipt=None):
    live = {(panel, begin, word): count > 0 for panel, begin, word, count in receipt} if receipt is not None else {}
    chosen = {}
    for key, sites in index.items():
        flags = []
        for (panel, start), word in zip(sites, words[key[2]]):
            spec = panel, start, word
            if spec not in live:
                live[spec] = next(indels.alignments(bodies[panel][start:start + 42], word, 3), None) is not None
            flags.append(live[spec])
        if flags[0] != flags[1]:
            chosen[key] = 0 if flags[0] else 1
    return chosen


def quotient_paths(raw, word, budget):
    """Independent route: remove source positions, then choose a raw subsequence."""
    anchor = dict(zip(raw[:9], word[:9]))
    if len(raw) < 9 or any(anchor[glyph] != letter for glyph, letter in zip(raw[:9], word[:9])):
        return []
    n = len(word)
    prefix = tuple((i, i) for i in range(9))
    shapes = []
    for m in range(budget + 1):
        letters = n - m
        if letters > len(raw):
            continue
        for removed in combinations(range(9, n), m):
            sites = tuple(i for i in range(9, n) if i not in removed)
            observed = dict(anchor)
            kept, omit = [], []

            def scan(k, j, remaining, skipped_last):
                if len(sites) - k > len(raw) - j:
                    return
                if k == len(sites):
                    if not skipped_last:
                        shapes.append(indels.Alignment(prefix + tuple(kept), removed, tuple(omit), j))
                    return
                i = sites[k]
                glyph, letter = raw[j], word[i]
                earlier = observed.get(glyph)
                if earlier in (None, letter):
                    observed[glyph] = letter
                    kept.append((i, j))
                    scan(k + 1, j + 1, remaining, False)
                    kept.pop()
                    if earlier is None:
                        del observed[glyph]
                if remaining > 0 and j + 1 < len(raw):
                    omit.append(j)
                    scan(k, j + 1, remaining - 1, True)
                    omit.pop()

            scan(0, 9, budget - m, False)
    return shapes


def replay_join(left, right):
    a, left_chart, learned, a_tail = left
    b, right_chart, net_learned, b_tail = right
    forbidden = {(h - g) % 83 for g, first in left_chart.items() for h, second in right_chart.items() if first != second}
    for shift in sorted(set(range(83)) - forbidden):
        right_patched = {((r - shift) % 83): letter for r, letter in right_chart.items()}
        if any(rank in left_chart and left_chart[rank] != letter for rank, letter in right_patched.items()):
            raise ValueError("An independently joined chart cannot re-encode")
        taught = learned | {((r - shift) % 83): letter for r, letter in net_learned.items()}
        replayed = (sum((r, letter) in taught.items() for r, letter in a_tail),
                    sum(((r - shift) % 83, letter) in taught.items() for r, letter in b_tail))
        yield a, b, shift, replayed


def grade(words, index, bodies, subset, replay=False, deadline=None):
    matcher = quotient_paths if replay else lambda raw, word, cap: list(indels.alignments(raw, word, cap))
    join = replay_join if replay else indels.joint_alignments
    cache = {}
    rows = {}
    witnesses = []
    support = {(order, law): {} for order in run.ORDERS for law in run.LAWS}
    for key, anchor in sorted(subset.items()):
        if deadline is not None and perf_counter() > deadline:
            raise TimeoutError("Anchor-focused edit budget expired")
        loaded = []
        cols = index[key]
        for side, ((panel, start), word) in enumerate(zip(cols, words[key[2]])):
            budget = 3 if side == anchor else 5
            id = panel, start, word, budget
            if id not in cache:
                raw = bodies[panel][start:start + 39 + budget]
                paths = matcher(raw, word, budget)
                cache[id] = [indels.typed_alignment(raw, word, path) for path in paths]
            loaded.append(cache[id])
        other = loaded[1 - anchor]
        floor = min((len(path.deleted) + len(path.skipped) for path, *_ in other), default=None)
        stats = Counter()
        for left in loaded[0]:
            for right in loaded[1]:
                for a, b, shift, forecasts in join(left, right):
                    choices = ("shift",) if shift else ("common", "shift")
                    for law in choices:
                        stats[f"{law}_exact"] += 1
                        if min(forecasts) >= 5:
                            stats[f"{law}_predictive"] += 1
                            spots = frozenset((p, i) for (p, start), alignment in zip(cols, (a, b))
                                              for i in range(start, start + alignment.consumed))
                            support[(key[2], law)].setdefault(spots, key)
                    if len(witnesses) < 8:
                        witnesses.append({"key": key, "shift": shift, "predictions": forecasts, "paths": (a, b)})
        rows[key] = {"key": key, "anchor": anchor, "sites": cols, "paths": [len(x) for x in loaded],
                     "least_mate_edits": floor, "joint": dict(stats)}
    scores = {}
    for (order, law), hits in support.items():
        pair = next(([hits[a], hits[b]] for a, b in combinations(hits, 2) if a.isdisjoint(b)), None)
        scores[f"{order}/{law}"] = {"score": int(bool(hits)) + int(bool(pair)), "pairs": pair}
    return list(rows.values()), scores, witnesses


def edits(rng, total, dropped):
    removed = set(rng.sample(range(9, 38), dropped))
    positions = [i for i in range(9, 39) if i not in removed]
    return removed, set(rng.sample(positions, total - dropped))


def control_sets(quotes, words, index, lengths):
    rng = random.Random(39920261213)
    alphabet = sorted(set("".join(quotes)))
    for ordinal in range(12):
        order, anchor, law = run.ORDERS[(ordinal // 2) % 2], ordinal % 2, run.LAWS[(ordinal // 4) % 2]
        mate_edits = 4 + ordinal // 6
        choices = [key for key, starts in index.items() if key[2] == order
                   and all(begin + 44 <= lengths[panel] for panel, begin in starts)]
        key = rng.choice(choices)
        current = words[key[2]]
        for _ in range(100):
            shuffled = rng.sample(range(83), 83)
            chart = {letter: shuffled[i * 3:i * 3 + 3] for i, letter in enumerate(alphabet)}
            spare = shuffled[3 * len(alphabet):]
            delta = rng.randrange(1, 83) if law == "shift" else 0
            bodies = {panel: [None] * width for panel, width in lengths.items()}
            paths = []
            for side, ((panel, start), word) in enumerate(zip(index[key], current)):
                total = 3 if side == anchor else mate_edits
                dropped = rng.randrange(total + 1)
                word_edits = edits(rng, total, dropped)
                track = []
                path = indels.write_leg(track, word, chart, spare, word_edits, rng, set())
                bodies[panel][start:start + len(track)] = [(value + (delta if side else 0)) % 83 for value in track]
                paths.append(path)
            homophones.fill_unplanted(bodies, rng)
            p, j = index[key][1 - anchor]
            mate_raw = bodies[p][j:j + 42]
            if next(indels.alignments(mate_raw, current[1 - anchor]), None) is not None:
                continue
            known = [indels.typed_alignment(bodies[p][j:j + path.consumed], word, path)
                     for (p, j), path, word in zip(index[key], paths, current)]
            forecasts = next((forecasts for _, _, d, forecasts in indels.joint_alignments(*known) if d == delta), None)
            if forecasts is None or min(forecasts) < 5:
                continue
            for side, ((p, j), path, word) in enumerate(zip(index[key], paths, current)):
                raw = bodies[p][j:j + 39 + (3 if side == anchor else mate_edits)]
                if path not in indels.alignments(raw, word, 3 if side == anchor else mate_edits):
                    raise ValueError("A supplied anchor expansion failed exact path recovery")
            yield {"key": key, "ordinal": ordinal, "anchor": anchor, "mate_edits": mate_edits, "law": law,
                   "shift": delta, "chart": chart, "paths": paths, "bodies": bodies, "forecasts": forecasts}
            break
        else:
            raise ValueError("The seeded control could not require the expanded mate budget")


def verify_controls(cases, corpus_index, words):
    hist = Counter()
    for item in cases:
        key = tuple(item["key"])
        current = words[key[2]]
        known = []
        if any(a == b for leg in item["bodies"].values() for a, b in zip(leg, leg[1:])):
            raise ValueError("A planted anchor control has adjacent glyph repeats")
        for side, ((p, begin), path, word) in enumerate(zip(corpus_index[key], item["paths"], current)):
            pairs, deleted, skipped, n = path
            limit = 3 if side == item["anchor"] else item["mate_edits"]
            raw = item["bodies"][p][begin:begin + 39 + limit]
            delta = item["shift"] if side else 0
            if len(deleted) + len(skipped) != limit or any(i < 9 for i in deleted + skipped):
                raise ValueError("Incorrect number or position of planted edits")
            if any((raw[j] - delta) % 83 not in item["chart"][word[i]] for i, j in pairs):
                raise ValueError("Independent control re-encoding failed")
            path = indels.Alignment(tuple(tuple(pair) for pair in pairs), tuple(deleted), tuple(skipped), n)
            if limit > 3 and quotient_paths(raw[:42], word, 3):
                raise ValueError("The planted mate fits in the narrower anchor menu")
            if path not in quotient_paths(raw, word, limit):
                raise ValueError("Independent path extraction did not recover the supplied edits")
            known.append(indels.typed_alignment(raw, word, path))
        candidates = {shift: list(counts) for _, _, shift, counts in replay_join(*known)}
        if candidates[item["shift"]] != item["forecasts"]:
            raise ValueError("Synthetic widened mate forecast changed")
        hist[item["mate_edits"]] += 1
    if hist != {4: 6, 5: 6}:
        raise ValueError("Incomplete asymmetric edit control cohorts")
    return hist


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--replay", action="store_true")
    replay = parser.parse_args().replay
    start = perf_counter()
    quotes = run.read_quotes()
    words = words_by_order(quotes)
    if replay:
        bodies, physical_count = published.physical_bodies()
        index, _ = physical_starts(published.load_atlas(), bodies)
        subset = selected_from_paths(words, index, bodies)
    else:
        bodies = run.read_csv()
        index = dict(indels.geometry(run.read_atlas(), {p: len(tape) for p, tape in bodies.items()}))
        fixed = json.loads((run.OUT / "INDELS.json").read_text(encoding="utf-8"))["leg_path_counts"]
        subset = selected_from_paths(words, index, bodies, fixed)
    control_path = run.GENERATED / "anchor_controls.json"
    if not replay:
        cases = list(control_sets(quotes, words, index, {p: len(tape) for p, tape in bodies.items()}))
        run.write_json(control_path, cases)
    rows, scores, witnesses = grade(words, index, bodies, subset, replay=replay, deadline=start + 900)
    maxima = []
    if any(arm["score"] == 2 for arm in scores.values()):
        primary = json.loads((run.OUT / "PRIMARY.json").read_text(encoding="utf-8"))
        for item in primary["nulls"]:
            decoy = words_by_order(item["quotes"])
            new_subset = selected_from_paths(decoy, index, bodies)
            _, scored, _ = grade(decoy, index, bodies, new_subset, replay=replay, deadline=start + 900)
            maxima.append(run.menu_score(scored))
    observed = max((value["score"] for name, value in scores.items() if name.startswith("matched/")), default=0)
    result = {"rows": rows, "scores": scores, "null_scores": maxima,
              "matched_tail_numerator": 1 + sum(value >= observed for value in maxima) if maxima else None,
              "controls_checksum": run.digest(control_path)}
    if replay:
        original = json.loads((run.OUT / "ANCHOR_EDITS.json").read_text(encoding="utf-8"))
        if any(canonical(value) != original[key] for key, value in result.items()):
            raise ValueError("Independent anchor tracing results differ")
        checked = verify_controls(json.loads(control_path.read_text(encoding="utf-8")), index, words)
        result = {"replayed_anchor_geometries": len(rows), "physical_trigrams": physical_count,
                  "positive_mate_edits": dict(checked), "null_menus": len(maxima)}
    else:
        result["witnesses"] = witnesses
    result["runtime_seconds"] = perf_counter() - start
    run.write_json(run.OUT / ("ANCHOR_EDIT_REPLAY.json" if replay else "ANCHOR_EDITS.json"), result)
    print(json.dumps({key: value for key, value in result.items() if key not in ("witnesses", "null_scores")}))


if __name__ == "__main__":
    main()
