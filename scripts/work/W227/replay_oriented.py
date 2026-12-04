"""Independent W227 up/down replay using window masks over projection choices."""

import itertools
import json
import random
from collections import Counter
from time import perf_counter

from replay import (MAPS, RESULTS, SQUARES, apply_pairs, digest, forward_pairs, physical_bodies,
                    pupils, read_morse, repeat_null, write_morse)

SINGLE = tuple(itertools.product(range(3), MAPS))
N = len(SINGLE)
MODES = ("plain", "even", "factor")


def divider_catalog():
    lookup = {}
    for j, (coordinate, mapping) in enumerate(SINGLE):
        divider = tuple(k for k, role in enumerate(mapping) if role == "/")
        lookup.setdefault((coordinate, divider), []).append(j)
    return list(lookup.items())


CATALOG = divider_catalog()
D = len(CATALOG)
ALL_DIVIDERS = (1 << (D * D)) - 1


def choice_masks():
    masks = [[0] * 125 for _ in range(2)]
    for num in range(125):
        digits = pupils(num)
        compatible = [i for i, ((c, directions), _) in enumerate(CATALOG) if digits[c] in directions]
        for x in compatible:
            for y in range(D):
                masks[0][num] |= 1 << (D * x + y)
                masks[1][num] |= 1 << (D * y + x)
    return masks


DIVIDER_AT = choice_masks()


def setting_pairs(mask):
    while mask:
        first = mask & -mask
        yield divmod(first.bit_length() - 1, D)
        mask -= first


def window_masks(body, side):
    columns = [DIVIDER_AT[down][glyph] for glyph, down in zip(body, side)]
    legal = ALL_DIVIDERS
    prefix_cut = None
    for j, current in enumerate(columns):
        if j:
            legal &= ~(current & columns[j - 1])
        if j >= 4:
            every_mark = columns[j] | columns[j - 1] | columns[j - 2] | columns[j - 3] | columns[j - 4]
            legal &= every_mark
        if not legal:
            prefix_cut = j + 1
            break
    return legal, legal & ~columns[0] & columns[-1], prefix_cut


def components(setting):
    return [SINGLE[i] for i in divmod(setting, N)]


def wire_letters(body, flags, setting):
    choices = components(setting)
    roles = []
    for value, face in zip(body, flags):
        c, mapping = choices[face]
        roles.append(mapping[pupils(value)[c]])
    return "".join(roles)


def test_setting(body, flags, setting):
    word = wire_letters(body, flags, setting)
    whole = read_morse(word)
    if not word.endswith("/"):
        word = word + "/"
    if word.startswith("/"):
        word = "." + word
    factor = read_morse(word)
    return {"plain": whole is not None, "even": whole is not None and len(whole) % 2 == 0,
            "factor": factor is not None}


def independent_alias_check(body, flags, setting, text):
    grids = [[mapping[pupils(glyph)[coordinate]] for glyph in range(125)]
             for coordinate, mapping in components(setting)]
    reencoded = write_morse(text)
    if len(reencoded) != len(body):
        return False
    for glyph, face, expected in zip(body, flags, reencoded):
        role_grid = grids[face]
        index = role_grid[:glyph].count(role_grid[glyph])
        matches = [number for number, role in enumerate(role_grid) if role == expected]
        if index >= len(matches) or matches[index] != glyph:
            return False
    return True


def independent_collections(body, flags):
    open_masks, end_masks, cut = window_masks(body, flags)
    open_options, end_options = list(setting_pairs(open_masks)), list(setting_pairs(end_masks))
    viable = {mode: [] for mode in MODES}
    for a, b in open_options:
        for i, j in itertools.product(CATALOG[a][1], CATALOG[b][1]):
            identifier = i * N + j
            for mode, value in test_setting(body, flags, identifier).items():
                if value:
                    viable[mode].append(identifier)
    return open_options, end_options, cut, {mode: sorted(values) for mode, values in viable.items()}


def audit_packet(bodies, orientations, receipt):
    records = [independent_collections(body, flags) for body, flags in zip(bodies, orientations)]
    for j, label in enumerate(("open", "strict")):
        name = "factor" if j == 0 else label
        assert digest([r[j] for r in records]) == receipt[f"divider_{label}_sha256"]
        assert [len(r[j]) for r in records] == receipt[f"divider_{name}_counts"]
    maxima = {}
    for mode in MODES:
        passed = [r[3][mode] for r in records]
        stored = receipt["modes"][mode]
        assert digest(passed) == stored["legal_sets_sha256"]
        assert list(map(len, passed)) == stored["by_body"]
        num_bodies = Counter(itertools.chain.from_iterable(passed))
        distribution = Counter(num_bodies.values())
        distribution[0] = N * N - len(num_bodies)
        assert distribution == {int(k): v for k, v in stored["distribution"].items()}
        assert sorted(k for k, v in num_bodies.items() if v == len(bodies)) == stored["complete_settings"]
        maxima[mode] = max(num_bodies.values(), default=0)
        assert maxima[mode] == stored["maximum"]
    for row in receipt.get("survivors", []):
        setting = row["setting"]
        inner = [read_morse(wire_letters(body, flags, setting)) for body, flags in zip(bodies, orientations)]
        assert inner == row["plain_morse"]
        for trial in row["inner_charts"]:
            cipher = forward_pairs(SQUARES[trial["key"]])
            inverse = {v: k for k, v in cipher.items()}
            decoded = [apply_pairs(text, inverse) for text in inner]
            assert decoded == trial["padded_plaintext"]
            checks = [text is not None and independent_alias_check(body, flags, setting, apply_pairs(text, cipher))
                      for text, body, flags in zip(decoded, bodies, orientations)]
            assert checks == trial["exact_by_body"]
    return maxima, [r[2] for r in records]


def synthetic_replay(orientations):
    prior = json.loads((RESULTS / "qualification.json").read_text(encoding="utf-8"))["cases"]
    oriented = json.loads((RESULTS / "oriented_qualification.json").read_text(encoding="utf-8"))
    roles = 0
    for source, case in zip(prior, oriented):
        setting = case["setting"]
        packet = case["packet"]
        assert source["case"] == case["case"]
        up, down = components(setting)
        assert up[0] != down[0]
        cipher = forward_pairs(SQUARES[source["keyword"]])
        for record, body, flags in zip(source["records"], packet, orientations):
            text = record["padded"]
            assert all(a != b for a, b in zip(body, body[1:]))
            inner = apply_pairs(text, cipher)
            assert write_morse(inner) == wire_letters(body, flags, setting)
            assert independent_alias_check(body, flags, setting, inner)
            roles += len(body)
        clipped = [body[left:-1] for body, left in zip(packet, case["crop_positions"])]
        clipped_orientations = [flags[left:-1] for flags, left in zip(orientations, case["crop_positions"])]
        sections = {"plant": (packet, orientations), "cropped": (clipped, clipped_orientations)}
        for kind, (panel, position, alias) in case["edits"].items():
            modified = [body.copy() for body in packet]
            assert modified[panel][position] != alias
            modified[panel][position] = alias
            assert all(a != b for a, b in zip(modified[panel], modified[panel][1:]))
            sections[kind] = (modified, orientations)
        for kind, (data, layout) in sections.items():
            audit_packet(data, layout, case["scans"][kind])
    return {"packets": len(oriented), "variants": 4 * len(oriented), "roles": roles}


def main():
    start = perf_counter()
    bodies, orientations = physical_bodies()
    synthetic = synthetic_replay(orientations)
    receipt = json.loads((RESULTS / "oriented.json").read_text(encoding="utf-8"))
    target, longest = audit_packet(bodies, orientations, receipt["target"])
    rng = random.Random(receipt["seed"])
    null_scores = []
    for case in receipt["nulls"]:
        samples = [repeat_null(body, rng, flags, draws)
                   for body, flags, draws in zip(bodies, orientations, case["draws"])]
        assert digest(samples) == case["packet_sha256"]
        null_scores.append(audit_packet(samples, orientations, case["scan"])[0])
    for key in MODES:
        assert receipt["tails"][key] == [1 + sum(row[key] >= target[key] for row in null_scores),
                                         1 + len(null_scores)]
    result = {"synthetic": synthetic, "target_legal_body_maxima": target,
              "minimum_impossible_open_prefix_by_body": longest,
              "null_packets": len(null_scores), "seconds": perf_counter() - start}
    (RESULTS / "replay_oriented.json").write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(result))


if __name__ == "__main__":
    main()
