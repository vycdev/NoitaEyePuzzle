"""Finite two-pupil relation charts, with independent choices for up and down tiles."""

import itertools
import json
import random
from collections import Counter
from time import perf_counter

import oriented
import screen
from pair_factor import admissible_phases, inner_letters

PAIR_KEYS = tuple(itertools.combinations(range(3), 2))
MODES = ("plain", "even", "factor", "paired", "paired_factor")
SEED = 227120406


def relation(first, second):
    if first == 0:
        return 0 if second == 0 else 1
    if second == 0:
        return 2
    return (3, 5, 4, 6)[(second - first) % 4]


def menu():
    pair_maps = tuple("".join(row) for row in itertools.product(screen.MARKS, repeat=7)
                      if len(set(row)) == 3)
    choices = [(coordinate, mapping) for coordinate, mapping in screen.PROJECTIONS]
    choices += [(i + 3, mapping) for i in range(len(PAIR_KEYS)) for mapping in pair_maps]
    assert len(pair_maps) == 1806 and len(choices) == 5868
    return choices


CHOICES = menu()
SIZE = len(CHOICES)
COLUMNS = [[digits[i] for digits in screen.DIGITS] for i in range(3)]
COLUMNS += [[relation(digits[a], digits[b]) for digits in screen.DIGITS] for a, b in PAIR_KEYS]
ROLE_TABLES = [bytes(ord(mapping[feature]) for feature in COLUMNS[family]) for family, mapping in CHOICES]


def divider_groups():
    groups = {}
    for i, (family, mapping) in enumerate(CHOICES):
        dividers = tuple(j for j, role in enumerate(mapping) if role == "/")
        groups.setdefault((family, dividers), []).append(i)
    assert len(groups) == 432
    return list(groups.items())


GROUPS = divider_groups()
D = len(GROUPS)
SHAPES = D ** 2 - 75 ** 2
NEW_SETTINGS = SIZE ** 2 - len(screen.PROJECTIONS) ** 2


def precomputed_masks():
    all_columns = (1 << D) - 1
    repeat = sum(1 << (D * i) for i in range(D))
    tables = [[], []]
    for glyph in range(125):
        chosen = [i for i, ((family, dividers), _) in enumerate(GROUPS) if COLUMNS[family][glyph] in dividers]
        tables[0].append(sum(all_columns << (D * i) for i in chosen))
        tables[1].append(sum(1 << i for i in chosen) * repeat)
    unary = ((1 << 75) - 1) * sum(1 << (D * i) for i in range(75))
    universe = ((1 << (D * D)) - 1) ^ unary
    assert bin(universe).count("1") == SHAPES
    return tables, universe


MASKS, UNIVERSE = precomputed_masks()


def shape_pairs(mask):
    while mask:
        only = mask & -mask
        yield divmod(only.bit_length() - 1, D)
        mask -= only


def open_and_closed_masks(body, orientations):
    dividers = [MASKS[face][glyph] for face, glyph in zip(orientations, body)]
    allowable = UNIVERSE
    for i in range(len(dividers)):
        if i >= 1:
            allowable &= ~(dividers[i - 1] & dividers[i])
        if i >= 4:
            allowable &= (dividers[i - 4] | dividers[i - 3] | dividers[i - 2] | dividers[i - 1] | dividers[i])
        if not allowable:
            break
    return allowable, allowable & ~dividers[0] & dividers[-1]


def project(body, orientations, up, down):
    choices = ROLE_TABLES[up], ROLE_TABLES[down]
    return bytes(choices[face][glyph] for glyph, face in zip(body, orientations)).decode("ascii")


def outputs_from_roles(wire):
    plain = screen.plain_morse(wire)
    factor = oriented.as_factor(wire)
    return {
        "plain": plain is not None,
        "even": plain is not None and len(plain) % 2 == 0,
        "factor": factor,
        "paired": bool(admissible_phases(plain, "strict")),
        "paired_factor": factor and bool(admissible_phases(inner_letters(wire, "factor"), "factor")),
    }


def scan_body(body, orientations):
    allowable, strict = open_and_closed_masks(body, orientations)
    factor_choices = list(shape_pairs(allowable))
    strict_choices = set(shape_pairs(strict))
    eligible = {mode: [] for mode in MODES}
    seen = {}
    for a, b in factor_choices:
        for i, j in itertools.product(GROUPS[a][1], GROUPS[b][1]):
            wire = project(body, orientations, i, j)
            if wire not in seen:
                seen[wire] = outputs_from_roles(wire)
            for mode, value in seen[wire].items():
                if value:
                    eligible[mode].append(i * SIZE + j)
                    if mode == "plain":
                        assert (a, b) in strict_choices
    return factor_choices, sorted(strict_choices), eligible


def alias_replay(body, flags, up, down, cipher):
    maps = [ROLE_TABLES[i] for i in (up, down)]
    banks = [screen.aliases(mapping) for mapping in maps]
    wire = screen.morse_stream(cipher)
    if len(wire) != len(body):
        return False
    for old, visible, role in zip(body, flags, wire):
        index = banks[visible][chr(maps[visible][old])].index(old)
        bank = banks[visible][role]
        if index >= len(bank) or bank[index] != old:
            return False
    return True


def decode_outputs(packet, flags, settings):
    results = []
    for setting in settings:
        a, b = divmod(setting, SIZE)
        inner = [screen.plain_morse(project(body, layout, a, b)) for body, layout in zip(packet, flags)]
        assert all(alias_replay(body, layout, a, b, text) for body, layout, text in zip(packet, flags, inner))
        trials = []
        if all(len(text) % 2 == 0 for text in inner):
            for keyword in screen.KEYWORDS:
                square = screen.square(keyword)
                texts = [screen.playfair(text, square, -1) for text in inner]
                replayed = [plain is not None and alias_replay(body, layout, a, b, screen.playfair(plain, square, 1))
                            for body, layout, plain in zip(packet, flags, texts)]
                trials.append({"key": keyword, "padded_plaintext": texts, "exact_by_body": replayed})
        results.append({"setting": setting, "up_chart": CHOICES[a], "down_chart": CHOICES[b],
                        "plain_morse": inner, "trials": trials})
    return results


def scan(packet, flags, capture=False):
    panels = [scan_body(body, side) for body, side in zip(packet, flags)]
    modes = {}
    for mode in MODES:
        passed = [sorted(panel[2][mode]) for panel in panels]
        counts = Counter(itertools.chain.from_iterable(passed))
        dist = Counter(counts.values())
        dist[0] = NEW_SETTINGS - len(counts)
        modes[mode] = {"maximum": max(counts.values(), default=0), "distribution": dict(dist),
                       "by_body": list(map(len, passed)),
                       "legal_sets_sha256": screen.compact_sha(passed),
                       "complete": sorted(k for k, v in counts.items() if v == len(packet))}
    result = {"modes": modes,
              "factor_divider_counts": [len(panel[0]) for panel in panels],
              "strict_divider_counts": [len(panel[1]) for panel in panels],
              "divider_sets_sha256": screen.compact_sha([[panel[0], panel[1]] for panel in panels])}
    if capture:
        result["survivors"] = decode_outputs(packet, flags, modes["plain"]["complete"])
    return result


def pack_wire(wire, flags, packed, rng):
    banks = [screen.aliases(ROLE_TABLES[i]) for i in packed]
    output = []
    previous = 66
    for role, flag in zip(wire, flags):
        previous = rng.choice([glyph for glyph in banks[flag][role] if glyph != previous])
        output.append(previous)
    return output


def choose_chart(feature, rng):
    base = feature * 150 if feature < 3 else 450 + (feature - 3) * 1806
    return base + rng.randrange(150 if feature < 3 else 1806)


def plant_charts(case, pair, rng):
    variant = case % 8
    if variant in (0, 1):
        features = (pair + 3, (pair + 1) % 3 + 3)
    elif variant in (2, 3):
        features = (pair, pair + 3)
    elif variant in (4, 5):
        features = (pair + 3, pair)
    else:
        chart = choose_chart(pair + 3, rng)
        return chart, chart
    return tuple(choose_chart(family, rng) for family in features)


def qualify(flags):
    baseline = json.loads((screen.RESULTS / "qualification.json").read_text(encoding="utf-8"))["cases"]
    rng = random.Random(SEED)
    witnesses = []
    for case in baseline:
        up, down = plant_charts(case["case"], case["setting"] // 150, rng)
        wires = [screen.morse_stream(record["inner"]) for record in case["records"]]
        packet = [pack_wire(wire, side, (up, down), rng) for wire, side in zip(wires, flags)]
        for wire, body, side in zip(wires, packet, flags):
            assert project(body, side, up, down) == wire and outputs_from_roles(wire)["paired"]
        decoded = decode_outputs(packet, flags, [up * SIZE + down])[0]
        trial = next(row for row in decoded["trials"] if row["key"] == case["keyword"])
        assert all(trial["exact_by_body"])
        assert trial["padded_plaintext"] == [record["padded"] for record in case["records"]]
        edits = {}
        for label, role in (("odd", "/"), ("malformed", ".")):
            edit = case["edits"][label]
            index, at = edit["body"], edit["index"]
            body = packet[index]
            choice = down if flags[index][at] else up
            bank = screen.aliases(ROLE_TABLES[choice])[role]
            fresh = rng.choice([value for value in bank if value not in (body[at - 1], body[at + 1])])
            changed = body[:at] + [fresh] + body[at + 1:]
            assert screen.no_double(changed)
            checked = outputs_from_roles(project(changed, flags[index], up, down))
            if label == "odd":
                assert checked["plain"] and not checked["even"]
            else:
                assert not checked["factor"]
            edits[label] = [index, at, fresh]
        witnesses.append({"case": case["case"], "setting": up * SIZE + down, "packet": packet, "edits": edits})
    return witnesses


def main():
    before = perf_counter()
    bodies, faces = screen.eye_input()
    witnesses = qualify(faces)
    target = scan(bodies, faces, capture=True)
    tested = []
    for case, draws in screen.shuffles(bodies, oriented.ORIENTED_NULL_SEED, screen.NULL_COUNT, faces):
        tested.append({"sha": screen.compact_sha([list(body) for body in case]), "draws": draws,
                       "scan": scan(case, faces)})
    tails = {mode: [1 + sum(row["scan"]["modes"][mode]["maximum"] >= target["modes"][mode]["maximum"]
                            for row in tested), 1 + len(tested)] for mode in MODES}
    result = {"qualification_seed": SEED, "null_seed": oriented.ORIENTED_NULL_SEED, "new_settings": NEW_SETTINGS,
              "new_divider_shapes": SHAPES, "target": target, "nulls": tested, "tails": tails,
              "seconds": perf_counter() - before}
    screen.dump(screen.RESULTS / "relation_qualification.json", witnesses)
    screen.dump(screen.RESULTS / "relations.json", result)
    print(json.dumps({key: value for key, value in result.items() if key != "nulls"}))


if __name__ == "__main__":
    main()
