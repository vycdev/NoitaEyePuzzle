"""W120 follow-up: test one-way charts and line resets at the fixed positions."""

import json
import random
import time
from collections import Counter, defaultdict
from itertools import combinations

from bookends import LENGTHS, NAMES, OUT, WIDTH, filler, score, sha, utc, write_json


SEED = 120041
LINE_RANGES = tuple(range(start, start + 8) for start in range(0, 2 * WIDTH, 8))
SCOPES = {
    **{f"line_{index + 1}": indexes for index, indexes in enumerate(LINE_RANGES)},
    "opening": range(WIDTH),
    "closing": range(WIDTH, 2 * WIDTH),
    "both": range(2 * WIDTH),
}
ARMS = ("cross_syllable_split", "cross_glyph_merge", "line_syllable_split", "independent_panel_charts")


def modal_erasures(pairs):
    groups = defaultdict(Counter)
    for key, value in pairs:
        groups[key][value] += 1
    return sum(sum(histogram.values()) - max(histogram.values()) for histogram in groups.values())


def subset_erasures(pairs):
    for kept in range(len(pairs), -1, -1):
        for retained in combinations(range(len(pairs)), kept):
            constraints = [pairs[index] for index in retained]
            if all(a != b or x == y for (a, x), (b, y) in combinations(constraints, 2)):
                return len(pairs) - kept
    raise AssertionError("the empty retained set is legal")


def one_way_grade(tokens, glyphs, body_length):
    report = {}
    for direction, (given, output) in {"forward": (tokens, glyphs), "inverse": (glyphs, tokens)}.items():
        scopes = {}
        for name, indexes in SCOPES.items():
            pairs = [(given[index], output[index]) for index in indexes]
            erasures = modal_erasures(pairs)
            first = next(((i, j) for i, j in combinations(indexes, 2)
                          if given[i] == given[j] and output[i] != output[j]), ())
            if bool(first) != bool(erasures):
                raise ValueError(f"modal counts and explicit pair tests differ in {name}")
            if len(indexes) == 8 and subset_erasures(pairs) != erasures:
                raise ValueError(f"exhaustive eight-cell erasure bound differs in {name}")
            witnesses = []
            for index in first:
                body_index = index if index < WIDTH else body_length - 2 * WIDTH + index
                witnesses.append({"endpoint_index": index, "raw_index": body_index + 1,
                                  "syllable": tokens[index], "glyph": glyphs[index]})
            scopes[name] = {"erasures": erasures, "first_conflict": witnesses}
        report[direction] = scopes
    return report


def perturb(rng, arm, tokens, chart):
    glyphs = [chart[token] for token in tokens]
    opening, closing = set(tokens[:WIDTH]), set(tokens[WIDTH:])
    unused = sorted(set(range(83)).difference(chart.values()))
    line = None
    if arm == "cross_syllable_split":
        selected = rng.choice(sorted(opening & closing))
        replacement = rng.choice(unused)
        for index in range(WIDTH, len(tokens)):
            if tokens[index] == selected:
                glyphs[index] = replacement
    elif arm == "cross_glyph_merge":
        selected = rng.choice(sorted(closing - opening))
        replacement = chart[rng.choice(sorted(opening - closing))]
        for index in range(WIDTH, len(tokens)):
            if tokens[index] == selected:
                glyphs[index] = replacement
    elif arm == "line_syllable_split":
        repetitions = [(line_index, position) for line_index, indexes in enumerate(LINE_RANGES)
                       for position in indexes if sum(tokens[index] == tokens[position] for index in indexes) > 1]
        line, split = rng.choice(repetitions)
        glyphs[split] = rng.choice(unused)
    return tuple(glyphs), line


def make_chart(rng, vocabulary):
    return dict(zip(vocabulary, rng.sample(range(83), len(vocabulary))))


def practice(tokens):
    rng = random.Random(SEED)
    vocabulary = tuple(dict.fromkeys(tokens))
    report = {}
    for arm in ARMS:
        arm_records = []
        for trial in range(16):
            chart = make_chart(rng, vocabulary)
            body_data = []
            changed_lines = Counter()
            for length in LENGTHS:
                if arm == "independent_panel_charts":
                    chart = make_chart(rng, vocabulary)
                glyphs, line = perturb(rng, arm, tokens, chart)
                for _ in range(256):
                    interior = filler(rng, length - 2 * WIDTH, glyphs[WIDTH - 1])
                    if interior[-1] != glyphs[WIDTH]:
                        break
                else:
                    raise ValueError("synthetic filler cap")
                body = glyphs[:WIDTH] + interior + glyphs[WIDTH:]
                if any(a == b for a, b in zip(body, body[1:])):
                    raise ValueError("follow-up practice repeated an adjacent glyph")
                body_data.append(body)
                grade = one_way_grade(tokens, glyphs, length)
                opening_and_closing = all(not grade[direction][span]["erasures"]
                                          for direction in grade for span in ("opening", "closing"))
                forward = not grade["forward"]["both"]["erasures"]
                inverse = not grade["inverse"]["both"]["erasures"]
                line_costs = [grade["forward"][f"line_{index + 1}"]["erasures"] for index in range(6)]
                if arm == "cross_syllable_split" and (not opening_and_closing or forward or not inverse):
                    raise ValueError("cross-split control did not isolate the forward direction")
                if arm == "cross_glyph_merge" and (not opening_and_closing or not forward or inverse):
                    raise ValueError("cross-merge control did not isolate the inverse direction")
                if arm == "line_syllable_split":
                    if forward or not inverse or line_costs[line] != 1 or sum(line_costs) != 1:
                        raise ValueError("line-split control did not isolate one intraline erasure")
                    changed_lines[line + 1] += 1
                if arm == "independent_panel_charts" and not (forward and inverse):
                    raise ValueError("a supplied independent panel chart failed")
            joint, hits = score(tokens, tuple(body_data))
            expected = (1, 9) if arm == "independent_panel_charts" else (0, 0)
            if (joint, len(hits)) != expected:
                raise ValueError(f"unexpected joint score for {arm}: {(joint, hits)}")
            arm_records.append({"trial": trial + 1, "joint": joint, "individual_fits": len(hits),
                                "changed_lines": dict(changed_lines)})
        report[arm] = arm_records
    return report


def run():
    started = time.perf_counter()
    menu_path = OUT / "frozen_menu.json"
    menu = json.loads(menu_path.read_text(encoding="utf-8"))
    tokens = tuple(token for span in menu["target"] for line in span["syllables"] for token in line)
    controls = practice(tokens)

    eye_path = OUT / "eye_screen.json"
    eye = json.loads(eye_path.read_text(encoding="utf-8"))
    replay = json.loads((OUT / "eye_replay.json").read_text(encoding="utf-8"))
    if (eye["frozen_menu_sha256"] != sha(menu_path) or eye["bodies"] != list(NAMES)
            or eye["target_joint_score"] != replay["target_joint_score"]
            or set(replay["contradictions"]) != set(NAMES)):
        raise ValueError("missing or inconsistent fixed endpoint receipts")
    eye_grades = {name: one_way_grade(tokens, eye["target_glyphs"][name], length)
                  for name, length in zip(NAMES, LENGTHS)}
    survivors = {}
    line_reset_totals = {}
    for direction in ("forward", "inverse"):
        survivors[direction] = {scope: [name for name, grade in eye_grades.items()
                                        if grade[direction][scope]["erasures"] == 0] for scope in SCOPES}
        line_reset_totals[direction] = {name: sum(grade[direction][f"line_{line}"]["erasures"]
                                                 for line in range(1, 7)) for name, grade in eye_grades.items()}
    payload = {"utc": utc(), "seed": SEED, "eye_screen_sha256": sha(eye_path),
               "survivors": survivors, "line_reset_erasures": line_reset_totals,
               "eye_grades": eye_grades, "practice": controls}
    payload["elapsed_seconds"] = time.perf_counter() - started
    write_json("relaxed_charts.json", payload)
    print(json.dumps({key: value for key, value in payload.items() if key not in ("eye_grades", "practice")}))


if __name__ == "__main__":
    run()
