"""Screen two frozen Arabic cribs at W127's opening positions."""

import csv
import hashlib
import json
import random
import subprocess
import time
import unicodedata
from collections import Counter, defaultdict
from itertools import combinations, product
from pathlib import Path

import replay


ROOT = Path(__file__).resolve().parents[3]
CSV_PATH = ROOT / "data/derived/trigrams.csv"
JSON_PATH = ROOT / "data/derived/messages.json"
OUTPUT = ROOT / "results/work/W127/prescript.json"
NAMES = ("east1", "west1", "east2", "west2", "east3", "west3", "east4", "west4", "east5")
BODY_LENGTHS = (98, 102, 117, 101, 136, 123, 118, 119, 113)
STARTS = (0, 4, 8)
RESTARTS = (19, 23, 24)
MENU = tuple(product(STARTS, RESTARTS))
WRITTEN = ("السلام عليك", "أما بعد")
SALUTATION, TRANSITION = tuple(
    tuple(unicodedata.normalize("NFC", text).replace(" ", "")) for text in WRITTEN
)
ALPHABET = tuple(sorted("ابتثجحخدذرزسشصضطظعغفقكلمنهويأ"))


def utc_now():
    return subprocess.check_output(["date", "-u", "+%Y-%m-%dT%H:%M:%SZ"], text=True).strip()


def csv_bodies(path):
    rows = {name: [] for name in NAMES}
    with path.open(newline="", encoding="utf-8") as handle:
        for row in csv.DictReader(handle):
            values = rows[row["message"]]
            assert int(row["index"]) == len(values)
            values.append(int(row["value"]))
    bodies = tuple(tuple(rows[name][1:]) for name in NAMES)
    assert tuple(map(len, bodies)) == BODY_LENGTHS
    assert all(body[0] == 66 for body in bodies)
    return bodies


def extend(letters, glyphs, forward, reverse):
    """Return whether each additional equation preserves a partial bijection."""
    for letter, glyph in zip(letters, glyphs):
        if forward.get(letter, glyph) != glyph or reverse.get(glyph, letter) != letter:
            return False
        forward[letter] = glyph
        reverse[glyph] = letter
    return True


def score_groups(groups):
    return max((len({site[0] for site in group}) for group in groups), default=0)


def evaluate(bodies, salutation, transition):
    stages = {}
    found = defaultdict(list)
    for body_index, body in enumerate(bodies):
        for sal_start, trans_start in MENU:
            sal_end = sal_start + len(salutation)
            trans_end = trans_start + len(transition)
            assert sal_end <= trans_start and trans_end <= len(body)
            sal_cells = body[sal_start:sal_end]
            trans_cells = body[trans_start:trans_end]
            forward, reverse = {}, {}
            sal_ok = extend(salutation, sal_cells, forward, reverse)
            trans_ok = extend(transition, trans_cells, {}, {})
            correct = None
            joint = False
            site = (body_index, sal_start, trans_start)
            if sal_ok:
                predictions = [(forward[c], g) for c, g in zip(transition, trans_cells) if c in forward]
                correct = sum(expected == observed for expected, observed in predictions)
                if correct >= 2 and correct == len(predictions):
                    joint = extend(transition, trans_cells, forward, reverse)
            stages[site] = (sal_ok, trans_ok, correct, joint)
            if joint:
                assert tuple(forward[c] for c in salutation) == sal_cells
                assert tuple(forward[c] for c in transition) == trans_cells
                found[tuple(sorted(forward.items()))].append(site)
    groups = sorted(tuple(sites) for sites in found.values())
    return stages, groups, found


def checked_evaluate(bodies, salutation, transition, physical=None):
    stages, groups, charts = evaluate(bodies, salutation, transition)
    independent = bodies if physical is None else physical
    assert (stages, groups) == replay.evaluate(independent, salutation, transition, MENU)
    return stages, groups, charts


def make_plants(case):
    rng = random.Random(127010000 + case)
    sites = list(MENU)
    rng.shuffle(sites)
    sources = []
    for length, (sal_start, trans_start) in zip(BODY_LENGTHS, sites):
        body = [None] * length
        body[sal_start:sal_start + len(SALUTATION)] = SALUTATION
        body[trans_start:trans_start + len(TRANSITION)] = TRANSITION
        for index, value in enumerate(body):
            if value is not None:
                continue
            previous = body[index - 1] if index else None
            following = body[index + 1] if index + 1 < length else None
            body[index] = rng.choice([c for c in ALPHABET if c not in (previous, following)])
        assert all(left != right for left, right in zip(body, body[1:]))
        sources.append(body)
    rng_shared = random.Random(127020000 + case)
    rng_split = random.Random(127030000 + case)
    shared = dict(zip(ALPHABET, rng_shared.sample(range(83), len(ALPHABET))))
    split = [dict(zip(ALPHABET, rng_split.sample(range(83), len(ALPHABET)))) for _ in sites]
    return sites, sources, shared, split


def summarize(stages, groups, charts):
    return {
        "score_bodies": score_groups(groups),
        "salutation_only_starts": sorted({(b, s) for (b, s, _), v in stages.items() if v[0]}),
        "transition_only_starts": sorted({(b, t) for (b, _, t), v in stages.items() if v[1]}),
        "prediction_match_histogram_with_legal_salutation": dict(
            sorted(Counter(v[2] for v in stages.values() if v[0]).items())
        ),
        "local_fits": sum(v[3] for v in stages.values()),
        "charts": [
            {"bindings": dict(chart), "sites": sites}
            for chart, sites in sorted(charts.items())
        ],
        "distinct_offset_joint": any(
            a[0] != b[0] and a[2] != b[2] for group in groups for a, b in combinations(group, 2)
        ),
        "unequal_gap_joint": any(
            a[0] != b[0] and a[2] - a[1] != b[2] - b[1]
            for group in groups for a, b in combinations(group, 2)
        ),
        "distinct_offset_and_gap_joint": any(
            a[0] != b[0] and a[2] != b[2] and a[2] - a[1] != b[2] - b[1]
            for group in groups for a, b in combinations(group, 2)
        ),
    }


def run_controls():
    results = []
    for case in range(16):
        sites, sources, shared, split = make_plants(case)
        expected = tuple((index, *site) for index, site in enumerate(sites))
        shared_bodies = tuple(tuple(shared[c] for c in body) for body in sources)
        split_bodies = tuple(
            tuple(chart[c] for c in body) for chart, body in zip(split, sources)
        )
        shared_stages, shared_groups, shared_charts = checked_evaluate(
            shared_bodies, SALUTATION, TRANSITION
        )
        split_stages, split_groups, split_charts = checked_evaluate(
            split_bodies, SALUTATION, TRANSITION
        )
        expected_chart = tuple(sorted((c, shared[c]) for c in set(SALUTATION + TRANSITION)))
        qualified = set(expected) <= set(shared_charts.get(expected_chart, ()))
        assert all(split_stages[site][3] for site in expected)
        assert all(shared_stages[site][2] == split_stages[site][2] == 3 for site in expected)
        for (index, s, t) in expected:
            replay.check_known_fields(shared_bodies[index], shared, s, t)
            replay.check_known_fields(split_bodies[index], split[index], s, t)
        results.append({
            "case": case,
            "expected_sites": expected,
            "shared_qualified": qualified,
            "shared": summarize(shared_stages, shared_groups, shared_charts),
            "independent": summarize(split_stages, split_groups, split_charts),
        })
    return results


def eye_comparison():
    bodies = csv_bodies(CSV_PATH)
    physical = replay.physical_bodies(JSON_PATH, NAMES)
    assert bodies == physical
    stages, groups, charts = checked_evaluate(bodies, SALUTATION, TRANSITION, physical)
    observed = summarize(stages, groups, charts)
    reorders = []
    for replicate in range(399):
        rng = random.Random(127040000 + replicate)
        salutation = list(SALUTATION)
        transition = list(TRANSITION)
        rng.shuffle(salutation)
        rng.shuffle(transition)
        _, groups, _ = checked_evaluate(bodies, tuple(salutation), tuple(transition), physical)
        reorders.append(score_groups(groups))
    exceed = sum(score >= observed["score_bodies"] for score in reorders)
    return {
        "input_sha256": {
            str(path.relative_to(ROOT)): hashlib.sha256(path.read_bytes()).hexdigest()
            for path in (CSV_PATH, JSON_PATH)
        },
        "observed": observed,
        "literal_stages": [[*site, *status] for site, status in stages.items()],
        "salutation_conflicts": replay.salutation_conflicts(physical, STARTS),
        "reorder_scores": reorders,
        "tail": [1 + exceed, 400],
    }


def main():
    started = utc_now()
    start_clock = time.monotonic()
    assert len(set(ALPHABET)) == 29 and len(ALPHABET) == 29
    assert SALUTATION == replay.SALUTATION and TRANSITION == replay.TRANSITION
    controls = run_controls()
    controls_seconds = time.monotonic() - start_clock
    qualified = sum(row["shared_qualified"] for row in controls)
    false_joints = sum(row["independent"]["score_bodies"] >= 2 for row in controls)
    eye = eye_comparison() if qualified >= 12 else None
    output = {
        "started_utc": started,
        "finished_utc": utc_now(),
        "seconds": time.monotonic() - start_clock,
        "control_seconds": controls_seconds,
        "bodies": NAMES,
        "body_lengths": BODY_LENGTHS,
        "menu": MENU,
        "written": WRITTEN,
        "crib_code_points": [[f"U+{ord(c):04X}" for c in text] for text in (SALUTATION, TRANSITION)],
        "control_qualified": qualified,
        "independent_false_joints": false_joints,
        "controls": controls,
        "eye": eye,
    }
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    OUTPUT.write_text(json.dumps(output, ensure_ascii=False, separators=(",", ":")) + "\n",
                      encoding="utf-8")
    print(json.dumps({key: value for key, value in output.items() if key not in ("controls", "eye")}))
    if eye is not None:
        print(json.dumps({"observed": eye["observed"], "tail": eye["tail"],
                          "reorder_score_histogram": dict(sorted(Counter(eye["reorder_scores"]).items()))},
                         ensure_ascii=False))


if __name__ == "__main__":
    main()
