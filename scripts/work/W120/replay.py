"""Rebuild each trigram from orientation rows and replay pairwise equality."""

import csv
import json
import time
from collections import Counter, defaultdict
from itertools import combinations

from bookends import CONTROL_COUNT, EYES_CSV, EYES_JSON, LENGTHS, NAMES, OUT, WIDTH, sha, utc, write_json


POSITIONS = tuple(combinations(range(2 * WIDTH), 2))


def equality_pairs(items):
    return {(i, j) for i, j in POSITIONS if items[i] == items[j]}


def two_spans(body):
    size = len(body)
    return tuple(body[index] for index in (*range(WIDTH), *range(size - WIDTH, size)))


def pairwise_grade(tokens, bodies, observed_pairs):
    wanted = equality_pairs(tokens)
    hits = []
    clusters = defaultdict(set)
    for index, (body, observed) in enumerate(zip(bodies, observed_pairs)):
        if wanted == observed:
            hits.append(index)
            clusters[two_spans(body)].add(body)
    return max(map(len, clusters.values()), default=0), hits


def check_practice_pairwise(tokens, bodies, expected_score, expected_hits):
    pairs = [equality_pairs(two_spans(body)) for body in bodies]
    if pairwise_grade(tokens, bodies, pairs) != (expected_score, expected_hits):
        raise ValueError("pairwise and canonical pattern grades differ in practice")


def physical_trigrams(stream):
    """Use each row pair's eye count to derive alternating triangle positions."""
    rows = stream.removesuffix("5").split("5")
    if not stream.endswith("5") or len(rows) % 2:
        raise ValueError("malformed rendered orientation stream")
    for row_pair, (upper, lower) in enumerate(zip(rows[::2], rows[1::2])):
        triangle_count, remainder = divmod(len(upper) + len(lower), 3)
        if remainder:
            raise ValueError("eye count is not a multiple of three")
        used = set()
        for offset in range(triangle_count):
            column = 3 * (offset // 2)
            if offset % 2:
                coordinates = ((1, column + 2), (1, column + 1), (0, column + 2))
                direction = "down"
            else:
                coordinates = ((0, column), (0, column + 1), (1, column))
                direction = "up"
            if used.intersection(coordinates):
                raise ValueError("physical eye reused")
            used.update(coordinates)
            digits = "".join((upper, lower)[row][col] for row, col in coordinates)
            yield row_pair, direction, digits, int(digits, 5)
        if used != {(row, col) for row, source_row in enumerate((upper, lower))
                    for col in range(len(source_row))}:
            raise ValueError("physical eye left unused")


def replay_corpus():
    csv_rows = defaultdict(list)
    with EYES_CSV.open(encoding="utf-8", newline="") as handle:
        for record in csv.DictReader(handle):
            group = csv_rows[record["message"]]
            if int(record["index"]) != len(group):
                raise ValueError(f"nonsequential CSV index: {record}")
            group.append((int(record["row_pair"]), record["type"], record["digits_base5"],
                          int(record["value"])))
    source = json.loads(EYES_JSON.read_text(encoding="utf-8"))["messages"]
    codes = tuple(("east" if name.startswith("E") else "west") + name[1:] for name in NAMES)
    if set(codes) != set(csv_rows) or set(codes) != set(source):
        raise ValueError("CSV or orientation streams have a different message set")

    bodies = []
    for code, length in zip(codes, LENGTHS):
        record = source[code]
        physical = list(physical_trigrams(record["rendered_stream"]))
        if physical != csv_rows[code] or len(physical) != length + 1:
            raise ValueError(f"physical row replay mismatch: {code}")
        archived_trigrams = [(item["row_pair"], item["type"], "".join(map(str, item["digits"])),
                              item["value"]) for item in record["trigrams"]]
        if physical != archived_trigrams:
            raise ValueError(f"JSON trigram annotation mismatch: {code}")
        labels = tuple(value for _, _, _, value in physical)
        if labels[1] != 66 or labels != tuple(record["values"]):
            raise ValueError(f"physical label replay or framing mismatch: {code}")
        bodies.append(labels[1:])
    return tuple(bodies), dict(zip(NAMES, (csv_rows[code] for code in codes)))


def segment_pair(pair):
    first, second = pair
    if second < WIDTH:
        return "within_opening"
    if first >= WIDTH:
        return "within_closing"
    return "cross_span"


def cite_position(index, tokens, body_length, raw):
    body_index = index if index < WIDTH else body_length - 2 * WIDTH + index
    raw_index = body_index + 1
    row_pair, direction, digits, value = raw[raw_index]
    return {"span": "opening" if index < WIDTH else "closing",
            "line": 1 + (index % WIDTH) // 8, "syllable_in_line": 1 + index % 8,
            "syllable": tokens[index], "body_index": body_index, "raw_index": raw_index,
            "row_pair": row_pair, "direction": direction, "digits": digits, "glyph": value}


def contradiction_counts(tokens, body, raw, observed):
    source = equality_pairs(tokens)
    report = {}
    for direction, pairs in (("same_syllable_different_glyph", source - observed),
                             ("different_syllable_same_glyph", observed - source)):
        groups = defaultdict(list)
        for pair in sorted(pairs):
            groups[segment_pair(pair)].append(pair)
        report[direction] = {}
        for part in ("within_opening", "within_closing", "cross_span"):
            violations = groups[part]
            example = [cite_position(index, tokens, len(body), raw) for index in violations[0]] if violations else None
            report[direction][part] = {"count": len(violations), "first_pair": example}
    return report


def replay():
    start = time.perf_counter()
    menu_path = OUT / "frozen_menu.json"
    menu = json.loads(menu_path.read_text(encoding="utf-8"))
    claimed = json.loads((OUT / "eye_screen.json").read_text(encoding="utf-8"))
    if claimed["frozen_menu_sha256"] != sha(menu_path) or claimed["eye_json_sha256"] != sha(EYES_JSON):
        raise ValueError("receipt input digest differs")
    bodies, raw = replay_corpus()
    extracted = list(map(two_spans, bodies))
    if any(row != tuple(claimed["target_glyphs"][name]) for name, row in zip(NAMES, extracted)):
        raise ValueError("independently sliced endpoints differ")

    observed = list(map(equality_pairs, extracted))
    tokens = tuple(token for span in menu["target"] for line in span["syllables"] for token in line)
    actual_score, hits = pairwise_grade(tokens, bodies, observed)
    actual_fits = [NAMES[index] for index in hits]
    if (actual_score, actual_fits) != (claimed["target_joint_score"], claimed["target_fits"]):
        raise ValueError("independently graded target differs")

    comparison_scores = []
    for pair, receipt in zip(menu["controls"], claimed["controls"]):
        units = tuple(token for side in ("opening", "closing") for line in pair[side] for token in line)
        joint, fits = pairwise_grade(units, bodies, observed)
        if pair["lines"] != receipt["lines"] or (joint, fits) != (receipt["joint_score"], receipt["fits"]):
            raise ValueError(f"independently graded control differs: {pair['lines']}")
        comparison_scores.append(joint)
    if len(comparison_scores) != CONTROL_COUNT:
        raise ValueError("wrong comparison count")
    histogram = Counter(comparison_scores)
    upper_count = sum(count for score, count in histogram.items() if score >= actual_score)
    tail = (1 + upper_count) / (1 + len(comparison_scores))
    if upper_count != claimed["upper_count"] or tail != claimed["inclusive_joint_tail"]:
        raise ValueError("independently aggregated joint tail differs")

    contradictions = {name: contradiction_counts(tokens, body, raw[name], observed_pairs)
                      for name, body, observed_pairs in zip(NAMES, bodies, observed)}
    report = {"utc": utc(), "csv_sha256": sha(EYES_CSV), "raw_positions_replayed": sum(map(len, raw.values())),
              "physical_eyes_replayed": 3 * sum(map(len, raw.values())), "body_positions_replayed": sum(LENGTHS),
              "target_endpoint_positions_replayed": len(NAMES) * len(tokens),
              "control_grades_replayed": len(NAMES) * len(comparison_scores),
              "target_joint_score": actual_score, "target_fits": actual_fits,
              "inclusive_joint_tail": tail, "contradictions": contradictions}
    report["elapsed_seconds"] = time.perf_counter() - start
    write_json("eye_replay.json", report)
    print(json.dumps({key: value for key, value in report.items() if key != "contradictions"}))


if __name__ == "__main__":
    replay()
