"""Use candidate-specific subwindows on one pair of translated copy tracts."""

import hashlib
import json
import signal
from collections import Counter, defaultdict
from itertools import product
from pathlib import Path
from time import perf_counter

from registration import (MENU, NOTE, PERIODS, ROOT, SIZE, TARGET, base_masks, diagnostics,
                          direct_pairs, make_plant, stages, summarize, true_aliases, windows)


SEEDS = range(2026120310500, 2026120310564)
TITLE = "### Follow-up 2 — Several registered subwindow pairs on one packet\n"


def maximal_tracts(translations):
    return tuple((max(0, -delta), max(0, delta), SIZE - abs(delta)) for delta in translations)


def count_unique_source(pair):
    (a, _, m), (b, _, n) = pair
    return m + n - max(0, min(a + m, b + n) - max(a, b))


def candidate_rows():
    menu = windows()
    a, b = base_masks(menu)
    first = [w for w in menu if a[w][0]]
    second = [w for w in menu if b[w][0]]
    for pair in product(first, second):
        x, y = pair
        mask = a[x][0] & b[y][0]
        if not mask:
            continue
        translations = tuple(right - left for left, right, _ in pair)
        aliases = true_aliases(maximal_tracts(translations))
        for i in range(len(MENU)):
            if mask & (1 << i):
                clean = not direct_pairs(a[x][1][i] + b[y][1][i], aliases)
                yield pair, i, translations, clean


def freeze_candidates():
    digest = hashlib.sha256()
    raw_counts = Counter()
    clean_counts = Counter()
    groups = defaultdict(dict)
    for pair, i, translations, clean in candidate_rows():
        raw_counts[i] += 1
        digest.update((json.dumps([pair, i, translations, clean], separators=(",", ":"))
                       + "\n").encode())
        if clean:
            clean_counts[i] += 1
            width = sum(w[2] for w in pair)
            rank = (width, -count_unique_source(pair), pair)
            current = groups[translations].get(i)
            if current is None or rank < current:
                groups[translations][i] = rank
    group_histogram = Counter(map(len, groups.values()))
    winner = None
    if groups:
        translations = min(groups, key=lambda group: (
            -len(groups[group]), sum(tract[2] for tract in maximal_tracts(group)), group))
        if len(groups[translations]) >= 2:
            winner = {"translations": translations, "tracts": maximal_tracts(translations),
                      "menu": [[i, rank[2]] for i, rank in sorted(groups[translations].items())]}
    return {"raw_counts": sorted(raw_counts.items()), "symbolic_clean_counts": sorted(clean_counts.items()),
            "group_histogram": sorted(group_histogram.items()), "menu_sha256": digest.hexdigest(),
            "selected": winner}


def select(seed, frozen):
    source, chart, rows = make_plant(seed, frozen["tracts"])
    true, values = diagnostics(rows, chart, PERIODS, frozen["tracts"], 0)
    true["known_chart_matches_source"] = values == source
    rival_records = [{"ineligible_reasons": ["not_registered"]} for _ in MENU]
    eligibles = []
    for i, pair in frozen["menu"]:
        periods, shift = MENU[i]
        record, _ = diagnostics(rows, chart, periods, pair, shift)
        reasons = [f"known_chart_window_{n}_fits"
                   for n, count in enumerate(record["known_chart_mismatches"], 1) if not count]
        if record["all_direct_pairs"]:
            reasons.append("label_direct")
        if not reasons:
            eligibles.append(i)
        rival_records[i] = {**record, "ineligible_reasons": reasons}
    return {"seed": seed, "ciphertext": rows, "true": true, "rivals": rival_records,
            "eligible": eligibles, "selected": eligibles[:2] if len(eligibles) >= 2 else []}


def run_cohort(frozen):
    packets = []
    if not frozen:
        return packets
    accepted = 0
    for seed in SEEDS:
        packet = select(seed, frozen)
        packets.append(packet)
        accepted += bool(packet["selected"])
        if accepted == TARGET:
            break
    for packet in packets:
        rows = packet["ciphertext"]
        packet["true"]["stages"] = stages(rows, PERIODS, frozen["tracts"], 0)
        packet["true_subwindows"] = {}
        for i, pair in frozen["menu"]:
            packet["true_subwindows"][i] = stages(rows, PERIODS, pair, 0)
            if not packet["true"]["stages"]["combined"]["rejected"]:
                assert not any(stage["rejected"] for stage in packet["true_subwindows"][i].values())
            if i in packet["selected"]:
                periods, shift = MENU[i]
                packet["rivals"][i]["stages"] = stages(rows, periods, pair, shift)
    return packets


def protocol_hash():
    protocol = NOTE.read_text().split(TITLE, 1)[1]
    protocol = protocol.split("\n## Results", 1)[0].split("\n### Follow-up", 1)[0].rstrip()
    return hashlib.sha256(protocol.encode()).hexdigest()


def main():
    signal.alarm(300)
    started = perf_counter()
    layout = freeze_candidates()
    after_layout = perf_counter()
    packets = run_cohort(layout["selected"])
    paths = [Path(__file__), Path(__file__).with_name("subwindows_replay.py"),
             Path(__file__).with_name("registration.py"), Path(__file__).with_name("registration_replay.py")]
    result = {"protocol_sha256": protocol_hash(),
              "source_sha256": {p.name: hashlib.sha256(p.read_bytes()).hexdigest() for p in paths},
              "layout": layout, "summary": summarize(packets, TARGET), "packets": packets,
              "geometry_seconds": after_layout - started, "wall_seconds": perf_counter() - started}
    print(json.dumps(result, separators=(",", ":"), allow_nan=False))


if __name__ == "__main__":
    main()
