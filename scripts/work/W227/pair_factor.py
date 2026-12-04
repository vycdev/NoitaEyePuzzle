"""Diagnose orientation-only Morse and canonical Playfair pairing in valid factors."""

import itertools
import json
import random
from collections import Counter
from time import perf_counter

import oriented
import screen

EDIT_SEED = 227120405
FACES = tuple(itertools.product(screen.MARKS, repeat=2))


def inner_letters(wire, mode):
    if mode == "strict":
        return screen.plain_morse(wire)
    between = wire[wire.index("/") + 1:wire.rindex("/") + 1]
    return screen.plain_morse(between)


def admissible_phases(text, mode):
    if not text or len(text) < 2 or "J" in text:
        return []
    if mode == "strict":
        if len(text) % 2:
            return []
        phases = (0,)
    else:
        phases = (0, 1)
    return [phase for phase in phases if len(text) >= phase + 2 and
            all(a != b for a, b in zip(text[phase::2], text[phase + 1::2]))]


def orientation_matches(wire, flags):
    return [face for face in FACES if all(role == face[flag] for role, flag in zip(wire, flags))]


def scan(packet, orientation, full=False):
    compatible = {"strict": [], "factor": []}
    by_orientation = {name: [] for name in compatible}
    eligible = set()
    strict_outputs = []
    example_ranges = []
    for i, (body, flags) in enumerate(zip(packet, orientation)):
        accepted = oriented.expand_body(body, flags)[0]
        eligible.update(accepted["factor"])
        strict_candidates, factor_candidates = set(), set()
        strict_baseline, factor_baseline = set(), set()
        body_rows = {}
        inner_shapes = set()
        for setting in sorted(accepted["factor"]):
            up, down = divmod(setting, oriented.MENU_SIZE)
            wire = oriented.project(body, flags, up, down)
            factor_text = inner_letters(wire, "factor")
            assert factor_text
            inner_shapes.add(factor_text)
            matches = orientation_matches(wire, flags)
            if matches:
                factor_baseline.add(setting)
            if admissible_phases(factor_text, "factor"):
                factor_candidates.add(setting)
            if setting in accepted["plain"]:
                strict_text = inner_letters(wire, "strict")
                if matches:
                    strict_baseline.add(setting)
                phases = admissible_phases(strict_text, "strict")
                if phases:
                    strict_candidates.add(setting)
                if full:
                    row = body_rows.setdefault(strict_text, {"settings": [], "orientation_only": matches,
                                                             "playfair_trials": []})
                    row["settings"].append(setting)
                    if phases and not row["playfair_trials"]:
                        for key in screen.KEYWORDS:
                            square = screen.square(key)
                            source = screen.playfair(strict_text, square, -1)
                            assert oriented.replay_aliases(body, flags, up, down, screen.playfair(source, square, 1))
                            row["playfair_trials"].append({"key": key, "padded_plaintext": source, "exact": True})
        compatible["strict"].append(strict_candidates)
        compatible["factor"].append(factor_candidates)
        by_orientation["strict"].append(strict_baseline)
        by_orientation["factor"].append(factor_baseline)
        if full:
            strict_outputs.append(body_rows)
            example_ranges.append({"distinct_factor_texts": len(inner_shapes),
                                   "factor_token_counts": sorted({len(s) for s in inner_shapes}),
                                   "factor_alphabet": "".join(sorted(set("".join(inner_shapes))))})
    summary = {}
    for mode in compatible:
        candidates = compatible[mode]
        per_setting = Counter(itertools.chain.from_iterable(candidates))
        summary[mode] = {"accepted_by_body": [len(ids) for ids in candidates],
                         "orientation_only_matches_by_body": [len(ids) for ids in by_orientation[mode]],
                         "maximum": max(per_setting.values(), default=0),
                         "legal_sets_sha256": screen.compact_sha([sorted(ids) for ids in candidates])}
    if full:
        matches = {}
        for setting in sorted(eligible):
            up, down = divmod(setting, oriented.MENU_SIZE)
            candidates = set(FACES)
            for body, flags in zip(packet, orientation):
                wire = oriented.project(body, flags, up, down)
                candidates.intersection_update(orientation_matches(wire, flags))
            if candidates:
                assignment = "".join(next(iter(candidates)))
                matches[assignment] = matches.get(assignment, 0) + 1
        summary["orientation_only_all_bodies"] = matches
        summary["eligible_setting_count"] = len(eligible)
        summary["distinct_strict_outputs_by_body"] = strict_outputs
        summary["factor_text_diagnostics_by_body"] = example_ranges
    return summary


def echo_triplet(wire):
    tokens = wire.split("/")
    offsets = []
    position = 0
    for token in tokens:
        offsets.append(position)
        position += len(token) + 1
    for i in range(1, len(tokens) - 3):
        triple = tokens[i:i + 3]
        length = sum(map(len, triple))
        if length % 3 == 0:
            return offsets[i], offsets[i] + length + 3, length // 3
    return None


def mutate(body, flags, setting, start, end, width, rng):
    up, down = divmod(setting, oriented.MENU_SIZE)
    banks = [screen.aliases(screen.TRANSLATIONS[i]) for i in (up, down)]
    result = list(body)
    repeated = ("." * width + "/") * 3
    assert len(repeated) == end - start
    for i, role in enumerate(repeated, start):
        choices = [value for value in banks[flags[i]][role]
                   if value != result[i - 1] and (i != end - 1 or value != result[i + 1])]
        result[i] = rng.choice(choices)
    assert screen.no_double(result)
    return result


def qualify(orientations):
    qualification = json.loads((screen.RESULTS / "oriented_qualification.json").read_text(encoding="utf-8"))
    rng = random.Random(EDIT_SEED)
    witnesses = []
    for case in qualification:
        setting = case["setting"]
        up, down = divmod(setting, oriented.MENU_SIZE)
        clipped = [body[left:-1] for body, left in zip(case["packet"], case["crop_positions"])]
        flags = [mask[left:-1] for mask, left in zip(orientations, case["crop_positions"])]
        wires = [oriented.project(body, mask, up, down) for body, mask in zip(clipped, flags)]
        entries = [inner_letters(wire, "factor") for wire in wires]
        positive = [admissible_phases(text, "factor") for text in entries]
        assert all(positive)
        search_from = case["edits"]["odd"][0]
        for offset in range(len(clipped)):
            panel = (search_from + offset) % len(clipped)
            edit = echo_triplet(wires[panel])
            if edit is not None:
                break
        assert edit is not None
        start, end, width = edit
        result = mutate(clipped[panel], flags[panel], setting, start, end, width, rng)
        malformed = oriented.project(result, flags[panel], up, down)
        assert oriented.as_factor(malformed)
        text = inner_letters(malformed, "factor")
        negative = admissible_phases(text, "factor")
        assert not negative
        witnesses.append({"case": case["case"], "setting": setting, "positive_phases": positive,
                          "edited_panel": panel, "edit": edit, "modified_body": result,
                          "modified_inner": text, "negative_phases": negative})
    return witnesses


def main():
    start = perf_counter()
    bodies, orientations = screen.eye_input()
    witnesses = qualify(orientations)
    target = scan(bodies, orientations, full=True)
    tested = []
    for packet, draws in screen.shuffles(bodies, oriented.ORIENTED_NULL_SEED, screen.NULL_COUNT, orientations):
        tested.append({"sha": screen.compact_sha([list(body) for body in packet]), "draws": draws,
                       "scan": scan(packet, orientations)})
    tails = {mode: [1 + sum(row["scan"][mode]["maximum"] >= target[mode]["maximum"] for row in tested),
                    1 + len(tested)] for mode in ("strict", "factor")}
    result = {"seed": EDIT_SEED, "qualify": witnesses, "target": target,
              "nulls": tested, "tails": tails, "seconds": perf_counter() - start}
    screen.dump(screen.RESULTS / "pair_factor.json", result)
    print(json.dumps({key: value for key, value in result.items() if key not in ("qualify", "nulls")}))


if __name__ == "__main__":
    main()
