"""W009's six fixed reciprocal Beaufort settings and matched shuffle screen."""

import csv
import hashlib
import json
import random
import string
import sys
from collections import Counter
from pathlib import Path
from statistics import fmean
from time import perf_counter

SCRIPTS = Path(__file__).resolve().parents[2]
ROOT = SCRIPTS.parent
sys.path.insert(0, str(SCRIPTS))

from corpus import NAMES, triangles
from tier1_crib_beaufort import FAMILIES, decode, oracle
from tier1_game_autokey_language_inspection import (
    CORPORA, LANGUAGES, codes_from_text, corpus_body, score_codes, train,
)


CSV = ROOT / "data/derived/trigrams.csv"
GEOMETRY = ROOT / "data/derived/messages.json"
OUTPUT = ROOT / "results/work/W009/screen.json"
LEADING = string.ascii_uppercase + "ÅÄÖ "
ALPHABET = (LEADING + "".join(chr(n) for n in range(32, 127) if chr(n) not in LEADING))[:83]
RANK = {character: index for index, character in enumerate(ALPHABET)}
FAMILY = FAMILIES[0]
KEYS = (
    "ITISNEITHERWISENOR",
    "ITISNEITHERRELIGIOUSNORWISETOJUDGETHATOFWHICHYOUKNOWNOTHING",
    "CELESTIALRUBY",
)
MENU = KEYS + tuple(key[::-1] for key in KEYS)
KEY_RANKS = [[RANK[ch] for ch in key] for key in MENU]
SEED = 20261203009
NULL_COUNT = 99
MAX_DRAWS = 1000

PLANTS = (
    ("EN", (
        "WHEN THE RIVER ROSE AFTER SUNSET, WE MOVED THE BOAT UP THE BANK AND TIED IT TO A TREE. "
        "THE FOOTPATH WAS GONE BY MORNING.",
        "WE FOUND A DRY ROAD BEHIND THE STONE WALL AND FOLLOWED IT TO THE MILL. "
        "THE MILLER LENT US A LANTERN FOR THE WALK HOME.",
    )),
    ("FI", (
        "KUN SAAVUIMME LAITURILLE, JÄRVEN YLLÄ LEIJUI SUMUA. "
        "SIDOIMME VENEEN KIINNI JA JÄTIMME MÄRÄT TAKIT KUIVUMAAN TERASSILLE.",
        "ILLALLA TUULI TYYNTYI, JA KUULIMME RANNALTA VAIN AALTOJEN ÄÄNEN. "
        "HAIMME LAMPPUUN ÖLJYÄ JA SULJIMME OVEN ENNEN PIMEÄÄ.",
    )),
    ("EN", (
        "THE POST OFFICE WAS CLOSED, BUT A CLERK SAW US WAITING AND OPENED THE SIDE DOOR. "
        "SHE ASKED US TO LEAVE THE PARCEL ON HER DESK.",
        "WE LEFT THE PARCEL BESIDE THE WINDOW. WHEN WE CAME BACK THE NEXT DAY, "
        "THE CLERK TOLD US IT HAD ALREADY REACHED THE VILLAGE.",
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


def read_bodies():
    values = {name: [] for name in NAMES}
    with CSV.open(encoding="utf-8", newline="") as handle:
        for row in csv.DictReader(handle):
            panel = values[row["message"]]
            assert int(row["index"]) == len(panel)
            assert int(row["digits_base5"], 5) == int(row["value"])
            panel.append(int(row["value"]))
    geometry = json.loads(GEOMETRY.read_text(encoding="utf-8"))["messages"]
    physical = [[cell["value"] for cell in triangles(geometry[name]["rows"])] for name in NAMES]
    assert list(values.values()) == physical
    assert sum(map(len, physical)) == 1036
    bodies = [values[name][1:] for name in NAMES]
    assert all(body[0] == 66 and no_double(body) for body in bodies)
    chart = sorted({glyph for body in bodies for glyph in body})
    assert len(chart) == 83
    ranks = {glyph: rank for rank, glyph in enumerate(chart)}
    return [[ranks[glyph] for glyph in body] for body in bodies], chart, [row[1:] for row in physical]


def replay(plaintext, setting, chart):
    # Parse the emitted characters afresh and use the rolling queue for encryption.
    key = [ALPHABET.index(ch) for ch in MENU[setting]]
    plain = [ALPHABET.index(ch) for ch in plaintext]
    return [chart[rank] for rank in oracle(FAMILY, plain, key)]


def grade(bodies, models):
    outputs = []
    for key in KEY_RANKS:
        decoded = ["".join(ALPHABET[p] for p in decode(FAMILY, body, key)) for body in bodies]
        rows = [score_codes(codes_from_text(body), models) for body in decoded]
        means = {language: fmean(row[0][j] for row in rows) for j, language in enumerate(LANGUAGES)}
        outputs.append({"means": means, "body_scores": [row[0] for row in rows],
                        "floor_penalty_slots": [row[1] for row in rows], "bodies": decoded})
    return outputs


def winner(outputs):
    return max(((i, language, outputs[i]["means"][language])
                for i in range(len(MENU)) for language in LANGUAGES), key=lambda row: row[2])


def check_plants(models):
    assert oracle(FAMILY, [25, 0, 29], [8, 19]) == [66, 19, 62]
    assert decode(FAMILY, [66, 19, 62], [8, 19]) == [25, 0, 29]
    chart = list(range(83))
    plants = []
    for i, (language, plaintexts) in enumerate(PLANTS):
        period = len(MENU[i])
        assert min(map(len, plaintexts)) > period and len(plaintexts[0]) % period != 0
        ciphertexts = [replay(plain, i, chart) for plain in plaintexts]
        rows = grade(ciphertexts, models)
        recovered = rows[i]["bodies"]
        assert tuple(recovered) == plaintexts
        assert [replay(plain, i, chart) for plain in recovered] == ciphertexts
        scores = [row["means"][language] for row in rows]
        assert scores[i] > max(score for j, score in enumerate(scores) if j != i), scores
        plants.append({"setting": i, "language": language, "plaintexts": recovered,
                       "ciphertext_ranks": ciphertexts, "intended_language_scores": scores,
                       "exact_recovered_and_replayed_cells": sum(map(len, recovered))})
    return plants


def no_double(body):
    return all(a != b for a, b in zip(body, body[1:]))


def shuffle_body(body, rng):
    for tries in range(1, MAX_DRAWS + 1):
        proposal = body.copy()
        rng.shuffle(proposal)
        if no_double(proposal):
            assert len(proposal) == len(body) and Counter(proposal) == Counter(body)
            return proposal, tries
    raise RuntimeError(f"Shuffle cap reached after {MAX_DRAWS} draws")


def main():
    start = perf_counter()
    assert len(RANK) == 83 and len(set(MENU)) == 6
    models, pins = load_models()
    plants = check_plants(models)
    bodies, chart, physical = read_bodies()
    actual = grade(bodies, models)
    for setting, row in enumerate(actual):
        replayed = [replay(body, setting, chart) for body in row["bodies"]]
        assert replayed == physical
        row["replayed_cells"] = sum(map(len, replayed))
    eye_best = winner(actual)

    rng = random.Random(SEED)
    nulls, best_null = [], None
    for replicate in range(1, NULL_COUNT + 1):
        shuffled, draws = zip(*(shuffle_body(body, rng) for body in bodies))
        rows = grade(shuffled, models)
        best = winner(rows)
        nulls.append({"replicate": replicate, "draws_per_body": draws,
                      "setting_language_means": [row["means"] for row in rows], "winner": best})
        if best_null is None or best[2] > best_null["winner"][2]:
            best_null = {"replicate": replicate, "winner": best, "bodies": rows[best[0]]["bodies"]}
    exceedances = sum(row["winner"][2] >= eye_best[2] for row in nulls)
    for path in (CSV, GEOMETRY):
        pins[str(path.relative_to(ROOT))] = digest(path.read_bytes())
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    receipt = {"input_sha256": pins, "script_sha256": digest(Path(__file__).read_bytes()),
               "alphabet": ALPHABET, "glyph_chart": chart, "menu": MENU, "body_order": NAMES,
               "body_lengths": list(map(len, bodies)), "score_language_order": LANGUAGES,
               "models": {language: model["summary"] for language, model in zip(LANGUAGES, models)},
               "plants": plants, "eye_settings": actual, "eye_winner": eye_best,
               "seed": SEED, "nulls": nulls, "best_null": best_null, "null_at_least_eye": exceedances,
               "menu_tail_rank": (1 + exceedances) / (1 + len(nulls)),
               "compute_seconds": perf_counter() - start}
    OUTPUT.write_text(json.dumps(receipt, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(OUTPUT.relative_to(ROOT))


if __name__ == "__main__":
    main()
