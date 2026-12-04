"""Independent W227 replay via physical cells, a Morse tree and inverse pair tables."""

import argparse
import hashlib
import itertools
import json
import random
import runpy
import unicodedata
from collections import Counter
from pathlib import Path
from time import perf_counter

ROOT = Path(__file__).resolve().parents[3]
RESULTS = ROOT / "results/work/W227"
ROLES = ".-/"
MORSE_TREE = "__ETIANMSURWDKGOHVF_L_PJBXCYZQ__"
SQUARES = {
    "MAGICK": ("MAGIC", "KBDEF", "HLNOP", "QRSTU", "VWXYZ"),
    "KOLMISILMÄ": ("KOLMI", "SABCD", "EFGHN", "PQRTU", "VWXYZ"),
}
BODY_LENGTHS = (98, 102, 117, 101, 136, 123, 118, 119, 113)


def role_maps():
    maps = []
    direction_set = set(range(5))
    for divider_size in (1, 2, 3):
        for dividers in itertools.combinations(direction_set, divider_size):
            remaining = direction_set.difference(dividers)
            for dot_size in range(1, len(remaining)):
                for dots in itertools.combinations(remaining, dot_size):
                    projection = tuple("/" if d in dividers else "." if d in dots else "-" for d in range(5))
                    maps.append(projection)
    return sorted(maps, key=lambda directions: tuple(ROLES.index(role) for role in directions))


MAPS = role_maps()


def pupils(glyph):
    quotient, last = divmod(glyph, 5)
    first, middle = divmod(quotient, 5)
    return first, middle, last


def project(body, coordinate, mapping):
    return "".join(mapping[pupils(glyph)[coordinate]] for glyph in body)


def read_morse(roles):
    node = 1
    decoded = []
    for role in roles:
        if role == "/":
            if MORSE_TREE[node] == "_":
                return None
            decoded.append(MORSE_TREE[node])
            node = 1
        else:
            node = 2 * node + (role == "-")
            if node >= len(MORSE_TREE):
                return None
    if node == 1 and decoded:
        return "".join(decoded)
    return None


def write_morse(text):
    return "".join("".join("-" if bit == "1" else "." for bit in bin(MORSE_TREE.index(letter))[3:]) + "/"
                   for letter in text)


def forward_pairs(square):
    horizontal = {row[i]: row[(i + 1) % 5] for row in square for i in range(5)}
    vertical = {column[i]: column[(i + 1) % 5] for column in zip(*square) for i in range(5)}
    table = {}
    for first_row, second_row in itertools.product(square, repeat=2):
        for first_col, first in enumerate(first_row):
            for second_col, second in enumerate(second_row):
                if first == second:
                    continue
                if first_row == second_row:
                    encrypted = horizontal[first] + horizontal[second]
                elif first_col == second_col:
                    encrypted = vertical[first] + vertical[second]
                else:
                    encrypted = first_row[second_col] + second_row[first_col]
                table[first + second] = encrypted
    assert len(table) == len(set(table.values())) == 600
    return table


def apply_pairs(text, table):
    text = text.replace("J", "I")
    if len(text) % 2:
        return None
    pairs = [text[i:i + 2] for i in range(0, len(text), 2)]
    if not all(pair in table for pair in pairs):
        return None
    return "".join(table[pair] for pair in pairs)


def prepare_replay(source):
    raw = unicodedata.normalize("NFKD", source).encode("ascii", "ignore").decode("ascii").upper().replace("J", "I")
    chars = iter(c for c in raw if "A" <= c <= "Z")
    output, fillers = [], []
    for c in chars:
        if len(output) % 2 and output[-1] == c:
            fillers.append(len(output))
            output.append("Q" if c == "X" else "X")
        output.append(c)
    if len(output) % 2:
        fillers.append(len(output))
        output.append("Q" if output[-1] == "X" else "X")
    return "".join(output), fillers


def glyph_replay(body, cipher, coordinate, mapping):
    role_of = [mapping[pupils(glyph)[coordinate]] for glyph in range(125)]
    source_wire = write_morse(cipher)
    if len(source_wire) != len(body):
        return False
    for glyph, new_role in zip(body, source_wire):
        old_role = role_of[glyph]
        alias_number = role_of[:glyph].count(old_role)
        candidates = [i for i, role in enumerate(role_of) if role == new_role]
        if alias_number >= len(candidates) or candidates[alias_number] != glyph:
            return False
    return True


def digest(values):
    return hashlib.sha256(json.dumps(values, separators=(",", ":")).encode("ascii")).hexdigest()


def scan(packet, receipt):
    records = []
    for coordinate in range(3):
        physical = [tuple(pupils(glyph)[coordinate] for glyph in body) for body in packet]
        for mapping in MAPS:
            records.append([len(read_morse(map(mapping.__getitem__, body)) or "") for body in physical])
    assert len(records) == receipt["menu"] == 450
    assert digest(records) == receipt["token_matrix_sha256"]
    grades = {}
    for name in ("plain", "even"):
        mask = [[bool(n) and (name == "plain" or n % 2 == 0) for n in group] for group in records]
        counts = [sum(row) for row in mask]
        assert [sum(col) for col in zip(*mask)] == receipt[f"{name}_by_body"]
        assert Counter(counts) == {int(k): v for k, v in receipt[f"{name}_scores"].items()}
        assert [i for i, completed in enumerate(counts) if completed == len(packet)] == receipt[f"complete_{name}_settings"]
        grades[name] = counts
    for survivor in receipt.get("survivors", []):
        coordinate, map_index = divmod(survivor["setting"], len(MAPS))
        mapping = MAPS[map_index]
        assert survivor["projection"] == [coordinate, "".join(mapping)]
        texts = [read_morse(project(body, coordinate, mapping)) for body in packet]
        assert texts == survivor["plain_morse"]
        assert [glyph_replay(body, text, coordinate, mapping) for body, text in
                zip(packet, texts)] == survivor["plain_exact_by_body"]
        for trial in survivor.get("inner_charts", []):
            grid = SQUARES[trial["keyword"]]
            encipher = forward_pairs(grid)
            decipher = {after: before for before, after in encipher.items()}
            decoded = [apply_pairs(text, decipher) for text in texts]
            assert "".join(grid) == trial["square"] and decoded == trial["padded_plaintext"]
            replayed = [plain is not None and glyph_replay(body, apply_pairs(plain, encipher), coordinate, mapping)
                        for body, plain in zip(packet, decoded)]
            assert replayed == trial["exact_by_body"]
    return tuple(max(grades[kind]) for kind in ("plain", "even"))


def replay_qualification():
    receipt = json.loads((RESULTS / "qualification.json").read_text(encoding="utf-8"))
    cohorts = Counter()
    padding_count = 0
    source_set = set()
    for plant in receipt["cases"]:
        coordinate, map_index = divmod(plant["setting"], len(MAPS))
        mapping = MAPS[map_index]
        key = plant["keyword"]
        cohorts[coordinate, key, plant["language"]] += 1
        encipher = forward_pairs(SQUARES[key])
        decipher = {after: before for before, after in encipher.items()}
        bodies = plant["packet"]
        assert tuple(map(len, bodies)) == BODY_LENGTHS
        for body, record in zip(bodies, plant["records"]):
            source_set.add(record["source"])
            assert 66 != body[0] and all(a != b for a, b in zip(body, body[1:]))
            padded, pads = prepare_replay(record["source"])
            assert padded == record["padded"] and pads == record["pads"]
            inner = read_morse(project(body, coordinate, mapping))
            assert inner == record["inner"] and apply_pairs(inner, decipher) == padded
            assert apply_pairs(padded, encipher) == inner and glyph_replay(body, inner, coordinate, mapping)
            assert all(padded[i] in "XQ" and i % 2 == 1 for i in pads)
            padding_count += len(pads)
        scan(bodies, plant["scans"]["plant"])
        for kind, edit in plant["edits"].items():
            controlled = [list(body) for body in bodies]
            changed = controlled[edit["body"]]
            at = edit["index"]
            assert changed[at] == edit["old"] != edit["new"]
            changed[at] = edit["new"]
            assert 66 != changed[0] and all(a != b for a, b in zip(changed, changed[1:]))
            old = read_morse(project(bodies[edit["body"]], coordinate, mapping))
            new = read_morse(project(changed, coordinate, mapping))
            if kind == "odd":
                assert new is not None and len(new) == len(old) + 1 and len(new) % 2 == 1
            else:
                assert new is None
            scan(controlled, plant["scans"][kind])
    assert len(cohorts) == 12 and set(cohorts.values()) == {2}
    assert len(source_set) == 216
    return {"packets": 24, "edited_packets": 48, "source_bodies": len(source_set),
            "padding_positions_replayed": padding_count}


def repeat_null(original, rng, down_flags, expected_draws):
    pools = [range(24, len(original))]
    if down_flags is not None:
        pools = [[i for i in range(24, len(original)) if down_flags[i] == flag] for flag in (False, True)]
    lists = [[original[i] for i in pool] for pool in pools]
    for attempt in range(1, expected_draws + 1):
        output = original.copy()
        for pool, values in zip(pools, lists):
            rng.shuffle(values)
            for i, glyph in zip(pool, values):
                output[i] = glyph
        broken = any(output[i - 1] == output[i] for i in range(1, len(output)))
        if not broken:
            assert attempt == expected_draws and output[:24] == original[:24]
            assert all(Counter(output[i] for i in pool) == Counter(original[i] for i in pool) for pool in pools)
            return output
    raise AssertionError("independent shuffle exhausted expected draw count")


def physical_bodies():
    reference = runpy.run_path(str(ROOT / "scripts/work/W086/replay.py"))
    panels = reference["physical_panels"]()
    bodies = [[int(cell[2], 5) for cell in cells[1:]] for cells in panels.values()]
    orientations = [[cell[1] == "down" for cell in cells[1:]] for cells in panels.values()]
    assert tuple(map(len, bodies)) == BODY_LENGTHS
    assert all(all(a[3] != b[3] for a, b in zip(cells, cells[1:])) for cells in panels.values())
    assert all(body[0] == 66 and all(a != b for a, b in zip(body, body[1:])) for body in bodies)
    return bodies, orientations


def audit_eye(bodies, receipt, orientations=None):
    observed = scan(bodies, receipt["target"])
    rng = random.Random(receipt["seed"])
    null_counts = [0, 0]
    for case in receipt["nulls"]:
        replayed = [repeat_null(body, rng, None if orientations is None else orientations[i], case["draws"][i])
                    for i, body in enumerate(bodies)]
        assert digest(replayed) == case["packet_sha256"]
        control = scan(replayed, case["scan"])
        null_counts = [count + (score >= target) for count, score, target in zip(null_counts, control, observed)]
    for i, kind in enumerate(("plain", "even")):
        tail = receipt["tails"][kind]
        assert tail == {"observed": observed[i], "numerator": 1 + null_counts[i], "denominator": 1 + len(receipt["nulls"])}
    return {"null_packets": len(receipt["nulls"]), "max_completed_bodies": observed}


def edge_oracles():
    # The independent tree and pair tables are checked against the primary routines here only.
    primary = runpy.run_path(str(ROOT / "scripts/work/W227/screen.py"))
    streams = 0
    for length in range(11):
        for seq in itertools.product(ROLES, repeat=length):
            wire = "".join(seq)
            assert read_morse(wire) == primary["plain_morse"](wire)
            streams += 1
    pairs = 0
    for keyword, grid in SQUARES.items():
        assert "".join(grid) == primary["square"](keyword)
        encipher = forward_pairs(grid)
        decipher = {after: before for before, after in encipher.items()}
        for two_letters in itertools.product("ABCDEFGHIJKLMNOPQRSTUVWXYZ", repeat=2):
            pair = "".join(two_letters)
            assert apply_pairs(pair, encipher) == primary["playfair"](pair, "".join(grid), 1)
            assert apply_pairs(pair, decipher) == primary["playfair"](pair, "".join(grid), -1)
            pairs += 1
    # J is a valid Morse letter, and folding its inner name is not exact physical replay.
    mapping = MAPS[0]
    banks = {role: [g for g in range(125) if mapping[pupils(g)[2]] == role] for role in ROLES}
    physical = [banks[role][0] for role in write_morse("JA")]
    assert read_morse(project(physical, 2, mapping)) == "JA"
    assert glyph_replay(physical, "JA", 2, mapping) and not glyph_replay(physical, "IA", 2, mapping)
    return {"ternary_streams": streams, "pair_inputs_both_directions": pairs, "J_exact_replay_control": True}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("qualify", "eyes"))
    args = parser.parse_args()
    start = perf_counter()
    if args.stage == "qualify":
        result = replay_qualification() | edge_oracles()
    else:
        bodies, orientations = physical_bodies()
        receipt = json.loads((RESULTS / "primary.json").read_text(encoding="utf-8"))
        labels = sorted(set(itertools.chain.from_iterable(bodies)))
        effective = {project(labels, coordinate, mapping) for coordinate in range(3) for mapping in MAPS}
        assert len(effective) == receipt["distinct_effective_projections"]
        result = audit_eye(bodies, receipt) | {"physical_triangles": sum(map(len, bodies)) + 9,
                                               "physical_pupils": (sum(map(len, bodies)) + 9) * 3,
                                               "body_pupil_directions": [
                                                   sorted({pupils(glyph)[index] for glyph in labels})
                                                   for index in range(3)
                                               ]}
    result["seconds"] = perf_counter() - start
    (RESULTS / f"replay_{args.stage}.json").write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(result))


if __name__ == "__main__":
    main()
