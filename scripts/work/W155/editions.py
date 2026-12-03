#!/usr/bin/env python3
"""Check W155 with the letters as printed by Bignon and the spelling in Zeumer."""

import itertools
import json
import random
import time

from replay import physical_packet, relation_degree, verify_variants
from scan import CSV, JSON, RESULT, SOURCE, load_csv, normalize
from spacers import TITLE, WORDS, abbreviated, plant, replay, same_as_packed, scan
from titles import euler_packet
from variants import isolated, maximum, scan_variant

BIGNON_WORDS = ("VRBIS",) + WORDS[1:]
BIGNON = (SOURCE[0].replace("V", "U"), TITLE, "".join(BIGNON_WORDS[:2]), "".join(BIGNON_WORDS[2:]))
ZEUMER = (SOURCE[0][:-1] + "E",) + SOURCE[1:]
ZEUMER_15_FIXED = (
    "In nomine", "Reverentissimo sancto et Deo amabile",
    "archiepiscopo Senonice urbis ego enim in Dei nomine",
    "Cinomanice civitatis episcopus",
    "in Domino Iesu Christo opto vobis salutem in perpetuum",
)


def shuffled(strings, seed):
    rng = random.Random(seed)
    result = []
    for span in strings:
        seq = list(span)
        rng.shuffle(seq)
        result.append("".join(seq))
    return tuple(result)


def controls():
    out = []
    for case in range(8):
        shared, split, placements = plant(case, BIGNON_WORDS, 20261203164000)
        expected = set(itertools.combinations(placements, 2))
        for mode, packet in (("shared", shared), ("split", split)):
            result = scan(packet, TITLE, BIGNON_WORDS)
            replay(packet, result, TITLE, BIGNON_WORDS)
            same_as_packed(packet, result, TITLE, BIGNON_WORDS)
            recovered = len(expected.intersection(result["pairs"]))
            assert recovered == (len(expected) if mode == "shared" else 0)
            out.append(dict(case=case, arm=mode, injected=len(expected), recovered=recovered))
    return out


def zeumer_heads(packet):
    records = {}
    for head in (ZEUMER[0], ZEUMER[0].replace("V", "U")):
        fits = []
        windows = 0
        for name, cells in packet.items():
            n = len(cells) - len(head) + 1
            windows += max(0, n)
            observed = set(isolated(cells, head))
            exact = {i for i in range(n) if relation_degree(set(zip(head, cells[i:i + len(head)]))) is not None}
            assert observed == exact
            fits.extend((name, i) for i in sorted(observed))
        records[head] = dict(windows=windows, fits=fits)
    return records


def main():
    before = time.monotonic()
    report = {"controls": controls(), "Bignon_source": BIGNON, "Zeumer_source": ZEUMER}
    packet, frame = physical_packet(JSON, CSV)
    assert packet == load_csv()
    packed = scan_variant(packet, BIGNON)
    verify_variants(packet, BIGNON, packed)
    spaced = scan(packet, TITLE, BIGNON_WORDS)
    replay(packet, spaced, TITLE, BIGNON_WORDS)
    same_as_packed(packet, spaced, TITLE, BIGNON_WORDS)
    report["Bignon_packed"] = packed
    report["Bignon_spaced_remainder"] = spaced
    fixed = maximum([packed])
    if fixed:
        nulls = []
        for draw in range(199):
            texts = shuffled(BIGNON, 20261203157000 + 4 * draw)
            result = scan_variant(packet, texts)
            verify_variants(packet, texts, result)
            nulls.append(maximum([result]))
        report["Bignon_packed_tail"] = (1 + sum(n >= fixed for n in nulls), 200)
        report["Bignon_packed_null_counts"] = nulls
    if spaced["pairs"]:
        nulls = {"source": [], "euler": []}
        for draw in range(199):
            texts = shuffled((TITLE,) + BIGNON_WORDS, 20261203163000 + draw)
            for k, body, title, words in (("source", packet, texts[0], texts[1:]),
                                         ("euler", euler_packet(packet, draw), TITLE, BIGNON_WORDS)):
                result = scan(body, title, words)
                replay(body, result, title, words)
                nulls[k].append(len(result["pairs"]))
        report["Bignon_spaced_null_counts"] = nulls
        report["Bignon_spaced_tails"] = {name: (1 + sum(n >= len(spaced["pairs"]) for n in rows), 200)
                                         for name, rows in nulls.items()}

    assert ZEUMER[2:] == ("".join(WORDS[:2]), "".join(WORDS[2:]))
    report["Zeumer_head"] = zeumer_heads(packet)
    report["Zeumer_tail_matches_follow_up_4_source"] = True
    minimum = sum(len(normalize(text)) for text in ZEUMER_15_FIXED)
    assert minimum == sum(char in "ABCDEFGHIJKLMNOPQRSTUVWXYZ" for char in " ".join(ZEUMER_15_FIXED).upper())
    report["Zeumer_15"] = {"fixed_field_lengths": [len(normalize(text)) for text in ZEUMER_15_FIXED],
                           "fixed_minimum": minimum, "longest_body": max(map(len, packet.values()))}
    report["frame"] = frame
    report["seconds"] = time.monotonic() - before
    RESULT.with_name("editions.json").write_text(json.dumps(report, indent=2) + "\n")
    print(json.dumps({"Bignon_packed_pairs": fixed, "Bignon_spaced": abbreviated(spaced),
                      "Zeumer_heads": report["Zeumer_head"], "Zeumer_15": report["Zeumer_15"],
                      "seconds": report["seconds"]}, indent=2))


if __name__ == "__main__":
    main()
