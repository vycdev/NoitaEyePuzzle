"""Recheck wrong-period rivals after removing structural collision shortcuts."""

import hashlib
import json
import signal
from collections import Counter, defaultdict
from functools import lru_cache
from itertools import product
from pathlib import Path
from time import perf_counter

import period_width
import registration as reg
from hidden_trifid import Closure
from joint import positional_collisions
from period_width import grouped_masks, source_addresses
from registration_replay import coordinate_edges, has_direct, symbolic_words, wire_by_source_slot
from scripts.work.W103.replay import stage
from subwindows import count_unique_source


START = 2026120311100
TITLE = "### Follow-up 10 — Require new label coincidences for the wrong-period result\n"
WRONG = reg.MENU[:5]
PRIOR = reg.ROOT / "results/work/W103/period_width.json"


@lru_cache(maxsize=None)
def registered_signatures(period, window, row):
    a, b, width = window
    return {tuple((a + pos - b, axis) for pos, axis in word): row * reg.SIZE + output
            for output, word in enumerate(source_addresses(period))
            if all(b <= pos < b + width for pos, _ in word)}


def receiver_collisions(periods, pair):
    a = registered_signatures(periods[1], pair[0], 1)
    b = registered_signatures(periods[2], pair[1], 2)
    return sorted([a[word], b[word]] for word in a.keys() & b.keys())


def edges_at_resolution(aliases, periods, pair):
    rows = [aliases[i:i + reg.SIZE] for i in range(0, 3 * reg.SIZE, reg.SIZE)]
    wires = [wire_by_source_slot(row, period) for row, period in zip(rows, periods)]
    return [coordinate_edges(wires, span, row, 0) for row, span in enumerate(pair, 1)]


def original_attribution(prior):
    pair = tuple(map(tuple, prior["geometry"]["selected"]["windows"]))
    identities = list(range(3 * reg.SIZE))
    aliases = symbolic_words(pair)
    records = []
    for packet in prior["packets"]:
        rows = tuple(map(tuple, packet["ciphertext"]))
        for i in packet["selected"]:
            periods = WRONG[i][0]
            edges = edges_at_resolution(identities, periods, pair)
            predicted = receiver_collisions(periods, pair)
            assert stage(edges)["colliding_labels"] == predicted
            actual = tuple(label for row in rows for label in row)
            raw_pairs = sorted({tuple(sorted((actual[a], actual[b]))) for a, b in predicted
                                if actual[a] != actual[b]})
            assert raw_pairs == positional_collisions(rows, periods, pair, 0, identities)
            symbolic = positional_collisions(rows, periods, pair, 0, aliases)
            collisions = {tuple(p) for p in packet["rivals"][i]["stages"]["combined"]["colliding_labels"]}
            assert set(raw_pairs) <= set(symbolic) <= collisions
            records.append({"seed": packet["seed"], "menu_index": i, "receiver_slot_pairs": predicted,
                            "raw_label_pairs": raw_pairs, "symbolic_label_pairs": symbolic})
    return records


def select_geometry():
    windows = sorted((a, b, w) for w in range(3, 24)
                     for a, b in product(range(min(12, reg.SIZE + 1 - w)), repeat=2))
    first, second = grouped_masks(windows, WRONG)
    qualified_widths = defaultdict(list)
    for ((w1, a), left), ((w2, b), right) in product(first.items(), second.items()):
        indexes = sorted(a & b)
        if len(indexes) >= 2:
            qualified_widths[min(w1, w2)].append((left, right, indexes))
    unique = [list(range(r * reg.SIZE, (r + 1) * reg.SIZE)) for r in range(3)]
    wires = [[reg.inverse_slots(row, period) for row, period in zip(unique, periods)]
             for periods, _ in WRONG]
    stats = {}
    winner = None
    for width in sorted(qualified_widths, reverse=True):
        counts = Counter()
        stats[width] = counts
        for left, right, indexes in qualified_widths[width]:
            for pair in product(left, right):
                counts["geometries"] += 1
                passed_position = []
                for i in indexes:
                    counts["rivals_considered"] += 1
                    if receiver_collisions(WRONG[i][0], pair):
                        counts["receiver_collision"] += 1
                    else:
                        passed_position.append(i)
                if len(passed_position) < 2:
                    continue
                aliases = reg.true_aliases(pair)
                eligible = []
                for i in passed_position:
                    ties = tuple(edge for n, span in enumerate(pair, 1)
                                 for edge in reg.ties(wires[i], span, n, 0))
                    if reg.direct_pairs(ties, aliases):
                        counts["symbolic_direct"] += 1
                        continue
                    equality = Closure(reg.LABEL_COUNT)
                    for a, b in ties:
                        x, u = divmod(a, 3)
                        y, v = divmod(b, 3)
                        equality.parents[equality.root(3 * aliases[x] + u)] = equality.root(3 * aliases[y] + v)
                    if equality.summarize()["rejected"]:
                        counts["symbolic_indirect"] += 1
                    else:
                        eligible.append(i)
                if len(eligible) >= 2:
                    counts["geometries_admitted"] += 1
                    rank = (-width, -len(eligible), -len(indexes), -sum(w[2] for w in pair),
                            -count_unique_source(pair), pair)
                    if winner is None or rank < winner["rank"]:
                        winner = {"windows": pair, "raw_position_clean": indexes,
                                  "index_clean": eligible, "rank": rank}
        if winner is not None:
            break
    return {"selected": winner, "width_counts": stats, "possible_widths": sorted(qualified_widths)}


def verify_winner(winner):
    pair = winner["windows"]
    aliases = symbolic_words(pair)
    raw_ids = list(range(3 * reg.SIZE))
    position_clean = []
    alias_required = []
    for i, (periods, _) in enumerate(WRONG):
        edges = edges_at_resolution(raw_ids, periods, pair)
        parallels = [(a, b, 1 << u) for span in edges for (a, u), (b, v) in span if u == v]
        if has_direct(parallels):
            continue
        position_clean.append(i)
        raw = stage(edges)["colliding_labels"]
        assert raw == receiver_collisions(periods, pair)
        if raw:
            continue
        symbolic_edges = edges_at_resolution(aliases, periods, pair)
        parallel = [(a, b, 1 << u) for span in symbolic_edges
                    for (a, u), (b, v) in span if u == v]
        if not has_direct(parallel) and not stage(symbolic_edges)["rejected"]:
            alias_required.append(i)
    assert position_clean == winner["raw_position_clean"] and alias_required == winner["index_clean"]


def main():
    signal.alarm(300)
    started = perf_counter()
    protocol = reg.NOTE.read_text().split(TITLE, 1)[1]
    protocol = protocol.split("\n## Results", 1)[0].split("\n### Follow-up", 1)[0].rstrip()
    original = PRIOR.read_bytes()
    audited = original_attribution(json.loads(original))
    geometry = select_geometry()
    winner = geometry["selected"]
    if winner:
        verify_winner(winner)
    after_geometry = perf_counter()
    # Reuse the wrong-period grader with this follow-up's disjoint seed range.
    period_width.START = START
    packets, witnesses = period_width.score_cohort(winner)
    if winner:
        for packet in packets:
            for i, record in enumerate(packet["rivals"]):
                if i not in winner["index_clean"] and i in winner["raw_position_clean"]:
                    assert record["ineligible_reasons"] == ["position_direct"]
                    record["ineligible_reasons"] = ["pre_draw_structural_collision"]
    result = {"protocol_sha256": hashlib.sha256(protocol.encode()).hexdigest(),
              "source_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
              "prior_sha256": hashlib.sha256(original).hexdigest(),
              "original_attribution": audited, "geometry": geometry,
              "summary": reg.summarize(packets, reg.TARGET), "packets": packets,
              "added_witnesses": witnesses, "geometry_seconds": after_geometry - started,
              "wall_seconds": perf_counter() - started}
    print(json.dumps(result, separators=(",", ":"), allow_nan=False))


if __name__ == "__main__":
    main()
