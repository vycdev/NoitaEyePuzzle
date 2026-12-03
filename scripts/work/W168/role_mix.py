"""Construct matched reserve-sign controls whose trigger sometimes supplies a letter."""

import argparse
import itertools
import random
import time
from collections import Counter, defaultdict

from common import GENERATED, NOTE, RESULTS, digest, dump, load, utc
from continuity import forward_continuity, literal_bank, replay_chart, reverse_continuity
from grade import independent_runes
from infer import Budget, Capped

ARMS = ("cycle_preserving", "blocker")


def near_tag(body, positions, gap):
    index = positions[gap]
    return (body[index + 1], body[positions[gap - 1]], body[index])


def no_doubles(body, removed=frozenset()):
    kept = [glyph for glyph in body if glyph not in removed]
    return all(left != right for left, right in zip(kept, kept[1:]))


def distance_band(distance):
    return sum(distance > stop for stop in (4, 12, 32))


def word_at(text, position):
    left = text.rfind(" ", 0, position) + 1
    right = text.find(" ", position)
    return text[left:] if right < 0 else text[left:right]


def pair_menu(packet, selected, dictionary):
    chart = packet["chart"]
    reserve = set(packet["reserve"])
    roles = {glyph: char for char, bank in chart.items() for glyph in bank}
    all_bodies = packet["bodies"]
    occurrences = [set(gap for gap in body["gaps"] if gap >= 1) for body in all_bodies]
    original_triggers = Counter(
        near_tag(body["glyphs"]["insertion"], body["positions"]["insertion"], gap)
        for body, marked in zip(all_bodies, occurrences) for gap in marked
    )
    choices = {arm: defaultdict(list) for arm in ARMS}
    counts = Counter()
    for body_index in range(4, 8):
        body = all_bodies[body_index]
        text = body["text"]
        before = body["glyphs"]["insertion"]
        positions = body["positions"]["insertion"]
        marked = occurrences[body_index]
        for left, right in itertools.combinations(sorted(marked), 2):
            a, b = text[left], text[right]
            if a == b or a == " " or b == " ":
                continue
            counts["distinct_letter_pairs"] += 1
            first, second = positions[left], positions[right]
            mutated = before.copy()
            mutated[first], mutated[second] = mutated[second], mutated[first]
            if not all(no_doubles(mutated, mask) for mask in (frozenset(), reserve, selected)):
                continue
            affected = marked.intersection({left, left + 1, right, right + 1})
            current = original_triggers.copy()
            current.subtract(near_tag(before, positions, gap) for gap in affected)
            current.update(near_tag(mutated, positions, gap) for gap in affected)
            first_trigger = near_tag(mutated, positions, left)
            second_trigger = near_tag(mutated, positions, right)
            if current[first_trigger] != 1 or current[second_trigger] != 1:
                continue
            has_blocker = any(roles.get(glyph) in (a, b) for glyph in before[first + 1:second])
            literal = literal_bank(tuple(chart[a]), [mutated]) and literal_bank(tuple(chart[b]), [mutated])
            assert literal == (not has_blocker)
            alternative = list(text)
            alternative[left], alternative[right] = b, a
            alternative = "".join(alternative)
            words = [word_at(alternative, position) for position in (left, right)]
            in_dictionary = all(word in dictionary for word in words)
            arm = "blocker" if has_blocker else "cycle_preserving"
            counts[arm] += 1
            counts[f"{arm}_dictionary"] += in_dictionary
            cell = body_index, distance_band(right - left)
            choices[arm][cell].append({
                "body": body_index, "left": left, "right": right, "tape": mutated,
                "roles": [[first_trigger, a], [second_trigger, b]], "words": words,
                "prior_words": [word_at(text, position) for position in (left, right)],
                "in_dictionary": in_dictionary, "physical": [first, second],
            })
    return choices, counts


def prepare():
    start = utc()
    began = time.process_time()
    input_truth = load(GENERATED / "dense_answers.json")
    baseline = load(GENERATED / "dense_sealed.json")["rows"]
    packet_by_index = {packet["pair"]: packet for packet in input_truth["pairs"]}
    runes, _ = independent_runes()
    dictionary = {word for rune in range(1, 11) for word in runes[rune].split()}
    rng = random.Random(168401)
    order_rng = random.Random(168402)
    holdout = []
    evaluator = []
    for ident, (pair, arm) in sorted(input_truth["ids"].items(), key=lambda entry: entry[1]):
        if arm != "insertion":
            continue
        packet = packet_by_index[pair]
        if baseline[ident]["status"] != "complete":
            evaluator.append({"pair": pair, "id": ident, "status": "training UNKNOWN"})
            continue
        options, counts = pair_menu(packet, set(baseline[ident]["forced"]), dictionary)
        common = sorted(options["cycle_preserving"].keys() & options["blocker"].keys())
        if not common:
            evaluator.append({"pair": pair, "id": ident, "status": "no matched cell", "counts": dict(counts)})
            continue
        cell = rng.choice(common)
        alternatives = {}
        for role in ARMS:
            outcome = rng.choice(options[role][cell])
            tapes = [body["glyphs"]["insertion"] for body in packet["bodies"][4:]]
            tapes[outcome["body"] - 4] = outcome.pop("tape")
            holdout.append({"id": f"role-{order_rng.getrandbits(64):016x}", "training_id": ident, "bodies": tapes})
            alternatives[role] = {"id": holdout[-1]["id"], **outcome}
        evaluator.append({
            "pair": pair, "id": ident, "status": "matched", "counts": dict(counts), "matched_cells": len(common),
            "cell": cell, "alternatives": alternatives,
        })
    # The arm identity is held back when the counterfactual tapes are checked.
    order_rng.shuffle(holdout)
    assert len({packet["id"] for packet in holdout}) == len(holdout)
    dump(GENERATED / "role_holdout.json", {"packets": holdout, "protocol": digest(NOTE)})
    dump(GENERATED / "role_answers.json", {"rows": evaluator, "start": start, "end": utc(),
                                         "cpu_seconds": time.process_time() - began, "seed": 168401})


def test():
    start = utc()
    began = time.process_time()
    forward_path = GENERATED / "dense_fit_forward.json"
    reverse_path = GENERATED / "dense_fit_reverse.json"
    holdout_path = GENERATED / "role_holdout.json"
    train_path = GENERATED / "dense_training.json"
    fits = load(forward_path)["fits"], load(reverse_path)["fits"]
    cribs = {packet["id"]: packet["cribs"] for packet in load(train_path)["packets"]}
    holds = load(holdout_path)["packets"]
    results = {}
    phase_caps = [0.0, 0.0]
    for packet in holds:
        ident = packet["training_id"]
        tapes = packet["bodies"]
        statuses = []
        for i, method in enumerate((forward_continuity, reverse_continuity)):
            started = time.process_time()
            budget = Budget(8, started + (150 - phase_caps[i]))
            try:
                budget.check()
                outcome = method(fits[i][ident]["paths"], tapes, budget)
                budget.check()
                if outcome["possible"]:
                    replay_chart(outcome["chart"], outcome["drops"], cribs[ident], tapes)
                outcome["status"] = "complete"
            except Capped:
                outcome = {"status": "UNKNOWN"}
            phase_caps[i] += time.process_time() - started
            statuses.append(outcome)
        if all(outcome["status"] == "complete" for outcome in statuses):
            assert statuses[0]["possible"] == statuses[1]["possible"]
        results[packet["id"]] = statuses
    dump(GENERATED / "role_seal.json", {
        "start": start, "end": utc(), "training_fits": [digest(forward_path), digest(reverse_path)],
        "holdout": digest(holdout_path), "cpu_seconds": time.process_time() - began,
        "continuity_cpu_seconds": phase_caps, "results": results,
    })


def verify_role(packet, holdout, outcome, selected):
    original = [row["glyphs"]["insertion"] for row in packet["bodies"]]
    swapped = original[:4] + holdout
    reserve = set(packet["reserve"])
    chart = packet["chart"]
    letter = {glyph: char for char, bank in chart.items() for glyph in bank}
    corrections = {tuple(trigger): replacement for trigger, replacement in outcome["roles"]}
    actual_edits = []
    alternate_snippets = []
    decoded = []
    matched_triggers = Counter()
    for i, (truth, tape, original_tape) in enumerate(zip(packet["bodies"], swapped, original)):
        assert Counter(tape) == Counter(original_tape)
        assert [j for j, glyph in enumerate(tape) if glyph in reserve] == [
            j for j, glyph in enumerate(original_tape) if glyph in reserve]
        assert [glyph in selected for glyph in tape] == [glyph in selected for glyph in original_tape]
        clear = [letter[glyph] for glyph in tape if glyph not in reserve]
        repaired = clear.copy()
        prior = []
        for glyph in tape:
            if glyph not in reserve:
                prior.append(glyph)
            elif len(prior) >= 2:
                trigger = (glyph, prior[-2], prior[-1])
                if trigger in corrections:
                    repaired[len(prior) - 1] = corrections[trigger]
                    matched_triggers[trigger] += 1
        assert "".join(repaired) == truth["text"]
        changed = [j for j, (left, right) in enumerate(zip(clear, repaired)) if left != right]
        actual_edits.extend((i, j) for j in changed)
        if changed:
            alternate_snippets = [{"position": j, "source": word_at(truth["text"], j),
                                   "literal": word_at("".join(clear), j)} for j in changed]
        rings = {char: itertools.cycle(bank) for char, bank in chart.items()}
        plain_ordinary = [next(rings[char]) for char in repaired]
        marks = dict(truth["markers"]["insertion"])
        reencoded = []
        for j, glyph in enumerate(plain_ordinary):
            reencoded.append(glyph)
            if j in marks:
                reencoded.append(marks[j])
        if i == outcome["body"]:
            a, b = outcome["physical"]
            reencoded[a], reencoded[b] = reencoded[b], reencoded[a]
        assert reencoded == tape
        decoded.append("".join(clear))
    assert set(matched_triggers) == set(corrections) and set(matched_triggers.values()) == {1}
    assert actual_edits == [(outcome["body"], outcome["left"]), (outcome["body"], outcome["right"])]
    return alternate_snippets, decoded


def grade():
    start = utc()
    began = time.process_time()
    seal_path = GENERATED / "role_seal.json"
    counterfactual_path = GENERATED / "role_holdout.json"
    seal = load(seal_path)
    assert seal["holdout"] == digest(counterfactual_path)
    reveal = utc()
    answers_path = GENERATED / "role_answers.json"
    answers = load(answers_path)
    assert reveal >= seal["end"]
    baseline = load(GENERATED / "dense_sealed.json")["rows"]
    dense_truth = {packet["pair"]: packet for packet in load(GENERATED / "dense_answers.json")["pairs"]}
    ids = {row["id"]: row["bodies"] for row in load(counterfactual_path)["packets"]}
    rows = []
    for row in answers["rows"]:
        if row["status"] != "matched":
            rows.append(row)
            continue
        selected = set(baseline[row["id"]]["forced"])
        packet = dense_truth[row["pair"]]
        for arm, outcome in row["alternatives"].items():
            tapes = ids[outcome["id"]]
            words, decoded = verify_role(packet, tapes, outcome, selected)
            status = seal["results"][outcome["id"]]
            if all(result["status"] == "complete" for result in status):
                passes_chart = status[0]["possible"]
                if arm == "cycle_preserving":
                    assert passes_chart
                    assert all(literal_bank(bank, tapes) for bank in packet["chart"].values())
                    # The true chart can re-encode the alternative reading in the mute-only rule.
                    for body, text in zip(tapes, decoded[4:]):
                        rings = {char: itertools.cycle(bank) for char, bank in packet["chart"].items()}
                        ordinary = iter(next(rings[char]) for char in text)
                        assert [glyph if glyph in packet["reserve"] else next(ordinary) for glyph in body] == body
                qualified = passes_chart and baseline[row["id"]]["rules"]["chart_tolerant"]
            else:
                passes_chart = qualified = None
            outcome.update({"passes_chart": passes_chart, "qualified": qualified, "edited_words": words})
        rows.append(row)
    summary = {
        arm: {
            "selected": sum(arm in row.get("alternatives", {}) for row in rows),
            "complete": sum(row["alternatives"][arm]["passes_chart"] is not None
                            for row in rows if row["status"] == "matched"),
            "passes_chart": sum(row["alternatives"][arm]["passes_chart"] is True
                                for row in rows if row["status"] == "matched"),
            "qualified": sum(row["alternatives"][arm]["qualified"] is True
                             for row in rows if row["status"] == "matched"),
            "eligible_pairs": sum(row.get("counts", {}).get(arm, 0) for row in rows),
            "eligible_dictionary_pairs": sum(row.get("counts", {}).get(f"{arm}_dictionary", 0) for row in rows),
        }
        for arm in ARMS
    }
    receipt = {
        "start": start, "end": utc(), "answer_reveal": reveal, "seal_time": seal["end"],
        "seal": digest(seal_path), "truth": digest(answers_path),
        "summary": summary, "rows": rows,
        "cpu_seconds": {"generate": answers["cpu_seconds"], "test": seal["cpu_seconds"],
                        "grade": time.process_time() - began},
    }
    dump(RESULTS / "role_mix.json", receipt)
    print(summary)


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("stage", choices=("prepare", "test", "grade"))
    globals()[cli.parse_args().stage]()
