"""Replay the pair-admissible Morse factors from physical cells and test both phases."""

import itertools
import json
import random
from collections import Counter
from time import perf_counter

from replay import RESULTS, digest, physical_bodies, read_morse, repeat_null
from replay_oriented import independent_collections, wire_letters


def cut_inner(wire):
    before, last = wire.index("/"), wire.rindex("/")
    return read_morse(wire[before + 1:last + 1])


def phase_answers(text, factors):
    if not text or "J" in text or (not factors and len(text) % 2):
        return []
    answers = []
    for phase in range(2 if factors else 1):
        intervals = list(range(phase, len(text) - 1, 2))
        if intervals and all(text[i:i + 2] != text[i] * 2 for i in intervals):
            answers.append(phase)
    return answers


def matches_face_pattern(wire, flags):
    values = [[role for role, flag in zip(wire, flags) if flag == side] for side in (False, True)]
    return [tuple(roles) for roles in itertools.product(".-/", repeat=2)
            if all(all(c == r for c in seq) for r, seq in zip(roles, values))]


def replay_target_packet(packet, orientations, claims):
    qualified = {"strict": [], "factor": []}
    face_only = {mode: [] for mode in qualified}
    eligible = set()
    strict_outputs = []
    strict_pair_misses = []
    for body, flags in zip(packet, orientations):
        candidates = independent_collections(body, flags)[3]
        strict = set(candidates["plain"])
        factors = candidates["factor"]
        eligible.update(factors)
        bodies = {mode: [] for mode in qualified}
        face_match = {mode: [] for mode in qualified}
        selected = {}
        for identifier in factors:
            wire = wire_letters(body, flags, identifier)
            same_orientation = bool(matches_face_pattern(wire, flags))
            if same_orientation:
                face_match["factor"].append(identifier)
            if phase_answers(cut_inner(wire), True):
                bodies["factor"].append(identifier)
            if identifier in strict:
                if same_orientation:
                    face_match["strict"].append(identifier)
                text = read_morse(wire)
                if phase_answers(text, False):
                    bodies["strict"].append(identifier)
                selected.setdefault(text, []).append(identifier)
        strict_outputs.append(selected)
        strict_pair_misses.append(sorted({sum(text[i] == text[i + 1] for i in range(0, len(text) - 1, 2))
                                          for text in selected}))
        for mode in qualified:
            qualified[mode].append(bodies[mode])
            face_only[mode].append(face_match[mode])
    scores = {}
    for mode in qualified:
        counts = Counter(itertools.chain.from_iterable(qualified[mode]))
        claim = claims[mode]
        assert claim["accepted_by_body"] == list(map(len, qualified[mode]))
        assert claim["orientation_only_matches_by_body"] == list(map(len, face_only[mode]))
        assert claim["legal_sets_sha256"] == digest(qualified[mode])
        scores[mode] = max(counts.values(), default=0)
        assert scores[mode] == claim["maximum"]
    if "distinct_strict_outputs_by_body" in claims:
        target = [{text: row["settings"] for text, row in listed.items()}
                  for listed in claims["distinct_strict_outputs_by_body"]]
        assert target == strict_outputs
        compatible = Counter()
        for setting in eligible:
            pool = set(itertools.product(".-/", repeat=2))
            for body, flags in zip(packet, orientations):
                roles = wire_letters(body, flags, setting)
                pool.intersection_update(matches_face_pattern(roles, flags))
            for pair in pool:
                compatible["".join(pair)] += 1
        assert compatible == claims["orientation_only_all_bodies"]
    return scores, strict_pair_misses


def replay_qualification(cases, orientation):
    planted = json.loads((RESULTS / "oriented_qualification.json").read_text(encoding="utf-8"))
    for source, edited in zip(planted, cases):
        setting = edited["setting"]
        packet = [segment[left:-1] for segment, left in zip(source["packet"], source["crop_positions"])]
        masks = [flags[left:-1] for flags, left in zip(orientation, source["crop_positions"])]
        words = [wire_letters(panel, flags, setting) for panel, flags in zip(packet, masks)]
        observed_positives = [phase_answers(cut_inner(wire), True) for wire in words]
        assert edited["positive_phases"] == observed_positives
        assert all(observed_positives)
        panel = edited["edited_panel"]
        body = edited["modified_body"]
        start, end, size = edited["edit"]
        assert body[:start] == packet[panel][:start] and body[end:] == packet[panel][end:]
        assert all(a != b for a, b in zip(body, body[1:]))
        mutated = wire_letters(body, masks[panel], setting)
        assert mutated[start:end] == ("." * size + "/") * 3
        text = cut_inner(mutated)
        assert text == edited["modified_inner"] and text
        simplified = phase_answers(text, True)
        assert simplified == edited["negative_phases"] == []
    return len(cases)


def main():
    start = perf_counter()
    physical, orientations = physical_bodies()
    receipt = json.loads((RESULTS / "pair_factor.json").read_text(encoding="utf-8"))
    qualification_cases = replay_qualification(receipt["qualify"], orientations)
    observed, strict_misses = replay_target_packet(physical, orientations, receipt["target"])
    seed = json.loads((RESULTS / "oriented.json").read_text(encoding="utf-8"))["seed"]
    rng = random.Random(seed)
    scores = []
    for row in receipt["nulls"]:
        packet = [repeat_null(body, rng, flags, draws)
                  for body, flags, draws in zip(physical, orientations, row["draws"])]
        assert digest(packet) == row["sha"]
        scores.append(replay_target_packet(packet, orientations, row["scan"])[0])
    for key in observed:
        assert receipt["tails"][key] == [1 + sum(score[key] >= observed[key] for score in scores), 1 + len(scores)]
    result = {"qualified_cropped_packets": qualification_cases, "matched_triple_controls": qualification_cases,
              "scores": observed, "strict_repeated_pair_count_range_by_body": [
                  [min(counts), max(counts)] if counts else None for counts in strict_misses],
              "null_packets": len(scores), "seconds": perf_counter() - start}
    (RESULTS / "replay_pair_factor.json").write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(result))


if __name__ == "__main__":
    main()
