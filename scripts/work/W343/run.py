"""Run the frozen W343 screen, paired packets, and full-menu word shuffles."""

import argparse
from hashlib import sha256
import json
from pathlib import Path
from random import Random
from time import perf_counter

import replay
import screen


PLANT_SEED = 343226601
SHUFFLE_SEED = 343226602
SHUFFLES = 399
NOTE = screen.ROOT / "notes/work/WORK_W343.md"


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def write_receipt(filename, content):
    path = screen.RESULTS / filename
    payload = json.dumps(content, sort_keys=True, separators=(",", ":")) + "\n"
    assert len(payload.encode("utf-8")) < 1024 ** 2
    path.write_text(payload, encoding="utf-8")


def compare(direct, physical, spelling, alphabet, settings):
    compact = screen.normalize(spelling)
    result = screen.evaluate(direct, compact, alphabet, settings)
    other = replay.evaluate(physical, spelling, alphabet, settings)
    for setting in settings:
        replay.verify_placements(
            direct, physical, spelling, alphabet, setting, screen.normalize, screen.placement,
        )
        for field in result[setting.name]:
            value = result[setting.name][field]
            replayed = other[setting.name][field]
            assert value == replayed, (setting.name, field, value, replayed)
    return result


def filler(rng, alphabet, length, scored):
    glyphs = []
    for raw in range(length):
        if raw in scored:
            glyphs.append(scored[raw])
            continue
        previous = glyphs[-1] if glyphs else None
        following = scored.get(raw + 1)
        options = [glyph for glyph in alphabet if glyph != previous and glyph != following]
        glyphs.append(rng.choice(options))
    return glyphs


def transposed(chart, glyphs, fields, pivot, alphabet, step):
    used = set(chart.values())
    positions = [t for _, start, word in fields for t, letter in enumerate(word, start) if letter == pivot]
    assert len(positions) == 1
    t = positions[0]
    neighbors = (glyphs[t], glyphs[t + 2])
    spare = next(
        rank for rank in range(len(alphabet))
        if rank not in used and alphabet[(rank + step * t) % len(alphabet)] not in neighbors
    )
    altered = list(glyphs)
    altered[t + 1] = alphabet[(spare + step * t) % len(alphabet)]
    assert altered[t + 1] != glyphs[t + 1]
    return altered, {**chart, pivot: spare}


def make_plant(rng, template, setting, replicate, alphabet, coordinates, shapes):
    compact = screen.normalize(screen.LITERALS)
    letters = sorted(set("".join(compact) if setting.issuer else compact[1]))
    chart = dict(zip(letters, rng.sample(range(len(alphabet)), len(letters))))
    pivot = compact[1][0]
    direct_positive, direct_adverse, independent_positive, independent_adverse = [], [], [], []
    alterations = []
    emitted = 0

    for index, (panel, coords, shape) in enumerate(zip(template, coordinates, shapes)):
        fields = screen.spans(panel, setting, compact)
        assert fields is not None
        exposed = {
            t + 1: alphabet[(chart[letter] + setting.step * t) % len(alphabet)]
            for _, start, word in fields for t, letter in enumerate(word, start)
        }
        assert 1 not in exposed
        glyphs = filler(rng, alphabet, len(panel), {1: 66, **exposed})
        for j in range(1, len(glyphs)):
            if glyphs[j] == glyphs[j - 1]:
                assert j in exposed and j - 1 in exposed
        positive_chart = chart
        if replicate == 2 and index == 8:
            glyphs, positive_chart = transposed(chart, glyphs, fields, pivot, alphabet, setting.step)
        adverse_glyphs, adverse_chart = glyphs, positive_chart
        if index in (6, 7):
            adverse_glyphs, adverse_chart = transposed(chart, glyphs, fields, pivot, alphabet, setting.step)
        alterations.append({
            "positive": positive_chart[pivot] if positive_chart != chart else None,
            "adverse": adverse_chart[pivot] if adverse_chart != chart else None,
        })
        rotations = replay.rotation_views(alphabet, len(panel) - 1, setting.step)
        for actual, own_chart, primary, independent in (
            (glyphs, positive_chart, direct_positive, independent_positive),
            (adverse_glyphs, adverse_chart, direct_adverse, independent_adverse),
        ):
            rebuilt = replay.reconstitute(panel, actual, coords, shape)
            rows = replay.make_rows(rebuilt, index, setting, screen.LITERALS, rotations)
            assert rows and replay.first_difference(rows) is None
            assert all(row.glyph == rotations[row.cell][own_chart[row.letter]] for row in rows)
            assert all(row.rank == own_chart[row.letter] for row in rows)
            emitted += len(rows)
            independent.append(rebuilt)
            direct = tuple(old._replace(glyph=new) for old, new in zip(panel, actual))
            assert [(tri.row_pair, tri.glyph) for tri in direct] == [
                (tri.row_pair, tri.glyph) for tri in rebuilt
            ]
            primary.append(direct)

    positive = compare(direct_positive, independent_positive, screen.LITERALS, alphabet, screen.SETTINGS)
    adverse = compare(direct_adverse, independent_adverse, screen.LITERALS, alphabet, screen.SETTINGS)
    selected_positive, selected_adverse = positive[setting.name], adverse[setting.name]
    assert selected_positive["chart"] == selected_adverse["chart"] == tuple(sorted(chart.items()))
    assert all(row["fits"] for row in selected_positive["local"] + selected_adverse["local"])
    assert selected_positive["score"] == (2 if replicate == 2 else 3)
    assert selected_adverse["score"] == (0 if replicate == 2 else 1)
    return {
        "setting": setting.name,
        "replicate": replicate,
        "designated_positive": selected_positive["score"],
        "designated_adverse": selected_adverse["score"],
        "positive_scores": {name: result["score"] for name, result in positive.items()},
        "adverse_scores": {name: result["score"] for name, result in adverse.items()},
        "altered_pivot_ranks": alterations,
        "physically_reemitted_cells": emitted,
    }


def shuffle_word(rng, word):
    chars = list(word)
    rng.shuffle(chars)
    return "".join(chars)


def shuffles(packet, physical, alphabet, observed):
    rng = Random(SHUFFLE_SEED)
    values = []
    local_fits = []
    trained_settings = []
    for _ in range(SHUFFLES):
        shuffled = tuple(
            " ".join(shuffle_word(rng, word) for word in phrase.split(" "))
            for phrase in screen.LITERALS
        )
        result = compare(packet, physical, shuffled, alphabet, screen.SETTINGS)
        values.append(screen.score(result))
        local_fits.append(sum(r["fits"] for setting in result.values() for r in setting["local"]))
        trained_settings.append(sum(setting["chart"] is not None for setting in result.values()))
    return {
        "seed": SHUFFLE_SEED,
        "scores": values,
        "score_histogram": replay.hist(values),
        "local_fit_histogram": replay.hist(local_fits),
        "trained_setting_histogram": replay.hist(trained_settings),
        "inclusive_tail": [1 + sum(value >= observed for value in values), len(values) + 1],
    }


def with_coordinates(failure, coordinates):
    if not failure or failure == "geometry":
        return failure
    kind, anchor, row = failure
    points = []
    for value in (anchor, row):
        point = value._asdict()
        point["panel"] = screen.SHORT_NAMES[value.panel]
        point["raw_index"] = value.cell + 1
        point["physical_eyes"] = coordinates[value.panel][value.cell + 1]
        points.append(point)
    return {"kind": kind, "anchor": points[0], "failure": points[1]}


def eye_output(result, alphabet, packet, coordinates):
    report = {}
    local_fits, chart_count = 0, 0
    for setting in screen.SETTINGS:
        row = result[setting.name]
        named_cases = {}
        for index, name in enumerate(screen.SHORT_NAMES):
            trial = row["local"][index]
            fields = screen.spans(packet[index], setting, screen.normalize(screen.LITERALS))
            named_cases[name] = {
                "body_spans": [(field, start, start + len(word)) for field, start, word in fields or ()],
                "fits": trial["fits"],
                "first_conflict": with_coordinates(trial["conflict"], coordinates),
            }
            local_fits += trial["fits"]
        chart_count += row["chart"] is not None
        report[setting.name] = {
            "panels": named_cases,
            "training_prefix_conflicts": [with_coordinates(fail, coordinates) for fail in row["cumulative"]],
            "chart": row["chart"],
            "held": row["held"],
            "score": row["score"],
        }
    return {
        "score": screen.score(result),
        "local_fits": local_fits,
        "trained_settings": chart_count,
        "alphabet": alphabet,
        "settings": report,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--started-utc", required=True)
    args = parser.parse_args()
    clock = perf_counter()
    protocol = NOTE.read_text(encoding="utf-8").split("## Test as fixed before running\n", 1)[1]
    protocol = protocol.split("\n## What was run\n", 1)[0]
    assert "Fixed at " in protocol and "399" in protocol

    packet = screen.load_csv()
    physical, coordinates, shapes = replay.load_physical()
    assert packet == physical
    assert sum(map(len, packet)) == 1036
    assert all(panel[1].glyph == 66 for panel in packet)
    alphabet = tuple(sorted({tri.glyph for panel in packet for tri in panel[1:]}))
    assert len(alphabet) == screen.SIZE
    metadata = {
        "started_utc": args.started_utc,
        "protocol_sha256": sha256(protocol.encode("utf-8")).hexdigest(),
        "source_sha256": {
            path.name: digest(path)
            for path in (Path(__file__), Path(screen.__file__), Path(replay.__file__), screen.ROOT / "scripts/corpus.py")
        },
        "input_sha256": {name: digest(screen.DATA / name) for name in ("trigrams.csv", "messages.json")},
        "body_lengths": [len(panel) - 1 for panel in packet],
        "raw_trigrams_replayed": sum(map(len, packet)),
    }

    begin = perf_counter()
    rng = Random(PLANT_SEED)
    controls = [
        make_plant(rng, packet, setting, rep, alphabet, coordinates, shapes)
        for setting in screen.SETTINGS for rep in range(3)
    ]
    positive = sum(max(c["positive_scores"].values()) >= 2 for c in controls)
    adverse = sum(max(c["adverse_scores"].values()) >= 2 for c in controls)
    write_receipt("controls.json", {
        **metadata,
        "seed": PLANT_SEED,
        "positive_calls": positive,
        "adverse_calls": adverse,
        "control_pairs": controls,
        "elapsed_seconds": perf_counter() - begin,
    })

    begin = perf_counter()
    result = compare(packet, physical, screen.LITERALS, alphabet, screen.SETTINGS)
    output = eye_output(result, alphabet, packet, coordinates)
    write_receipt("main.json", {
        **metadata, **output, "elapsed_seconds": perf_counter() - begin,
        "controls_pass": positive >= 18 and adverse <= 2,
    })

    begin = perf_counter()
    null = shuffles(packet, physical, alphabet, output["score"])
    write_receipt("source_null.json", {**metadata, **null, "elapsed_seconds": perf_counter() - begin})
    print(json.dumps({
        "positive": positive, "adverse": adverse, "local_fits": output["local_fits"],
        "trained_settings": output["trained_settings"], "held_score": output["score"],
        "tail": null["inclusive_tail"], "elapsed_seconds": perf_counter() - clock,
    }))


if __name__ == "__main__":
    main()
