"""W241's fixed literal mixed-chart screen."""

import csv
import hashlib
import json
import random
import re
import sys
from collections import Counter
from itertools import combinations, product
from pathlib import Path
from statistics import fmean
from time import perf_counter

from replay import encode, replay_panel, substitution_rows, trace

SCRIPTS = Path(__file__).resolve().parents[2]
ROOT = SCRIPTS.parent
sys.path.insert(0, str(SCRIPTS))

from corpus import NAMES
from tier1_game_autokey_language_inspection import (
    CORPORA, LANGUAGES, codes_from_text, corpus_body, literal_oracle, score_codes, train,
)
from work.W060.solver import ALPHABET as BASE
from work.W009.celestial_beaufort import KEYS as W009_KEYS


ATLAS = ROOT / "notes/EYE_PASSAGE_CONTEXT_ATLAS_20261029.md"
CSV = ROOT / "data/derived/trigrams.csv"
GEOMETRY = ROOT / "data/derived/messages.json"
OUTPUT = ROOT / "results/work/W241/screen.json"
SHORT_NAMES = ("E1", "W1", "E2", "W2", "E3", "W3", "E4", "W4", "E5")
SEED = 20261203241
NULL_COUNT = 99
MAX_DRAWS = 1000
LETTERS = frozenset(BASE[:29])
PHRASES = W009_KEYS[:2]

PLANTS = (
    ("EN", (
        "AFTER THE FROST HAD MELTED, WE SAW A LINE OF SMALL FOOTPRINTS LEADING FROM THE HEDGE TO THE OLD WELL.",
        "THE CHILDREN FOLLOWED THE TRACKS AT FIRST, THEN STOPPED WHEN THEY HEARD THE FARMER CALL THEM HOME.",
    )),
    ("FI", (
        "KUN AAMULLA AVASIN IKKUNAN, PIHAN PERÄLLÄ OLI VIELÄ USVAA JA KATOLTA PUTOILI VETTÄ.",
        "METSÄTIEN VARRELLA NÄKYI TUOREITA JÄLKIÄ. PALASIMME NIITÄ PITKIN TAKAISIN KOTIIN.",
    )),
    ("EN", (
        "THE LIGHT IN THE LIBRARY STAYED ON UNTIL DAWN WHILE WE SORTED THE BOXES AND REPAIRED THE SHELVES.",
        "IN THE MORNING THE LIBRARIAN BROUGHT US COFFEE AND FOUND A PLACE FOR THE NEW BOOKS NEAR THE DOOR.",
    )),
    ("FI", (
        "KYLÄN KAUPPA MENI KIINNI JO KUUDELTA, JOTEN LEIVOIMME ILLALLISEKSI LEIPÄÄ JA KEITIMME PERUNOITA.",
        "NAAPURI TOI MEILLE PURKIN MUSTIKKAHILLOA. JÄTIMME HÄNELLE OSAN LEIVÄSTÄ SEURAAVAKSI AAMUKSI.",
    )),
    ("FI", (
        "KUN VANHA JUNASILTA SULJETTIIN, PYÖRÄILIMME JOEN TOISELLE PUOLELLE JA SÖIMME EVÄÄT SUUREN KOIVUN ALLA.",
        "PALUUMATKALLA SADE ALKOI, JA ODOTTELIMME PITKÄÄN LINJA-AUTOA. AURINKO TULI ESIIN VASTA KOTIPIHALLA.",
    )),
    ("EN", (
        "EARLY ONE MORNING WE CARRIED A BASKET OF WARM BREAD DOWN TO THE HARBOUR AND WAITED FOR OUR NEIGHBOUR.",
        "SHE ROWED OVER FROM THE ISLAND, GAVE US A BAG OF APPLES, AND STAYED TO HELP MEND THE TORN SAIL.",
    )),
    ("FI", (
        "SYYSILLAN PIMETESSÄ POLULLA OLI OHUT KERROS LUNTA. KANNESKELIMME KUIVIA OKSIA, JOTTA SAISIMME NUOTION.",
        "AAMUUN MENNESSÄ LUMI OLI SULANUT JA MÄEN ALLE OLI MUODOSTUNUT MATALA LAMMIKKO. KULJIMME SEN REUNAA.",
    )),
    ("EN", (
        "THE CARETAKER OPENED THE GARDEN GATE BEFORE BREAKFAST. WE BROUGHT A SPADE, TWO BUCKETS, AND DRY GLOVES.",
        "AFTER THE LAST BED WAS READY, SHE WATERED THE SEEDLINGS AND WE STACKED THE TOOLS INSIDE THE SHED.",
    )),
)


def digest(blob):
    return hashlib.sha256(blob).hexdigest()


def load_models():
    models, pins = [], {}
    for language in LANGUAGES:
        path, size, expected, _ = CORPORA[language]
        blob = (ROOT / path).read_bytes()
        assert len(blob) == size and digest(blob) == expected, path
        models.append(train(corpus_body(blob.decode("utf-8-sig"))))
        pins[path] = expected
    return models, pins


def setting_menu():
    hydraulic, ruby = (''.join(dict.fromkeys(head + BASE)) for head in ("HYDRAULIC", "CELESTIALRUBY"))
    assert len(BASE) == len(set(BASE)) == 83 and list(map(len, PHRASES)) == [18, 59]
    return [
        {
            "id": f"{len(key)}-{'RH' if swapped else 'HR'}-{'reverse' if reverse else 'forward'}",
            "key": key[::-1] if reverse else key,
            "input": ruby if swapped else hydraulic,
            "output": hydraulic if swapped else ruby,
        }
        for key, swapped, reverse in product(PHRASES, (False, True), (False, True))
    ]


def compile_setting(setting, glyphs):
    primary = setting["input"]
    wire = [glyphs[BASE.index(character)] for character in setting["output"]]
    inverse = {glyph: offset for offset, glyph in enumerate(wire)}
    key_ranks = tuple(primary.index(letter) for letter in setting["key"])
    return primary, inverse, key_ranks


def decode(body, compiled):
    primary, inverse, key_ranks = compiled
    return ''.join(
        primary[(inverse[glyph] - key_ranks[t % len(key_ranks)]) % 83]
        for t, glyph in enumerate(body)
    )


def grade(bodies, compiled, models):
    outputs = []
    for setting in compiled:
        decoded = [decode(body, setting) for body in bodies]
        rows = [score_codes(codes_from_text(body), models) for body in decoded]
        means = {language: fmean(row[0][j] for row in rows) for j, language in enumerate(LANGUAGES)}
        outputs.append({"means": means, "body_scores": [row[0] for row in rows],
                        "floor_slots": [row[1] for row in rows], "bodies": decoded})
    return outputs


def winner(outputs):
    return max(((i, language, row["means"][language])
                for i, row in enumerate(outputs) for language in LANGUAGES), key=lambda row: row[2])


def check_plants(menu, models):
    # 83 nonconsecutive base-5 values exercise literal wire ranks independently of the Eyes.
    glyphs = [x for x in range(125) if x % 3 != 1]
    assert len(glyphs) == 83
    compiled = [compile_setting(setting, glyphs) for setting in menu]
    plants = []
    for i, (setting, (language, plaintexts)) in enumerate(zip(menu, PLANTS)):
        key = setting["key"]
        assert min(map(len, plaintexts)) > len(key) and len(plaintexts[0]) % len(key)
        tableau = substitution_rows(setting["input"], setting["output"], BASE, glyphs)
        cells_checked = 0
        for phase in range(len(key)):
            char_to_glyph = tableau[key[phase]]
            wire_order = [char_to_glyph[ch] for ch in BASE]
            phase_compiled = (compiled[i][0], compiled[i][1], (compiled[i][2][phase],))
            assert decode(wire_order, phase_compiled) == BASE
            cells_checked += len(wire_order)
        ciphertext = [encode(body, key, tableau) for body in plaintexts]
        recoveries = grade(ciphertext, compiled, models)
        recovered = recoveries[i]["bodies"]
        assert tuple(recovered) == plaintexts
        assert [encode(body, key, tableau) for body in recovered] == ciphertext
        carried = key[len(plaintexts[0]) % len(key):] + key[:len(plaintexts[0]) % len(key)]
        assert encode(plaintexts[1], carried, tableau) != ciphertext[1]
        scores = [row["means"][language] for row in recoveries]
        plants.append({
            "id": setting["id"], "language": language, "bodies": recovered,
            "ciphertext": ciphertext, "exact_recovered_cells": sum(map(len, recovered)),
            "enumerated_phase_cells": cells_checked, "own_language_scores": scores,
            "own_language_rank": 1 + sum(score > scores[i] for score in scores),
        })
    assert len(plants) == len(menu) == 8
    return plants


def no_double(body):
    return all(a != b for a, b in zip(body, body[1:]))


def read_eyes():
    csv_rows = {name: [] for name in NAMES}
    with CSV.open(encoding="utf-8", newline="") as stream:
        for row in csv.DictReader(stream):
            records = csv_rows[row["message"]]
            assert int(row["index"]) == len(records)
            records.append((int(row["row_pair"]), row["type"], row["digits_base5"], int(row["value"])))
    geometry = json.loads(GEOMETRY.read_text(encoding="utf-8"))["messages"]
    physical = [geometry[name]["rows"] for name in NAMES]
    traced = [trace(rows) for rows in physical]
    assert all([cell[:4] for cell in cells] == csv_rows[name] for name, cells in zip(NAMES, traced))
    assert all([cell[3] for cell in cells] == geometry[name]["values"] for name, cells in zip(NAMES, traced))
    bodies = [[cell[3] for cell in csv_rows[name][1:]] for name in NAMES]
    glyphs = sorted({glyph for body in bodies for glyph in body})
    assert len(glyphs) == 83 and sum(map(len, bodies)) == 1027
    assert all(body[0] == 66 and no_double(body) for body in bodies)
    return bodies, glyphs, traced, physical


def shuffled_body(body, rng, prefix=1):
    interior = body[prefix:-1]
    for draws in range(1, MAX_DRAWS + 1):
        trial = interior.copy()
        rng.shuffle(trial)
        candidate = body[:prefix] + trial + body[-1:]
        if no_double(candidate):
            assert Counter(candidate) == Counter(body)
            return candidate, draws
    raise RuntimeError(f"No-double shuffle capped after {MAX_DRAWS} draws")


def read_atlas():
    pattern = r"^\| (P\d\d) \| (\w+) \[(\d+),(\d+)\) / (\w+) \[(\d+),(\d+)\) \|"
    windows = []
    for match in re.finditer(pattern, ATLAS.read_text(encoding="utf-8"), flags=re.M):
        name, left, start, end, right, start2, end2 = match.groups()
        length = int(end) - int(start)
        assert length == int(end2) - int(start2) > 0
        windows.append((name, SHORT_NAMES.index(left), int(start), SHORT_NAMES.index(right), int(start2), length))
    assert [row[0] for row in windows] == [f"P{i:02}" for i in range(1, 19)]
    return windows


def aligned_atlas(windows):
    return {
        name: [(a, x + d, b, y + d) for d in range(length)]
        for name, a, x, b, y, length in windows
    }


def prefix_length(left, right):
    return next((t for t, (a, b) in enumerate(zip(left, right)) if a != b), min(len(left), len(right)))


def atlas_comparison(bodies, plaintext, windows):
    aligned = aligned_atlas(windows)
    unique = set().union(*aligned.values())

    def equalities(coords):
        pairs = [(plaintext[a][x], plaintext[b][y]) for a, x, b, y in coords]
        return {
            "cells": len(coords), "equal_characters": sum(x == y for x, y in pairs),
            "equal_letters": sum(x == y and x in LETTERS for x, y in pairs),
        }

    windows_out = {}
    for name, coords in aligned.items():
        pairs = [(plaintext[a][x], plaintext[b][y]) for a, x, b, y in coords]
        originals = [(bodies[a][x], bodies[b][y]) for a, x, b, y in coords]
        joint_repeats = retained = matching_repeats = 0
        for i, j in combinations(range(len(pairs)), 2):
            if pairs[i] == pairs[j] and all(c in LETTERS for c in pairs[i]):
                joint_repeats += 1
                retained += originals[i] == originals[j]
                matching_repeats += pairs[i][0] == pairs[i][1]
        windows_out[name] = {
            **equalities(coords),
            "cipher_repeat_pairs": sum(a == b for a, b in combinations(originals, 2)),
            "joint_plaintext_letter_repeat_pairs": joint_repeats,
            "retained_cipher_repeat_pairs": retained,
            "matching_plaintext_letter_repeat_pairs": matching_repeats,
        }
    return {"unique": equalities(unique), "windows": windows_out}


def audit_scores(graded, models):
    return max(abs(literal_oracle(body, models[j]) - row["body_scores"][i][j])
               for row in graded for i, body in enumerate(row["bodies"]) for j in range(len(models)))


def as_json(path, obj):
    path.write_text(json.dumps(obj, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


def main():
    started = perf_counter()
    menu = setting_menu()
    models, pins = load_models()
    plants = check_plants(menu, models)
    atlas = read_atlas()
    bodies, glyphs, traced, physical = read_eyes()
    compiled = [compile_setting(setting, glyphs) for setting in menu]
    actual = grade(bodies, compiled, models)
    score_error = audit_scores(actual, models)
    assert score_error < 1e-12
    panel_pairs = list(combinations(range(len(bodies)), 2))
    prefixes = [prefix_length(bodies[a], bodies[b]) for a, b in panel_pairs]
    for setting, row in zip(menu, actual):
        tableau = substitution_rows(setting["input"], setting["output"], BASE, glyphs)
        row["physical_replay_body_cells"] = sum(
            replay_panel(plain, setting["key"], tableau, cells, eyes)
            for plain, cells, eyes in zip(row["bodies"], traced, physical)
        )
        assert [prefix_length(row["bodies"][a], row["bodies"][b]) for a, b in panel_pairs] == prefixes
        row["prefix24"] = [body[:24] for body in row["bodies"]]
        row["atlas"] = atlas_comparison(bodies, row["bodies"], atlas)

    rng = random.Random(SEED)
    nulls, best_null = [], None
    for packet in range(1, NULL_COUNT + 1):
        shuffled, draws = zip(*(shuffled_body(body, rng) for body in bodies))
        outputs = grade(shuffled, compiled, models)
        best = winner(outputs)
        nulls.append({"packet": packet, "draws": draws, "means": [row["means"] for row in outputs], "winner": best})
        if best_null is None or best[2] > best_null["winner"][2]:
            best_null = {"packet": packet, "winner": best, "bodies": outputs[best[0]]["bodies"]}
    eye_best = winner(actual)
    exceedances = sum(row["winner"][2] >= eye_best[2] for row in nulls)
    for path in (CSV, GEOMETRY, ATLAS, Path(__file__), Path(__file__).with_name("replay.py"),
                 SCRIPTS / "work/W060/solver.py", SCRIPTS / "work/W009/celestial_beaufort.py",
                 SCRIPTS / "tier1_game_autokey_language_inspection.py"):
        pins[str(path.resolve().relative_to(ROOT))] = digest(path.read_bytes())
    report = {
        "input_and_script_sha256": pins, "body_order": SHORT_NAMES, "body_lengths": list(map(len, bodies)),
        "base_alphabet": BASE, "sorted_glyphs": glyphs, "settings": menu,
        "models": {language: model["summary"] for language, model in zip(LANGUAGES, models)},
        "max_independent_score_error": score_error, "plants": plants,
        "prefix_equal_lengths": {f"{SHORT_NAMES[a]}/{SHORT_NAMES[b]}": length
                                 for (a, b), length in zip(panel_pairs, prefixes)},
        "atlas_windows": atlas, "eye": actual, "eye_winner": eye_best,
        "seed": SEED, "nulls": nulls, "best_null": best_null, "null_at_least_eye": exceedances,
        "inclusive_menu_rank": (1 + exceedances) / (1 + len(nulls)),
        "wall_seconds": perf_counter() - started,
    }
    as_json(OUTPUT, report)
    print(OUTPUT.relative_to(ROOT))


if __name__ == "__main__":
    main()
