"""Verify W200 from physical rows and direct equality-pair comparisons."""

import csv
import hashlib
import json
import re
import subprocess
import unicodedata
from collections import Counter
from itertools import product
from time import perf_counter

from scripts import corpus


ROOT = corpus.ROOT
RESULTS = ROOT / "results/work/W200"
ATLAS_ROWS = """
E1 52 77 E2 64 89
W1 61 86 E2 36 61
W1 28 56 E2 33 61
W1 59 86 E2 69 96
W1 31 56 E2 71 96
E3 62 90 E4 71 99
E3 62 90 W4 74 102
E3 62 90 E5 72 100
E4 67 101 W4 70 104
E4 81 107 W4 84 110
E4 56 89 E5 57 90
E4 67 97 E5 68 98
E4 70 98 E5 71 99
E4 71 99 E5 72 100
W4 67 100 E5 65 98
W4 73 101 E5 71 99
W4 74 102 E5 72 100
W4 33 66 E5 32 65
"""


def atlas_rows():
    rows = {}
    for i, line in enumerate(ATLAS_ROWS.strip().split("\n"), 1):
        a, b, c, d, e, f = line.split()
        rows[f"P{i:02}"] = [[a, int(b), int(c)], [d, int(e), int(f)]]
    return rows


def clock_time():
    return subprocess.check_output(["date", "-u", "+%Y-%m-%dT%H:%M:%SZ"], text=True).strip()


def normalize(line):
    return re.sub("[^A-ZÅÄÖ]", "", unicodedata.normalize("NFC", line.upper()))


def quotes(bundle):
    before, jaw, after = bundle
    return {
        "before_jaw": (before + jaw, len(before)),
        "jaw_after": (jaw + after, len(jaw)),
        "jaw": (jaw, len(jaw) - 6),
    }


def verify_inputs(receipt, passages):
    for path, digest in receipt["inputs_sha256"].items():
        expected_paths = {
            "data/reference_texts/kalevala_finnish_pg7000.txt",
            "notes/EYE_PASSAGE_CONTEXT_ATLAS_20261029.md",
            "data/derived/trigrams.csv",
        }
        if path not in expected_paths:
            raise ValueError(f"Undeclared input in receipt: {path}")
        if hashlib.sha256((ROOT / path).read_bytes()).hexdigest() != digest:
            raise ValueError(f"Input digest mismatch: {path}")
    edition = (ROOT / "data/reference_texts/kalevala_finnish_pg7000.txt").read_bytes()
    lines = edition.decode("utf-8-sig").split("\n")
    printed = [line.strip() for line in lines[18643:18646]]
    if printed != receipt["printed"] or list(map(normalize, printed)) != receipt["normalized"]:
        raise ValueError("Pinned physical source lines differ")
    nearest_heading = max(index for index, line in enumerate(lines[:18643], 1)
                          if re.fullmatch(r"    \S(?:.*\S)? runo", line.rstrip("\r")))
    if nearest_heading != 18407 or lines[nearest_heading - 1].strip() != "Neljäskymmenes runo":
        raise ValueError("Pinned physical source is not in runo XL")
    if passages != receipt["passages"]:
        raise ValueError("Independent atlas transcription disagrees")


def physical_rows():
    raw_messages = corpus.load()
    reconstructed = {long: corpus.triangles(raw_messages[long]["rows"]) for long in corpus.NAMES}
    expected_cells = {
        (name, cell["index"]): cell
        for name, cells in reconstructed.items() for cell in cells
    }
    with (ROOT / "data/derived/trigrams.csv").open(newline="", encoding="utf-8") as handle:
        for row in csv.DictReader(handle):
            name, index = row["message"], int(row["index"])
            cell = expected_cells.pop((name, index))
            label = "".join(str(value) for value in cell["digits"])
            if (label != row["digits_base5"] or int(label, 5) != int(row["value"])
                    or cell["type"] != row["type"] or cell["row_pair"] != int(row["row_pair"])):
                raise ValueError(f"Derived CSV differs from physical rows at {name}[{index}]")
    if expected_cells:
        raise ValueError("CSV omits physical trigrams")
    bodies = {}
    for long, cells in reconstructed.items():
        name = long[0].upper() + long[-1]
        for cell, old_value in zip(cells, raw_messages[long]["values"]):
            if cell["value"] != old_value:
                raise ValueError("Stored JSON value disagrees with reconstruction")
        if len(cells) != len(raw_messages[long]["values"]):
            raise ValueError("Stored JSON value count disagrees with reconstruction")
        bodies[name] = cells[1:]
    return bodies


def window_menu(tract_menu, passages, body_rows):
    windows = {}
    for name, (text, _) in tract_menu.items():
        windows[name] = {}
        for passage, legs in passages.items():
            halves = []
            for panel, start, stop in legs:
                leg = []
                body = body_rows[panel]
                bound = stop if name == "jaw" else len(body)
                for off in range(4):
                    begin = start + off
                    end = begin + len(text)
                    leg.append((panel, begin, body[begin:end]) if end <= bound else None)
                halves.append(leg)
            windows[name][passage] = halves
    return windows


def ranks_at(window, rate):
    _, begin, cells = window
    return [(int("".join(map(str, cell["digits"])), 5) - rate * body_index) % 83
            for body_index, cell in enumerate(cells, begin)]


def direct_grade(text, train, ranks):
    """Use equality of every pair and invert only the known training chart."""
    for end, letter in enumerate(text):
        earlier = next((i for i in range(end)
                        if (text[i] == letter) != (ranks[i] == ranks[end])), None)
        if earlier is not None:
            break
    else:
        end, earlier = len(text), None
    if end < train:
        return [end, earlier, None]
    inverse = dict(zip(ranks[:train], text[:train]))
    if len(inverse) != len(set(text[:train])):
        raise ValueError("The training chart's inverse is not injective")
    predictions = sum(inverse.get(ranks[i]) == text[i] for i in range(len(text) - 6, len(text)))
    return [end, earlier, predictions]


def certificate(windows, tract_menu, receipt):
    physical_reads = 0
    rate_trials = 0
    body_wraps = 0
    per_leg = {}
    for name, passage_windows in windows.items():
        text, train = tract_menu[name]
        per_leg[name] = Counter()
        for passage, sides in passage_windows.items():
            actual = receipt["leg_scores"][name][passage]
            for side, offsets in enumerate(sides):
                for offset, window in enumerate(offsets):
                    expected = actual[side][offset]
                    if (expected is None) != (window is None):
                        raise ValueError(f"Eligibility differs for {name} {passage} {side} {offset}")
                    if window is None:
                        continue
                    per_leg[name]["eligible"] += 1
                    _, start, cells = window
                    if start < 83 < start + len(cells):
                        body_wraps += 1
                    physical_reads += len(cells)
                    stored_rate, stored_grade = expected[2]
                    fits = []
                    for rate in range(83):
                        assessment = direct_grade(text, train, ranks_at(window, rate))
                        if assessment[0] == len(text):
                            fits.append(rate)
                        if rate in (0, 1) and assessment != expected[rate]:
                            raise ValueError(f"Fixed-rate replay differs at {name} {passage} {side} {offset}")
                        if rate == stored_rate and stored_grade != assessment:
                            raise ValueError(f"Reduced-rate replay differs at {name} {passage} {side} {offset}")
                    if fits != ([stored_rate] if stored_grade[0] == len(text) else []):
                        raise ValueError("Exhaustive drift scan and reduction disagree")
                    rate_trials += 83
                    for key, assessment in (("stationary", expected[0]), ("unit_drift", expected[1]),
                                            ("any_rate", stored_grade)):
                        if assessment[0] >= train:
                            per_leg[name][key + "_train"] += 1
                        if assessment[0] == len(text):
                            per_leg[name][key + "_full"] += 1
    return {"eligible_leg_windows": per_leg, "physical_cell_window_visits": physical_reads,
            "exhaustive_rate_trials": rate_trials, "windows_crossing_83": body_wraps}


def same_at_pairs(ranks, equal_pairs, distinct_pairs):
    return (all(ranks[i] == ranks[j] for i, j in equal_pairs)
            and all(ranks[i] != ranks[j] for i, j in distinct_pairs))


def pairs_for(text):
    equal, distinct = [], []
    for right in range(len(text)):
        for left in range(right):
            expected = equal if text[left] == text[right] else distinct
            expected.append((left, right))
    return equal, distinct


def null_arithmetic_menu(windows):
    """Use relative positions to cache fixed frames and arithmetic rate candidates."""
    lookup = [{(rate * gap) % 83: rate for rate in range(83)} for gap in range(1, 44)]
    resource = {}
    for name, passage_windows in windows.items():
        resource[name] = {}
        for passage, sides in passage_windows.items():
            entries = []
            for offsets in sides:
                frames = []
                for window in offsets:
                    if window is None:
                        frames.append(None)
                        continue
                    raw = ranks_at(window, 0)
                    unit = [(symbol - i) % 83 for i, symbol in enumerate(raw)]
                    frames.append((raw, unit, lookup))
                entries.append(frames)
            resource[name][passage] = entries
    return resource


def compatible_modes(frames, constraints):
    if frames is None:
        return False, False, None
    raw, unit, lookup = frames
    same, distinct = constraints
    i, j = same[-1]
    rate_delta = (raw[j] - raw[i]) % 83
    rate = lookup[j - i - 1][rate_delta]
    at_zero = same_at_pairs(raw, same, distinct)
    at_one = same_at_pairs(unit, same, distinct)
    if rate == 0:
        compatible = at_zero
    elif rate == 1:
        compatible = at_one
    else:
        compatible = all(((raw[b] - raw[a]) - rate * (b - a)) % 83 == 0 for a, b in same)
        compatible = compatible and all(
            ((raw[b] - raw[a]) - rate * (b - a)) % 83 != 0 for a, b in distinct)
    return at_zero, at_one, rate if compatible else None


def null_counts(trial, menu):
    result = {}
    for name, (text, train) in quotes(trial).items():
        result[name] = counts = dict.fromkeys(("0", "1", "shared_rate", "independent_rates"), 0)
        if sum(letter in text[:train] for letter in text[-6:]) < 3:
            continue
        constraints = pairs_for(text)
        for sides in menu[name].values():
            left, right = [[compatible_modes(frames, constraints) for frames in leg] for leg in sides]
            for (zero_l, one_l, rate_l), (zero_r, one_r, rate_r) in product(left, right):
                counts["0"] += zero_l and zero_r
                counts["1"] += one_l and one_r
                both = rate_l is not None and rate_r is not None
                counts["shared_rate"] += both and rate_l == rate_r
                counts["independent_rates"] += both
    return result


def double_offsets(lines):
    text = "".join(lines)
    return {i for i in range(1, len(text)) if text[i] == text[i - 1]}


def any_hit(counts):
    return any(value for scores in counts.values() for value in scores.values())


def verify_nulls(receipt, windows):
    menu = null_arithmetic_menu(windows)
    original = receipt["normalized"]
    expected_histograms = list(map(Counter, original))
    expected_doubles = double_offsets(original)
    eye = null_counts(original, menu)
    expected_eye = {name: {arm: counts["qualified"] for arm, counts in item["all"].items()}
                    for name, item in receipt["summary"].items()}
    if eye != expected_eye or int(any_hit(eye)) != receipt["observed_binary_score"]:
        raise ValueError("Aggregate Eye score disagrees")
    results = {}
    for name, packet in receipt["nulls"].items():
        draws = packet["draws"]
        if len(draws) != 399:
            raise ValueError("Null count differs from the frozen count")
        hits = 0
        tail = 1
        for trial in draws:
            lines = trial["lines"]
            if list(map(Counter, lines)) != expected_histograms:
                raise ValueError("Trial line histogram differs")
            if name == "runs" and double_offsets(lines) != expected_doubles:
                raise ValueError("Trial adjacent-repeat positions differ")
            counts = null_counts(lines, menu)
            if counts != trial["qualified"]:
                raise ValueError("A null full-menu score disagrees")
            hit = any_hit(counts)
            hits += hit
            tail += hit >= any_hit(eye)
        if hits != packet["any_qualified"] or tail != packet["inclusive_tail_numerator"]:
            raise ValueError("Null tail or joint false-positive count differs")
        results[name] = {"draws": len(draws), "any_hit": hits, "tail_count_inclusive": tail}
    return results


def verify_plants(receipt, tract_menu):
    counts = Counter()
    for plant in receipt["plants"]:
        source, train = tract_menu[plant["tract"]]
        steps = plant["rates"]
        for leg, start, rate in zip(range(2), plant["starts"], steps):
            chart = plant["charted"][leg]
            encoded = plant["raw"][leg]
            inverse = {v: k for k, v in chart.items()}
            if len(inverse) != len(chart):
                raise ValueError("A control chart is not injective")
            ranks = [(raw - (start + i) * rate) % 83 for i, raw in enumerate(encoded)]
            back = "".join(inverse[rank] for rank in ranks)
            if back != source:
                raise ValueError("A supplied chart does not invert")
            for i, letter in enumerate(back):
                rerender = (chart[letter] + (start + i) * rate) % 83
                if rerender != encoded[i]:
                    raise ValueError("A supplied chart does not re-encrypt")
            allowed = [s for s in range(83) if direct_grade(
                source, train, [(raw - (start + i) * s) % 83 for i, raw in enumerate(encoded)]
            )[0] == len(source)]
            if allowed != [rate]:
                raise ValueError("Independent supplied-rate check disagrees")
            if leg == 1:
                continue
            for which in ("holdout_mutation", "collision_mutation"):
                offset, raw_alternative = plant[which]
                patched = list(ranks)
                patched[offset] = (raw_alternative - (start + offset) * rate) % 83
                if direct_grade(source, train, patched)[0] != offset:
                    raise ValueError("Control mutation did not first fail at the intended offset")
                counts[which] += 1
        counts["matched_equal_rates" if steps[0] == steps[1] else "matched_unequal_rates"] += 1
    return counts


def main():
    start, clock = clock_time(), perf_counter()
    receipt = json.loads((RESULTS / "SCREEN.json").read_text(encoding="utf-8"))
    passages = atlas_rows()
    verify_inputs(receipt, passages)
    tracts = quotes(receipt["normalized"])
    eyes = physical_rows()
    if {key: len(rows) for key, rows in eyes.items()} != receipt["body_lengths"]:
        raise ValueError("Body lengths differ")
    adjacent_equal = sum(
        a["digits"] == b["digits"] for cells in eyes.values() for a, b in zip(cells, cells[1:]))
    if adjacent_equal != receipt["stationary_containment"]["adjacent_equal_cells"]:
        raise ValueError("Adjacent physical double count disagrees")
    geometry = max(stop - start for legs in passages.values() for _, start, stop in legs)
    if geometry != receipt["stationary_containment"]["max_atlas_length"]:
        raise ValueError("Atlas length maximum differs")
    windows = window_menu(tracts, passages, eyes)
    result = {
        "started_utc": start, "physical_triples_checked": sum(map(len, eyes.values())) + len(eyes),
        "verified_plant_counts": verify_plants(receipt, tracts),
        "verified_witnesses": certificate(windows, tracts, receipt),
        "verified_nulls": verify_nulls(receipt, windows),
    }
    result["finished_utc"] = clock_time()
    result["seconds"] = perf_counter() - clock
    with (RESULTS / "REPLAY.json").open("x", encoding="utf-8") as output:
        json.dump(result, output, ensure_ascii=False, indent=2)
        output.write("\n")
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
