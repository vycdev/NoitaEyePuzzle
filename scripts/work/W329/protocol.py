"""Frozen inputs, synthetic packet generation, and literal T1 model."""

import ast
import hashlib
import itertools
import json
import math
import random
import re
import subprocess
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
WORK = ROOT / "scripts/work/W329"
RESULTS = ROOT / "results/work/W329"
GENERATED = ROOT / "generated/work_W329"
SOURCE = "data/reference_texts/kalevala_english_pg5186.txt"
WORD = (10, 0, 11, 4, 21, 0)
LENGTHS = (98, 102, 117, 101, 136, 123, 118, 119, 113)
OFFSETS = tuple(itertools.accumulate(LENGTHS, initial=0))
FAMILIES = ((0, 1, 2), (3, 4, 5), (6, 7, 8))
NAMES = ("E1", "W1", "E2", "W2", "E3", "W3", "E4", "W4", "E5")
LEGACY_ORDER = (4, 0, 1, 2, 3, 5, 6, 7, 8)
ABC = "abcdefghijklmnopqrstuvwxyz "
READERS = tuple(83 * a // 27 for a in range(27))
READER_INDEX = {site: letter for letter, site in enumerate(READERS)}
SUPPORTS = (READERS[:14], tuple(i for i in range(83) if i not in READERS)[:13])
CAP = 60.0
PINNED = {
    SOURCE: "e98322160b0161120f0d0ceda251ca7f12a38915d33db6d9517734f4489d6017",
    "scripts/naming951_common.py": "d7a639142d741aa7cde47b53971d18c6bff20afdc576b04ee2e5033d79c3e072",
    "scripts/naming951_model.py": "d57d947307c3b7838c9260c30ed74c59fa8f9cadafda1e4e0236ee570f1eb5f3",
    "scripts/naming951_stage1.py": "09dd6109bb64c056d1d92a9bee65576d092e817b3468f41a1da771932f5931d9",
    "scripts/naming951_exactness.py": "6402a214fc41541fe5c659c21f3eda03254661909975016f15a0252bb45767d7",
    "scripts/naming951_engine.cpp": "fa4626cfae861c0b4510b99daf4785073bd1494f00b116692393a0c25888e47e",
}


def now():
    return subprocess.check_output(["date", "-u", "+%Y-%m-%dT%H:%M:%SZ"], text=True).strip()


def digest(blob):
    return hashlib.sha256(blob).hexdigest()


def sha(path):
    return digest(path.read_bytes())


def read(path):
    return json.loads(path.read_text())


def write(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    payload = json.dumps(value, sort_keys=True, separators=(",", ":"))
    path.write_text(payload + "\n")
    return sha(path)


def script_pins(*names):
    return {f"scripts/work/W329/{name}": sha(WORK / name) for name in names}


def naming_menu():
    digits = tuple(itertools.permutations(range(5)))
    positions = tuple(itertools.permutations(range(3)))
    glyphs = [(value // 25, value // 5 % 5, value % 5) for value in range(83)]
    maps = {}
    affine = []
    for rank in range(729):
        digit_order, position_order = digits[rank % 120], positions[(rank // 120) % 6]
        codes = [tuple(digit_order[glyph[pos]] for pos in position_order) for glyph in glyphs]
        naming = tuple(sorted(range(83), key=codes.__getitem__))
        step = naming[1] - naming[0]
        if all((naming[0] + step * i) % 83 == value for i, value in enumerate(naming)):
            affine.append(rank)
        else:
            maps.setdefault(naming, []).append(rank)

    # Execute only the two pure definitions to avoid the old module's setup writes.
    old = ast.parse((ROOT / "scripts/naming951_common.py").read_text())
    definitions = [node for node in old.body if isinstance(node, ast.FunctionDef)
                   and node.name in {"namings", "nonaffine"}]
    scope = {"itertools": itertools}
    exec(compile(ast.Module(body=definitions, type_ignores=[]), "naming951_common.py", "exec"), scope)
    expected = [(27 * row["parameter"][0] + row["parameter"][1], tuple(row["map"]))
                for row in scope["namings"]("G5")]
    assert len(maps) == 718
    assert expected == [(ranks[0], naming) for naming, ranks in maps.items()]
    assert sum(map(len, maps.values())) + len(affine) == 729
    return list(maps), [ranks for ranks in maps.values()], affine


def initial_deck(word, naming):
    columns = sorted(range(6), key=lambda j: (word[j], j))
    return [naming[pos] for j in columns for pos in range(j, 83, 6)]


def swaps_t1(word):
    actions = []
    for letter in range(27):
        pairs = []
        z = letter + word[letter % 6] + 1
        bias = word[(letter + 1) % 6]
        for support in SUPPORTS:
            order = sorted(range(len(support)), key=lambda j: (math.gcd(j + 1, z),
                                                                (j + bias) % len(support), j))
            pairs.extend((support[order[j]], support[order[j + 1]]) for j in (0, 2, 4))
        actions.append(pairs)
    return actions


def literal(wire, base_deck, origin, swaps, *, decode=False):
    """Independent physical deck rotate and swap with no position cache."""
    deck = base_deck[origin:] + base_deck[:origin]
    plaintext = []
    output = []
    for t, cell in enumerate(wire):
        history = sum(letter + 1 for letter in plaintext[-3:])
        if decode:
            reader = READER_INDEX.get(deck.index(cell))
            if reader is None:
                break
            letter = (reader - history) % 27
            output.append(letter)
        else:
            letter = cell
            output.append(deck[READERS[(letter + history) % 27]])
        plaintext.append(letter)
        deck = deck[1:] + deck[:1]
        if t >= 3:
            for left, right in swaps[plaintext[t - 3]]:
                deck[left], deck[right] = deck[right], deck[left]
    return bytes(output)


def source_text():
    book = (ROOT / SOURCE).read_text(encoding="utf-8-sig")
    text = book.split("\nRUNE I.\n", 1)[1].split("\n*** END OF ", 1)[0]
    return re.sub(r"[^a-z]+", " ", text.lower()).strip()


def draw_plaintext(seed, source, starts, used):
    rng = random.Random(seed)
    plaintext = []
    window_starts = []
    for length in LENGTHS:
        for _ in range(10_000):
            start = rng.choice(starts)
            end = start + length
            if end <= len(source) and all(end <= lo or start >= hi for lo, hi in used):
                used.append((start, end))
                window_starts.append(start)
                plaintext.append([ABC.index(c) for c in source[start:end]])
                break
        else:
            raise RuntimeError(f"Source draw exhausted for {seed}")
    for lead, *siblings in FAMILIES:
        for sibling in siblings:
            plaintext[sibling][:12] = plaintext[lead][:12]
    return plaintext, window_starts


def shuffled_bodies(packet, seed, prefix=0):
    rng = random.Random(seed)
    null = []
    attempts = []
    for body in packet:
        tail = body[prefix:]
        for attempt in range(1, 1025):
            rng.shuffle(tail)
            candidate = body[:prefix] + tail
            if all(a != b for a, b in zip(candidate, candidate[1:])):
                assert Counter(body) == Counter(candidate)
                null.append(candidate)
                attempts.append(attempt)
                break
        else:
            raise RuntimeError(f"Shuffle exhausted for {seed}")
    return null, attempts


def make_primary(maps):
    source = source_text()
    starts = [0] + [match.end() for match in re.finditer(" ", source)]
    names = random.Random(329000).sample(range(len(maps)), 16)
    used = []
    swaps = swaps_t1(WORD)
    inputs = []
    answers = []
    for index, name in enumerate(names):
        seed = 329010 + index
        plaintext, windows = draw_plaintext(seed, source, starts, used)
        deck = initial_deck(WORD, maps[name])
        disturbed = index % 3
        origins = tuple(int(i // 3 == disturbed) for i in range(9))
        common = [list(literal(body, deck, 0, swaps)) for body in plaintext]
        split = [list(literal(body, deck, o, swaps)) for body, o in zip(plaintext, origins)]
        null, attempts = shuffled_bodies(split, 329110 + index)
        for packet in (common, split, null):
            assert all(a != b for body in packet for a, b in zip(body, body[1:]))
        for body in range(9):
            assert (common[body] != split[body]) == bool(origins[body])
        for kind, packet in (("common", common), ("split", split), ("null", null)):
            inputs.append({"id": f"{kind}_{index:02}", "ciphertext": packet})
        answers.append({"index": index, "name": name, "seed": seed, "windows": windows,
                        "null_attempts": attempts, "plaintext": plaintext,
                        "disturbed_family": disturbed, "split_origins": origins})
    return inputs, answers


def freeze_primary():
    for name, expected in PINNED.items():
        assert sha(ROOT / name) == expected, name
    maps, aliases, affine = naming_menu()
    menu_hash = write(RESULTS / "menu.json", {"aliases": aliases, "affine_ranks": affine})
    freeze_path = RESULTS / "primary_protocol.json"
    assert not freeze_path.exists(), "Primary already frozen"
    freeze = {
        "utc": now(), "section": "Test as fixed before running",
        "note_sha256_at_freeze": sha(ROOT / "notes/work/WORK_W329.md"),
        "inputs": PINNED, "word": WORD, "lengths": LENGTHS, "families": FAMILIES,
        "body_names": NAMES, "legacy_order": LEGACY_ORDER, "origins": [0, 1],
        "seeds": {"names": 329000, "primary_first": 329010, "null_first": 329110,
                  "reduced_first": 329200},
        "caps_process_cpu_seconds": {"common": CAP, "separate": CAP, "audit": CAP},
        "menu_count": len(maps), "menu_receipt_sha256": menu_hash,
        "source_scripts": script_pins("protocol.py", "search.cpp", "run.py", "audit.py"),
    }
    write(freeze_path, freeze)


def prepare_primary():
    assert (RESULTS / "primary_protocol.json").exists()
    assert not (GENERATED / "primary_inputs.json").exists()
    maps, _, _ = naming_menu()
    inputs, answers = make_primary(maps)
    input_hash = write(GENERATED / "primary_inputs.json", inputs)
    answer_hash = write(GENERATED / "primary_answers.json", answers)
    write(GENERATED / "primary_prepared.json", {"utc": now(), "inputs": input_hash,
                                               "answers": answer_hash})


if __name__ == "__main__":
    {"freeze": freeze_primary, "prepare": prepare_primary}[sys.argv[1]]()
