"""Audit W425 after removing only the per-panel frame glyph."""

import json
import random
from itertools import permutations
from time import perf_counter

from all_starts import shuffle_suffix
from replay import audit_layouts, check_physical, independent_judge, independent_sources
from screen import (ARMS, JSON, OUT, PANELS, body_and_rows, census, crop, judge, layouts,
                    make_plant, read_csv, relabel_companion, sources, write_receipt)
from separator import menu_count
from separator_membership import census as separator_census


def checked(bodies, menu, normalized):
    row = census(bodies, menu, normalized)
    assert row == census(bodies, menu, normalized, independent_judge)
    return row


def control_census(normalized, menu, lengths, seed_start):
    outcomes = []
    for k in range(32):
        label, sites, positive, changed = make_plant(k, normalized, menu, lengths,
                                                     seed_start=seed_start)
        words = normalized[label[0]]
        result = {"case": k, "label": label, "sites": sites}
        for name, packet in (("positive", positive), ("changed", changed)):
            spans = crop(packet, sites, tuple(map(len, words)))
            designated = judge(words, *spans)
            assert designated == independent_judge(words, *spans)
            result[name] = {"designated": designated, "score": checked(packet, menu, normalized)["score"]}
        outcomes.append(result)
    calls = {name: sum(bool(row[name]["score"]) for row in outcomes)
             for name in ("positive", "changed")}
    return calls, outcomes


def main():
    started = perf_counter()
    normalized = sources()
    assert normalized == independent_sources()
    raw = read_csv()
    physical = check_physical(JSON, raw, PANELS)
    carriers, geometry = zip(*(body_and_rows(raw[panel]) for panel in PANELS))
    frames = tuple(body[0] for body in carriers)
    bodies = tuple(body[1:] for body in carriers)
    assert all(body[0] == 66 for body in bodies)
    shifted = tuple(((0, group[0][1] - 1), *[(start - 1, size) for start, size in group[1:]])
                    for group in geometry)
    framings = {"clipped_first_pair": shifted,
                "complete_pairs_only": tuple(rows[1:] for rows in shifted)}
    menus, eye, controls = {}, {}, {}
    lengths = list(map(len, bodies))
    for i, (name, rows) in enumerate(framings.items()):
        menus[name] = layouts(rows, normalized)
        audit_layouts(tuple(cells[1:] for cells in physical), menus[name], normalized, first_row_pair=i)
        eye[name] = checked(bodies, menus[name], normalized)
        calls, cases = control_census(normalized, menus[name], lengths, 42591000 + i * 100)
        controls[name] = {"calls": calls, "cases": cases}
    score = max(row["score"] for row in eye.values())
    menu_size = sum(len(cases) for menu in menus.values() for cases in menu.values())

    def max_score(packet, words):
        return max(checked(packet, menu, words)["score"] for menu in menus.values())

    draws = random.Random(42591900).sample(list(permutations(range(7)))[1:], 399)
    source = [max_score(bodies, {arm: relabel_companion(words, permutation)
                                 for arm, words in normalized.items()}) for permutation in draws]
    cipher = [max_score(shuffle_suffix(bodies, 42592000 + r, prefix=24), normalized) for r in range(199)]

    words = normalized[ARMS[0]]
    broad = separator_census(bodies, words, replay=True)
    assert broad == separator_census(bodies, normalized[ARMS[1]], replay=True)
    raw_broad = json.loads((OUT / "separator_membership.json").read_text())["eye"]
    admissible = []
    for sites, order, cap, fixed, added in raw_broad["witnesses"]:
        if all(t[0] > 0 and h[0] > 0 for _, t, h in sites):
            shifted_sites = tuple((panel, (t[0] - 1, t[1]), (h[0] - 1, h[1]))
                                  for panel, t, h in sites)
            admissible.append((shifted_sites, order, cap, fixed, added))
    assert broad["witnesses"] == admissible
    tails = {"source": [1 + sum(n >= score for n in source), 400],
             "cipher": [1 + sum(n >= score for n in cipher), 200]}
    receipt = {"frame_glyphs": frames, "body_lengths": lengths, "native_menu": menu_size,
               "eye": eye, "controls": controls, "tails": tails, "nulls": {"source": source, "cipher": cipher},
               "full_search_menu": menu_count(lengths, tuple(map(len, words))),
               "full_search": broad, "raw_witnesses_removed": len(raw_broad["witnesses"]) - len(admissible),
               "elapsed_seconds": perf_counter() - started}
    write_receipt("body_framing.json", receipt)
    print(json.dumps({key: value for key, value in receipt.items() if key not in ("controls", "nulls")},
                     indent=2))


if __name__ == "__main__":
    main()
