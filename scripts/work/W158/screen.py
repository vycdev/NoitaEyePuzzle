"""Run the frozen W158 screen, including the plant and matched null menus."""

import resource
import sys
from hashlib import sha256
from time import process_time

from scripts.work.W158.pam5 import (
    COMMON, RULES, ScoreMenu, detailed_chart, full_grid_witness, plant,
    read_csv, require, shuffled_packet, write_json,
)


def score_summary(scores):
    return [
        {"minimum_deletions": min(row), "survivors": row.count(0),
         "minimizing_charts": [i for i, score in enumerate(row) if score == min(row)]}
        for row in scores
    ]


def main():
    resource.setrlimit(resource.RLIMIT_CPU, (900, 901))
    start = process_time()
    if sys.argv[1:] not in ([], ["--controls"]):
        raise SystemExit("usage: python3 -B -m scripts.work.W158.screen [--controls]")
    menu = ScoreMenu()
    if sys.argv[1:] == ["--controls"]:
        plants = []
        for rule in range(2):
            for seed in range(15841000 + 1000 * rule, 15841008 + 1000 * rule):
                index, bodies, attempts, support, counts = plant(rule, seed)
                scores = menu.scores(bodies)
                require(scores[rule][index] == 0, "Planted chart did not survive")
                plants.append({
                    "seed": seed, "rule": RULES[rule], "chart_index": index,
                    "bodies": bodies, "attempts": attempts, "support": support,
                    "violation_counts_planted_chart": counts, "menu": score_summary(scores),
                })
        write_json("plants.json", {
            "plants": plants, "full_grid_witness": full_grid_witness(),
            "cpu_seconds": process_time() - start,
        })
        print(f"Generated and screened 16 plants in {process_time() - start:.3f} CPU seconds")
        return

    eye = read_csv()
    scores = menu.scores(eye)
    summary = score_summary(scores)
    rows = []
    for index, chart in enumerate(COMMON):
        result = detailed_chart(eye, chart)
        require([row["deletions"] for row in result] == [row[index] for row in scores],
                "Traceback disagrees with score-only recurrence")
        rows.append({"levels_by_digit": chart, **dict(zip(RULES, result))})
    write_json("eye_charts.json", {
        "violation_row": ["body", "first_position", "last_position",
                          "first_value", "last_value", "distance_squared"],
        "chart_rows": rows,
        "cpu_seconds": process_time() - start,
    })

    results = []
    for seed in range(15804000, 15804199):
        bodies, attempts = shuffled_packet(eye, seed)
        result = score_summary(menu.scores(bodies))
        results.append({
            "seed": seed, "attempts": attempts, "menu": result,
            "body_labels_sha256": sha256(bytes(label for body in bodies for label in body)).hexdigest(),
        })
        if len(results) % 25 == 0:
            print(f"Completed {len(results)} matched shuffles", flush=True)

    for index, row in enumerate(summary):
        minimum = row["minimum_deletions"]
        matched = [result["menu"][index]["minimum_deletions"] for result in results]
        lower = sum(score <= minimum for score in matched)
        row.update({
            "matched_at_or_below": lower, "lower_tail": (1 + lower) / 200,
            "adjusted_lower_tail": min(1.0, 2 * (1 + lower) / 200),
            "null_minimum": min(matched), "null_maximum": max(matched),
        })
    write_json("histogram_null.json", {
        "rules": list(RULES), "eye": summary, "nulls": results,
        "cpu_seconds": process_time() - start,
    })
    for name, row in zip(RULES, summary):
        print(name, row)
    print(f"Eye and 199 matched nulls completed in {process_time() - start:.3f} CPU seconds")


if __name__ == "__main__":
    main()
