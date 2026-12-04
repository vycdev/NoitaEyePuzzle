"""W227 follow-up: distinct fixed projections for up and down triangles."""

import itertools
import json
import random
from collections import Counter, defaultdict
from time import perf_counter

import screen

ORIENTED_SEED = 227120403
ORIENTED_NULL_SEED = 227120404
MODES = ("plain", "even", "factor")
MENU_SIZE = len(screen.PROJECTIONS)


def divider_groups():
    groups = defaultdict(list)
    for i, (coordinate, mapping) in enumerate(screen.PROJECTIONS):
        directions = tuple(d for d, role in enumerate(mapping) if role == "/")
        groups[coordinate, directions].append(i)
    assert len(groups) == 75
    return tuple(groups.items())


GROUPS = divider_groups()


def split_digits(body, orientation):
    positions = [[], []]
    for i, (glyph, down) in enumerate(zip(body, orientation)):
        positions[down].append((i, screen.DIGITS[glyph]))
    return positions


def divider_masks(positions):
    masks = [[0] * 5 for _ in range(3)]
    for i, digits in positions:
        for j, d in enumerate(digits):
            masks[j][d] |= 1 << i
    return [sum(masks[coordinate][d] for d in directions) for (coordinate, directions), _ in GROUPS]


def project(body, orientation, up, down):
    maps = (screen.TRANSLATIONS[up], screen.TRANSLATIONS[down])
    return bytes(maps[face][glyph] for face, glyph in zip(orientation, body)).decode("ascii")


def as_factor(wire):
    # Every binary sequence of length 1–3 is already a legal Morse letter.
    # A fragment of length four must itself be a whole legal four-mark letter.
    chunks = wire.split("/")
    return (len(chunks) > 1 and
            all(token in screen.FROM_MORSE for token in chunks[1:-1]) and
            all(not token or token in screen.FROM_MORSE for token in (chunks[0], chunks[-1])))


def expand_body(body, orientation):
    positions = split_digits(body, orientation)
    up_masks, down_masks = [divider_masks(pos) for pos in positions]
    full = (1 << len(body)) - 1
    terminal = 1 << (len(body) - 1)
    relaxed, strict = [], []
    valid = {mode: set() for mode in MODES}
    for i, up in enumerate(up_masks):
        for j, down in enumerate(down_masks):
            div = up | down
            marks = full ^ div
            if div & (div >> 1) or marks & (marks >> 1) & (marks >> 2) & (marks >> 3) & (marks >> 4):
                continue
            relaxed.append((i, j))
            whole_body = not div & 1 and bool(div & terminal)
            if whole_body:
                strict.append((i, j))
            for a, b in itertools.product(GROUPS[i][1], GROUPS[j][1]):
                wire = project(body, orientation, a, b)
                identifier = a * MENU_SIZE + b
                if as_factor(wire):
                    valid["factor"].add(identifier)
                if whole_body:
                    text = screen.plain_morse(wire)
                    if text is not None:
                        valid["plain"].add(identifier)
                        if len(text) % 2 == 0:
                            valid["even"].add(identifier)
    return valid, relaxed, strict


def replay_aliases(body, flags, up, down, cipher):
    maps = (screen.TRANSLATIONS[up], screen.TRANSLATIONS[down])
    banks = tuple(screen.aliases(table) for table in maps)
    fresh_wire = screen.morse_stream(cipher)
    if len(fresh_wire) != len(body):
        return False
    for glyph, face, fresh_role in zip(body, flags, fresh_wire):
        index = banks[face][chr(maps[face][glyph])].index(glyph)
        bank = banks[face][fresh_role]
        if index >= len(bank) or bank[index] != glyph:
            return False
    return True


def outputs(packet, orientations, settings):
    receipts = []
    for setting in settings:
        up, down = divmod(setting, MENU_SIZE)
        inner = [screen.plain_morse(project(body, flags, up, down)) for body, flags in zip(packet, orientations)]
        assert all(replay_aliases(body, flags, up, down, cipher)
                   for body, flags, cipher in zip(packet, orientations, inner))
        trials = []
        if all(len(text) % 2 == 0 for text in inner):
            for keyword in screen.KEYWORDS:
                square = screen.square(keyword)
                texts = [screen.playfair(text, square, -1) for text in inner]
                replayed = [plain is not None and
                            replay_aliases(body, flags, up, down, screen.playfair(plain, square, 1))
                            for body, flags, plain in zip(packet, orientations, texts)]
                trials.append({"key": keyword, "padded_plaintext": texts, "exact_by_body": replayed})
        receipts.append({"setting": setting, "up": screen.PROJECTIONS[up], "down": screen.PROJECTIONS[down],
                         "plain_morse": inner, "inner_charts": trials})
    return receipts


def scan(packet, orientations, capture=False):
    parsed = [expand_body(body, flags) for body, flags in zip(packet, orientations)]
    score = {}
    for mode in MODES:
        counts = Counter(itertools.chain.from_iterable(valid[mode] for valid, _, _ in parsed))
        distribution = Counter(counts.values())
        distribution[0] = MENU_SIZE ** 2 - len(counts)
        score[mode] = {"by_body": [len(valid[mode]) for valid, _, _ in parsed],
                       "maximum": max(counts.values(), default=0), "distribution": dict(distribution),
                       "complete_settings": sorted(k for k, v in counts.items() if v == len(packet)),
                       "legal_sets_sha256": screen.compact_sha([sorted(valid[mode]) for valid, _, _ in parsed])}
    result = {"menu": MENU_SIZE ** 2, "divider_menu": len(GROUPS) ** 2,
              "divider_factor_counts": [len(relaxed) for _, relaxed, _ in parsed],
              "divider_strict_counts": [len(strict) for _, _, strict in parsed],
              "divider_open_sha256": screen.compact_sha([relaxed for _, relaxed, _ in parsed]),
              "divider_strict_sha256": screen.compact_sha([strict for _, _, strict in parsed]),
              "modes": score}
    if capture:
        result["survivors"] = outputs(packet, orientations, score["plain"]["complete_settings"])
    return result


def pack_wire(wire, flags, up, down, rng):
    banks = [screen.aliases(screen.TRANSLATIONS[setting]) for setting in (up, down)]
    result = []
    previous = 66
    for role, flag in zip(wire, flags):
        previous = rng.choice([glyph for glyph in banks[flag][role] if glyph != previous])
        result.append(previous)
    return bytes(result)


def changed(packet, orientations, panel, at, role, up, down, rng):
    body = packet[panel]
    flag = orientations[panel][at]
    table = screen.TRANSLATIONS[down if flag else up]
    prior = 66 if at == 0 else body[at - 1]
    subsequent = None if at + 1 == len(body) else body[at + 1]
    new = rng.choice([value for value in screen.aliases(table)[role] if value not in (prior, subsequent)])
    altered = list(packet)
    altered[panel] = body[:at] + bytes([new]) + body[at + 1:]
    return altered, [panel, at, new]


def qualify(orientations):
    qualification = json.loads((screen.RESULTS / "qualification.json").read_text(encoding="utf-8"))
    rng = random.Random(ORIENTED_SEED)
    witnesses = []
    for plant in qualification["cases"]:
        index = plant["case"]
        up_coordinate = plant["setting"] // 150
        down_coordinate = (up_coordinate + 1 + index % 2) % 3
        up, down = (coordinate * 150 + rng.randrange(150) for coordinate in (up_coordinate, down_coordinate))
        setting = up * MENU_SIZE + down
        wires = [screen.morse_stream(record["inner"]) for record in plant["records"]]
        packet = [pack_wire(wire, flags, up, down, rng) for wire, flags in zip(wires, orientations)]
        crop_positions = [wire.index("/") for wire in wires]
        clipped = [body[left:-1] for body, left in zip(packet, crop_positions)]
        clipped_orientations = [flags[left:-1] for flags, left in zip(orientations, crop_positions)]
        panel = plant["edits"]["odd"]["body"]
        edits = {}
        variants = {"plant": (packet, orientations), "cropped": (clipped, clipped_orientations)}
        for kind, role in (("odd", "/"), ("malformed", ".")):
            at = plant["edits"][kind]["index"]
            variant, edit = changed(packet, orientations, panel, at, role, up, down, rng)
            variants[kind] = (variant, orientations)
            edits[kind] = edit
        scores = {kind: scan(bodies, flags) for kind, (bodies, flags) in variants.items()}
        for name, mode, accepted in (("plant", "even", True), ("odd", "plain", True), ("odd", "even", False),
                                      ("malformed", "factor", False), ("cropped", "factor", True),
                                      ("cropped", "plain", False)):
            assert (setting in scores[name]["modes"][mode]["complete_settings"]) == accepted
        trial = next(item for item in outputs(packet, orientations, [setting])[0]["inner_charts"]
                     if item["key"] == plant["keyword"])
        assert trial["padded_plaintext"] == [record["padded"] for record in plant["records"]]
        assert all(trial["exact_by_body"])
        witnesses.append({"case": index, "setting": setting, "packet": [list(body) for body in packet],
                          "crop_positions": crop_positions, "edits": edits, "scans": scores})
    return witnesses


def main():
    start = perf_counter()
    bodies, orientations = screen.eye_input()
    synthetic = qualify(orientations)
    qualification_time = perf_counter() - start
    target = scan(bodies, orientations, capture=True)
    tested = []
    for shuffled, draws in screen.shuffles(bodies, ORIENTED_NULL_SEED, screen.NULL_COUNT, orientations):
        tested.append({"draws": draws, "packet_sha256": screen.compact_sha([list(body) for body in shuffled]),
                       "scan": scan(shuffled, orientations)})
    tails = {}
    for mode in MODES:
        observed = target["modes"][mode]["maximum"]
        upper = sum(case["scan"]["modes"][mode]["maximum"] >= observed for case in tested)
        tails[mode] = [upper + 1, len(tested) + 1]
    support = [sorted({glyph for body, flags in zip(bodies, orientations)
                       for glyph, side in zip(body, flags) if side == flag}) for flag in (False, True)]
    effective = [len({bytes(labels).translate(table) for table in screen.TRANSLATIONS}) for labels in support]
    result = {"seed": ORIENTED_NULL_SEED, "qualification_seed": ORIENTED_SEED,
              "distinct_effective_by_orientation": effective,
              "distinct_effective_settings": effective[0] * effective[1],
              "qualification_seconds": qualification_time, "seconds": perf_counter() - start,
              "target": target, "nulls": tested, "tails": tails}
    screen.dump(screen.RESULTS / "oriented_qualification.json", synthetic)
    screen.dump(screen.RESULTS / "oriented.json", result)
    print(json.dumps({key: value for key, value in result.items() if key != "nulls"}))


if __name__ == "__main__":
    main()
