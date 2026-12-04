"""Generate and score wrong-reference controls that preserve the full core."""

import argparse
import bisect
import random
import time
from collections import Counter, defaultdict

from generate_packets import books, encipher, matching_carrier
from grade import check_case, independent_book
from literal import apply, encrypt
from score_packets import assess
from setup_w266 import (BODY_WIDTH, BOUNDARY, CORPORA, PREFIX, RESULTS, SOURCE_WIDTH, WORK,
                        chart_table, load, no_doubles, record, save, tagged, utc)

SEED = 2661210


def graft(text, cut, source_rune, letters, intervals, rng):
    width = SOURCE_WIDTH - cut
    runes = [r for r in range(26, 51) if r != source_rune]
    bounds, universe = [], 0
    for rune in runes:
        universe += len(letters[rune]) - width + 1
        bounds.append(universe)
    for attempts, index in enumerate(rng.sample(range(universe), 128), 1):
        block = bisect.bisect_right(bounds, index)
        rune = runes[block]
        at = index - (bounds[block - 1] if block else 0)
        if any(lo < at + width and at < hi for lo, hi in intervals[rune]):
            continue
        variant = text[:cut] + letters[rune][at:at + width]
        if variant != text and no_doubles(tagged(variant)):
            intervals[rune].append((at, at + width))
            return variant, [rune, at, at + width], attempts
    return None, None, 128


def generate():
    start, clock = utc(), time.perf_counter()
    inputs = load(RESULTS / "inputs.json")
    assert inputs["observations"] == record(WORK / "packets.json")
    assert inputs["answers"] == record(WORK / "answers.json")
    packets, truth = (load(WORK / f"{name}.json") for name in ("packets", "answers"))
    letters = {lang: books(lang, {})[0] for lang in CORPORA}
    used = defaultdict(lambda: defaultdict(list))
    for answer in truth.values():
        for tract in (answer["source"], answer["donor"]):
            if tract is not None:
                interval = tract["start"], tract["start"] + SOURCE_WIDTH
                if interval not in used[answer["language"]][tract["rune"]]:
                    used[answer["language"]][tract["rune"]].append(interval)
    controls, fails, rng = [], [], random.Random(SEED)
    for ident, answer in truth.items():
        if answer["arm"] != "plant":
            continue
        packet = packets[ident]
        source, language = answer["source"], answer["language"]
        text = source["text"]
        start_a, start_b, start_c = packet["offsets"]
        site, kind, _ = answer["edits"][0]
        shared = chart_table(answer["charts"][1])
        clean = encipher(text, shared)
        fronts, ends = answer["carriers"][1]
        suffix_needed = BODY_WIDTH - start_b - SOURCE_WIDTH
        b_tail = ends[:suffix_needed]
        if len(b_tail) < suffix_needed:
            b_tail = list(b_tail)
            while len(b_tail) < suffix_needed:
                choices = sorted(set(range(len(shared))) - {b_tail[-1]})
                b_tail.append(rng.choice(choices))
        b_frame = fronts + clean + b_tail
        assert no_doubles(b_frame) and len(b_frame) == BODY_WIDTH

        def build(role, variant, donor_span=None, attempts=None):
            encoded = encipher(variant, shared)
            c_pre, c_post = matching_carrier(
                encoded, start_c, answer["carriers"][0], len(shared), rng)
            c_frame = c_pre + encoded + c_post
            assert len(c_frame) == BODY_WIDTH and no_doubles(c_frame)
            obs = {"offsets": [start_a, start_b, start_c], "word": packet["word"],
                   "alphabet": packet["alphabet"],
                   "crib_cells": [i + answer["crib_at"] for i in packet["offsets"]],
                   "registered": [packet["registered"][0], clean[:PREFIX], encoded]}
            truth_row = {"original": ident, "role": role, "language": language,
                         "span": donor_span, "attempts": attempts,
                         "bodies": [answer["bodies"][0], b_frame, c_frame],
                         "carriers": [answer["carriers"][0], [fronts, b_tail], [c_pre, c_post]]}
            controls.append((obs, truth_row))

        weakened, donor_span, attempts = graft(
            text, BOUNDARY + site, source["rune"], letters[language], used[language], rng)
        if weakened is None:
            fails.append({"original": ident, "attempts": attempts})
        else:
            build("graft", weakened, donor_span, attempts)
        if kind == "substitution":
            build("reversed_substitution", apply(text, answer["edits"]))
    rng.shuffle(controls)
    observations, roles = {}, {}
    for i, (packet, answer) in enumerate(controls, 1):
        ident = f"W266-D{i:03}"
        observations[ident], roles[ident] = packet, answer
    receipt = {"observations": save(WORK / "hard_observations.json", observations, compact=True),
               "roles": save(WORK / "hard_roles.json", roles, compact=True), "seed": SEED,
               "unfilled": fails, "start_utc": start, "end_utc": utc(),
               "seconds": time.perf_counter() - clock}
    save(RESULTS / "hard_inputs.json", receipt)
    print({"controls": len(controls), "unfilled": fails, "seconds": receipt["seconds"]})


def score():
    start, clock = utc(), time.perf_counter()
    inputs = load(RESULTS / "hard_inputs.json")
    assert inputs["observations"] == record(WORK / "hard_observations.json")
    decisions = {ident: assess(packet, ident)
                 for ident, packet in load(WORK / "hard_observations.json").items()}
    receipt = {"observations": inputs["observations"],
               "decisions": save(WORK / "hard_decisions.json", decisions, compact=True),
               "start_utc": start, "end_utc": utc(), "seconds": time.perf_counter() - clock}
    save(RESULTS / "hard_seal.json", receipt)
    print(receipt)


def grade():
    start, clock = utc(), time.perf_counter()
    inputs, seal = (load(RESULTS / f"hard_{name}.json") for name in ("inputs", "seal"))
    assert seal["observations"] == inputs["observations"] == record(WORK / "hard_observations.json")
    assert inputs["roles"] == record(WORK / "hard_roles.json")
    assert seal["decisions"] == record(WORK / "hard_decisions.json")
    annotations = load(WORK / "answers.json")
    books = {lang: independent_book(lang) for lang in CORPORA}
    packets, roles, calls = (load(WORK / f"hard_{name}.json")
                             for name in ("observations", "roles", "decisions"))
    checked, summary, flagged, used = Counter(), defaultdict(Counter), {}, defaultdict(set)
    for base in annotations.values():
        for tract in (base["source"], base["donor"]):
            if tract is not None:
                at = tract["start"]
                used[base["language"], tract["rune"]].add((at, at + SOURCE_WIDTH))
    for ident, packet in packets.items():
        answer = roles[ident]
        lang, role = answer["language"], answer["role"]
        original = annotations[answer["original"]]
        text = original["source"]["text"]
        j, word = original["crib_at"], packet["word"]
        if role == "graft":
            rune, at, stop = answer["span"]
            assert original["source"]["rune"] != rune and 1 <= answer["attempts"] <= 128
            intervals = used[lang, rune]
            assert all(y <= at or stop <= x for x, y in intervals)
            intervals.add((at, stop))
            cut = BOUNDARY + original["edits"][0][0]
            assert len(books[lang][rune][0][at:stop]) == SOURCE_WIDTH - cut
            c_text = text[:cut] + books[lang][rune][0][at:stop]
        else:
            assert original["edits"][0][1] == "substitution"
            c_text = apply(text, original["edits"])
        assert c_text != text and c_text[:BOUNDARY] == text[:BOUNDARY]
        assert c_text[j - 6:j + len(word) + 6] == text[j - 6:j + len(word) + 6]
        a_chart, shared = map(chart_table, original["charts"])
        encoded = [encrypt(text, a_chart), encrypt(text, shared), encrypt(c_text, shared)]
        for guide, at, frame, (head, tail), core in zip(
                packet["registered"], packet["offsets"], answer["bodies"], answer["carriers"], encoded):
            assert frame == head + core + tail and len(frame) == BODY_WIDTH and no_doubles(frame)
            assert frame[at:at + len(guide)] == guide
            checked["physical_cells"] += len(frame)
        row = calls[ident]
        check_case(packet, {"arm": "graft_control", "edits": []}, row, encoded, checked)
        assert row["two"][0]["status"] == "viable"
        record_row = summary[lang, role]
        record_row["cases"] += 1
        for field in ("two_call", "shared_call", "call"):
            record_row[field + "_false"] += row[field] is not None
        if row["shared_call"] or row["call"]:
            flagged[ident] = {"language": lang, "role": role,
                              "shared_call": row["shared_call"], "guarded_call": row["call"]}
    receipt = {"counts": {".".join(key): value for key, value in summary.items()},
               "checks": checked, "flagged": flagged, "start_utc": start, "end_utc": utc(),
               "seconds": time.perf_counter() - clock}
    save(RESULTS / "hard_grades.json", receipt)
    print({"counts": receipt["counts"], "checks": checked, "seconds": receipt["seconds"]})


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("generate", "score", "grade"))
    {"generate": generate, "score": score, "grade": grade}[parser.parse_args().stage]()
