"""Fixed W387 literal Kantele trial and supplied-key controls."""

import csv
import hashlib
import json
import random
import sys
from collections import Counter
from itertools import groupby, permutations, product
from pathlib import Path
from time import perf_counter

import replay


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(HERE.parent / "W060"))
from solver import ALPHABET, LENGTHS


TUNES = {"portal": (0, 2, 3, 4), "bomb": (4, 1, 3, 1), "worm": (1, 3, 0, 3, 2)}
IDENTITY = tuple(range(5))
PANELS = ("E1", "W1", "E2", "W2", "E3", "W3", "E4", "W4", "E5")
CORPUS_NAMES = tuple(("east" if p[0] == "E" else "west") + p[1] for p in PANELS)
ORDINARY = frozenset(ALPHABET[:30])
SEED = 20261205387
PLANTS = (
    "THE LANTERN WAS STILL BURNING WHEN WE REACHED THE SHORE. WE LEFT IT IN THE WINDOW SO THAT THE BOAT COULD FIND ITS WAY HOME BEFORE THE STORM. ",
    "RANNALLA PALAVA LYHTY NÄKYI VIELÄ KAUKAA. KUN TUULI KÄÄNTYI, JÄTIMME SEN IKKUNAAN, JOTTA VENE LÖYTÄISI TURVALLISESTI TAKAISIN KOTIIN. ",
)


def fingerprint(value):
    return hashlib.sha256(json.dumps(value, ensure_ascii=False, separators=(",", ":")).encode()).hexdigest()


def write_json(path, value):
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def direct_walk(rank, delta, sign):
    steps = 0
    while True:
        high, tail = divmod(rank, 25)
        middle, low = divmod(tail, 5)
        rank = (25 * ((high + sign * delta[0]) % 5)
                + 5 * ((middle + sign * delta[1]) % 5)
                + (low + sign * delta[2]) % 5)
        steps += 1
        if rank < 83:
            return rank, steps
        assert steps < 5


def direct_schedule(setting):
    name, direction, remap = setting
    tune = tuple(remap[note] for note in TUNES[name])
    if direction == "reverse":
        tune = tune[::-1]
    return tuple(tuple(tune[(t + k) % len(tune)] for k in range(3)) for t in range(len(tune)))


def walk_tables(oracle):
    direct = {}
    counts = {}
    for delta in product(range(5), repeat=3):
        direct[delta] = {sign: [direct_walk(rank, delta, sign) for rank in range(83)]
                         for sign in (-1, 1)}
        assert direct[delta] == oracle[delta]
    for sign in (-1, 1):
        counts[sign] = dict(sorted(Counter(steps for table in direct.values()
                                          for _, steps in table[sign]).items()))
    assert direct_walk(75, (1, 0, 0), 1) == (0, 2)
    assert direct_walk(0, (1, 0, 0), -1) == (75, 2)
    assert direct_walk(0, (4, 4, 4), 1) == (62, 3)
    assert direct_walk(75, (0, 1, 4), 1) == (75, 5)
    return direct, counts


def apply(body, schedule, tables, sign):
    return [tables[schedule[t % len(schedule)]][sign][value] for t, value in enumerate(body)]


def glyphs(pairs):
    return [rank for rank, _ in pairs]


def menu():
    maps = [IDENTITY] + random.Random(SEED).sample(list(permutations(range(5)))[1:], 39)
    return [(tune, direction, remap) for remap in maps for tune in TUNES
            for direction in ("printed", "reverse")]


def qualify(settings, direct, oracle):
    data = []
    for setting in settings:
        schedule = direct_schedule(setting)
        assert list(schedule) == replay.schedule(*setting)
        skips = [0, 0]
        for j in range(12):
            for k, plant in enumerate(PLANTS):
                text = (plant[j:] + plant[:j]) * 2
                text = text[:120 + 5 * k + j]
                ranks = [ALPHABET.index(c) for c in text]
                enc = replay.translate(ranks, setting, oracle, 1)
                assert enc == apply(ranks, schedule, direct, 1)
                skipped = sum(steps > 1 for _, steps in enc)
                skips[k] += skipped
                cipher = glyphs(enc)
                dec = apply(cipher, schedule, direct, -1)
                assert dec == replay.translate(cipher, setting, oracle, -1)
                assert "".join(ALPHABET[r] for r in glyphs(dec)) == text
                assert [steps for _, steps in dec] == [steps for _, steps in enc]
        assert all(skips), (setting, skips)
        data.append(skips)
    return data


def read_eye():
    csv_path = ROOT / "data/derived/trigrams.csv"
    json_path = ROOT / "data/derived/messages.json"
    entries = {name: [] for name in CORPUS_NAMES}
    with csv_path.open(encoding="utf-8", newline="") as handle:
        for item in csv.DictReader(handle):
            rows = entries[item["message"]]
            assert int(item["index"]) == len(rows)
            assert int(item["digits_base5"], 5) == int(item["value"])
            rows.append(item)
    physical = replay.read_physical(json_path, CORPUS_NAMES)
    frames, bodies = [], []
    for name, (_, coords, digits, values) in zip(CORPUS_NAMES, physical):
        assert len(entries[name]) == len(coords)
        for row, triangle, digit, value in zip(entries[name], coords, digits, values):
            direction = "up" if triangle[0][0] % 2 == 0 else "down"
            assert (row["digits_base5"], int(row["value"]), row["type"], int(row["row_pair"])) == (
                digit, value, direction, triangle[0][0] // 2)
        frames.append(values[0])
        bodies.append(values[1:])
    assert tuple(map(len, bodies)) == LENGTHS and all(body[0] == 66 for body in bodies)
    chart = sorted({value for body in bodies for value in body})
    assert len(chart) == len(ALPHABET) == 83
    pins = {str(p.relative_to(ROOT)): hashlib.sha256(p.read_bytes()).hexdigest()
            for p in (csv_path, json_path)}
    return bodies, frames, chart, physical, pins


def score(text):
    count = sum(c in ORDINARY for c in text)
    longest = max((sum(1 for _ in run) for ordinary, run in groupby(text, ORDINARY.__contains__)
                   if ordinary), default=0)
    return [count, longest, text.count(" ")]


def decode(bodies, chart, frames, physical, setting, direct, oracle):
    schedule = direct_schedule(setting)
    plaintext = []
    wraps = []
    for body, frame, (rows, coords, _, _) in zip(bodies, frames, physical):
        cipher = [chart.index(v) for v in body]
        inverse = apply(cipher, schedule, direct, -1)
        assert inverse == replay.translate(cipher, setting, oracle, -1)
        recovered = glyphs(inverse)
        text = "".join(ALPHABET[rank] for rank in recovered)
        plain_ranks = list(map(ALPHABET.index, text))
        forward = replay.translate(plain_ranks, setting, oracle, 1)
        assert glyphs(forward) == cipher
        assert [steps for _, steps in forward] == [steps for _, steps in inverse]
        raw = [frame] + [chart[rank] for rank, _ in forward]
        assert raw == [frame] + body
        assert replay.pack(raw, coords, list(map(len, rows))) == rows
        plaintext.append(text)
        wraps.append(sum(steps > 1 for _, steps in inverse))
    return plaintext, wraps


def mutation(bodies, chart, frames, physical, settings, baseline, direct, oracle):
    counts = Counter(value for body in bodies for value in body)
    pos = next(i for i in range(24, len(bodies[0]) - 1) if counts[bodies[0][i]] > 1)
    left, before, right = bodies[0][pos - 1:pos + 2]
    after = next(v for v in chart if v not in (left, before, right))
    changed = [bodies[0][:], *bodies[1:]]
    changed[0][pos] = after
    assert sorted({v for body in changed for v in body}) == chart
    rows, coords, _, _ = physical[0]
    changed_rows = replay.pack([frames[0]] + changed[0], coords, list(map(len, rows)))
    new_physical = [(changed_rows, coords, None, None), *physical[1:]]
    outcomes = []
    for index, setting in enumerate(settings[:6]):
        output, _ = decode(changed, chart, frames, new_physical, setting, direct, oracle)
        diffs = [(panel, t, a, b) for panel, (old, new) in enumerate(zip(baseline[index], output))
                 for t, (a, b) in enumerate(zip(old, new)) if a != b]
        assert len(diffs) == 1 and diffs[0][:2] == (0, pos)
        outcomes.append({"before": diffs[0][2], "after": diffs[0][3],
                         "new_score": sum(score(body)[0] for body in output)})
    return {"body_cell": pos, "glyph_before_after": [before, after], "outcomes": outcomes}


def readout(path, chosen, outputs, records):
    pieces = []
    for index in chosen:
        name, direction, ranks = records[index]["setting"]
        pieces.append(f"=== {index} {name} {direction} {ranks} ===")
        pieces.extend(f"{name} |{output}|" for name, output in zip(PANELS, outputs[index]))
        pieces.append("")
    path.write_text("\n".join(pieces), encoding="utf-8")


def main():
    start = perf_counter()
    out = ROOT / "results/work/W387"
    oracle = replay.cycle_tables()
    direct, counts = walk_tables(oracle)
    settings = menu()
    plant_skips = qualify(settings, direct, oracle)
    preflight_seconds = perf_counter() - start
    bodies, frames, chart, physical, pins = read_eye()
    outputs = []
    records = []
    for index, setting in enumerate(settings):
        text, wraps = decode(bodies, chart, frames, physical, setting, direct, oracle)
        summaries = [score(body) for body in text]
        outputs.append(text)
        records.append({"setting": setting, "profiles": summaries, "skips": wraps,
                        "plant_skips": plant_skips[index], "output_sha256": fingerprint(text),
                        "ordinary": sum(s[0] for s in summaries), "longest": max(s[1] for s in summaries),
                        "schedule_sha256": fingerprint(direct_schedule(setting))})

    primary = max(range(6), key=lambda i: records[i]["ordinary"])
    control = max(range(6, len(settings)), key=lambda i: records[i]["ordinary"])
    assert len({r["output_sha256"] for r in records[:6]}) == 6
    changed = mutation(bodies, chart, frames, physical, settings, outputs, direct, oracle)
    changed["new_selected_primary"] = max(range(6), key=lambda i: changed["outcomes"][i]["new_score"])
    readout(out / "literal_readout.txt", range(6), outputs, records)
    readout(out / "control_readout.txt", [control], outputs, records)
    write_json(out / "primary.json", {
        "sha256": pins, "seed": SEED, "alphabet": ALPHABET,
        "frames": frames, "lengths": LENGTHS, "chart": chart,
        "all_step_counts_by_direction": counts, "settings": records,
        "distinct_schedules": len({r["schedule_sha256"] for r in records}),
        "distinct_output_packets": len({r["output_sha256"] for r in records}),
        "selected_primary": primary, "selected_control": control, "mutation": changed,
        "preflight_seconds": preflight_seconds, "wall_seconds": perf_counter() - start,
    })


if __name__ == "__main__":
    main()
