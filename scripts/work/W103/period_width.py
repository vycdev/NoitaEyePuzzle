"""Verify position masks by token signatures and isolate wrong-period rivals."""

import hashlib
import json
import signal
from collections import Counter, defaultdict
from functools import lru_cache
from itertools import product
from pathlib import Path
from time import perf_counter

import registration as reg
from registration_replay import (coordinate_edges, has_direct, replay_setting, reproduce_plant,
                                 symbolic_words, wire_by_source_slot)
from scripts.work.W103.replay import certify_added, replay_stages
from subwindows import count_unique_source


START = 2026120310900
TITLE = "### Follow-up 8 — Find the longest windows that admit wrong-period rivals\n"


@lru_cache(maxsize=None)
def source_addresses(period):
    words = []
    for block in range(0, reg.SIZE, period):
        size = min(period, reg.SIZE - block)
        for i in range(size):
            coordinates = [divmod(3 * i + a, size) for a in range(3)]
            words.append(tuple((block + offset, axis) for axis, offset in coordinates))
    return words


@lru_cache(maxsize=None)
def signatures(period, start, width, shift):
    return frozenset(tuple(((pos - start - shift) % width, axis) for pos, axis in word)
                     for word in source_addresses(period)
                     if all(start <= pos < start + width for pos, _ in word))


def signature_mask(window, receiving, menu):
    a, b, width = window
    return frozenset(i for i, (periods, shift) in enumerate(menu)
                     if signatures(periods[0], a, width, 0).isdisjoint(
                         signatures(periods[receiving], b, width, shift)))


def grouped_masks(windows, menu):
    groups = [defaultdict(list), defaultdict(list)]
    for row, window in product((1, 2), windows):
        groups[row - 1][(window[2], signature_mask(window, row, menu))].append(window)
    return groups


def verify_original():
    checks = []
    original = json.loads((reg.ROOT / "results/work/W103/screen.json").read_text())
    translated = json.loads((reg.ROOT / "results/work/W103/registration.json").read_text())
    for same_start in (True, False):
        windows = [window for window in reg.windows() if not same_start or window[0] == window[1]]
        first, second = grouped_masks(windows, reg.MENU)
        mask_counts = Counter()
        per_rival = [0] * len(reg.MENU)
        for ((_, a), left), ((_, b), right) in product(first.items(), second.items()):
            shared = a & b
            n = len(left) * len(right)
            mask_counts[len(shared)] += n
            for i in shared:
                per_rival[i] += n
        if same_start:
            assert mask_counts == {i: n for i, _, n in original["geometry"]["clean_count_histogram"]}
        else:
            assert list(map(list, sorted(mask_counts.items()))) == translated["geometry"]["position_clean_histogram"]
            assert per_rival == translated["geometry"]["position_clean_pairs_per_rival"]
        checks.append({"same_start": same_start, "position_counts": sorted(mask_counts.items()),
                       "clean_pairs_per_rival": per_rival, "geometries": len(windows) ** 2})
    return checks


def find_geometry():
    menu = reg.MENU[:5]
    windows = sorted((a, b, w) for w in range(3, 24)
                     for a, b in product(range(min(12, reg.SIZE + 1 - w)), repeat=2))
    first, second = grouped_masks(windows, menu)
    rows = [list(range(r * reg.SIZE, (r + 1) * reg.SIZE)) for r in range(3)]
    wires = [[wire_by_source_slot(row, period) for row, period in zip(rows, periods)]
             for periods, _ in menu]
    direct_free_edges = {}
    for right, groups in enumerate((first, second), 1):
        for (_, expected), members in groups.items():
            for window in members:
                check = []
                for i, slots in enumerate(wires):
                    edges = coordinate_edges(slots, window, right, 0)
                    same = [(a, b, 1 << u) for (a, u), (b, v) in edges if u == v]
                    if not has_direct(same):
                        check.append(i)
                        direct_free_edges[right, window, i] = same
                assert set(check) == expected

    qualifying = defaultdict(list)
    counts = Counter()
    for ((w1, a), left), ((w2, b), right) in product(first.items(), second.items()):
        indexes = sorted(a & b)
        if len(indexes) >= 2:
            width = min(w1, w2)
            counts[width] += len(left) * len(right)
            qualifying[width].append((left, right, indexes))
    chosen = None
    symbolically_checked = 0
    for width in sorted(qualifying, reverse=True):
        for left, right, indexes in qualifying[width]:
            for pair in product(left, right):
                symbolically_checked += 1
                a, b = pair
                names = symbolic_words(pair)
                clean = [i for i in indexes if not has_direct(
                    direct_free_edges[1, a, i] + direct_free_edges[2, b, i], names)]
                if len(clean) < 2:
                    continue
                rank = (-width, -len(clean), -len(indexes), -sum(w[2] for w in pair),
                        -count_unique_source(pair), pair)
                if chosen is None or rank < chosen["rank"]:
                    chosen = {"windows": pair, "index_clean": indexes, "symbolic_clean": clean,
                              "rank": rank}
        if chosen is not None:
            break
    if chosen:
        # A separate forward symbolic encoding and integer-label direct mask checks the winner.
        pair = chosen["windows"]
        names = reg.true_aliases(pair)
        alias_clean = []
        for i in chosen["index_clean"]:
            periods, _ = menu[i]
            slots = [reg.inverse_slots(row, period) for row, period in zip(rows, periods)]
            ties = tuple(edge for n, span in enumerate(pair, 1) for edge in reg.ties(slots, span, n, 0))
            if not reg.direct_pairs(ties, names):
                alias_clean.append(i)
        assert alias_clean == chosen["symbolic_clean"]
    return {"per_window": len(windows), "geometry_pairs": len(windows) ** 2,
            "rival_checks": len(windows) ** 2 * len(menu),
            "geometries_with_two_clean_by_min_width": sorted(counts.items()),
            "symbolically_checked": symbolically_checked, "selected": chosen}


def score_cohort(winner):
    if not winner:
        return [], []
    pair = winner["windows"]
    packets = []
    retained = 0
    for seed in range(START, START + 64):
        packet = reg.select_packet(seed, winner)
        packet["rivals"] = packet["rivals"][:5]
        packets.append(packet)
        retained += bool(packet["selected"])
        if retained == reg.TARGET:
            break
    all_witnesses = []
    for packet in packets:
        rows = packet["ciphertext"]
        source, chart = reproduce_plant(packet["seed"], pair, rows)
        decoded, ties, actual = replay_setting(rows, chart, reg.PERIODS, pair, 0)
        assert source == decoded and actual == {"known_chart_mismatches": [0, 0], "all_direct_pairs": []}
        assert all(packet["true"][k] == v for k, v in actual.items())
        packet["true"]["stages"] = reg.stages(rows, reg.PERIODS, pair, 0)
        assert not any(s["rejected"] for s in replay_stages(ties, packet["true"]["stages"]))
        eligible = []
        for i, record in enumerate(packet["rivals"]):
            if i not in winner["index_clean"]:
                assert record == {"ineligible_reasons": ["position_direct"]}
                continue
            periods = reg.MENU[i][0]
            _, edges, diag = replay_setting(rows, chart, periods, pair, 0)
            assert diag == {k: json.loads(json.dumps(record[k])) for k in diag}
            reasons = [f"known_chart_window_{n}_fits"
                       for n, mismatches in enumerate(diag["known_chart_mismatches"], 1) if not mismatches]
            if diag["all_direct_pairs"]:
                reasons.append("label_direct")
            assert record["ineligible_reasons"] == reasons
            if not reasons:
                eligible.append(i)
            if i in packet["selected"]:
                record["stages"] = reg.stages(rows, periods, pair, 0)
                first, union = replay_stages(edges, json.loads(json.dumps(record["stages"])))
                if union["rejected"] and not first["rejected"]:
                    all_witnesses.append(certify_added(
                        packet["seed"], i, edges, union["colliding_labels"]))
        assert eligible == packet["eligible"]
        assert packet["selected"] == (eligible[:2] if len(eligible) >= 2 else [])
    return packets, all_witnesses


def main():
    signal.alarm(300)
    started = perf_counter()
    protocol = reg.NOTE.read_text().split(TITLE, 1)[1]
    protocol = protocol.split("\n## Results", 1)[0].split("\n### Follow-up", 1)[0].rstrip()
    original = verify_original()
    geometry = find_geometry()
    after_geometry = perf_counter()
    packets, witnesses = score_cohort(geometry["selected"])
    result = {"protocol_sha256": hashlib.sha256(protocol.encode()).hexdigest(),
              "source_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
              "signature_replays": original, "geometry": geometry,
              "summary": reg.summarize(packets, reg.TARGET), "packets": packets,
              "added_witnesses": witnesses, "geometry_seconds": after_geometry - started,
              "wall_seconds": perf_counter() - started}
    print(json.dumps(result, separators=(",", ":"), allow_nan=False))


if __name__ == "__main__":
    main()
