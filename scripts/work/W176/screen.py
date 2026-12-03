"""W176's fixed, three-fragment Kalevala crib screen."""

import csv
import hashlib
import itertools
import json
import random
import subprocess
import time
import unicodedata
from collections import Counter
from dataclasses import dataclass
from pathlib import Path

from scripts.homophonic_source_screen import equality_pairs


ROOT = Path(__file__).resolve().parents[3]
SOURCE = ROOT / "data/reference_texts/kalevala_finnish_pg7000.txt"
CSV = ROOT / "data/derived/trigrams.csv"
JSON = ROOT / "data/derived/messages.json"
NOTE = ROOT / "notes/work/WORK_W176.md"
RESULTS = ROOT / "results/work/W176"
GENERATED = ROOT / "generated/work_W176"
PANELS = ("east1", "west1", "east2", "west2", "east3", "west3", "east4", "west4", "east5")
SHORT = ("E1", "W1", "E2", "W2", "E3", "W3", "E4", "W4", "E5")
LENGTHS = (98, 102, 117, 101, 136, 123, 118, 119, 113)
ALPHABET = "ABCDEFGHIJKLMNOPQRSTUVWXYZÅÄÖ"
GLYPHS = tuple(range(83))
OFFSETS = (0, 2, 5, 9, 20, 24)
DISTANCES = tuple(range(5))
CAPS = (1, 3)
PAIRS = tuple(itertools.permutations(range(6, 9), 2))
FORKS = (
    (2, tuple(range(9))),
    (5, tuple(range(3, 9))),
    (9, (4, 6, 7, 8)),
    (20, (6, 7, 8)),
    (24, (0, 1, 2)),
)
PLANT_SEED, SOURCE_SEED, EYE_SEED = 1760016, 1760399, 1761399
NULL_COUNT = 399


@dataclass(frozen=True)
class Cribs:
    head: tuple
    named: tuple
    unnamed: tuple


def utc():
    return subprocess.check_output(["date", "-u", "+%Y-%m-%dT%H:%M:%SZ"], text=True).strip()


def firm_write(path, payload):
    with path.open("x", encoding="utf-8") as handle:
        json.dump(payload, handle, ensure_ascii=False, indent=2)
        handle.write("\n")


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def normalize(line):
    upper = unicodedata.normalize("NFC", unicodedata.normalize("NFC", line).upper())
    return "".join(letter for letter in upper if letter in ALPHABET)


def read_source():
    lines = SOURCE.read_text(encoding="utf-8-sig").splitlines()
    head = lines[20529:20531]
    named = lines[20539:20547]
    unnamed = lines[20547:20549]
    assert head[0].strip().startswith("Teki poikoa yheksän")
    assert named[0].strip().startswith("minkä pisti pistokseksi")
    assert unnamed[0].strip().startswith("Jäi yksi nimittämättä")
    raw = Cribs(tuple(line.strip() for line in head), tuple(line.strip() for line in named),
                tuple(line.strip() for line in unnamed))
    return raw, Cribs(tuple(map(normalize, raw.head)), tuple(map(normalize, raw.named)),
                      tuple(map(normalize, raw.unnamed)))


def read_csv():
    indexed = {panel: [] for panel in PANELS}
    with CSV.open(encoding="utf-8", newline="") as handle:
        for row in csv.DictReader(handle):
            indexed[row["message"]].append((int(row["index"]), int(row["value"])))
    raw = tuple(tuple(glyph for _, glyph in sorted(indexed[panel])) for panel in PANELS)
    for panel, body in zip(PANELS, raw):
        assert sorted(index for index, _ in indexed[panel]) == list(range(len(body)))
    return raw


def adjacent_repeats(values):
    return [i for i in range(1, len(values)) if values[i - 1] == values[i]]


def expected_prefix(i, j):
    return max(length for length, group in FORKS if i in group and j in group)


def prefixes(bodies):
    return {
        (i, j): next(
            (d for d, (a, b) in enumerate(zip(bodies[i], bodies[j])) if a != b),
            min(len(bodies[i]), len(bodies[j])),
        )
        for i, j in itertools.combinations(range(9), 2)
    }


def validate_geometry(bodies, require_83=True, no_double=True):
    assert tuple(map(len, bodies)) == LENGTHS
    if require_83:
        assert set(itertools.chain.from_iterable(bodies)) == set(GLYPHS)
    assert prefixes(bodies) == {pair: expected_prefix(*pair)
                                for pair in itertools.combinations(range(9), 2)}
    if no_double:
        assert not any(adjacent_repeats(body) for body in bodies)


def clips(cribs):
    return "".join(cribs.head), cribs.named, "".join(cribs.unnamed)


def bind(glyphs, letters):
    """The earlier Kalevala predicate supplies the repeated-glyph test."""
    assert len(glyphs) == len(letters)
    if any(letters[a] != letters[b] for a, b in equality_pairs(glyphs)):
        return None
    return dict(zip(glyphs, letters))


def within_cap(binding, cap):
    return binding is not None and max(Counter(binding.values()).values(), default=0) <= cap


def join(left, right, cap):
    overlap = left.keys() & right.keys()
    if any(left[glyph] != right[glyph] for glyph in overlap):
        return None
    combined = left.copy()
    combined.update(right)
    return (combined, len(overlap)) if within_cap(combined, cap) else None


def end_start(body, text, distance):
    return len(body) - len(text) - distance


def local_bindings(bodies, cribs):
    head, named, unnamed = clips(cribs)
    heads = {(i, start): bind(bodies[i][start:start + len(head)], head)
             for i in range(6) for start in OFFSETS}
    named_legs = {
        (i, n, distance): bind(bodies[i][start:start + len(line)], line)
        for i in range(6, 9) for n, line in enumerate(named) for distance in DISTANCES
        for start in (end_start(bodies[i], line, distance),)
    }
    unnamed_legs = {
        (i, distance): bind(bodies[i][start:start + len(unnamed)], unnamed)
        for i in range(6, 9) for distance in DISTANCES
        for start in (end_start(bodies[i], unnamed, distance),)
    }
    return heads, named_legs, unnamed_legs


def evaluate(bodies, cribs):
    legs = local_bindings(bodies, cribs)
    out = {}
    for cap in CAPS:
        heads, named, unnamed = ({key: binding for key, binding in role.items()
                                  if within_cap(binding, cap)} for role in legs)
        exact = []
        peak = [0, 0]
        anchored = [0, 0]
        for (train, start), head in heads.items():
            named_fit = {key: joint for key, leg in named.items()
                         for joint in [join(head, leg, cap)] if joint is not None}
            unnamed_fit = {key: joint for key, leg in unnamed.items()
                           for joint in [join(head, leg, cap)] if joint is not None}
            for role, fit in enumerate((named_fit, unnamed_fit)):
                peak[role] = max(peak[role], max((count for _, count in fit.values()), default=0))
                anchored[role] += len(fit)
            for (named_body, index, distance), (named_joint, named_score) in named_fit.items():
                for unnamed_body in range(6, 9):
                    if named_body == unnamed_body:
                        continue
                    unnamed_joint = unnamed_fit.get((unnamed_body, distance))
                    if unnamed_joint is None:
                        continue
                    unnamed_map, unnamed_score = unnamed_joint
                    if join(named_joint, unnamed_map, cap) is not None:
                        exact.append(((train, start, named_body, unnamed_body, index, distance),
                                      (named_score, unnamed_score)))
        out[cap] = {
            "local_counts": [len(heads), len(named), len(unnamed)],
            "anchored_counts": anchored,
            "role_maxima": peak,
            "exact": exact,
        }
    return out


def truth_layout(i):
    named, unnamed = PAIRS[(5 * i + 1) % len(PAIRS)]
    return ((i + 2) % 6, OFFSETS[i % len(OFFSETS)], named, unnamed, i % 8, i % 5)


def spans(bodies, cribs, layout):
    train, start, named_body, unnamed_body, index, distance = layout
    head, named, unnamed = clips(cribs)
    named = named[index]
    return (
        (train, start, head),
        (named_body, end_start(bodies[named_body], named, distance), named),
        (unnamed_body, end_start(bodies[unnamed_body], unnamed, distance), unnamed),
    )


def new_key(rng, cap):
    order = list(GLYPHS)
    rng.shuffle(order)
    short = set(rng.sample(list(ALPHABET), 4))
    aliases = {}
    cursor = 0
    for letter in ALPHABET:
        width = 1 if cap == 1 else 2 if letter in short else 3
        aliases[letter] = tuple(order[cursor:cursor + width])
        cursor += width
    assert cursor == (len(GLYPHS) if cap == 3 else len(ALPHABET))
    return aliases


def fork_groups(depth):
    groups = {}
    for i, length in enumerate(LENGTHS):
        if depth < length:
            group = tuple(j for j in range(9) if i == j or depth < expected_prefix(i, j))
            groups[group] = None
    return tuple(groups)


def plant_bodies(cribs, layout, aliases, rng, cap):
    slots = [dict() for _ in LENGTHS]
    bodies = [[] for _ in LENGTHS]
    geometry_only = [range(length) for length in LENGTHS]
    for body, start, letters in spans(geometry_only, cribs, layout):
        slots[body].update(enumerate(letters, start))
    inventory = tuple(sorted(itertools.chain.from_iterable(aliases.values())))

    def fixed(group, depth):
        letters = {slots[i][depth] for i in group if depth in slots[i]}
        assert len(letters) <= 1
        return next(iter(letters), None)

    parents = {i: tuple(range(9)) for i in range(9)}
    for depth in range(max(LENGTHS)):
        groups = sorted(fork_groups(depth), key=lambda group: fixed(group, depth) is None)
        used = {}
        for group in groups:
            representative = group[0]
            letter = fixed(group, depth)
            options = aliases[letter] if letter is not None else inventory
            blocked = used.setdefault(parents[representative], set()).copy()
            permitted_double = (
                cap == 1 and letter is not None
                and any(slots[i].get(depth - 1) == letter for i in group)
            )
            if depth and not permitted_double:
                blocked.add(bodies[representative][-1])
            if cap == 1 and letter is None:
                # Filler must not create an avoidable double at a fixed crib boundary.
                for i in group:
                    right = slots[i].get(depth + 1)
                    if right is not None:
                        blocked.update(aliases[right])
            glyph = rng.choice([candidate for candidate in options if candidate not in blocked])
            used[parents[representative]].add(glyph)
            for i in group:
                bodies[i].append(glyph)
                parents[i] = group
    return tuple(map(tuple, bodies))


def plant(cribs, case, rng, cap):
    layout = truth_layout(case)
    aliases = new_key(rng, cap)
    for attempt in range(1, 65):
        bodies = plant_bodies(cribs, layout, aliases, rng, cap)
        if cap == 1 or len(set(itertools.chain.from_iterable(bodies))) == 83:
            break
    else:
        raise RuntimeError(f"plant {case} exhausted full-inventory redraws")
    validate_geometry(bodies, require_83=cap == 3, no_double=cap == 3)
    key = {glyph: letter for letter, glyphs in aliases.items() for glyph in glyphs}
    for i, start, text in spans(bodies, cribs, layout):
        assert "".join(key[glyph] for glyph in bodies[i][start:start + len(text)]) == text
    outcome = evaluate(bodies, cribs)
    truth = dict(outcome[cap]["exact"])[layout]
    return {"case": case, "cap": cap, "attempt": attempt, "layout": layout,
            "truth_scores": truth, "summary": outcome, "key": key, "bodies": bodies}


def shuffle_lines(cribs, rng):
    def shuffled(line):
        letters = list(line)
        rng.shuffle(letters)
        return "".join(letters)

    return Cribs(tuple(map(shuffled, cribs.head)), tuple(map(shuffled, cribs.named)),
                 tuple(map(shuffled, cribs.unnamed)))


def fixed_prefix_widths(bodies):
    lcp = prefixes(bodies)
    return tuple(1 + max(lcp[min(i, j), max(i, j)] for j in range(9) if i != j)
                 for i in range(9))


def shuffle_suffixes(bodies, widths, rng):
    shuffles = []
    attempts = []
    for i, (body, width) in enumerate(zip(bodies, widths)):
        suffix = list(body[width:])
        for attempt in range(1, 4097):
            rng.shuffle(suffix)
            if body[width - 1] != suffix[0] and not adjacent_repeats(suffix):
                break
        else:
            raise RuntimeError(f"body {i} exhausted no-double redraws")
        shuffled = body[:width] + tuple(suffix)
        assert Counter(shuffled) == Counter(body)
        shuffles.append(shuffled)
        attempts.append(attempt)
    return tuple(shuffles), attempts


def null_row(result):
    return {
        "role_maxima": [max(out["role_maxima"][role] for out in result.values())
                        for role in range(2)],
        "caps": {cap: {**out, "exact": len(out["exact"])} for cap, out in result.items()},
    }


def evaluate_nulls(bodies, cribs):
    source_rng = random.Random(SOURCE_SEED)
    eye_rng = random.Random(EYE_SEED)
    widths = fixed_prefix_widths(bodies)
    source_packets, eye_packets = [], []
    source_rows, eye_rows = [], []
    for _ in range(NULL_COUNT):
        shuffled_lines = shuffle_lines(cribs, source_rng)
        source_packets.append(shuffled_lines)
        source_rows.append(null_row(evaluate(bodies, shuffled_lines)))
        shuffled_bodies, attempts = shuffle_suffixes(bodies, widths, eye_rng)
        validate_geometry(shuffled_bodies)
        eye_packets.append(shuffled_bodies)
        eye_rows.append({**null_row(evaluate(shuffled_bodies, cribs)), "attempts": attempts})
    return source_packets, eye_packets, source_rows, eye_rows, widths


def shortlist(result, controls):
    selected = []
    for cap, outcome in result.items():
        for layout, scores in outcome["exact"]:
            if min(scores) < 3:
                continue
            ranks = {
                name: [1 + sum(row["role_maxima"][i] >= score for row in nulls)
                       for i, score in enumerate(scores)]
                for name, nulls in controls.items()
            }
            selected.append({"cap": cap, "layout": layout, "scores": scores,
                             "inclusive_numerators_over_400": ranks,
                             "lead": all(rank <= 20 for row in ranks.values() for rank in row)})
    return selected


def main():
    start = utc()
    began = time.perf_counter()
    cpu_start = time.process_time()
    protocol = NOTE.read_text().split("## Test as fixed before running\n", 1)[1]
    protocol = protocol.split("\n## What was run\n", 1)[0].strip()
    assert protocol.startswith("Frozen at")
    raw, cribs = read_source()
    rng = random.Random(PLANT_SEED)
    plants = [plant(cribs, i, rng, 3) for i in range(16)]
    oracles = [plant(cribs, i, rng, 1) for i in range(8)]
    qualified = sum(min(case["truth_scores"]) >= 3 for case in plants)
    print(f"Matched plants: {qualified}/16 meet both transfer floors", flush=True)

    bodies = tuple(body[1:] for body in read_csv())
    validate_geometry(bodies)
    result = evaluate(bodies, cribs)
    source, eyes, source_rows, eye_rows, widths = evaluate_nulls(bodies, cribs)
    controls = {"line_shuffles": source_rows, "suffix_shuffles": eye_rows}
    bulk_path = GENERATED / "PRIMARY_INPUTS.json"
    firm_write(bulk_path, {"plants": plants, "injective_oracles": oracles,
                           "line_shuffles": [case.__dict__ for case in source],
                           "suffix_shuffles": eyes})
    receipt = {
        "start": start, "end": utc(), "wall_seconds": time.perf_counter() - began,
        "cpu_seconds": time.process_time() - cpu_start,
        "protocol_sha256": hashlib.sha256(protocol.encode()).hexdigest(),
        "file_sha256": {str(path.relative_to(ROOT)): sha(path)
                        for path in (SOURCE, CSV, Path(__file__), bulk_path)},
        "source_raw": raw.__dict__, "source_normalized": cribs.__dict__,
        "settings_per_cap": 6 * len(OFFSETS) * len(PAIRS) * len(cribs.named) * len(DISTANCES),
        "seeds": {"plants": PLANT_SEED, "line_shuffles": SOURCE_SEED, "suffix_shuffles": EYE_SEED},
        "body_lengths": LENGTHS, "fixed_prefix_widths": widths,
        "distinct_nulls": {"line_shuffles": len(set(source)), "suffix_shuffles": len(set(eyes))},
        "transfer_qualified": qualified, "eye": result,
        "eye_transfer_survivors": shortlist(result, controls),
        "controls": controls,
    }
    firm_write(RESULTS / "PRIMARY.json", receipt)
    print(json.dumps({key: receipt[key] for key in ("eye", "wall_seconds", "distinct_nulls")},
                     ensure_ascii=False), flush=True)


if __name__ == "__main__":
    main()
