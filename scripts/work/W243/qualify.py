"""Generate and grade the frozen translated one-pupil qualification packets."""

import random

import replay
import screen

SEED = 202612042431
CASE_CAP = 4096
WIDTH = 12


def no_doubles(tape):
    trigrams = [tape[i:i + 3] for i in range(0, len(tape), 3)]
    return all(left != right for left, right in zip(trigrams, trigrams[1:]))


def replace(text, index, value):
    assert value != text[index]
    return text[:index] + value + text[index + 1:]


def draw_digits(rng, size):
    return "".join(rng.choices(replay.ALPHABET, k=size))


def trigger(arm, labeling, raw):
    return labeling[int(raw)] == "0" if arm == "pinned" else raw == "0"


def make_case(rng, arm, change_trigger, negative_type):
    for attempt in range(1, CASE_CAP + 1):
        left_prefix = draw_digits(rng, 6)
        right_prefix = draw_digits(rng, 6)
        left_steps, left_states = replay.lookup_timeline(left_prefix, arm)
        right_steps, right_states = replay.lookup_timeline(right_prefix, arm)
        left_entry, right_entry = left_states[-1], right_states[-1]
        if (left_entry[1] == right_entry[1] or
                replay.coordinates(left_steps)[-1] == replay.coordinates(right_steps)[-1]):
            continue

        left_raw = draw_digits(rng, WIDTH)
        motif, _ = replay.lookup_timeline(left_raw, arm, left_entry)
        right_raw = replay.inverse(motif, right_entry, arm)
        if (replay.coordinates(motif)[-1] == 0j or
                not no_doubles(left_prefix + left_raw) or not no_doubles(right_prefix + right_raw)):
            continue

        _, carriers = replay.lookup_timeline(right_raw, arm, right_entry)
        mutations = [(i, new)
                     for i, raw in enumerate(right_raw)
                     for new in replay.ALPHABET
                     if new != raw and (trigger(arm, carriers[i][1], raw) !=
                                        trigger(arm, carriers[i][1], new)) == change_trigger]
        if not mutations:
            continue
        index, changed = rng.choice(mutations)
        corrupted = replace(right_raw, index, changed)
        if not no_doubles(right_prefix + corrupted):
            continue

        if negative_type == "two_edits":
            other = rng.choice([i for i in range(WIDTH) if i != index])
            new = rng.choice(replay.ALPHABET.replace(corrupted[other], ""))
            negative = replace(corrupted, other, new)
            negative_data = {"second_corruption": [other, new]}
        else:
            wrong_prefix = draw_digits(rng, 6)
            _, wrong_states = replay.lookup_timeline(wrong_prefix, arm)
            wrong_entry = wrong_states[-1]
            if wrong_entry[1] == right_entry[1]:
                continue
            negative = replay.inverse(motif, wrong_entry, arm)
            negative_data = {"wrong_prefix": wrong_prefix, "wrong_entry": wrong_entry}

        if not no_doubles(right_prefix + negative):
            continue
        return {
            "arm": arm, "trigger_status_changed": change_trigger,
            "left": left_prefix + left_raw,
            "right_clean": right_prefix + right_raw,
            "right_one_edit": right_prefix + corrupted,
            "right_control": right_prefix + negative,
            "right_control_type": negative_type,
            "expected_repair": [index, right_raw[index]],
            "left_entry": left_entry, "right_entry": right_entry,
            "target_steps": motif, "generation_attempts": attempt,
            **negative_data,
        }
    raise RuntimeError(f"qualification generation capped for {arm} / {negative_type}")


def verify_equivalence(tapes, starts, arm, width=WIDTH):
    forward = screen.scan(tapes, starts, width, arm)
    backward = replay.scan(tapes, starts, width, arm)
    assert forward == backward
    assert forward[2] == [replay.literal_rewrite(tape, arm) for tape in tapes]
    return forward


def finite_checks():
    assert replay.literal_rewrite("00423", "pinned") == "01004"
    assert replay.literal_rewrite("00423", "raw_center") == "01140"
    for arm in screen.ARMS:
        example = "042132001243023410224320213140"
        raw = tuple(map(int, example))
        steps, states = screen.timeline(raw, screen.TABLES[arm])
        for start in range(len(raw) - WIDTH + 1):
            original = screen.pack(steps[start:start + WIDTH])
            edits = list(screen.variants(raw, states, original, start, WIDTH, screen.TABLES[arm]))
            assert len(edits) == 48
            assert len(set((i, new) for i, new, _ in edits)) == 48
            for index, replacement, result in edits:
                offset = start + index
                edited = replace(example, offset, str(replacement))
                literal = replay.literal_rewrite(edited, arm)[start:start + WIDTH]
                assert screen.unpack(result, WIDTH) == literal

    motif = "232423224232"
    exact = verify_equivalence([motif, motif], [(0,), (0,)], "fixed")
    assert not exact[0] and len(exact[1]) == 1
    closed = "1234" * 3
    open_leg = replace(closed, 1, "1")
    repairs, _, _ = verify_equivalence([closed, open_leg], [(0,), (0,)], "fixed")
    assert repairs == [screen.Repair(0, 0, 1, 0, 1, 1, open_leg)]
    outside = "1111" + motif + "22"
    altered = replace(outside, 8, "1")
    found, _, _ = verify_equivalence([outside, altered], [(3, 4, 5, 6)] * 2, "fixed")
    assert screen.Repair(1, 4, 0, 4, 4, int(outside[8]), motif) in found
    assert not verify_equivalence([outside, altered], [(3, 4, 5, 6), ()], "fixed")[0]
    assert not verify_equivalence([motif + replace(motif, 0, "0")],
                                  [(0, 12)], "fixed")[0]
    return {"literal_variant_checks": (len(example) - WIDTH + 1) * 48 * len(screen.ARMS),
            "exact_closed_masked_off_trigram_same_panel_and_trigger_checks": True}


def run():
    checks = finite_checks()
    rng = random.Random(SEED)
    cases = []
    for arm in screen.ARMS[1:]:
        for change_trigger in (True, False):
            for draw in range(6):
                negative = "two_edits" if draw % 2 == 0 else "wrong_entry"
                case = make_case(rng, arm, change_trigger, negative)
                positive_tapes = [case["left"], case["right_one_edit"]]
                control_tapes = [case["left"], case["right_control"]]
                starts = [(6,), (6,)]
                positive, exact, _ = verify_equivalence(positive_tapes, starts, arm)
                assert not exact
                controls, exact, _ = verify_equivalence(control_tapes, starts, arm)
                assert not exact
                index, replacement = case["expected_repair"]
                planted = screen.Repair(1, 6, 0, 6, index, int(replacement), case["target_steps"])
                case["planted_detected"] = planted in positive
                case["control_detected"] = bool(controls)
                case["positive_witnesses"] = [replay.verify_repair(positive_tapes, WIDTH, arm, r)
                                              for r in positive]
                case["control_witnesses"] = [replay.verify_repair(control_tapes, WIDTH, arm, r)
                                             for r in controls]
                cases.append(case)

    detected = sum(case["planted_detected"] for case in cases)
    false_detections = sum(case["control_detected"] for case in cases)
    return {
        "seed": SEED, "positive_detected": detected, "negative_detected": false_detections,
        "passed": detected >= 18 and false_detections <= 2, "cases": cases, **checks,
    }
