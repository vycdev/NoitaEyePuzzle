"""Output lookup direction and stronger nulls, frozen after W241's base menu."""

import json
import random
from time import perf_counter

from replay import replay_panel, substitution_rows
from screen import (
    BASE, LETTERS, NULL_COUNT, OUTPUT, SEED, aligned_atlas, as_json, atlas_comparison, audit_scores,
    check_plants, compile_setting, decode, digest, grade, load_models, read_atlas, read_eyes,
    setting_menu, shuffled_body, winner,
)

DESTINATION = OUTPUT.with_name("lookup_and_nulls.json")
PREFIX_SEED = f"{SEED}:prefix24"
RELABEL_SEED = f"{SEED}:global-labels"


def transpose(setting):
    output = setting["output"]
    inverse = dict(zip(output, BASE))
    return {**setting, "id": setting["id"] + "-transpose",
            "output": ''.join(inverse[ch] for ch in BASE)}


def inverse_function_digest(compiled, glyphs, length):
    probe = [[glyph] * length for glyph in glyphs]
    return digest(''.join(decode(body, compiled) for body in probe).encode("utf-8"))


def count_aligned_letters(plaintext, coords):
    return sum(plaintext[a][x] == plaintext[b][y] and plaintext[a][x] in LETTERS
               for a, x, b, y in coords)


def run_null(kind, seed, bodies, glyphs, compiled, models, coords):
    rng = random.Random(seed)
    rows, best_null = [], None
    for packet in range(1, NULL_COUNT + 1):
        if kind == "prefix24":
            shuffled, draws = zip(*(shuffled_body(body, rng, prefix=24) for body in bodies))
            assert all(row[:24] == original[:24] and row[-1] == original[-1]
                       for row, original in zip(shuffled, bodies))
        else:
            order = glyphs.copy()
            rng.shuffle(order)
            relabel = dict(zip(glyphs, order))
            shuffled = [[relabel[glyph] for glyph in body] for body in bodies]
            draws = None
        decoded = grade(shuffled, compiled, models)
        best = winner(decoded)
        data = {"packet": packet, "draws": draws, "means": [row["means"] for row in decoded], "winner": best}
        if kind == "global-labels":
            data["atlas_equal_letters"] = [count_aligned_letters(row["bodies"], coords) for row in decoded]
        rows.append(data)
        if best_null is None or best[2] > best_null["winner"][2]:
            best_null = {"packet": packet, "winner": best, "bodies": decoded[best[0]]["bodies"]}
    return rows, best_null


def main():
    started = perf_counter()
    original = json.loads(OUTPUT.read_text(encoding="utf-8"))
    forward = setting_menu()
    transposed = [transpose(setting) for setting in forward]
    menu = forward + transposed
    models, _ = load_models()
    plants = check_plants(transposed, models)
    atlas = read_atlas()
    unique = set().union(*aligned_atlas(atlas).values())
    bodies, glyphs, traced, physical = read_eyes()
    for given, other in zip(forward, transposed):
        _, inverse, _ = compile_setting(other, glyphs)
        for offset, ch in enumerate(BASE):
            assert inverse[glyphs[given["output"].index(ch)]] == offset
    compiled = [compile_setting(setting, glyphs) for setting in menu]
    decoder_digests = [inverse_function_digest(setting, glyphs, max(map(len, bodies)))
                       for setting in compiled]
    assert len(set(decoder_digests)) == len(menu) == 16
    actual = grade(bodies, compiled, models)
    assert [row["bodies"] for row in actual[:8]] == [row["bodies"] for row in original["eye"]]
    score_error = audit_scores(actual, models)
    assert score_error < 1e-12
    for setting, row in zip(transposed, actual[8:]):
        tableau = substitution_rows(setting["input"], setting["output"], BASE, glyphs)
        row["physical_replay_body_cells"] = sum(
            replay_panel(plain, setting["key"], tableau, cells, eyes)
            for plain, cells, eyes in zip(row["bodies"], traced, physical)
        )
        row["atlas"] = atlas_comparison(bodies, row["bodies"], atlas)

    eye_best = winner(actual)
    eye_atlas = [count_aligned_letters(row["bodies"], unique) for row in actual]
    assert eye_atlas == [row["atlas"]["unique"]["equal_letters"] for row in original["eye"] + actual[8:]]
    report = {"settings": menu, "distinct_inverse_functions_sha256": decoder_digests, "plants": plants,
              "eye_transposed": actual[8:], "eye_winner": eye_best, "eye_atlas_equal_letters": eye_atlas,
              "max_independent_score_error": score_error, "nulls": {}}
    for kind, seed in (("prefix24", PREFIX_SEED), ("global-labels", RELABEL_SEED)):
        rows, best_null = run_null(kind, seed, bodies, glyphs, compiled, models, unique)
        exceedances = sum(row["winner"][2] >= eye_best[2] for row in rows)
        arm = {"seed": seed, "rows": rows, "best_null": best_null, "at_least_eye": exceedances,
               "inclusive_rank": (exceedances + 1) / (NULL_COUNT + 1)}
        if kind == "global-labels":
            atlas_exceedances = sum(max(row["atlas_equal_letters"]) >= max(eye_atlas) for row in rows)
            arm.update(atlas_at_least_eye=atlas_exceedances,
                       atlas_inclusive_rank=(atlas_exceedances + 1) / (NULL_COUNT + 1))
        report["nulls"][kind] = arm
    report.update(wall_seconds=perf_counter() - started)
    as_json(DESTINATION, report)
    print(DESTINATION)


if __name__ == "__main__":
    main()
