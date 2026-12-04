"""Replay signed two-pupil relations using vectors and scalar span tests."""

import itertools
import json
import random
from collections import Counter
from time import perf_counter

from replay import (MAPS, RESULTS, SQUARES, apply_pairs, digest, forward_pairs, physical_bodies,
                    pupils, read_morse, repeat_null, write_morse)
from replay_pair_factor import cut_inner, phase_answers

ROLES = ".-/"
DIRECTION = ((0, 0), (0, 1), (1, 0), (0, -1), (-1, 0))
MODE_NAMES = ("plain", "even", "factor", "paired", "paired_factor")


def vector_relation(a, b):
    if not (a and b):
        return (a != 0) * 2 + (b != 0)
    ax, ay = DIRECTION[a]
    bx, by = DIRECTION[b]
    dot = ax * bx + ay * by
    if dot:
        return 3 if dot > 0 else 4
    return 5 if ax * by < ay * bx else 6


def relation_maps():
    choices = []
    members = tuple(range(7))
    for k in range(1, 6):
        for divider in itertools.combinations(members, k):
            rest = [item for item in members if item not in divider]
            for m in range(1, len(rest)):
                for dots in itertools.combinations(rest, m):
                    choices.append(tuple("/" if v in divider else "." if v in dots else "-" for v in members))
    return sorted(choices, key=lambda chart: tuple(map(ROLES.index, chart)))


def universe():
    table = []
    equivalent = {}
    split_maps = relation_maps()
    for channel in range(6):
        for chart in MAPS if channel < 3 else split_maps:
            value = tuple(i for i, decision in enumerate(chart) if decision == "/")
            equivalent.setdefault((channel, value), []).append(len(table))
            table.append((channel, chart))
    return table, list(equivalent.items())


CHOICES, GROUPED = universe()
N = len(CHOICES)


def location_features(label):
    one, two, three = pupils(label)
    return (one, two, three, vector_relation(one, two), vector_relation(one, three), vector_relation(two, three))


FEATURES = tuple(map(location_features, range(125)))


def project(body, orientations, up, down):
    pair = CHOICES[up], CHOICES[down]
    return "".join(pair[side][1][FEATURES[glyph][pair[side][0]]] for glyph, side in zip(body, orientations))


def divider_by_face(body, faces):
    positions = [([0] * 5 if k < 3 else [0] * 7) for k in range(6)]
    per_face = []
    for side in (False, True):
        for column in positions:
            for j in range(len(column)):
                column[j] = 0
        for index, (glyph, flag) in enumerate(zip(body, faces)):
            if side == flag:
                for k, feature in enumerate(FEATURES[glyph]):
                    positions[k][feature] |= 1 << index
        per_face.append([sum(positions[k][value] for value in dividers) for (k, dividers), _ in GROUPED])
    return per_face


def certify_shapes(body, faces):
    up, down = divider_by_face(body, faces)
    full = (1 << len(body)) - 1
    end = 1 << (len(body) - 1)
    open_ok, strict_ok = [], []
    for a, ascending in enumerate(up):
        for b in range(75 if a < 75 else 0, len(down)):
            dividers = ascending | down[b]
            if dividers & (dividers >> 1):
                continue
            marks = full - dividers
            three_marks = marks & (marks >> 1) & (marks >> 2)
            if three_marks & (three_marks >> 2):
                continue
            open_ok.append((a, b))
            if dividers & end and not dividers & 1:
                strict_ok.append((a, b))
    return open_ok, strict_ok


def replay_body(body, flags):
    open_ok, framed_ok = certify_shapes(body, flags)
    all_legal = {mode: [] for mode in MODE_NAMES}
    parse_memo = {}
    for a, b in open_ok:
        for i, j in itertools.product(GROUPED[a][1], GROUPED[b][1]):
            wire = project(body, flags, i, j)
            if wire not in parse_memo:
                full = read_morse(wire)
                padded = ("." if wire[0] == "/" else "") + wire + ("/" if wire[-1] != "/" else "")
                factor = bool(read_morse(padded))
                parse_memo[wire] = (
                    bool(full), bool(full and len(full) % 2 == 0), factor,
                    bool(phase_answers(full, False)), factor and bool(phase_answers(cut_inner(wire), True)),
                )
            for mode, value in zip(MODE_NAMES, parse_memo[wire]):
                if value:
                    all_legal[mode].append(i * N + j)
    return (open_ok, framed_ok), all_legal


def audit(packet, orientations, receipt):
    records = [replay_body(body, flags) for body, flags in zip(packet, orientations)]
    assert digest([entry[0] for entry in records]) == receipt["divider_sets_sha256"]
    assert [len(entry[0][0]) for entry in records] == receipt["factor_divider_counts"]
    assert [len(entry[0][1]) for entry in records] == receipt["strict_divider_counts"]
    summaries = {}
    for mode in MODE_NAMES:
        counts_by_body = [sorted(sequences[mode]) for _, sequences in records]
        stored = receipt["modes"][mode]
        assert digest(counts_by_body) == stored["legal_sets_sha256"]
        assert list(map(len, counts_by_body)) == stored["by_body"]
        counts = Counter(itertools.chain.from_iterable(counts_by_body))
        frequencies = Counter(counts.values())
        frequencies[0] = N ** 2 - 450 ** 2 - len(counts)
        assert frequencies == {int(key): val for key, val in stored["distribution"].items()}
        assert sorted(k for k, n in counts.items() if n == len(packet)) == stored["complete"]
        summaries[mode] = max(counts.values(), default=0)
        assert summaries[mode] == stored["maximum"]
    for row in receipt.get("survivors", []):
        up, down = divmod(row["setting"], N)
        inner = [read_morse(project(body, flags, up, down)) for body, flags in zip(packet, orientations)]
        assert inner == row["plain_morse"]
        for trial in row["trials"]:
            forward = forward_pairs(SQUARES[trial["key"]])
            inverse = {v: k for k, v in forward.items()}
            decoded = [apply_pairs(text, inverse) for text in inner]
            assert decoded == trial["padded_plaintext"]
            checks = [text is not None and exact_alias_replay(body, flags, up, down, apply_pairs(text, forward))
                      for text, body, flags in zip(decoded, packet, orientations)]
            assert checks == trial["exact_by_body"]
    return summaries


def exact_alias_replay(body, flags, up, down, text):
    lookup = [project(range(125), [side] * 125, up, down) for side in (False, True)]
    roles = write_morse(text)
    if len(roles) != len(body):
        return False
    for glyph, face, fresh in zip(body, flags, roles):
        row = lookup[face]
        index = row[:glyph].count(row[glyph])
        options = [j for j, observed in enumerate(row) if observed == fresh]
        if index >= len(options) or glyph != options[index]:
            return False
    return True


def qualify(orientations):
    prior = json.loads((RESULTS / "qualification.json").read_text(encoding="utf-8"))["cases"]
    plants = json.loads((RESULTS / "relation_qualification.json").read_text(encoding="utf-8"))
    observed = Counter()
    for witness, baseline in zip(plants, prior):
        assert witness["case"] == baseline["case"]
        up, down = divmod(witness["setting"], N)
        assert max(up, down) >= 450
        observed[(up >= 450, down >= 450, up == down)] += 1
        table = forward_pairs(SQUARES[baseline["keyword"]])
        for pupil, flags, row in zip(witness["packet"], orientations, baseline["records"]):
            cipher = apply_pairs(row["padded"], table)
            assert all(a != b for a, b in zip(pupil, pupil[1:]))
            assert read_morse(project(pupil, flags, up, down)) == cipher
            assert exact_alias_replay(pupil, flags, up, down, cipher)
        for label, (panel, at, glyph) in witness["edits"].items():
            current = witness["packet"][panel]
            assert current[at] != glyph
            current = current[:at] + [glyph] + current[at + 1:]
            assert all(a != b for a, b in zip(current, current[1:]))
            altered = read_morse(project(current, orientations[panel], up, down))
            if label == "odd":
                assert altered and len(altered) % 2 == 1
            else:
                assert altered is None
    return {"plates": len(plants), "morphologies": sorted((a, b, same, n) for (a, b, same), n in observed.items())}


def main():
    before = perf_counter()
    bodies, faces = physical_bodies()
    receipt = json.loads((RESULTS / "relations.json").read_text(encoding="utf-8"))
    assert N ** 2 - 450 ** 2 == receipt["new_settings"] and len(GROUPED) ** 2 - 75 ** 2 == receipt["new_divider_shapes"]
    planted = qualify(faces)
    target = audit(bodies, faces, receipt["target"])
    rng = random.Random(receipt["null_seed"])
    controls = []
    for row in receipt["nulls"]:
        packet = [repeat_null(body, rng, flags, draw) for body, flags, draw in zip(bodies, faces, row["draws"])]
        assert digest(packet) == row["sha"]
        controls.append(audit(packet, faces, row["scan"]))
    for mode, value in target.items():
        assert receipt["tails"][mode] == [1 + sum(row[mode] >= value for row in controls), 1 + len(controls)]
    result = {"qualification": planted, "target_legal_body_maxima": target, "null_packets": len(controls),
              "seconds": perf_counter() - before}
    (RESULTS / "replay_relations.json").write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(result))


if __name__ == "__main__":
    main()
