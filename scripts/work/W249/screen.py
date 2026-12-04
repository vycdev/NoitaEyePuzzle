"""Score Crawford's two fixed prayer clauses at literal opening forks."""

from __future__ import annotations

import csv
import json
import random
import re
from collections import Counter, defaultdict
from dataclasses import dataclass
from itertools import combinations
from pathlib import Path
from string import ascii_uppercase
from time import perf_counter

from scripts.corpus import NAMES


ROOT = Path(__file__).resolve().parents[3]
SOURCE = ROOT / "data/reference_texts/kalevala_english_pg5186.txt"
CSV = ROOT / "data/derived/trigrams.csv"
OUT = ROOT / "results/work/W249/primary.json"
PANELS = ("E1", "W1", "E2", "W2", "E3", "W3", "E4", "W4", "E5")
FORKS = (2, 5, 9, 20, 24)
LATE_FORKS = (20, 24)
CLAUSES = ("Come thou hither, thou art needed", "Come thou hither, I implore thee")


def first_difference(left, right):
    return next((i for i, pair in enumerate(zip(left, right)) if pair[0] != pair[1]), None)


def double_positions(seq):
    return tuple(i for i, (a, b) in enumerate(zip(seq, seq[1:])) if a == b)


@dataclass(frozen=True)
class Template:
    spacing: str
    prefix: str
    arms: tuple[str, str]


def templates(lines):
    result = []
    for name, pair in (("spaced", lines), ("compact", tuple(s.replace(" ", "") for s in lines))):
        split = first_difference(*pair)
        assert split is not None
        result.append(Template(name, pair[0][:split], tuple(s[split:] for s in pair)))
    return tuple(result)


def source_templates():
    lines = SOURCE.read_text(encoding="utf-8-sig").splitlines()
    start = lines.index("RUNE I.")
    stop = lines.index("RUNE II.")
    positions = [lines.index(clause + ",", start, stop) for clause in CLAUSES]
    assert positions[1] == positions[0] + 1
    words = [re.findall(r"[A-Za-z]+", lines[i]) for i in positions]
    normalized = tuple(" ".join(re.sub(r"(.)\1+", r"\1", w.upper()) for w in arm) for arm in words)
    return templates(normalized), [i + 1 for i in positions]


@dataclass(frozen=True, order=True)
class Placement:
    spacing: str
    fork: int
    a_panel: int
    b_panel: int


@dataclass(frozen=True)
class Judgement:
    status: str
    chart: tuple = ()
    predictions: tuple = ()
    novel: tuple = ()


def injective_bindings(cells):
    forward = {}
    reverse = {}
    for letter, glyph in cells:
        if forward.get(letter, glyph) != glyph or reverse.get(glyph, letter) != letter:
            return None
        forward[letter] = glyph
        reverse[glyph] = letter
    return forward


def judge(template, placement, bodies):
    fork = placement.fork
    a, b = bodies[placement.a_panel], bodies[placement.b_panel]
    prefix = a[fork - len(template.prefix):fork]
    chart = injective_bindings(zip(template.prefix, prefix))
    if chart is None:
        return Judgement("prefix_conflict")

    cells = tuple(tuple(zip(text, body[fork:fork + len(text)])) for text, body in zip(template.arms, (a, b)))
    forecasts = tuple(tuple((i, chart[letter], glyph) for i, (letter, glyph) in enumerate(arm)
                            if letter in chart) for arm in cells)
    key = tuple(sorted(chart.items()))
    if any(len(arm) < 4 for arm in forecasts):
        return Judgement("insufficient_forecasts", key, forecasts)
    if any(prediction != actual for arm in forecasts for _, prediction, actual in arm):
        return Judgement("forecast_mismatch", key, forecasts)
    novel = tuple((letter, glyph) for arm in cells for letter, glyph in arm if letter not in chart)
    extension = injective_bindings(key + novel)
    if extension is None:
        return Judgement("extension_conflict", key, forecasts)
    return Judgement("hit", key, forecasts, tuple(sorted(set(novel))))


def disjoint_witness(judgements):
    groups = defaultdict(list)
    for slot, outcome in sorted(judgements.items()):
        if outcome.status == "hit":
            groups[(slot.spacing, outcome.chart)].append((slot, outcome))

    best = ()

    def extend(group, start, used, bindings, chosen):
        nonlocal best
        if len(chosen) > len(best) or (len(chosen) == len(best) and chosen < best):
            best = chosen
        for i in range(start, len(group)):
            slot, outcome = group[i]
            panels = {slot.a_panel, slot.b_panel}
            if used & panels:
                continue
            if injective_bindings(bindings + outcome.novel) is not None:
                extend(group, i + 1, used | panels, bindings + outcome.novel, chosen + (slot,))

    for (_, chart), group in groups.items():
        extend(group, 0, set(), chart, ())
    return best


def scan(bodies, variants):
    depths = {(a, b): first_difference(bodies[a], bodies[b]) for a, b in combinations(range(len(bodies)), 2)}
    judgements = {}
    for (a, b), fork in depths.items():
        if fork not in FORKS:
            continue
        for template in variants:
            if fork < len(template.prefix):
                continue
            for left, right in ((a, b), (b, a)):
                if all(fork + len(text) <= len(bodies[panel]) for text, panel in zip(template.arms, (left, right))):
                    slot = Placement(template.spacing, fork, left, right)
                    judgements[slot] = judge(template, slot, bodies)
    return depths, judgements, disjoint_witness(judgements)


def csv_corpus():
    records = {name: [] for name in NAMES}
    with CSV.open(encoding="utf-8", newline="") as handle:
        for row in csv.DictReader(handle):
            panel = records[row["message"]]
            assert int(row["index"]) == len(panel)
            panel.append(row)
    return tuple(records[name] for name in NAMES)


def fresh_key(rng, alphabet):
    return dict(zip(alphabet, rng.sample(range(83), len(alphabet))))


def append_fill(rng, word, pool, length):
    result = list(word)
    while len(result) < length:
        val = rng.choice(pool)
        if not result or val != result[-1]:
            result.append(val)
    return tuple(result)


def practice_cases(variants):
    rng = random.Random(202612040249)
    alphabet = ascii_uppercase + " "
    for template in variants:
        for fork in LATE_FORKS:
            for _ in range(6):
                start = fork - len(template.prefix)
                chart = fresh_key(rng, alphabet)
                other = fresh_key(rng, alphabet)
                while other[template.prefix[0]] == chart[template.prefix[0]]:
                    other = fresh_key(rng, alphabet)
                pool = tuple(sorted(set(range(83)) - set(chart.values()) - set(other.values())))
                roles = rng.sample(range(9), 4)
                background = rng.sample(pool, 7)
                padding_a = append_fill(rng, background[:1], pool, start) if start else ()
                padding_b = append_fill(rng, background[1:2], pool, start) if start else ()
                unused = [i for i in range(9) if i not in roles]
                filler = {i: append_fill(rng, (v,), pool, 64) for i, v in zip(unused, background[2:])}

                def packet(arms, switched=False):
                    result = dict(filler)
                    for j, (role, arm) in enumerate(zip(roles, arms)):
                        local = other if switched and j >= 2 else chart
                        pad = padding_b if switched and j >= 2 else padding_a
                        text = template.prefix + template.arms[arm]
                        encrypted = tuple(local[c] for c in text)
                        inverse = {glyph: letter for letter, glyph in local.items()}
                        assert "".join(inverse[glyph] for glyph in encrypted) == text
                        result[role] = append_fill(rng, pad + encrypted, pool, 64)
                        assert double_positions(result[role]) == tuple(start + i for i in double_positions(text))
                    assert not any(double_positions(result[i]) for i in unused)
                    return tuple(result[i] for i in range(9))

                split = packet((0, 1, 0, 1))
                same = packet((0, 0, 0, 0))
                switched = packet((0, 1, 0, 1), switched=True)
                bad_panel = roles[3]
                location = rng.choice([fork + i for i, c in enumerate(template.arms[1])
                                       if i > 1 and c != " " and c in template.prefix])
                fault = rng.choice([v for v in pool if v not in split[bad_panel][location - 1:location + 2]])
                corrupted = list(split)
                row = corrupted[bad_panel]
                corrupted[bad_panel] = row[:location] + (fault,) + row[location + 1:]
                assert double_positions(corrupted[bad_panel]) == double_positions(row)
                yield (("split", split, 2), ("same_request", same, 0), ("one_fault", tuple(corrupted), 1),
                       ("chart_switch", switched, 1))


def shuffled_templates(variants, rng):
    spaced = variants[0]
    wanted_doubles = tuple(double_positions(variants[1].prefix + arm) for arm in variants[1].arms)
    attempts = 0
    while True:
        attempts += 1
        shuffled = []
        for arm in spaced.arms:
            letters = [c for c in arm if c != " "]
            rng.shuffle(letters)
            remaining = iter(letters)
            shuffled.append("".join(" " if c == " " else next(remaining) for c in arm))
        phrases = tuple(spaced.prefix + suffix for suffix in shuffled)
        proposal_doubles = tuple(double_positions(s.replace(" ", "")) for s in phrases)
        if shuffled[0][0] != shuffled[1][0] and proposal_doubles == wanted_doubles:
            return templates(phrases), attempts


def display_slot(slot):
    return {"spacing": slot.spacing, "fork": slot.fork, "a_panel": PANELS[slot.a_panel], "b_panel": PANELS[slot.b_panel]}


def summarize(scan_result):
    depths, judgements, witness = scan_result
    return {
        "pair_forks": {f"{PANELS[a]}:{PANELS[b]}": fork for (a, b), fork in depths.items()},
        "menu_counts": dict(Counter(f"{slot.spacing}@{slot.fork}" for slot in judgements)),
        "outcomes": dict(Counter(outcome.status for outcome in judgements.values())),
        "score": len(witness),
        "selected_witness": [display_slot(slot) for slot in witness],
        "trials": [{**display_slot(slot), **outcome.__dict__} for slot, outcome in sorted(judgements.items())],
    }


def main():
    from scripts.work.W249.replay import checked_scan, physical_corpus, prefix_certificates

    start_time = perf_counter()
    variants, lines = source_templates()
    controls = defaultdict(list)
    for group in practice_cases(variants):
        for kind, bodies, expected in group:
            trial = checked_scan(bodies, variants)
            controls[kind].append({"score": len(trial[2]), "hit_count": sum(j.status == "hit" for j in trial[1].values())})
            assert len(trial[2]) == expected, (kind, controls[kind][-1])
    after_control = perf_counter()

    records = csv_corpus()
    physical = physical_corpus(records)
    target = tuple(tuple(int(row["value"]) for row in rows[1:]) for rows in records)
    physical_bodies = tuple(tuple(cell["value"] for cell in row[1:]) for row in physical)
    eye = checked_scan(target, variants, physical_bodies)
    assert set(eye[0].values()) == set(FORKS)
    certificates = prefix_certificates(physical, variants, eye)
    null_rng = random.Random(202612041249)
    nulls = []
    null_menu = Counter()
    for _ in range(399):
        shuffled, attempts = shuffled_templates(variants, null_rng)
        trial = checked_scan(target, shuffled, physical_bodies)
        null_menu.update(trial[1].keys())
        nulls.append({"score": len(trial[2]), "draws": attempts, "suffixes": shuffled[0].arms})

    assert set(null_menu) == set(eye[1]) and set(null_menu.values()) == {399}
    score = len(eye[2])
    tail = 1 + sum(row["score"] >= score for row in nulls)
    record = {
        "source_lines_one_based": lines,
        "templates": [template.__dict__ for template in variants],
        "eye_lengths": list(map(len, target)),
        "physical_trigrams_verified": sum(map(len, physical)),
        "eye": summarize(eye),
        "prefix_conflict_certificates": certificates,
        "controls": controls,
        "joint_null": {"draws": nulls, "tail_numerator": tail, "tail_denominator": 400},
        "elapsed_seconds": {"practice": after_control - start_time, "total": perf_counter() - start_time},
    }
    OUT.write_text(json.dumps(record, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"eye_score": score, "eye_status": record["eye"]["outcomes"],
                      "eye_trials": len(eye[1]), "tail": f"{tail}/400", "seconds": record["elapsed_seconds"]}))


if __name__ == "__main__":
    main()
