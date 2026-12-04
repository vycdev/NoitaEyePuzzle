"""W239 literal Rune II crib screen. Run from any directory with python3 -B."""

import argparse
import csv
import hashlib
import itertools
import json
import random
import re
import time
import unicodedata
from collections import Counter
from dataclasses import dataclass
from pathlib import Path


ROOT = Path(__file__).resolve().parents[3]
SOURCE = ROOT / "data/reference_texts/kalevala_finnish_pg7000.txt"
CSV = ROOT / "data/derived/trigrams.csv"
JSON = ROOT / "data/derived/messages.json"
RESULTS = ROOT / "results/work/W239"
NAMES = ("east1", "west1", "east2", "west2", "east3", "west3", "east4", "west4", "east5")
QUOTES = ("uros silmänluontiansa", "syltä oli silmien välitse")
ROOT_WORD = (1, 2)
ROOT_TEXT = "SILM"
PRIMARY_MODES = ("exact", "within_word")


@dataclass(frozen=True)
class Panel:
    values: tuple
    starts: tuple


@dataclass(frozen=True)
class Quote:
    letters: str
    root: tuple
    word_lengths: tuple


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def write_json(name, data):
    path = RESULTS / name
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def literal_words():
    assert digest(SOURCE) == "23e57fdc123b738f49e31a68ceef2b74b77a83baa0359ffd820f682905283631"
    lines = SOURCE.read_text(encoding="utf-8").splitlines()
    second = next(i for i, line in enumerate(lines) if line.strip() == "Toinen runo")
    third = next(i for i, line in enumerate(lines) if line.strip() == "Kolmas runo")
    words = []
    locations = []
    for quote in QUOTES:
        match, = (i for i in range(second + 1, third) if lines[i].strip().rstrip(",") == quote)
        nfc = unicodedata.normalize("NFC", lines[match].upper())
        words.append(tuple(re.findall(r"[^\W\d_]+", nfc)))
        locations.append(match + 1)
    return tuple(words), tuple(locations)


def collapse(letters):
    return "".join(letter for letter, _ in itertools.groupby(letters))


def normalize(words, quote_type, mode):
    if mode == "within_word":
        words = tuple(collapse(word) for word in words)
    assert words[ROOT_WORD[quote_type]].startswith(ROOT_TEXT)
    flat = "".join(words)
    root_begin = sum(map(len, words[:ROOT_WORD[quote_type]]))
    if mode == "across_words":
        retained = []
        projected = []
        for letter in flat:
            if not retained or retained[-1] != letter:
                retained.append(letter)
            projected.append(len(retained) - 1)
        root = tuple(projected[i] for i in range(root_begin, root_begin + 4))
        flat = "".join(retained)
    else:
        root = tuple(range(root_begin, root_begin + 4))
    assert "".join(flat[i] for i in root) == ROOT_TEXT
    return Quote(flat, root, tuple(map(len, words)))


def variants(words, modes):
    """Deduplicate normalization aliases without dropping either declaration."""
    return {
        mode: tuple(normalize(word_list, i, mode) for i, word_list in enumerate(words))
        for mode in modes
    }


def load_csv():
    series = {name: [] for name in NAMES}
    with CSV.open(encoding="utf-8", newline="") as handle:
        for row in csv.DictReader(handle):
            value = int(row["value"])
            digits = row["digits_base5"]
            assert len(digits) == 3 and set(digits) <= set("01234") and int(digits, 5) == value
            name = row["message"]
            index = int(row["index"])
            assert index == len(series[name])
            series[name].append((int(row["row_pair"]), row["type"], digits, value))
    panels = []
    for name in NAMES:
        rows = series[name]
        assert rows[0][0] == 0
        starts = (0,) + tuple(
            raw_index - 1 for raw_index in range(2, len(rows))
            if rows[raw_index][0] != rows[raw_index - 1][0]
        )
        panels.append(Panel(tuple(row[3] for row in rows[1:]), starts))
    return tuple(panels), series


def adjacency(letters):
    return tuple(i for i in range(1, len(letters)) if letters[i - 1] == letters[i])


def control_signature(words):
    return tuple(
        (quote.word_lengths, adjacency(quote.letters), quote.root)
        for quotes in variants(words, PRIMARY_MODES).values() for quote in quotes
    )


def source_controls(words):
    rng = random.Random(239003)
    signature = control_signature(words)
    accepted = []
    for proposal in range(1, 100001):
        shuffled = []
        for quote_type, line in enumerate(words):
            shuffled_line = []
            for i, word in enumerate(line):
                prefix = ROOT_TEXT if i == ROOT_WORD[quote_type] else ""
                shuffled_line.append(prefix + "".join(rng.sample(word[len(prefix):], len(word) - len(prefix))))
            shuffled.append(tuple(shuffled_line))
        shuffled = tuple(shuffled)
        if control_signature(shuffled) == signature:
            accepted.append(shuffled)
            if len(accepted) == 399:
                return accepted, proposal
    raise RuntimeError(f"Source control proposal cap with {len(accepted)} accepted")


def sites(panels, length):
    return tuple(
        (panel_id, start) for panel_id, panel in enumerate(panels) for start in panel.starts
        if start + length <= len(panel.values)
    )


def window(panels, where, length):
    panel_id, start = where
    return panels[panel_id].values[start:start + length]


def bind(letters, glyphs, seed=None):
    forward, inverse = ({}, {}) if seed is None else tuple(mapping.copy() for mapping in seed)
    for letter, glyph in zip(letters, glyphs):
        if forward.get(letter, glyph) != glyph or inverse.get(glyph, letter) != letter:
            return None
        forward[letter] = glyph
        inverse[glyph] = letter
    return forward, inverse


def placement_menu(panels, quotes):
    return tuple(
        {where: window(panels, where, len(quote.letters)) for where in sites(panels, len(quote.letters))}
        for quote in quotes
    )


def forecast_indices(quotes):
    a, b = quotes
    return tuple(i for i, letter in enumerate(b.letters) if letter in a.letters)


def primary_scan(panels, quotes):
    a, b = quotes
    menu_a, menu_b = placement_menu(panels, quotes)
    matches_a = {
        site: chart for site, glyphs in menu_a.items() if (chart := bind(a.letters, glyphs)) is not None
    }
    matches_b = {
        site: chart for site, glyphs in menu_b.items() if (chart := bind(b.letters, glyphs)) is not None
    }
    forced = forecast_indices(quotes)
    assert len(forced) >= 6 and set(b.root) <= set(forced)
    pairs = []
    triples = []
    forecast_trials = Counter()
    for pos_a, chart in matches_a.items():
        predicted = tuple(chart[0][b.letters[i]] for i in forced)
        for pos_b, glyphs in menu_b.items():
            if pos_b[0] == pos_a[0]:
                continue
            observed = tuple(glyphs[i] for i in forced)
            forecast_trials[sum(want == got for want, got in zip(predicted, observed))] += 1
            if observed != predicted:
                continue
            combined = bind(b.letters, glyphs, chart)
            if combined is None:
                continue
            pairs.append((pos_a, pos_b))
            for third_type, solo in enumerate((matches_a, matches_b)):
                third = quotes[third_type]
                for pos_c in solo:
                    if pos_c[0] in (pos_a[0], pos_b[0]):
                        continue
                    trial = window(panels, pos_c, len(third.letters))
                    if bind(third.letters, trial, combined) is not None:
                        triples.append((pos_a, pos_b, third_type, pos_c))
    return {
        "menu": (tuple(menu_a), tuple(menu_b)),
        "solos": (tuple(matches_a), tuple(matches_b)),
        "forced": forced,
        "forecast_trials": dict(sorted(forecast_trials.items())),
        "pairs": tuple(pairs),
        "triples": tuple(triples),
    }


def score(scans):
    return sum(len(scan["triples"]) for scan in scans.values()), sum(len(scan["pairs"]) for scan in scans.values())


def plant_pair(panels, quotes, rng, third_type, starts=None, split_kind="root_swap"):
    lengths = tuple(len(quote.letters) for quote in quotes)
    designated = []
    used = set()
    for kind in (0, 1, third_type):
        options = [site for site in sites(panels, lengths[kind]) if site[0] not in used]
        if starts is not None:
            options = [site for site in options if site in starts]
        chosen = rng.choice(options)
        used.add(chosen[0])
        designated.append(chosen)
    alphabet = sorted(set(quotes[0].letters + quotes[1].letters))
    chart = dict(zip(alphabet, rng.sample(range(83), len(alphabet))))
    changed = chart.copy()
    if split_kind == "root_swap":
        l1, l2 = rng.sample(ROOT_TEXT, 2)
        changed[l1], changed[l2] = chart[l2], chart[l1]
    elif split_kind == "new_letter_swap":
        new = sorted(set(quotes[1].letters) - set(quotes[0].letters))
        name = rng.choice(new)
        clash = rng.choice(sorted(set(quotes[0].letters) - set(quotes[1].letters)))
        changed[name], changed[clash] = chart[clash], chart[name]
    else:
        raise ValueError(f"Unknown split {split_kind}")
    patches = {}
    for kind, (panel_id, start) in zip((0, 1, third_type), designated):
        letters = quotes[kind].letters
        shared = tuple(chart[letter] for letter in letters)
        split = tuple((changed if kind == 1 else chart)[letter] for letter in letters)
        patches[panel_id] = (start, shared, split)

    arms = ([], [])
    for panel_id, panel in enumerate(panels):
        start, shared, split = patches.get(panel_id, (-1, (), ()))
        stop = start + len(shared)
        digits = ([], [])
        for j in range(len(panel.values)):
            if start <= j < stop:
                digits[0].append(shared[j - start])
                digits[1].append(split[j - start])
                continue
            forbidden = {stream[-1] for stream in digits if stream}
            if j == start - 1:
                forbidden.update((shared[0], split[0]))
            common = rng.choice([glyph for glyph in range(83) if glyph not in forbidden])
            for stream in digits:
                stream.append(common)
        for arm, stream in zip(arms, digits):
            arm.append(Panel(tuple(stream), panel.starts))
    placement = (*designated[:2], third_type, designated[-1])
    return tuple(tuple(arm) for arm in arms), placement


def opens(path):
    return str(path.relative_to(ROOT))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("main", "across_words"))
    args = parser.parse_args()
    from replay import audit_plants, direct_scan, physical_replay, source_replay

    started = time.perf_counter()
    words, lines = literal_words()
    modes = PRIMARY_MODES if args.stage == "main" else ("across_words",)
    literal = variants(words, modes)
    distinct_literals = tuple(dict.fromkeys(literal.values()))
    source_replay(literal, lines)
    panels, csv_rows = load_csv()
    physical = physical_replay(panels, csv_rows)

    raw_controls, proposals = source_controls(words)
    draws = []
    for control in raw_controls:
        draws.append(tuple(dict.fromkeys(variants(control, modes).values())))
    rng = random.Random(239001 if args.stage == "main" else 239011)
    plants = audit_plants(panels, distinct_literals, rng, split_kind=(
        "root_swap" if args.stage == "main" else "new_letter_swap"
    ))

    def compare(panels, forms):
        all_scans = {}
        for quotes in forms:
            scan = primary_scan(panels, quotes)
            independently = direct_scan(panels, quotes)
            assert scan == independently
            all_scans[quotes] = scan
        return all_scans

    eye = compare(panels, distinct_literals)
    null_rows = []
    for i, forms in enumerate(draws):
        scans = compare(panels, forms)
        null_rows.append({
            "source": raw_controls[i],
            "score": score(scans),
            "solos": [tuple(map(len, result["solos"])) for result in scans.values()],
        })
    eye_score = score(eye)
    tail_num = 1 + sum(row["score"] >= eye_score for row in null_rows)
    report = {
        "stage": args.stage,
        "inputs": {opens(path): digest(path) for path in (SOURCE, CSV, JSON)},
        "source_lines": lines,
        "source_words": words,
        "modes": {mode: [vars(quote) for quote in quotes] for mode, quotes in literal.items()},
        "rows": {name: vars(record) | {"values": len(record.values)} for name, record in zip(NAMES, panels)},
        "physical_replay": physical,
        "plants": plants,
        "eye": list(eye.values()),
        "eye_score": eye_score,
        "upper_tail": (tail_num, 400),
        "null_proposals": proposals,
        "distinct_null_source_pairs": len(set(raw_controls)),
        "nulls": null_rows,
        "elapsed_seconds": time.perf_counter() - started,
    }
    write_json(f"{args.stage}.json", report)
    summary = {k: report[k] for k in ("stage", "physical_replay", "eye_score", "upper_tail", "elapsed_seconds")}
    summary["plant_counts"] = plants["counts"]
    summary["eligible"] = [tuple(map(len, scan["menu"])) for scan in eye.values()]
    summary["solos"] = [tuple(map(len, scan["solos"])) for scan in eye.values()]
    print(json.dumps(summary, ensure_ascii=False))


if __name__ == "__main__":
    main()
