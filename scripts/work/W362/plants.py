"""Calibrate W362 on paired physical controls and a ragged-row control."""

import json
from itertools import product
from math import comb

from extract import down_tips, inspect_panel, screen, triangles
from replay import ORDER, OUT, marker_read, reconstruct

POOL = (1, 0, 2, 3, 4)
CSV_FIELDS = ("index", "row_pair", "type", "digits_base5", "value")


def set_marker(rows, pair, slot):
    row, col = 2 * pair, 3 * slot
    rows[row][col:col + 2] = [2, 3]
    rows[row + 1][col] = 1


def message_from_rows(rows):
    canonical = triangles(rows)
    return {
        "rows": rows,
        "trigrams": canonical,
        "values": [triangle["value"] for triangle in canonical],
        "glyphs": [dict(row=row, col=col, x2=2 * col + row % 2, orientation=digit)
                   for row, line in enumerate(rows) for col, digit in enumerate(line)],
    }


def full_grid(index, paired_negative):
    rows = [[0] * 15 for _ in range(8)]
    first, second = index % 5, (index + 2) % 5
    second_pool = [POOL[(j + first - second) % 5] for j in range(5)]
    if paired_negative:
        neighbor = (second + 1) % 5
        second_pool[second], second_pool[neighbor] = second_pool[neighbor], second_pool[second]
    for slot, (digit_a, digit_b) in enumerate(zip(POOL, second_pool)):
        rows[1][3 * slot] = digit_a
        rows[5][3 * slot] = digit_b
    set_marker(rows, 0, 0)
    set_marker(rows, 1, first)
    set_marker(rows, 3, second)
    matched = [(10 + 2 * first, [1, 6 * first + 1, POOL[first]]),
               (30 + 2 * second, [5, 6 * second + 1, second_pool[second]])]
    return rows, matched


def verify_ragged():
    rows = [[0] * width for width in (9, 9, 3, 3, 12, 12)]
    set_marker(rows, 0, 0)
    set_marker(rows, 2, 2)
    set_marker(rows, 2, 3)
    rows[1][6] = 4
    canonical, candidates = reconstruct(rows)
    assert candidates == down_tips(message_from_rows(rows))
    marker = int(canonical[0][-1])
    assert marker_read(candidates, marker) == [(12, [1, 13, 4])]
    missing = [entry["index"] for entry in candidates[1:]
               if entry["value"] == marker and entry["fourth"] is None]
    assert missing == [14]
    return {"rows": rows, "farther_real_fourth": [1, 13, 4], "no_predecessor_indices": missing}


def run_packet(paired_negative):
    panels = {}
    fixtures = {}
    for index, name in enumerate(ORDER):
        rows, expected = full_grid(index, paired_negative)
        canonical, independently_found = reconstruct(rows)
        assert marker_read(independently_found, 66) == expected
        pool_a = [entry["fourth"][2] for entry in independently_found if entry["pair"] == 1]
        pool_b = [entry["fourth"][2] for entry in independently_found if entry["pair"] == 3]
        assert sorted(pool_a) == sorted(pool_b) == list(range(5))
        assert sum(a == b for a, b in product(pool_a, pool_b)) == 5
        message = message_from_rows(rows)
        panel = inspect_panel(message, [dict(zip(CSV_FIELDS, row)) for row in canonical])
        assert panel["down_tips"] == independently_found
        assert panel["selected"] == [j for j, _ in expected]
        panels[name] = panel
        fixtures[name] = {"rows": rows, "selected": expected, "output": panel["output"]}
    test = screen(panels)
    for side, n in (("east", 5), ("west", 4)):
        result = test["sides"][side]
        exact_hist = {score: comb(n, score) * 4 ** (n - score) for score in range(n + 1)}
        assert result["panels_with_two"] == n
        assert result["observed"] == (0 if paired_negative else n)
        result["exact_histogram"] = exact_hist
        result["exact_denominator"] = 5 ** n
    assert test["bilateral_pass"] != paired_negative
    return {"fixtures": fixtures, "sides": test["sides"], "bilateral_pass": test["bilateral_pass"]}


def main():
    ragged = verify_ragged()
    result = {"concentration_plant": run_packet(False), "paired_negative": run_packet(True),
              "ragged": ragged}
    (OUT / "plants.json").write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    for arm in ("concentration_plant", "paired_negative"):
        print(arm, json.dumps(result[arm]["sides"]))
    print("Ragged strip:", ragged)


if __name__ == "__main__":
    main()
