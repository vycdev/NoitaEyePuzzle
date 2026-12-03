"""Replay the complete W166 decision on fresh known-chart packets."""

import json
import random
import time
from collections import Counter

from screen import BODY_NAMES, LAWS, LINES, RESULT_DIR, count_menu, crib, letters, plant, shuffle_lines


def different_chart(packet, roles, plan, rng):
    a, b, c = roles
    train_end = len(plan.training)
    place_end = train_end + len(plan.fourth)
    heldout = {
        a: range(train_end, place_end + len(plan.music_attached)),
        b: range(train_end, place_end),
        c: range(len(plan.music_separate)),
    }
    labels = tuple(range(83))
    for draw in range(1, 257):
        swapped = rng.sample(labels, len(labels))
        if any(before == after for before, after in zip(labels, swapped)):
            continue
        edited = tuple(
            tuple(swapped[glyph] if site in heldout.get(panel, ()) else glyph
                  for site, glyph in enumerate(body))
            for panel, body in enumerate(packet)
        )
        if any(x == y for body in edited for x, y in zip(body, body[1:])):
            continue
        assert len(set(swapped)) == 83
        for panel, (old, new) in enumerate(zip(packet, edited)):
            sites = heldout.get(panel, ())
            assert tuple(i for i, (x, y) in enumerate(zip(old, new)) if x != y) == tuple(sites)
            assert all(new[i] == swapped[old[i]] for i in sites)
        return edited, draw, sum(map(len, heldout.values()))
    raise RuntimeError("no derangement satisfied the no-double control within 256 draws")


def run():
    started = time.perf_counter()
    lines = tuple(map(letters, LINES))
    plant_rng = random.Random(166031)
    null_rng = random.Random(166032)
    rival_rng = random.Random(166033)
    shuffles = [shuffle_lines(null_rng) for _ in range(199)]
    rows = []
    for law in LAWS:
        for injective in (True, False):
            for _ in range(4):
                packet, roles, _ = plant(lines, law, injective, plant_rng)
                roles_named = [BODY_NAMES[i] for i in roles]
                result = count_menu(lines, packet)
                target = next(row for row in result["by_law"][law]["compatible"]
                              if row["roles"] == roles_named)
                assert target["floors"] and target["injective"] == injective
                maxima = [count_menu(shuffle, packet)["maximum"] for shuffle in shuffles]
                tail = (1 + sum(score >= target["score"] for score in maxima)) / (1 + len(shuffles))
                rival, draw, checked = different_chart(packet, roles, crib(lines, law), rival_rng)
                rival_menu = count_menu(lines, rival)
                rival_eligible = sum(entry["scopes"]["functional"]["full_with_floors"]
                                     for entry in rival_menu["by_law"].values())
                rows.append({
                    "law": law, "injective": injective, "roles": roles_named, "positive": target,
                    "tail": tail, "passes_complete_rule": tail <= 0.05, "null_maxima": maxima,
                    "null_histogram": dict(Counter(maxima)), "rival_draw": draw,
                    "rival_changed_cells_verified": checked, "rival_eligible": rival_eligible,
                    "rival_maximum": rival_menu["maximum"],
                })
    output = {
        "plants": rows, "plant_seed": 166031, "null_seed": 166032, "rival_seed": 166033,
        "distinct_shuffles": len(set(shuffles)),
        "complete_rule_passes": sum(row["passes_complete_rule"] for row in rows),
        "rival_survivals": sum(row["rival_eligible"] > 0 for row in rows),
        "incidence_layouts_replayed": len(rows) * (2 + len(shuffles)) * 1008,
        "wall_seconds": time.perf_counter() - started,
    }
    (RESULT_DIR / "calibrate.json").write_text(json.dumps(output, indent=2) + "\n")
    print(json.dumps({key: value for key, value in output.items() if key != "plants"}, indent=2))


if __name__ == "__main__":
    run()
