"""Screen W178's four fixed cribs without assigning uncribbed Eye positions."""

import hashlib
import importlib.util
import json
import random
import sys
from collections import Counter
from itertools import product
from pathlib import Path
from time import perf_counter

import independent


ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "scripts/work/W127"))
from prescript import BODY_LENGTHS, CSV_PATH, JSON_PATH, NAMES, csv_bodies, utc_now
from replay import physical_bodies


def load_suffix_sampler():
    path = ROOT / "scripts/work/W058/clause_pointer.py"
    spec = importlib.util.spec_from_file_location("w178_suffix_sampler", path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


SUFFIX_SAMPLER = load_suffix_sampler()
WORDS = (
    ("ΚΥΡ", "ΓΕΩΡΓΙΕ", "ΚΑΛΩΝΑ"),
    ("ΠΑΠΑΣ", "ΜΑΝΟΥΗΛ"),
    ("ΤΟΝ", "ΟΔΕΙΝΑ"),
    ("ΤΟ", "ΚΑΙ", "ΤΟ"),
)
FIELDS = tuple("".join(words) for words in WORDS)
GREEK = "ΑΒΓΔΕΖΗΘΙΚΛΜΝΞΟΠΡΣΤΥΦΧΨΩ"
NAME_STARTS = (2, 5, 9, 20, 24)
PLACEHOLDER_STARTS = (36, 48)
NAME_GAPS = range(4)
PLACEHOLDER_GAPS = range(5)
CAPS = (1, 3)
NULL_COUNT = 399
PAIR_COUNT = 14400
FIELD_NAMES = ("address", "issuer", "long", "short")
NOTE = ROOT / "notes/work/WORK_W178.md"
OUTPUT = ROOT / "results/work/W178/screen.json"


def field_coordinates(layout, fields=FIELDS):
    a, n, ng, b, p, pg = layout
    return ((a, n), (a, n + len(fields[0]) + ng),
            (b, p), (b, p + len(fields[2]) + pg))


def chart_for(letters, glyphs):
    """Return both directions of the unique observed partial chart, if legal."""
    decoder = {}
    encoder = {}
    for letter, glyph in zip(letters, glyphs):
        if glyph in decoder and decoder[glyph] != letter:
            return None
        decoder[glyph] = letter
        encoder.setdefault(letter, set()).add(glyph)
    return decoder, encoder


def chart_cap(chart):
    return max(map(len, chart[1].values())) if chart is not None else None


def local_pairs(bodies, fields, starts, gaps, field_index):
    placements = {}
    field_caps = ({}, {})
    for body_index, body in enumerate(bodies):
        for start, gap in product(starts, gaps):
            second = start + len(fields[0]) + gap
            left = body[start:start + len(fields[0])]
            right = body[second:second + len(fields[1])]
            assert tuple(map(len, (left, right))) == tuple(map(len, fields))
            for caps, offset, letters, glyphs in zip(field_caps, (start, second), fields, (left, right)):
                key = body_index, offset
                if key not in caps:
                    caps[key] = chart_cap(chart_for(letters, glyphs))
            chart = chart_for("".join(fields), left + right)
            placements[body_index, start, gap] = (chart_cap(chart), chart, (left, right))
    return placements, {
        label: {str(cap): sum(required is not None and required <= cap for required in caps.values())
                for cap in CAPS} | {"total": len(caps)}
        for label, caps in zip(FIELD_NAMES[field_index:field_index + 2], field_caps)
    }


def forecast(head, literal, held):
    predictions = []
    for letters, glyphs in zip(literal, held):
        seen = set()
        for letter, glyph in zip(letters, glyphs):
            if glyph in head:
                if head[glyph] != letter:
                    return None
                seen.add(glyph)
        predictions.append(seen)
    return predictions


def merged_cap(head, tail):
    forward_a, forward_b = head[1], tail[1]
    return max(len(forward_a.get(letter, set()) | forward_b.get(letter, set()))
               for letter in forward_a.keys() | forward_b.keys())


def scan(bodies, fields=FIELDS):
    names, early = local_pairs(bodies, fields[:2], NAME_STARTS, NAME_GAPS, 0)
    placeholders, late = local_pairs(bodies, fields[2:], PLACEHOLDER_STARTS, PLACEHOLDER_GAPS, 2)
    summaries = {
        str(cap): {
            "names": sum(c is not None and c <= cap for c, _, _ in names.values()),
            "placeholders": sum(c is not None and c <= cap for c, _, _ in placeholders.values()),
            "both_local": 0, "locked_agrees": 0, "forecast_floor": 0,
            "exact": 0, "qualified": 0, "score": 0,
        }
        for cap in CAPS
    }
    exact = {}
    for key_a, (cap_a, chart_a, _) in names.items():
        if cap_a is None or cap_a > 3:
            continue
        for key_b, (cap_b, chart_b, glyphs_b) in placeholders.items():
            if key_a[0] == key_b[0] or cap_b is None or cap_b > 3:
                continue
            local = [summaries[str(cap)] for cap in CAPS if max(cap_a, cap_b) <= cap]
            for summary in local:
                summary["both_local"] += 1
            predicted = forecast(chart_a[0], fields[2:], glyphs_b)
            if predicted is None:
                continue
            long, short = predicted
            combined = len(long | short)
            floor = bool(long and short and combined >= 4)
            for summary in local:
                summary["locked_agrees"] += 1
                summary["forecast_floor"] += floor
            required = merged_cap(chart_a, chart_b)
            if required > 3:
                continue
            exact[key_a + key_b] = (required, len(long), len(short), combined)
            for cap in CAPS:
                if required > cap:
                    continue
                summary = summaries[str(cap)]
                summary["exact"] += 1
                summary["qualified"] += floor
                if floor:
                    summary["score"] = max(summary["score"], combined)
    return early | late, summaries, exact


def score(result):
    return max(summary["score"] for summary in result[1].values())


def shuffled_words(draw):
    rng = random.Random(178040000 + draw)
    result = []
    for field in WORDS:
        shuffled = []
        for word in field:
            letters = list(word)
            rng.shuffle(letters)
            assert Counter(letters) == Counter(word)
            shuffled.extend(letters)
        result.append("".join(shuffled))
    return tuple(result)


def draw_chart(rng, width):
    pool = rng.sample(range(83), width * len(GREEK))
    return {letter: tuple(pool[i * width:(i + 1) * width])
            for i, letter in enumerate(GREEK)}


def make_plant(case):
    rng = random.Random(178010000 + case)
    a, b = rng.sample(range(len(NAMES)), 2)
    layout = (a, rng.choice(NAME_STARTS), rng.choice(NAME_GAPS),
              b, rng.choice(PLACEHOLDER_STARTS), rng.choice(PLACEHOLDER_GAPS))
    width = 1 if case < 8 else 3
    fixed = [{} for _ in NAMES]
    seen = (Counter(), Counter())
    head_letters = set("".join(FIELDS[:2]))
    for field_index, ((body, start), letters) in enumerate(zip(field_coordinates(layout), FIELDS)):
        for position, letter in enumerate(letters, start):
            part = field_index // 2
            slot = 0 if part == 1 and letter in head_letters else seen[part][letter] % width
            fixed[body][position] = letter, slot
            seen[part][letter] += 1
    shared = draw_chart(random.Random(178020000 + case), width)
    split = draw_chart(random.Random(178030000 + case), width)
    positive, control = [], []
    for body, length in enumerate(BODY_LENGTHS):
        text_and_slots = []
        previous = None
        for position in range(length):
            if position in fixed[body]:
                letter, slot = fixed[body][position]
            else:
                following, _ = fixed[body].get(position + 1, (None, 0))
                letter = rng.choice([c for c in GREEK if c not in (previous, following)])
                slot = 0
            assert letter != previous
            text_and_slots.append((letter, slot))
            previous = letter
        split_chart = split if body == b else shared
        positive.append(tuple(shared[c][j] for c, j in text_and_slots))
        control.append(tuple(split_chart[c][j] for c, j in text_and_slots))
    return layout, width, tuple(positive), tuple(control), shared, split


def checked(bodies, fields=FIELDS):
    result = scan(bodies, fields)
    replay = independent.layout_census(bodies, fields)
    assert replay == result
    return result


def witness_details(bodies, result):
    return [{"layout": layout, "fields": independent.literal_replay(
                bodies, FIELDS, layout, counts[0]), "forecast": counts[1:]}
            for layout, counts in sorted(result[2].items())]


def run_plants():
    records = []
    for case in range(16):
        layout, width, positive, split, shared_chart, split_chart = make_plant(case)
        planted_result, split_result = checked(positive), checked(split)
        expected = planted_result[2].get(layout)
        coverage = expected is not None and min(expected[1:3]) >= 1 and expected[3] >= 4
        replay = independent.literal_replay(positive, FIELDS, layout, width)
        local = independent.literal_replay(split, FIELDS, layout, width, split=True)
        for crop_i, (given, altered) in enumerate(zip(replay, local)):
            known = split_chart if crop_i >= 2 else shared_chart
            assert all(g in shared_chart[c] for c, g in zip(given["letters"], given["glyphs"]))
            assert all(g in known[c] for c, g in zip(altered["letters"], altered["glyphs"]))
        assert all(SUFFIX_SAMPLER.no_doubles(row) for row in positive + split)
        records.append({
            "case": case, "cap": width, "layout": layout, "planted": expected,
            "passes": bool(coverage and expected[0] == width),
            "scores": [score(planted_result), score(split_result)],
            "split_designated_fit": split_result[2].get(layout),
            "plant_stages": planted_result[1], "split_stages": split_result[1],
            "replayed_plant_fields": replay, "replayed_split_fields": local,
        })
    return records


def run_nulls(bodies, observed_score):
    source, cipher = [], []
    for draw in range(NULL_COUNT):
        reorders = shuffled_words(draw)
        shuffled, attempts = SUFFIX_SAMPLER.shuffled_packet(
            tuple(map(bytes, bodies)), random.Random(178050000 + draw)
        )
        for packet, fields, rows, details in (
            (bodies, reorders, source, {"fields": reorders}),
            (shuffled, FIELDS, cipher, {"attempts": attempts}),
        ):
            result = scan(packet, fields)
            value = score(result)
            replayed = draw in (0, NULL_COUNT - 1) or value > 0
            if replayed:
                assert independent.layout_census(packet, fields) == result
            rows.append({"draw": draw, "score": value, "replayed": replayed,
                         "stages": result[1], **details})
    return {
        name: {"tail": [1 + sum(row["score"] >= observed_score for row in rows), NULL_COUNT + 1],
               "draws": rows}
        for name, rows in (("wordwise", source), ("conditional_suffix", cipher))
    }


def sha256(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    started, start_utc = perf_counter(), utc_now()
    frozen = NOTE.read_text(encoding="utf-8").split("## Test as fixed before running\n", 1)[1]
    frozen = frozen.split("\n## What was run\n", 1)[0].strip()
    assert independent.source_expansion() == FIELDS
    plants = run_plants()
    qualification = {
        "injective": sum(row["passes"] for row in plants[:8]),
        "cap_three": sum(row["passes"] for row in plants[8:]),
        "split_packets_qualified": sum(row["scores"][1] > 0 for row in plants),
    }
    qualified = (qualification["injective"] >= 7 and qualification["cap_three"] >= 7
                 and qualification["split_packets_qualified"] <= 2)
    bodies = csv_bodies(CSV_PATH)
    assert physical_bodies(JSON_PATH, NAMES) == bodies
    physical_count = independent.check_physical(CSV_PATH, JSON_PATH, NAMES, bodies)
    assert physical_count == sum(BODY_LENGTHS) + len(NAMES)
    eye = checked(bodies)
    eye_score = score(eye)
    nulls = run_nulls(bodies, eye_score)
    tails = [family["tail"][0] / family["tail"][1] for family in nulls.values()]
    verdict = "UNCLEAR"
    if qualified:
        if not eye[2]:
            verdict = "NOTHING"
        elif eye_score > 0 and max(tails) <= .05:
            verdict = "SIGNAL"
    elapsed = perf_counter() - started
    receipt = {
        "start_utc": start_utc, "end_utc": utc_now(), "elapsed_seconds": elapsed,
        "python": sys.version.split()[0], "verdict": verdict,
        "fixed_protocol_sha256": hashlib.sha256(frozen.encode()).hexdigest(),
        "input_sha256": {p.name: sha256(p) for p in (CSV_PATH, JSON_PATH)},
        "scripts_sha256": {p.name: sha256(p) for p in (
            Path(__file__), Path(independent.__file__), Path(SUFFIX_SAMPLER.__file__),
        )},
        "fields": FIELDS, "layouts_per_packet": PAIR_COUNT, "caps": CAPS,
        "positive_and_split": plants, "qualification": qualification,
        "eye": {"score": eye_score, "local_fields": eye[0], "stages": eye[1],
                "physical_triangles_replayed": physical_count,
                "witnesses": witness_details(bodies, eye)},
        "nulls": nulls,
    }
    OUTPUT.write_text(json.dumps(receipt, ensure_ascii=False, separators=(",", ":")) + "\n",
                      encoding="utf-8")
    print(json.dumps({key: receipt[key] for key in ("elapsed_seconds", "verdict", "qualification", "eye")},
                     ensure_ascii=False, indent=2))
    print({name: family["tail"] for name, family in nulls.items()})


if __name__ == "__main__":
    main()
